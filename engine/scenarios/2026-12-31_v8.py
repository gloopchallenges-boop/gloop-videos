"""2026-12-31 v8 — WHO FIRST: the GIANT PIGEON (New Year's Eve special; reskin of 2026-12-24 v3 robin). Snowy town square on
NYE with fireworks: a grumpy giant pigeon in a tiny party hat perches on the iron lamp bracket of a big clock tower (nearly
midnight). Glasses skin. Older notes: Snowy town square
at night: a huge decorated Christmas tree with string lights, far houses with lit windows. Gloop (orange, reindeer-antler skin)
+ two rival blobs bounce as passive rigid balls on the snow between a stack of wrapped presents and a snowy market stall.
A giant robin perched on a snowy tree branch swoops down feet-first at seeded-random times at where a random remaining blob
WAS a moment ago; the feet snatch whoever they touch. Gloop snatched = fail (dropped back feathery & dizzy).
Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import newyear as NY; draw_blob = NY.apply('glasses')

SAY = 'the giant pigeon'
SEED = int(os.environ.get('SEED', 4))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PIGEON?'; S.HOOK2_SIZE = 82; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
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
S.AMB = {'drone': 44, 'wind': 0.04}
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 760), _sr.uniform(1.2, 2.2)) for _ in range(40)]
SNOWF = [(_sr.uniform(0, W), _sr.uniform(0, H), _sr.uniform(2, 4.5), _sr.uniform(40, 90)) for _ in range(60)]
LIGHTC = ('#ff5a5a', '#ffd84a', '#5ad0ff', '#7dff8a', '#ff8ad8')
def bulbs(c, t, pts, r=7):
    for k, (x, y) in enumerate(pts):
        on = 0.55 + 0.45 * (math.sin(t * 3 + k * 1.7) > -0.3)
        cr, cg, cb = rgb(LIGHTC[k % 5]); c.set_source_rgb(cr * on, cg * on, cb * on); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def tree_layer(c, cx, ytop, w, h, col):
    c.move_to(cx, ytop); c.line_to(cx + w / 2, ytop + h); c.line_to(cx - w / 2, ytop + h); c.close_path(); c.set_source_rgb(*rgb(col)); c.fill()
def draw_bg(c, t):   # snowy town square on New Year's Eve: fireworks, far houses with lit windows, a big clock tower on the left with an iron lamp bracket
    c.set_source_rgb(*rgb('#141a2e')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.95, 0.95, 1, 0.45)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    NY.firework(c, t, 760, 560, 0.2, 2.6, '#ff5a8a', 120); NY.firework(c, t, 940, 700, 1.1, 3.0, '#ffd84a', 100); NY.firework(c, t, 560, 480, 1.9, 2.8, '#4ac0ff', 90)
    hx = 420
    for k, (w_, h_) in enumerate(((150, 230), (130, 300), (170, 210), (140, 270), (160, 240))):
        x0 = hx + k * 135; y0 = 1300 - h_
        c.set_source_rgb(*rgb(('#2a2a40', '#30283e', '#263044')[k % 3])); c.rectangle(x0, y0, w_, 1300 - y0); c.fill()
        c.set_source_rgb(*rgb('#e8eef6')); c.move_to(x0 - 10, y0 + 4); c.line_to(x0 + w_ / 2, y0 - 50); c.line_to(x0 + w_ + 10, y0 + 4); c.close_path(); c.fill()
        c.set_source_rgb(*rgb(('#2a2a40', '#30283e', '#263044')[k % 3])); c.move_to(x0 + 6, y0 + 6); c.line_to(x0 + w_ / 2, y0 - 36); c.line_to(x0 + w_ - 6, y0 + 6); c.close_path(); c.fill()
        for j in range(2):
            for i in range(2):
                lit = (k + i + j) % 3 != 0
                c.set_source_rgb(*rgb('#e8c870' if lit else '#1c1c2c')); c.rectangle(x0 + 24 + i * (w_ - 72), y0 + 40 + j * 80, 24, 34); c.fill()
    c.set_source_rgb(*rgb('#4a5470')); c.rectangle(0, 1290, W, GROUND - 1290); c.fill()
    c.set_source_rgb(*rgb('#6a7490')); c.rectangle(0, 1290, W, 14); c.fill()
    c.set_source_rgb(*rgb('#3a3a48')); c.set_line_width(3); pts = []   # string lights across the square
    c.move_to(600, 760); c.curve_to(760, 860, 900, 860, W + 10, 780); c.stroke()
    for k in range(10):
        u = k / 9; x = (1 - u) ** 3 * 600 + 3 * (1 - u) ** 2 * u * 760 + 3 * (1 - u) * u * u * 900 + u ** 3 * (W + 10)
        y = (1 - u) ** 3 * 760 + 3 * (1 - u) ** 2 * u * 860 + 3 * (1 - u) * u * u * 860 + u ** 3 * (780); pts.append((x, y + 8))
    bulbs(c, t, pts, 8)
    # big stone clock tower on the left, the clock nearly at midnight
    cx = 150
    c.set_source_rgb(*rgb('#3a3648')); c.rectangle(cx - 130, 560, 260, 1300 - 560); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
    for yy in range(600, 1300, 60): c.move_to(cx - 130, yy); c.line_to(cx + 130, yy); c.stroke()
    c.set_source_rgb(*rgb('#2a2638')); c.move_to(cx - 150, 560); c.line_to(cx, 380); c.line_to(cx + 150, 560); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#eef2f8')); c.move_to(cx - 150, 560); c.line_to(cx - 120, 540); c.line_to(cx + 120, 540); c.line_to(cx + 150, 560); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#c8a040')); c.arc(cx, 700, 100, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#f0e8cc')); c.arc(cx, 700, 86, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a2018')); c.set_line_width(5)
    for k in range(12): a = k / 12 * 2 * math.pi; c.move_to(cx + math.cos(a) * 70, 700 + math.sin(a) * 70); c.line_to(cx + math.cos(a) * 80, 700 + math.sin(a) * 80); c.stroke()
    c.set_line_width(9); c.move_to(cx, 700); c.line_to(cx - 3, 650); c.stroke(); c.set_line_width(6); c.move_to(cx, 700); c.line_to(cx - 8, 632); c.stroke()
    c.set_source_rgb(*rgb('#2a2018')); c.arc(cx, 700, 8, 0, 2 * math.pi); c.fill()
    for k in range(3): c.set_source_rgb(*rgb('#e8c870' if k != 1 else '#1c1c2c')); rrect(c, cx - 70 + k * 50, 1000, 36, 70, 18); c.fill()
    c.set_source_rgb(*rgb('#2a2638')); rrect(c, cx - 40, 1180, 80, 120, 40); c.fill()
    # iron lamp bracket reaching out of the tower (the pigeon perches on it), with a hanging lantern + garland
    c.set_source_rgb(*rgb('#22202a')); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx + 120, 900); c.line_to(590, 890); c.stroke()
    c.set_line_width(7); c.move_to(cx + 120, 960); c.curve_to(240, 930, 300, 900, 360, 895); c.stroke()
    c.set_line_width(4); c.move_to(570, 892); c.line_to(570, 940); c.stroke()
    c.set_source_rgb(*rgb('#22202a')); rrect(c, 548, 940, 44, 64, 8); c.fill()
    c.set_source_rgb(*rgb('#f0d890')); rrect(c, 556, 950, 28, 44, 4); c.fill()
    for k in range(9):
        x = 290 + k * 34; c.set_source_rgb(*rgb(NY.CONF[k % 5])); c.move_to(x - 9, 896); c.line_to(x + 9, 896); c.line_to(x, 918); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#eef2f8')); c.move_to(270, 886)
    for k in range(8): c.curve_to(280 + k * 40, 874, 296 + k * 40, 874, 310 + k * 40, 884)
    c.line_to(598, 884); c.line_to(270, 888); c.close_path(); c.fill()

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant grumpy pigeon, feet at (hx, hy); plump when perched, wings out while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -150; grey, dark, light = rgb('#8a90a4'), rgb('#5a6074'), rgb('#b4b8c8')
    if fly:
        fl = math.sin(t * 18) * 0.55
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 60, by - 20); c.rotate(s_ * (-0.3 - 0.6 * fl))
            c.set_source_rgb(*light); c.move_to(0, -30); c.curve_to(s_ * 120, -90, s_ * 220, -40, s_ * 240, 0)
            for k in range(4): c.line_to(s_ * (220 - k * 40), 26 + (k % 2) * 16)
            c.line_to(0, 34); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#2a2c38')); c.move_to(s_ * 70, -20); c.line_to(s_ * 90, -24); c.line_to(s_ * 100, 26); c.line_to(s_ * 80, 28); c.close_path(); c.fill()   # wing bars
            c.move_to(s_ * 120, -18); c.line_to(s_ * 140, -20); c.line_to(s_ * 148, 22); c.line_to(s_ * 128, 24); c.close_path(); c.fill()
            c.restore()
    c.set_source_rgb(*dark); c.move_to(-40, by + 60); c.line_to(-150, by + 110 + 10 * math.sin(t * 2)); c.line_to(-130, by + 146); c.line_to(-20, by + 100); c.close_path(); c.fill()   # tail
    c.set_source_rgb(*rgb('#1e2028')); c.move_to(-140, by + 120 + 10 * math.sin(t * 2)); c.line_to(-130, by + 146); c.line_to(-122, by + 138); c.close_path(); c.fill()
    c.set_source_rgb(*grey); c.save(); c.translate(0, by); c.scale(124, 116); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # plump body
    c.set_source_rgb(*rgb('#4a8a7a')); c.save(); c.translate(26, by - 30); c.scale(70, 52); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # iridescent neck
    c.set_source_rgb(*rgb('#7a5a9a')); c.save(); c.translate(36, by - 4); c.scale(56, 30); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgb(*grey); c.save(); c.translate(30, by - 66); c.scale(58, 50); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    if not fly:
        c.set_source_rgb(*light); c.save(); c.translate(-46, by + 14); c.rotate(0.3); c.scale(62, 86); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wing
        c.set_source_rgb(*rgb('#2a2c38'))
        for k in (0, 1): c.save(); c.translate(-50 + k * 14, by + 10 + k * 34); c.rotate(0.3); c.rectangle(-40, -8, 80, 14); c.restore(); c.fill()
    ey = by - 74 + 2 * math.sin(t * 1.3)
    for s_ in (-1, 1):
        ex = 32 + s_ * 26
        c.set_source_rgb(*rgb('#f09a3a')); c.arc(ex, ey, 13, 0, 2 * math.pi); c.fill()   # orange pigeon eyes
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(ex + 1, ey + 1, 7 if mo > 0 else 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#3a3c48')); c.set_line_width(6); c.move_to(ex - 15, ey - 17 - (s_ * 4 if mo > 0 else 0)); c.line_to(ex + 15, ey - 17 + (s_ * 4 if mo > 0 else 0)); c.stroke()   # grumpy brow
    c.set_source_rgb(*rgb('#eae6ee')); c.save(); c.translate(32, ey + 16); c.scale(14, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # white cere
    c.set_source_rgb(*rgb('#2a2a34')); c.move_to(20, ey + 20); c.line_to(44, ey + 20); c.line_to(32, ey + 46); c.close_path(); c.fill()   # beak
    c.save(); c.translate(52, by - 116); c.rotate(0.35)   # tiny party hat
    c.move_to(-20, 0); c.line_to(0, -56); c.line_to(20, 0); c.close_path(); c.set_source_rgb(*rgb('#ff5a8a')); c.fill()
    c.set_source_rgb(*rgb('#ffd84a')); c.set_line_width(5); c.move_to(-12, -22); c.line_to(12, -22); c.stroke(); c.arc(0, -58, 7, 0, 2 * math.pi); c.fill()
    c.restore()
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # pink legs + toes down to (0, 0)
        c.set_source_rgb(*rgb('#d87a8a')); c.set_line_width(10); c.move_to(s_ * 26, by + 106); c.line_to(s_ * 26, -10); c.stroke()
        c.set_line_width(6)
        for k in (-1, 0, 1): c.move_to(s_ * 26, -10); c.line_to(s_ * 26 + k * 24 * sp, 4); c.stroke()
    c.restore()

def gift(c, x, y, w, h, col, rib):   # a party crate (gold band + star)
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgb(*rgb(rib)); c.rectangle(x, y + h / 2 - 10, w, 20); c.fill()
    c.set_source_rgba(0, 0, 0, 0.15); c.rectangle(x + w - 12, y, 12, h); c.fill()
    c.set_source_rgb(*rgb('#ffe070')); star_path(c, x + w * 0.45, y + h * 0.24, 12); c.fill()
PEBBLES = [(_sr.uniform(20, W - 20), _sr.uniform(GROUND + 30, H - 20), _sr.uniform(6, 14)) for _ in range(20)]
def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#c8d2e2')); c.fill()   # packed snow
    c.set_source_rgba(0.6, 0.66, 0.8, 0.5)
    for (x, y, r) in PEBBLES: c.save(); c.translate(x, y); c.scale(r, r * 0.45); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # footprints
    c.set_source_rgb(*rgb('#eef2f8')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: tall stack of wrapped presents
    cols = (('#5a3a8a', '#e8c050'), ('#2a6a8a', '#e8c050'), ('#8a2a5a', '#e8c050'), ('#2a5a4a', '#e8c050'), ('#4a3a6a', '#e8c050'))
    for k, yy in enumerate(range(GROUND - 110, 900, -110)):
        off = (k * 29) % 30 - 15; col, rib = cols[k % 5]
        gift(c, -30 + off, yy, x1 + 30, 108, col, rib)
        c.set_source_rgb(*rgb('#f4f8fc')); c.rectangle(-30 + off, yy, x1 + 30, 8); c.fill()
    x0 = XMAX + R   # right wall: snowy wooden market stall
    c.set_source_rgb(*rgb('#6a4a30')); c.rectangle(x0, 1000, W - x0 + 20, GROUND - 1000 + 4); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for yy in range(1030, GROUND, 40): c.move_to(x0, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgb(*rgb('#8a6040')); c.rectangle(x0 - 10, 1180, W - x0 + 20, 26); c.fill()   # counter
    for k in range(3): c.set_source_rgb(*rgb(NY.CONF[k])); c.move_to(x0 + 16 + k * 34, 1146); c.line_to(x0 + 44 + k * 34, 1146); c.line_to(x0 + 40 + k * 34, 1180); c.line_to(x0 + 20 + k * 34, 1180); c.close_path(); c.fill()   # party cups on counter
    c.set_source_rgb(*rgb('#6a3a9a')); c.move_to(x0 - 20, 1000); c.line_to(W + 20, 1000); c.line_to(W + 20, 900); c.line_to(x0 + 20, 900); c.close_path(); c.fill()   # striped roof
    c.set_source_rgb(*rgb('#f0ece4'))
    for k in range(4): c.move_to(x0 + 6 + k * 40, 1000); c.line_to(x0 + 26 + k * 40, 1000); c.line_to(x0 + 40 + k * 40, 900); c.line_to(x0 + 20 + k * 40, 900); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f4f8fc')); c.move_to(x0 + 14, 900)
    for k in range(5): c.curve_to(x0 + 20 + k * 30, 876, x0 + 34 + k * 30, 876, x0 + 44 + k * 30, 900)
    c.line_to(W + 20, 900); c.line_to(W + 20, 892); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a3a2e')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):   # gently falling snow
    c.set_source_rgba(1, 1, 1, 0.7)
    for (x, y, r, v) in SNOWF:
        yy = (y + t * v) % (H - HEAD) + HEAD; xx = (x + 20 * math.sin(t * 0.8 + y)) % W
        c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()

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
    NY.header_confetti(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'eaten', [(NAMES[i], round(EATEN_AT[i] - S.T_START, 1)) for i in range(3) if EATEN_AT[i]], 'strikes', len([s for s in STR if S.T_START <= s['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
