"""2026-12-28 v2 — WHO FIRST [STYLE TEST]: the GIANT FLAMINGO (reskin of 2026-12-26 v3 parrot). Sunny pastel resort pool
deck, bright style-test palette. Gloop (orange) + two rival blobs bounce as passive rigid balls on mint deck tiles between a
striped lilac pool-house wall and a stack of folded pastel sun loungers. A giant grumpy flamingo perched on the end of the
diving board swoops down feet-first at seeded-random times at where a random remaining blob WAS a moment ago; whoever the
feet touch is snatched. Gloop snatched = fail (dropped back wet & dizzy). Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant flamingo'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT FLAMINGO?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.CARD = ['The flamingo grabs *ONE* blob at a time', 'Pick one: *ORANGE|#ff8a1f*, *BLUE|#4a90d0* or *PINK|#e070a0*?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (450, 882); TIP_R = 52; T_OUT, T_HOLD, T_BACK = 0.32, 0.08, 0.45
NAMES = ['GLOOP', 'BLUE', 'ROSIE']
SKINS = [('#ffd36b', '#ff8a1f', '#c45a00'), ('#b8dcff', '#4a90d0', '#2a5a8a'), ('#ffd0e4', '#e070a0', '#8a3a5a')]

TER = Terrain(GROUND, seed=SEED, bumps=4, amp=10, soft=False)
xs0 = rng.sample([250, 420, 600, 780], 3)
balls = [Ball(xs0[i], TER, R=R, seed=SEED * 3 + i, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 300)) for i in range(3)]
STR = []; t = 0.45
while t < S.T_END + 1:
    STR.append({'t': t}); t += rng.uniform(1.4, 2.4)
N0 = int(40 * FPS); POS = [], ; POS = []; EATEN_AT = [None, None, None]; T_FAIL = None; HIST = []
caught = {}   # blob -> strike index
def tongue_tip(s, t):
    k = t - s['t']
    if k < 0 or k > T_OUT + T_HOLD + T_BACK: return None
    tx, ty = s['tx'], s['ty']
    if k < T_OUT: a = ease(k / T_OUT)
    elif k < T_OUT + T_HOLD: a = 1
    else: a = 1 - ease((k - T_OUT - T_HOLD) / T_BACK)
    ax = clamp(a / 0.55, 0, 1); ay = clamp((a - 0.35) / 0.65, 0, 1)   # owl swoop: glide across high first, then drop talons-first
    return lerp(MOUTH[0], tx, ease(ax)), lerp(MOUTH[1], ty, ay * ay * (3 - 2 * ay)), k < T_OUT + T_HOLD
for f in range(N0):
    t = f / FPS
    HIST.append([(b.x, b.y) for b in balls])
    for si, s in enumerate(STR):
        if 'tx' not in s and t >= s['t'] - 0.001:
            alive = [i for i in range(3) if EATEN_AT[i] is None and i not in caught.values()]
            if s['t'] > S.T_END - T_OUT - T_HOLD: s['tx'], s['ty'], s['who'], s['skip'] = MOUTH[0], MOUTH[1], None, True   # too late to land before TIME: owl stays perched
            elif s['t'] < S.T_START or not alive or T_FAIL is not None:
                s['tx'], s['ty'], s['who'] = rng.choice((XMIN + 20, XMAX - 20)), GROUND - 40, None
            else:
                w = rng.choice(alive); lag = int(rng.uniform(0.7, 1.1) * FPS)
                px, py = HIST[max(0, f - lag)][w]; s['tx'], s['ty'], s['who'] = px, py, w
    for i, b in enumerate(balls):
        if EATEN_AT[i] is None and i not in caught: b.step(t)
    for i in range(3):   # rival collisions
        for j in range(i + 1, 3):
            a, b = balls[i], balls[j]
            if EATEN_AT[i] is not None or EATEN_AT[j] is not None or i in caught or j in caught: continue
            dx, dy = b.x - a.x, b.y - a.y; d = math.hypot(dx, dy)
            if 0 < d < 2 * R:
                nx, ny = dx / d, dy / d; ov = 2 * R - d
                a.x -= nx * ov / 2; a.y -= ny * ov / 2; b.x += nx * ov / 2; b.y += ny * ov / 2
                rel = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
                if rel > 0:
                    j_ = rel * 0.95; a.vx -= j_ * nx; a.vy -= j_ * ny; b.vx += j_ * nx; b.vy += j_ * ny
    for si, s in enumerate(STR):   # tongue catches whoever the extending tip touches
        if 'tx' not in s or s['t'] < S.T_START or T_FAIL is not None and s['t'] > T_FAIL: continue
        tip = tongue_tip(s, t)
        if tip and tip[2] and si not in caught.values():
            for i, b in sorted(enumerate(balls), key=lambda ib: math.hypot(ib[1].x - tip[0], ib[1].y - tip[1])):   # nearest blob first
                if EATEN_AT[i] is None and i not in caught and t < S.T_END and math.hypot(b.x - tip[0], b.y - tip[1]) < R + TIP_R:
                    caught[i] = si; s['got'] = i; s['tcatch'] = t
                    if i == 0 and T_FAIL is None: T_FAIL = t
                    break
    for i, si in list(caught.items()):
        s = STR[si]; tip = tongue_tip(s, t)
        if tip is None: EATEN_AT[i] = t; del caught[i]
    POS.append([(b.x, b.y) for b in balls])
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
END = S.END = Ending(S)
SPIT_T = (EATEN_AT[0] + 0.5) if T_FAIL else None
if T_FAIL:   # eagle drops Gloop back feathery & dizzy
    sx, sy = 540, GROUND - R
    S.GRAB = (sx, sy)
else:
    gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = POS[gi][0]
S.events = []
for s in STR:
    if s['t'] < S.T_RES + 0.1 and not s.get('skip'): S.events.append([s['t'], 'whoosh'])
    if 'got' in s and s['tcatch'] <= S.T_RES + 0.01: S.events.append([s['tcatch'], 'pop']); S.events.append([s['tcatch'] + 0.3, 'thump', 0.8])
for b in balls:
    for (tl, xl, imp) in b.landings:
        if tl < S.T_RES + 1.0: S.events.append([tl, 'hop'])
if T_FAIL: S.events.append([SPIT_T, 'pop'])
S.AMB = {'drone': 44, 'wind': 0.03}
def eaten(i, t): return EATEN_AT[i] is not None and t >= EATEN_AT[i]

def draw_bar(c, t, f):
    for i in range(3):
        x = W / 2 - 170 + i * 170; y = 232; gone = eaten(i, t) or (i in [s.get('got') for s in STR if s.get('tcatch', 99) <= t])
        sk = SKINS[i] if not gone else ('#5a5664', '#3a3644', '#2a2634')
        c.save(); c.translate(x, y)
        c.set_source_rgb(0, 0, 0); c.arc(0, 0, 36, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb(sk[1])); c.arc(0, 0, 30, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(-10, -4, 7, 0, 2 * math.pi); c.fill(); c.arc(10, -4, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.06, 0.05); c.arc(-9, -3, 3.5, 0, 2 * math.pi); c.fill(); c.arc(11, -3, 3.5, 0, 2 * math.pi); c.fill()
        if gone:
            c.set_source_rgb(*rgb('#ff4d4d')); c.set_line_width(8); c.move_to(-26, -26); c.line_to(26, 26); c.stroke(); c.move_to(26, -26); c.line_to(-26, 26); c.stroke()
        c.restore()
        if i == 0: text_at(c, 'YOU?', x, y + 52, 0.0001 + 22, rgb('#ffd36b'), lw=5) if False else None
S.draw_bar = draw_bar

_sr = random.Random(5)
CLOUDS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 220, 700), _sr.uniform(0.7, 1.2), _sr.uniform(8, 16)) for _ in range(4)]
def draw_bg(c, t):   # sunny pastel resort: sky, pastel hotel with balconies, palms, turquoise pool with a float, diving board the flamingo sits on
    c.set_source_rgb(*rgb('#86cdf2')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#aadcf6')); c.rectangle(0, 820, W, 300); c.fill()
    c.set_source_rgb(*rgb('#fff6d0')); c.arc(880, 620, 58, 0, 2 * math.pi); c.fill()
    for (cx, cy, sc, v) in CLOUDS:
        x = (cx + t * v) % (W + 300) - 150; c.set_source_rgb(1, 1, 1)
        for (dx, dy, r) in ((0, 0, 40), (44, -16, 50), (96, 0, 40), (48, 10, 40)): c.arc(x + dx * sc, cy + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    # pastel hotel block in the back
    c.set_source_rgb(*rgb('#f6c8d4')); c.rectangle(420, 760, 560, 480); c.fill()
    c.set_source_rgb(*rgb('#e8a8bc')); c.rectangle(420, 740, 560, 26); c.fill()
    for row in range(4):
        for col in range(4):
            x = 450 + col * 134; y = 800 + row * 108
            c.set_source_rgb(*rgb('#5aa8d8')); rrect(c, x, y, 76, 60, 8); c.fill()
            c.set_source_rgb(1, 1, 1); c.rectangle(x - 8, y + 58, 92, 8); c.fill()
            for k in range(5): c.rectangle(x - 6 + k * 21, y + 58, 4, 26); c.fill()
    for (px, h, lean) in ((330, 400, -0.10), (1000, 340, 0.12)):   # palms
        c.set_source_rgb(*rgb('#b08a6a')); c.set_line_width(24); c.move_to(px, 1300); c.curve_to(px + lean * 300, 1300 - h * 0.5, px + lean * 500, 1300 - h * 0.8, px + lean * 600, 1300 - h); c.stroke()
        tx, ty = px + lean * 600, 1300 - h; c.set_source_rgb(*rgb('#2eaa5a'))
        for a in (-2.6, -2.0, -1.3, -0.7, -0.2):
            c.save(); c.translate(tx, ty); c.rotate(a + 0.05 * math.sin(t * 1.5 + a)); c.move_to(0, 0); c.curve_to(60, -40, 130, -30, 170, 20); c.curve_to(120, 0, 60, 4, 0, 0); c.fill(); c.restore()
    # pool deck edge + turquoise pool
    c.set_source_rgb(*rgb('#f4f0e6')); c.rectangle(0, 1236, W, 30); c.fill()
    c.set_source_rgb(*rgb('#3cc8d8')); c.rectangle(0, 1266, W, 120); c.fill()
    c.set_source_rgba(1, 1, 1, 0.65); c.set_line_width(5)
    for k in range(5): y = 1290 + k * 20; x0 = (k * 210 + t * 35 * (1 if k % 2 else -1)) % W; c.move_to(x0, y); c.curve_to(x0 + 20, y - 6, x0 + 40, y + 6, x0 + 60, y); c.stroke()
    fx = 760 + 40 * math.sin(t * 0.4); fy = 1316 + 4 * math.sin(t * 2)   # a lilac donut float
    c.set_source_rgb(*rgb('#b898e8')); c.save(); c.translate(fx, fy); c.scale(70, 24); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#3cc8d8')); c.save(); c.translate(fx, fy - 3); c.scale(28, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#f4f0e6')); c.rectangle(0, 1386, W, 24); c.fill()
    c.set_source_rgb(*rgb('#cfeee2')); c.rectangle(0, 1410, W, GROUND - 1410); c.fill()   # far deck
    # diving board sticking out of the left wall; the flamingo perches near its tip
    c.set_source_rgb(*rgb('#b0b8c4')); c.rectangle(XMIN - R, 900, 40, 30); c.fill()
    c.set_source_rgb(*rgb('#3a9ad8')); rrect(c, XMIN - R, 882, 620 - (XMIN - R), 26, 10); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(XMIN - R, 905, 620 - (XMIN - R), 5); c.fill()
    c.set_source_rgb(*rgb('#b0b8c4')); c.set_line_width(12); c.move_to(XMIN - R, 1040); c.line_to(300, 908); c.stroke()   # steel brace

def yeti_body(c, t): pass

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

PINK, PINK_D, PINK_L = rgb('#f27aa6'), rgb('#d85a8a'), rgb('#ffa8c8')
def draw_snake(c, t, hx, hy, mo, bulge):   # the giant flamingo, feet at (hx, hy); one-leg perch, pink/black wings spread while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.76 if fly else 0.8
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -250
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if fly:
        fl = math.sin(t * 14) * 0.5
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 50, by - 10); c.rotate(s_ * (-0.35 - 0.6 * fl))
            c.set_source_rgb(0.12, 0.1, 0.12); c.move_to(0, -30); c.line_to(s_ * 270, -40); c.line_to(s_ * 280, 10); c.line_to(0, 30); c.close_path(); c.fill()   # black flight feathers
            c.set_source_rgb(*PINK); c.move_to(0, -34); c.line_to(s_ * 190, -40); c.line_to(s_ * 200, 14); c.line_to(0, 34); c.close_path(); c.fill()
            c.restore()
    # legs: long thin pink legs to the feet at (0, 0)
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    c.set_source_rgb(*PINK_D); c.set_line_width(11)
    if fly:
        for s_ in (-1, 1): c.move_to(s_ * 14, by + 50); c.line_to(s_ * 18, by + 150); c.line_to(s_ * 14, -8); c.stroke()
    else:
        c.move_to(-6, by + 50); c.line_to(-4, by + 150); c.line_to(-2, -8); c.stroke()   # standing leg
        c.move_to(16, by + 50); c.line_to(60, by + 130); c.line_to(10, by + 170); c.stroke()   # tucked leg
    for s_ in ((-1, 1) if fly else (-1,)):
        x0 = s_ * 14 if fly else -2
        c.set_source_rgb(*PINK_D); c.move_to(x0 - 30 * sp - 6, 2); c.line_to(x0 + 30 * sp + 6, 2); c.line_to(x0, -14); c.close_path(); c.fill()   # webbed foot
    c.set_source_rgb(*PINK); c.save(); c.translate(0, by); c.scale(110, 66); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    c.move_to(-110, by - 4); c.line_to(-160, by - 30); c.line_to(-150, by + 14); c.close_path(); c.fill()   # tail tuft
    if not fly:
        c.set_source_rgb(*PINK_L); c.save(); c.translate(-10, by - 6); c.scale(80, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wing
        c.set_source_rgb(0.12, 0.1, 0.12); c.move_to(-90, by - 4); c.line_to(-130, by + 6); c.line_to(-86, by + 16); c.close_path(); c.fill()
    # S-shaped neck up to a small head
    hy_ = by - 200 + 4 * math.sin(t * 1.3); hx_ = 40
    c.set_source_rgb(*PINK); c.set_line_width(30)
    c.move_to(80, by - 20); c.curve_to(140, by - 90, 0, by - 120, 20, by - 170); c.line_to(hx_, hy_); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.arc(hx_, hy_, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(hx_ - 6, hy_ - 6, 10, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.06, 0.05, 0.05); c.arc(hx_ - 8, hy_ - 5, 6 if mo > 0 else 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#a83a68')); c.set_line_width(5); c.move_to(hx_ - 24, hy_ - 22 + (4 if mo > 0 else 0)); c.line_to(hx_ + 6, hy_ - 18); c.stroke()   # grumpy brow
    # bent beak pointing down-left: pale with a black tip
    c.set_source_rgb(*rgb('#f4ece4')); c.move_to(hx_ - 20, hy_ - 14); c.line_to(hx_ - 56, hy_ - 6); c.line_to(hx_ - 66, hy_ + 30); c.line_to(hx_ - 46, hy_ + 26); c.line_to(hx_ - 30, hy_ + 14); c.close_path(); c.fill()
    c.set_source_rgb(0.12, 0.1, 0.12); c.move_to(hx_ - 58, hy_ + 4); c.line_to(hx_ - 68, hy_ + 34); c.line_to(hx_ - 46, hy_ + 26); c.close_path(); c.fill()
    c.restore()

TILES = [(x, y) for x in range(0, W + 90, 90) for y in range(GROUND, H, 90)]
def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#bfe8d4')); c.fill()   # mint deck tiles
    c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(4)
    for x in range(0, W + 1, 90): c.move_to(x, GROUND + 14); c.line_to(x, H); c.stroke()
    for y in range(GROUND + 80, H, 90): c.move_to(0, y); c.line_to(W, y); c.stroke()
    c.set_source_rgb(*rgb('#9ed4bc')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: striped lilac/white pool-house wall
    for k, xx in enumerate(range(-20, int(x1), 26)):
        c.set_source_rgb(*rgb('#c4a8f0' if k % 2 else '#f8f4ff')); c.rectangle(xx, 860, 26, H - 860); c.fill()
    c.set_source_rgb(*rgb('#9a7ad8')); c.rectangle(x1 - 14, 860, 14, H - 860); c.fill()
    c.set_source_rgb(*rgb('#4ab0e8')); c.move_to(-20, 860); c.line_to(x1 + 20, 860); c.line_to(x1, 820); c.line_to(-20, 820); c.close_path(); c.fill()   # blue roof edge
    x0 = XMAX + R   # right wall: a stack of folded pastel sun loungers
    cols = ('#4ab0e8', '#ff8ab4', '#7ad878', '#a88ae8', '#40c8c8', '#f8f4ff')
    for k, yy in enumerate(range(GROUND - 60, 860, -64)):
        c.set_source_rgb(*rgb('#e8e4dc')); c.rectangle(x0 + 2, yy + 46, W - x0, 12); c.fill()   # white frame
        c.set_source_rgb(*rgb(cols[k % len(cols)])); rrect(c, x0 + 8, yy, W - x0 + 40, 48, 12); c.fill()
        c.set_source_rgba(1, 1, 1, 0.6)
        for xx in range(x0 + 30, W, 40): c.rectangle(xx, yy + 4, 14, 40); c.fill()   # stripes
    c.set_source_rgb(*rgb('#9ed4bc')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):   # a beach ball rolling slowly on the far deck
    k = (t * 0.05) % 1; cx = 260 + k * 560; cy = 1450; r = 26
    c.save(); c.translate(cx, cy); c.rotate(k * 14)
    for j, col in enumerate(('#ff6a7a', '#ffffff', '#4ab0e8', '#ffffff', '#7ad878', '#ffffff')):
        c.set_source_rgb(*rgb(col)); c.move_to(0, 0); c.arc(0, 0, r, j * math.pi / 3, (j + 1) * math.pi / 3); c.close_path(); c.fill()
    c.restore()
def render(f, c):
    t = f / FPS; fi = min(f, len(POS) - 1)
    c.save()
    draw_bg(c, t); draw_floor(c)
    hx, hy, mo = snake_head(t)
    active = (None, (hx, hy, True)) if mo > 0 else None
    if SPIT_T and SPIT_T - 0.15 <= t < SPIT_T + 0.3: mo = 1.0
    bulge = 0.0
    for i in range(3):
        if EATEN_AT[i] and EATEN_AT[i] <= t < EATEN_AT[i] + 1.4 and not (i == 0 and SPIT_T and t >= SPIT_T): bulge = max(bulge, 1 - (t - EATEN_AT[i]) / 1.4 * 0.6)
    draw_snake(c, t, hx, hy, mo, bulge)
    for i in range(3):
        if eaten(i, t) and not (i == 0 and SPIT_T and t >= SPIT_T):
            k = clamp((t - EATEN_AT[i]) / 0.45, 0, 1)
            if i == 0:
                if SPIT_T and t < SPIT_T: draw_blob(c, t, hx, hy - 10, 'scared', 0, R=R)
                continue
            if k >= 1: continue
            x = lerp(MOUTH[0], 820, k); y = lerp(MOUTH[1], 640, k) - 120 * math.sin(math.pi * k); sc = 1 - 0.6 * k
            c.save(); c.translate(x, y); c.scale(sc, sc); draw_blob(c, t + i, 0, 0, 'scared', 0, R=R, skin=SKINS[i], sweat=False); c.restore(); continue
        x, y = POS[fi][i]
        for s in STR:   # being reeled in
            if s.get('got') == i and s['tcatch'] <= t:
                tip = tongue_tip(s, t)
                if tip: x, y = tip[0], tip[1]
        if i == 0 and SPIT_T and t >= SPIT_T:
            k = clamp((t - SPIT_T) / 0.5, 0, 1); x = lerp(MOUTH[0], S.GRAB[0], k); y = lerp(MOUTH[1], S.GRAB[1], k) - 260 * math.sin(math.pi * k)
            if t >= END.T_GRAB: x, y = S.GRAB
        if i == 0 and (END.carried(t) or (t >= END.T_GRAB)): x, y = (END.carry_xy(t) if END.carried(t) else S.GRAB)
        hh = max(0, TER.y(x) - R - y); kk = 1 / (1 + hh / 220)
        if not END.carried(t) or i:
            c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(x, TER.y(x) + 3); c.scale(R * (0.5 + 0.4 * kk), 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        danger = active is not None and math.hypot(active[1][0] - x, active[1][1] - y) < 300
        if i == 0:
            mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if danger or T_FAIL and t >= T_FAIL else 'worried')
            slimy = SPIT_T and t >= SPIT_T
            draw_blob(c, t, x, y, mood, 0, R=R, skin=SKINS[0], dizzy=bool(slimy))
            if slimy:
                c.set_source_rgba(0.6, 0.85, 1.0, 0.95)
                for j in range(4): c.arc(x - 45 + j * 30, y - R - 10 - 30 * ((t * 1.2 + j * 0.27) % 1), 6, 0, 2 * math.pi); c.fill()
        else:
            draw_blob(c, t + i, x, y, 'scared' if danger else 'worried', 0, R=R, skin=SKINS[i], sweat=False)
    draw_snow(c, t)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'eaten', [(NAMES[i], round(EATEN_AT[i] - S.T_START, 1)) for i in range(3) if EATEN_AT[i]], 'strikes', len([s for s in STR if S.T_START <= s['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
