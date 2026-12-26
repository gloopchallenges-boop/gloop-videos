"""2026-12-26 v3 — WHO FIRST [STYLE TEST]: the GIANT PARROT (reskin of 2026-12-23 v1 vulture). Sunny tropical beach,
bright style-test palette. Gloop (orange) + two rival blobs bounce as passive rigid balls on pastel coral sand between a
striped beach-hut wall and a stack of surfboards. A giant scarlet macaw perched on the hut's bamboo awning pole swoops
down feet-first at seeded-random times at where a random remaining blob WAS a moment ago; whoever the feet touch is
snatched. Gloop snatched = fail (dropped back sandy & dizzy). Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant parrot'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PARROT?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.CARD = ['The parrot grabs *ONE* blob at a time', 'Pick one: *ORANGE|#ff8a1f*, *BLUE|#4a90d0* or *PINK|#e070a0*?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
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
CLOUDS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 220, 760), _sr.uniform(0.7, 1.2), _sr.uniform(8, 16)) for _ in range(4)]
def draw_bg(c, t):   # sunny tropical beach: flat sky blue, turquoise sea, a far green island, palms, bamboo awning pole the parrot sits on
    c.set_source_rgb(*rgb('#7cc8f0')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#a4daf6')); c.rectangle(0, 860, W, 300); c.fill()   # paler sky near the horizon
    c.set_source_rgb(*rgb('#fff6d0')); c.arc(860, 640, 62, 0, 2 * math.pi); c.fill()   # sun
    for (cx, cy, sc, v) in CLOUDS:
        x = (cx + t * v) % (W + 300) - 150; c.set_source_rgb(1, 1, 1)
        for (dx, dy, r) in ((0, 0, 40), (44, -16, 50), (96, 0, 40), (48, 10, 40)): c.arc(x + dx * sc, cy + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3ab89a')); c.move_to(560, 1160); c.curve_to(640, 1090, 780, 1080, 860, 1160); c.close_path(); c.fill()   # far island
    c.set_source_rgb(*rgb('#28c0c8')); c.rectangle(0, 1160, W, 180); c.fill()   # turquoise sea
    c.set_source_rgb(*rgb('#1a9ab8')); c.rectangle(0, 1160, W, 24); c.fill()
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(5)
    for k in range(6): y = 1210 + k * 22; x0 = (k * 190 + t * 40 * (1 if k % 2 else -1)) % W; c.move_to(x0, y); c.line_to(x0 + 60, y); c.stroke()
    c.set_source_rgb(1, 1, 1); c.move_to(0, 1330)   # foam line
    for x in range(0, W + 30, 30): c.line_to(x, 1330 + 8 * math.sin(x * 0.05 + t * 2))
    c.line_to(W, 1350); c.line_to(0, 1350); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f4dcd8')); c.rectangle(0, 1346, W, GROUND - 1346); c.fill()   # far beach (pastel coral sand)
    for (px, h, lean) in ((720, 360, 0.18), (900, 300, -0.12)):   # palms
        c.set_source_rgb(*rgb('#a8806a')); c.set_line_width(26); c.move_to(px, 1380); c.curve_to(px + lean * 300, 1380 - h * 0.5, px + lean * 500, 1380 - h * 0.8, px + lean * 600, 1380 - h); c.stroke()
        tx, ty = px + lean * 600, 1380 - h; c.set_source_rgb(*rgb('#2eaa5a'))
        for a in (-2.6, -2.0, -1.3, -0.7, -0.2):
            c.save(); c.translate(tx, ty); c.rotate(a + 0.05 * math.sin(t * 1.5 + a)); c.move_to(0, 0); c.curve_to(60, -40, 130, -30, 170, 20); c.curve_to(120, 0, 60, 4, 0, 0); c.fill(); c.restore()
    # beach hut's bamboo awning pole sticking out of the left wall; the parrot perches near its tip
    c.set_source_rgb(*rgb('#c8b070')); c.rectangle(XMIN - R, 882, 600 - (XMIN - R), 28); c.fill()
    c.set_source_rgb(*rgb('#8a7040'))
    for xx in range(XMIN - R + 60, 600, 90): c.rectangle(xx, 882, 6, 28); c.fill()   # bamboo joints
    c.set_source_rgb(*rgb('#a08848')); c.set_line_width(14); c.move_to(XMIN - R, 1040); c.line_to(330, 910); c.stroke()   # brace
    c.set_source_rgb(*rgb('#5a4a30')); c.set_line_width(4); c.move_to(505, 910); c.line_to(505, 960); c.stroke(); c.move_to(585, 910); c.line_to(585, 960); c.stroke()
    c.set_source_rgb(*rgb('#40b8e0')); rrect(c, 486, 958, 120, 50, 10); c.fill()   # hanging surf-shack sign
    c.set_source_rgb(1, 1, 1); font(c, 26); e = c.text_extents('ALOHA'); c.move_to(546 - e.width / 2 - e.x_bearing, 993); c.show_text('ALOHA')

def yeti_body(c, t): pass

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant scarlet macaw, feet at (hx, hy); upright when perched, red/yellow/blue wings spread while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -170; red, yel, blu = rgb('#d8303a'), rgb('#f2c832'), rgb('#2a62c8')
    if not fly:   # long tail hanging down behind the perch
        c.set_source_rgb(*blu); c.move_to(-26, by + 120); c.line_to(26, by + 120); c.line_to(14, by + 330); c.line_to(-8, by + 330); c.close_path(); c.fill()
        c.set_source_rgb(*red); c.move_to(-8, by + 120); c.line_to(8, by + 120); c.line_to(3, by + 300); c.close_path(); c.fill()
    if fly:
        fl = math.sin(t * 16) * 0.5
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 60, by - 10); c.rotate(s_ * (-0.35 - 0.6 * fl))
            for (col, L, w0) in ((blu, 250, 56), (yel, 180, 44), (red, 110, 40)):   # banded wing: red shoulder, yellow band, blue flight feathers
                c.set_source_rgb(*col); c.move_to(0, -w0 * 0.6); c.line_to(s_ * L, -40); c.line_to(s_ * (L + 10), 10); c.line_to(0, w0 * 0.6); c.close_path(); c.fill()
            c.restore()
        c.set_source_rgb(*blu); c.move_to(-22, by + 110); c.line_to(22, by + 110); c.line_to(10, by + 260); c.line_to(-6, by + 260); c.close_path(); c.fill()   # tail streaming
    c.set_source_rgb(*red); c.save(); c.translate(0, by + 30); c.scale(86, 125); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    if not fly:
        for s_ in (-1, 1):   # folded wings: yellow band + blue tips
            c.save(); c.translate(s_ * 72, by + 50); c.rotate(s_ * -0.12)
            c.set_source_rgb(*blu); c.save(); c.scale(34, 110); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*yel); c.save(); c.translate(0, -40); c.scale(32, 44); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.restore()
    hy_ = by - 110 + 3 * math.sin(t * 1.3)
    c.set_source_rgb(*red); c.save(); c.translate(0, hy_); c.scale(66, 62); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    for s_ in (-1, 1):
        c.set_source_rgb(*rgb('#f6f0ea')); c.save(); c.translate(s_ * 28, hy_ - 2); c.scale(26, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # white face patch
        c.set_source_rgb(0.95, 0.9, 0.6); c.arc(s_ * 28, hy_ - 4, 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 28, hy_ - 3, 6 if mo > 0 else 5, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#8a1a20')); c.set_line_width(5); c.move_to(s_ * 14, hy_ - 22); c.line_to(s_ * 42, hy_ - 14 - (6 if mo > 0 else 0)); c.stroke()   # grumpy brow
    # big hooked beak: pale upper mandible curling over a black lower one
    c.set_source_rgb(*rgb('#2a2426')); c.save(); c.translate(0, hy_ + 40); c.scale(20, 16); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#ece4d4')); c.move_to(-22, hy_ + 8); c.line_to(22, hy_ + 8); c.curve_to(26, hy_ + 40, 14, hy_ + 64, -2, hy_ + 70); c.curve_to(2, hy_ + 52, -14, hy_ + 34, -22, hy_ + 8); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a3030')); c.move_to(6, hy_ + 52); c.curve_to(12, hy_ + 62, 6, hy_ + 70, -2, hy_ + 70); c.curve_to(0, hy_ + 62, 2, hy_ + 56, 6, hy_ + 52); c.fill()
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # grey zygodactyl feet reaching down to (0, 0)
        c.set_source_rgb(*rgb('#6a6670')); rrect(c, s_ * 28 - 9, by + 140, 18, -by - 156, 8); c.fill()
        c.set_source_rgb(*rgb('#3a3640')); c.set_line_width(8)
        for k in (-1, 1): c.move_to(s_ * 28, -14); c.line_to(s_ * 28 + k * 24 * sp, 4); c.stroke()
    c.restore()

PEBBLES = [(_sr.uniform(20, W - 20), _sr.uniform(GROUND + 30, H - 20), _sr.uniform(5, 12)) for _ in range(20)]
def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#ecc8c4')); c.fill()   # pastel coral sand
    for j, (x, y, r) in enumerate(PEBBLES):   # little shells + pebbles
        c.set_source_rgb(*rgb(('#ffffff', '#c8a0b8', '#a8d8e8')[j % 3])); c.save(); c.translate(x, y); c.scale(r, r * 0.6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#d8aeb0')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: striped mint/white beach-hut wall
    for k, xx in enumerate(range(-20, int(x1), 26)):
        c.set_source_rgb(*rgb('#6ad8b8' if k % 2 else '#f4fbf8')); c.rectangle(xx, 870, 26, H - 870); c.fill()
    c.set_source_rgb(*rgb('#3ab890')); c.rectangle(x1 - 14, 870, 14, H - 870); c.fill()
    c.set_source_rgb(*rgb('#e86a8a')); c.move_to(-20, 870); c.line_to(x1 + 20, 870); c.line_to(x1, 830); c.line_to(-20, 830); c.close_path(); c.fill()   # pink roof edge
    x0 = XMAX + R   # right wall: a stack of pastel surfboards lying flat
    cols = ('#4ab0e8', '#ff7aa8', '#7ad878', '#a88ae8', '#40c8c8', '#ff9ac0')
    for k, yy in enumerate(range(GROUND - 70, 860, -74)):
        c.set_source_rgb(*rgb(cols[k % len(cols)])); rrect(c, x0 + 2, yy, W - x0 + 60, 66, 33); c.fill()
        c.set_source_rgb(1, 1, 1); c.rectangle(x0 + 20, yy + 29, W - x0, 8); c.fill()   # stringer stripe
    c.set_source_rgb(*rgb('#d8aeb0')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):   # a beach ball resting by the hut + a little crab scuttling on the far beach
    k = (t * 0.07) % 1; cx = 200 + k * 700; cy = 1420
    c.set_source_rgb(*rgb('#e84a5a')); c.save(); c.translate(cx, cy); c.scale(26, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_width(5)
    for s_ in (-1, 1):
        for j in range(3): c.move_to(cx + s_ * 20, cy + 2); c.line_to(cx + s_ * (34 + j * 4), cy + 12 + j * 3 + 3 * math.sin(t * 20 + j)); c.stroke()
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
                c.set_source_rgba(0.93, 0.78, 0.76, 0.95)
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
