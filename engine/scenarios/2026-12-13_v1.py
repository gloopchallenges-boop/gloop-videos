"""2026-12-13 v1 — WHO FIRST: the GIANT CROW (based on 2026-12-11 v2 bat). Gloop (orange) + two rival blobs bounce as passive
rigid balls on a frosty cornfield at night, between a hay-bale stack and an old farm cart. A giant crow perched on a
scarecrow's arm swoops down talons-first at seeded-random times at where a random remaining blob WAS a moment ago; the
talons snatch whoever they touch and carry them up. Gloop snatched = fail (dropped back feathery & dizzy). Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant crow'
SEED = int(os.environ.get('SEED', 4))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT CROW?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.0; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (400, 900); TIP_R = 52; T_OUT, T_HOLD, T_BACK = 0.32, 0.08, 0.45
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
if T_FAIL:   # yeti tosses Gloop out snowy & dizzy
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
S.AMB = {'drone': 40, 'wind': 0.01}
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


_sr = random.Random(7)
STALKS = [(x + _sr.uniform(-14, 14), _sr.uniform(120, 220), _sr.uniform(-0.15, 0.15)) for x in range(-10, W + 30, 46)]
STARS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 20, 820), _sr.uniform(1.5, 3.2), _sr.uniform(0, 6.3)) for _ in range(40)]
FLAKES = [(_sr.uniform(0, W), _sr.uniform(0, 1), _sr.uniform(5, 9), _sr.uniform(2, 4)) for _ in range(22)]
def draw_bg(c, t):   # frosty cornfield at night: navy sky, moon, far barn + silo, dry corn rows, the scarecrow the crow sits on
    c.set_source_rgb(*rgb('#141a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r, ph) in STARS:
        c.set_source_rgba(0.85, 0.88, 1, 0.35 + 0.25 * math.sin(t * 2 + ph)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(830, 560, 54, 0, 2 * math.pi); c.fill()
    # far hills, barn + silo
    c.set_source_rgb(*rgb('#1c2236')); c.move_to(0, 1180); c.curve_to(250, 1080, 520, 1150, 700, 1100); c.curve_to(860, 1060, 980, 1110, W, 1090); c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a2226')); c.rectangle(640, 1010, 150, 110); c.fill()
    c.move_to(625, 1012); c.line_to(715, 950); c.line_to(805, 1012); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#2a1a1e')); c.rectangle(695, 1060, 40, 60); c.fill()
    c.set_source_rgb(*rgb('#e0c070')); c.rectangle(660, 1030, 22, 18); c.fill()   # one lit window
    c.set_source_rgb(*rgb('#2e3448')); c.rectangle(805, 960, 56, 160); c.fill(); c.arc(833, 960, 28, math.pi, 0); c.fill()
    # dry corn rows
    c.set_source_rgb(*rgb('#22283a')); c.rectangle(0, 1250, W, GROUND - 1250); c.fill()
    for (x, h, lean) in STALKS:
        y0 = 1330; sway = 6 * math.sin(t * 1.3 + x * 0.02)
        c.set_source_rgb(*rgb('#4a4230')); c.set_line_width(7); c.move_to(x, y0); c.line_to(x + lean * h + sway, y0 - h); c.stroke()
        c.set_source_rgb(*rgb('#5a5038')); c.set_line_width(5)
        for k in (0.35, 0.6, 0.85):
            px, py = x + lean * h * k + sway * k, y0 - h * k
            for s_ in (-1, 1): c.move_to(px, py); c.curve_to(px + s_ * 26, py - 10, px + s_ * 44, py + 4, px + s_ * 56, py + 22); c.stroke()
    # scarecrow (the crow's perch) at MOUTH
    px, py = MOUTH
    c.set_source_rgb(*rgb('#4a3626')); c.rectangle(px - 9, py - 120, 18, GROUND - py + 120); c.fill()   # pole
    c.rectangle(px - 200, py, 400, 16); c.fill()   # crossbar
    c.set_source_rgb(*rgb('#3a4a6a')); c.move_to(px - 60, py - 10); c.line_to(px + 60, py - 10); c.line_to(px + 70, py + 160); c.line_to(px - 70, py + 160); c.close_path(); c.fill()   # old coat
    c.move_to(px - 60, py - 6); c.line_to(px - 190, py + 2); c.line_to(px - 190, py + 34); c.line_to(px - 60, py + 50); c.close_path(); c.fill()
    c.move_to(px + 60, py - 6); c.line_to(px + 190, py + 2); c.line_to(px + 190, py + 34); c.line_to(px + 60, py + 50); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#c8a860'))   # straw tufts
    for sx in (-196, 196):
        for k in range(5): c.move_to(px + sx, py + 6 + k * 6); c.line_to(px + sx + (1 if sx > 0 else -1) * (18 + 6 * (k % 2)), py + 4 + k * 9); c.set_line_width(4); c.stroke()
    c.set_source_rgb(*rgb('#d8c8a0')); c.arc(px, py - 62, 40, 0, 2 * math.pi); c.fill()   # sack head
    c.set_source_rgb(*rgb('#3a2a1e')); c.set_line_width(4)
    for s_ in (-1, 1): c.move_to(px + s_ * 22, py - 76); c.line_to(px + s_ * 10, py - 64); c.stroke(); c.move_to(px + s_ * 10, py - 76); c.line_to(px + s_ * 22, py - 64); c.stroke()
    c.move_to(px - 16, py - 44); c.curve_to(px - 6, py - 38, px + 6, py - 50, px + 16, py - 42); c.stroke()
    c.set_source_rgb(*rgb('#5a3a28')); c.rectangle(px - 58, py - 104, 116, 12); c.fill(); c.rectangle(px - 34, py - 140, 68, 40); c.fill()   # hat
def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0


def draw_snake(c, t, hx, hy, mo, bulge):   # the giant crow, talons at (hx, hy); wings folded when perched, flapping while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -120; body, wing, feat = rgb('#22202e'), rgb('#2c2a3c'), rgb('#3c3a52')
    fl = math.sin(t * 18) * 0.7 if fly else 0
    if not fly:   # tail feathers pointing back-down
        c.set_source_rgb(*wing); c.move_to(-40, by + 40); c.line_to(-150, by + 130); c.line_to(-120, by + 150); c.line_to(-20, by + 70); c.close_path(); c.fill()
    for s_ in (-1, 1):
        if fly:   # big feathered wings, fingered tips
            c.set_source_rgb(*wing); c.move_to(s_ * 40, by - 30)
            c.curve_to(s_ * 160, by - 120 - 90 * fl, s_ * 260, by - 110 - 120 * fl, s_ * 330, by - 80 - 120 * fl)
            for k in range(4):
                ex = s_ * (330 - k * 40); ey = by - 80 - 120 * fl + k * 34
                c.line_to(ex - s_ * 12, ey + 40); c.line_to(ex - s_ * 30, ey + 30)
            c.curve_to(s_ * 180, by + 30, s_ * 100, by + 40, s_ * 40, by + 30); c.close_path(); c.fill()
            c.set_source_rgb(*feat); c.set_line_width(5)
            for k in range(3): c.move_to(s_ * (90 + k * 60), by - 30 - 30 * fl - k * 10); c.line_to(s_ * (120 + k * 60), by + 10 - 20 * fl); c.stroke()
        else:
            c.set_source_rgb(*wing); c.move_to(s_ * 30, by - 70); c.curve_to(s_ * 110, by - 40, s_ * 100, by + 60, s_ * 40, by + 100); c.line_to(s_ * 20, by); c.close_path(); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(0, by); c.scale(72, 96); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*feat); c.save(); c.translate(0, by + 18); c.scale(44, 60); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if fly:   # tail fan below
        c.set_source_rgb(*wing); c.move_to(-26, by + 80); c.line_to(-60, by + 150); c.line_to(60, by + 150); c.line_to(26, by + 80); c.close_path(); c.fill()
    hy_ = by - 112 + 3 * math.sin(t * 1.6)
    c.set_source_rgb(*body); c.arc(0, hy_, 60, 0, 2 * math.pi); c.fill()
    c.move_to(-30, hy_ - 52); c.line_to(-6, hy_ - 84); c.line_to(6, hy_ - 56); c.close_path(); c.fill()   # head tuft
    op = 14 if mo > 0 else 4   # big grey beak, opens when striking
    c.set_source_rgb(*rgb('#7a7a86')); c.move_to(-30, hy_ + 6); c.line_to(0, hy_ + 86); c.line_to(30, hy_ + 6); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#5a5a66')); c.move_to(-26, hy_ + 18 + op); c.line_to(0, hy_ + 78 + op); c.line_to(26, hy_ + 18 + op); c.close_path(); c.fill()
    for s_ in (-1, 1):
        c.set_source_rgb(*rgb('#e8e2c8')); c.arc(s_ * 26, hy_ - 10, 15, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 24, hy_ - 8, 9 if mo > 0 else 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#0e0c16')); c.set_line_width(7)   # angry brows
    c.move_to(-50, hy_ - 34); c.line_to(-10, hy_ - 20); c.stroke(); c.move_to(50, hy_ - 34); c.line_to(10, hy_ - 20); c.stroke()
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # legs + talons reaching down to (0, 0)
        c.set_source_rgb(*rgb('#4a4650')); c.set_line_width(10); c.move_to(s_ * 22, by + 80); c.line_to(s_ * 22, -16); c.stroke()
        c.set_source_rgb(*rgb('#1a1820')); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-1, 0, 1): c.move_to(s_ * 22, -16); c.line_to(s_ * 22 + k * 20 * sp + s_ * 6, 4); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.restore()

def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#3e3a34')); c.fill()   # frozen field dirt
    c.set_source_rgba(0.1, 0.08, 0.06, 0.5)
    for k in range(30):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; c.save(); c.translate(x, y); c.scale(20, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#b8c4d4')); c.set_line_width(7)   # frost on top
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: stack of hay bales
    for k, yy in enumerate(range(GROUND - 100, 860, -100)):
        c.set_source_rgb(*rgb(('#8a7a4a', '#7a6a40')[k % 2])); rrect(c, -40, yy, x1 + 40, 96, 10); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5); c.move_to(-40, yy + 32); c.line_to(x1, yy + 32); c.stroke(); c.move_to(-40, yy + 64); c.line_to(x1, yy + 64); c.stroke()
        c.set_source_rgba(0.85, 0.9, 1, 0.5); c.rectangle(-40, yy, x1 + 40, 6); c.fill()
    c.set_source_rgb(*rgb('#7a6a40')); c.rectangle(-40, GROUND, x1 + 40, H - GROUND); c.fill()
    x0 = XMAX + R   # right wall: old wooden farm cart on end + crates
    c.set_source_rgb(*rgb('#5a4030')); c.rectangle(x0, 900, W - x0 + 20, H - 900); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(5)
    for yy in range(940, GROUND, 70): c.move_to(x0, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgb(*rgb('#3a2a20')); c.set_line_width(12); c.arc(x0 + 80, 1200, 70, 0, 2 * math.pi); c.stroke()   # wheel
    for a in range(6): c.move_to(x0 + 80, 1200); c.line_to(x0 + 80 + 70 * math.cos(a * 1.047), 1200 + 70 * math.sin(a * 1.047)); c.stroke()
    c.set_source_rgba(0.85, 0.9, 1, 0.5); c.rectangle(x0, 900, W - x0 + 20, 8); c.fill()

def draw_snow(c, t):
    for (x, ph, sp, r) in FLAKES:
        k = (t / sp + ph) % 1; y = HEAD + k * (H - HEAD); xx = x + 20 * math.sin(t + ph * 6)
        c.set_source_rgba(0.9, 0.92, 1, 0.55); c.arc(xx, y, r, 0, 2 * math.pi); c.fill()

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
            x = lerp(MOUTH[0], 760, k); y = lerp(MOUTH[1], 420, k) - 120 * math.sin(math.pi * k); sc = 1 - 0.6 * k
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
                c.set_source_rgba(1, 1, 1, 0.95)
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
