"""2026-12-21 v2 — WHO FIRST: the GIANT PUFFIN (reskin of 2026-12-19 v1 eagle). Sea-cliff puffin colony at night. Gloop (orange) + two rival blobs bounce as
passive rigid balls on a dusty canyon floor at night, between a layered rock cliff and a pile of boulders. A giant bald eagle
perched on a dead pine branch swoops down talons-first at seeded-random times at where a random remaining blob WAS a moment
ago; the talons snatch whoever they touch and carry them up. Gloop snatched = fail (dropped back feathery & dizzy).
Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant puffin'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PUFFIN?'; S.HOOK2_SIZE = 82; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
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
S.AMB = {'drone': 42, 'wind': 0.035}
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 760), _sr.uniform(1.2, 2.2)) for _ in range(38)]
DUST = [(_sr.uniform(0, W), _sr.uniform(0, H), _sr.uniform(1.5, 3), _sr.uniform(60, 130)) for _ in range(22)]
def draw_bg(c, t):   # sea-cliff puffin colony at night: moon over the sea, far sea stack, the mossy rock ledge the puffin sits on
    c.set_source_rgb(*rgb('#121a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.94, 1, 0.4)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8e2cc')); c.arc(800, 560, 62, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1c2a44')); c.rectangle(0, 1080, W, GROUND - 1080); c.fill()   # sea
    c.set_source_rgba(0.9, 0.88, 0.75, 0.35)   # moon glitter path
    for k in range(9):
        yy = 1100 + k * 22; ww = 30 + k * 14 + 10 * math.sin(t * 2 + k); c.rectangle(800 - ww / 2, yy, ww, 5); c.fill()
    c.set_source_rgba(0.6, 0.7, 0.9, 0.18); c.set_line_width(3)
    for k in range(6):
        yy = 1120 + k * 30; ph = (t * 40 + k * 70) % 200
        for x in range(-200, W, 200): c.move_to(x + ph, yy); c.line_to(x + ph + 60, yy); c.stroke()
    c.set_source_rgb(*rgb('#2a3044')); c.move_to(640, 1090); c.line_to(660, 930); c.line_to(700, 900); c.line_to(740, 935); c.line_to(752, 1090); c.close_path(); c.fill()   # far sea stack
    c.set_source_rgb(*rgb('#2e4a3a')); c.move_to(650, 935); c.line_to(700, 900); c.line_to(742, 938); c.line_to(700, 925); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#1e2630')); c.move_to(0, 1260)   # far headland
    for x in range(0, W + 1, 90): c.line_to(x, 1240 - 26 * math.sin(x / 260) - (30 if x < 300 else 0))
    c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    # mossy rock ledge sticking out of the left cliff, the puffin perches near its tip
    c.set_source_rgb(*rgb('#4a4650')); c.move_to(XMIN - R, 896); c.curve_to(300, 892, 450, 896, 590, 892)
    c.curve_to(600, 910, 580, 930, 540, 936); c.curve_to(400, 950, 260, 960, XMIN - R, 990); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3e6a46')); c.move_to(XMIN - R, 896); c.curve_to(300, 888, 450, 892, 590, 888); c.line_to(588, 900); c.curve_to(440, 904, 300, 902, XMIN - R, 910); c.close_path(); c.fill()

def yeti_body(c, t): pass

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant puffin, feet at (hx, hy); perched when mo == 0, short wings whirring while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -170; black, white = rgb('#1c1a22'), rgb('#f2efe6')
    if fly:   # short stubby wings beating fast
        fl = math.sin(t * 34) * 0.6
        for s_ in (-1, 1):
            c.set_source_rgb(*black); c.save(); c.translate(s_ * 80, by - 10); c.rotate(s_ * (-0.5 - 0.7 * fl)); c.scale(150, 46); c.arc(s_ * 0.8, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*black); c.save(); c.translate(0, by + 20); c.scale(104, 138); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # black back
    c.set_source_rgb(*white); c.save(); c.translate(0, by + 44); c.scale(72, 106); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # white belly
    if not fly:
        for s_ in (-1, 1): c.set_source_rgb(*black); c.save(); c.translate(s_ * 88, by + 40); c.scale(30, 100); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wings
    hy_ = by - 120 + 3 * math.sin(t * 1.6)
    c.set_source_rgb(*black); c.save(); c.translate(0, hy_); c.scale(88, 80); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # black cap
    c.set_source_rgb(*rgb('#dcdad4')); c.save(); c.translate(0, hy_ + 8); c.scale(74, 62); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # pale face
    c.set_source_rgb(*black); c.save(); c.translate(0, hy_ + 74); c.scale(76, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # collar
    for s_ in (-1, 1):
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 34, hy_ - 4, 10 if mo > 0 else 8, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#d84a3a')); c.set_line_width(4); c.arc(s_ * 34, hy_ - 4, 14, 0, 2 * math.pi); c.stroke()   # red eye ring
        c.set_source_rgb(*rgb('#5a5a66')); c.set_line_width(5); c.move_to(s_ * 22, hy_ - 22); c.line_to(s_ * 56, hy_ + 4 - (8 if mo > 0 else 0)); c.stroke()   # grumpy brow
    # big triangular striped beak (grey-blue base, yellow band, red tip)
    bx, bw, bh = 0, 40, 70
    for (col, k0, k1) in (('#4a5a7a', 0.0, 0.35), ('#e8c840', 0.35, 0.48), ('#d8402e', 0.48, 1.0)):
        c.set_source_rgb(*rgb(col))
        c.move_to(-bw * (1 - k0), hy_ + 10 + bh * k0); c.line_to(bw * (1 - k0), hy_ + 10 + bh * k0)
        c.line_to(bw * (1 - k1) + 2, hy_ + 10 + bh * k1); c.line_to(-bw * (1 - k1) - 2, hy_ + 10 + bh * k1); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(3); c.move_to(-bw * 0.8, hy_ + 30); c.line_to(0, hy_ + 52); c.line_to(bw * 0.8, hy_ + 30); c.stroke()
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # red legs + webbed feet reaching down to (0, 0)
        c.set_source_rgb(*rgb('#c8442e')); rrect(c, s_ * 30 - 11, by + 120, 22, -by - 140, 10); c.fill()
        c.move_to(s_ * 30, -18); c.line_to(s_ * 30 - 26 * sp, 6); c.line_to(s_ * 30 + 26 * sp + s_ * 6, 6); c.close_path(); c.fill()
    c.restore()

THRIFT = [(_sr.uniform(20, W - 20), _sr.uniform(GROUND + 30, H - 20)) for _ in range(26)]
def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#4a6e44')); c.fill()   # grassy clifftop turf
    c.set_source_rgba(0.1, 0.16, 0.1, 0.6)
    for k in range(10):   # puffin burrows
        x = (k * 211 + 60) % W; y = GROUND + 90 + (k * 97) % 230; c.save(); c.translate(x, y); c.scale(26, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for (x, y) in THRIFT:   # sea-pink clumps
        c.set_source_rgb(*rgb('#2e4a30')); c.arc(x, y + 6, 14, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#c88aa8'))
        for dx in (-8, 0, 8): c.arc(x + dx, y - 4 - abs(dx) * 0.3, 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#5a7a4c')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: grey sea cliff with a grassy top
    c.set_source_rgb(*rgb('#4a4650')); c.rectangle(-20, 880, x1 + 20, H - 880); c.fill()
    for k, yy in enumerate(range(990, GROUND + 200, 110)):
        c.set_source_rgb(*rgb(('#56525c', '#403c46')[k % 2])); c.rectangle(-20, yy, x1 + 20 - (14 if k % 2 else 0), 50); c.fill()
    c.set_source_rgb(*rgb('#3e6a46')); c.rectangle(-20, 880, x1 + 24, 20); c.fill()
    x0 = XMAX + R   # right wall: stacked lobster pots
    for k, yy in enumerate(range(GROUND - 110, 880, -110)):
        for j, xx in enumerate(range(int(x0) - (40 if k % 2 else 0), W + 60, 150)):
            c.set_source_rgb(*rgb(('#6a4a34', '#5a3e2c')[(j + k) % 2])); rrect(c, xx, yy, 140, 104, 12); c.fill()
            c.set_source_rgb(*rgb('#2a2a30')); rrect(c, xx + 10, yy + 12, 120, 80, 8); c.fill()
            c.set_source_rgba(0.7, 0.75, 0.7, 0.55); c.set_line_width(3)
            for g in range(1, 6): c.move_to(xx + 10 + g * 20, yy + 12); c.line_to(xx + 10 + g * 20, yy + 92); c.stroke()
            for g in range(1, 4): c.move_to(xx + 10, yy + 12 + g * 20); c.line_to(xx + 130, yy + 12 + g * 20); c.stroke()
            c.set_source_rgb(*rgb(('#2a8a8a', '#c8a040')[(j + k) % 2])); c.arc(xx + 128, yy + 6, 12, 0, 2 * math.pi); c.fill()   # buoy
    c.set_source_rgb(*rgb('#2e2a30')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):   # drifting sea spray on the wind
    c.set_source_rgba(0.85, 0.9, 0.95, 0.22)
    for (x, y, r, v) in DUST:
        xx = (x + t * v) % W; yy = (y + 15 * math.sin(t + x)) % (H - HEAD) + HEAD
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

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'eaten', [(NAMES[i], round(EATEN_AT[i] - S.T_START, 1)) for i in range(3) if EATEN_AT[i]], 'strikes', len([s for s in STR if S.T_START <= s['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
