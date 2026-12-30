"""2026-12-30 v1 — WHO FIRST [STYLE TEST]: the GIANT COCKATOO (reskin of 2026-12-28 v2 flamingo). Sunny cottage garden
with a white gazebo, flower beds + picket fence, bright style-test palette. Gloop (orange) + two rival blobs bounce as passive
rigid balls on a pale stone garden path between a pastel blue garden shed and a stack of wicker picnic hampers. A giant grumpy
white cockatoo perched on the wisteria pergola beam swoops down feet-first at seeded-random times at where a random remaining blob WAS a moment ago; whoever the
feet touch is snatched. Gloop snatched = fail (dropped back wet & dizzy). Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant cockatoo'
SEED = int(os.environ.get('SEED', 10))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT COCKATOO?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.CARD = ['The cockatoo grabs *ONE* blob at a time', 'Pick one: *ORANGE|#ff8a1f*, *BLUE|#4a90d0* or *PINK|#e070a0*?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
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
def draw_bg(c, t):   # sunny cottage garden: sky, far green hills, white gazebo, pastel flower beds, a picket fence; pergola beam the cockatoo sits on
    c.set_source_rgb(*rgb('#8fd0f4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#b2e0f8')); c.rectangle(0, 860, W, 260); c.fill()
    c.set_source_rgb(*rgb('#fff6d0')); c.arc(900, 600, 56, 0, 2 * math.pi); c.fill()
    for (cx, cy, sc, v) in CLOUDS:
        x = (cx + t * v) % (W + 300) - 150; c.set_source_rgb(1, 1, 1)
        for (dx, dy, r) in ((0, 0, 40), (44, -16, 50), (96, 0, 40), (48, 10, 40)): c.arc(x + dx * sc, cy + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#a6dca0')); c.move_to(0, 1120); c.curve_to(250, 1000, 520, 1060, 700, 1010); c.curve_to(860, 970, 980, 1020, W, 990); c.line_to(W, 1300); c.line_to(0, 1300); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8ccf88')); c.move_to(0, 1180); c.curve_to(300, 1110, 600, 1170, W, 1100); c.line_to(W, 1300); c.line_to(0, 1300); c.close_path(); c.fill()
    # round trees on the hills
    for (tx, ty, r) in ((620, 1050, 46), (700, 1035, 38), (960, 1000, 40)):
        c.set_source_rgb(*rgb('#8a6a50')); c.rectangle(tx - 6, ty, 12, 50); c.fill()
        c.set_source_rgb(*rgb('#4cb06a')); c.arc(tx, ty, r, 0, 2 * math.pi); c.fill()
    # white gazebo with a lilac roof
    gx, gy = 760, 1080
    c.set_source_rgb(*rgb('#b898e8')); c.move_to(gx - 130, gy); c.line_to(gx, gy - 110); c.line_to(gx + 130, gy); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(gx - 120, gy, 240, 14); c.fill()
    for k in range(4): c.rectangle(gx - 110 + k * 70, gy + 14, 14, 170); c.fill()
    c.rectangle(gx - 125, gy + 180, 250, 16); c.fill()
    # flower beds + picket fence
    c.set_source_rgb(*rgb('#6cbf6c')); c.rectangle(0, 1300, W, 110); c.fill()
    fr = random.Random(9)
    for k in range(46):
        fx = fr.uniform(0, W); fy = fr.uniform(1310, 1395); col = fr.choice(('#ff8ab4', '#c4a8f0', '#ffffff', '#ffe36b', '#6ab0f0'))
        c.set_source_rgb(*rgb(col))
        for a in range(5): c.arc(fx + 8 * math.cos(a * 1.257), fy + 8 * math.sin(a * 1.257), 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffffff'))
    for x in range(10, W, 46):
        c.move_to(x, 1430); c.line_to(x, 1360); c.line_to(x + 13, 1346); c.line_to(x + 26, 1360); c.line_to(x + 26, 1430); c.close_path(); c.fill()
    c.rectangle(0, 1372, W, 10); c.fill(); c.rectangle(0, 1408, W, 10); c.fill()
    c.set_source_rgb(*rgb('#bfe6a8')); c.rectangle(0, 1430, W, GROUND - 1430); c.fill()   # far lawn
    # pergola beam sticking out of the left shed wall; the cockatoo perches near its tip
    c.set_source_rgb(*rgb('#ffffff')); rrect(c, XMIN - R, 882, 620 - (XMIN - R), 26, 6); c.fill()
    c.set_source_rgb(*rgb('#d8d4e8')); c.rectangle(XMIN - R, 904, 620 - (XMIN - R), 5); c.fill()
    for vx in (220, 330, 450, 560):   # wisteria hanging off the beam
        c.set_source_rgb(*rgb('#b898e8'))
        for j in range(4): c.arc(vx + 4 * math.sin(t * 1.4 + vx), 922 + j * 18, 13 - j * 2.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.set_line_width(12); c.move_to(XMIN - R, 1040); c.line_to(300, 908); c.stroke()   # brace

def yeti_body(c, t): pass

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

WHITE, WHITE_D, CREST = rgb('#fbfbfd'), rgb('#d6d8e2'), rgb('#ffd84a')
def draw_snake(c, t, hx, hy, mo, bulge):   # the giant cockatoo, feet at (hx, hy); white wings spread while swooping, yellow crest raised
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.8 if fly else 0.85
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -120
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if fly:
        fl = math.sin(t * 14) * 0.5
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 40, by - 10); c.rotate(s_ * (-0.35 - 0.6 * fl))
            c.set_source_rgb(*WHITE_D); c.move_to(0, -30); c.line_to(s_ * 250, -46); c.line_to(s_ * 262, 6); c.line_to(0, 30); c.close_path(); c.fill()
            c.set_source_rgb(*WHITE); c.move_to(0, -34); c.line_to(s_ * 180, -44); c.line_to(s_ * 190, 12); c.line_to(0, 34); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#fff0a0')); c.move_to(0, 4); c.line_to(s_ * 160, 0); c.line_to(0, 26); c.close_path(); c.fill()   # pale yellow underwing
            c.restore()
    # short grey legs + zygodactyl feet at (0, 0)
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    c.set_source_rgb(*rgb('#8a8a98')); c.set_line_width(14)
    for s_ in (-1, 1):
        c.move_to(s_ * 22, by + 60); c.line_to(s_ * 22, -6); c.stroke()
        c.set_line_width(9)
        c.move_to(s_ * 22, -4); c.line_to(s_ * 22 - 26 * sp - 6, 2); c.stroke(); c.move_to(s_ * 22, -4); c.line_to(s_ * 22 + 26 * sp + 6, 2); c.stroke()
        c.set_line_width(14)
    # tail + body
    c.set_source_rgb(*WHITE_D); c.move_to(-30, by + 50); c.line_to(-70, by + 150); c.line_to(10, by + 150); c.line_to(20, by + 50); c.close_path(); c.fill()
    c.set_source_rgb(*WHITE); c.save(); c.translate(0, by); c.scale(78, 100); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if not fly:
        c.set_source_rgb(*WHITE_D); c.save(); c.translate(-30, by + 6); c.rotate(0.3); c.scale(42, 82); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wing
    # head
    hx_, hy_ = 6, by - 120 + 4 * math.sin(t * 1.3)
    rise = 1.0 if fly else 0.55   # crest fans up when swooping
    c.set_source_rgb(*CREST)
    for k in range(5):
        a = -2.2 + k * 0.22 * (0.6 + 0.6 * rise)
        c.save(); c.translate(hx_ + 10, hy_ - 40); c.rotate(a + 1.57 + 0.6)
        c.move_to(-10, 0); c.curve_to(-10, -60 - 30 * rise, 10, -80 - 40 * rise, 6, -96 - 30 * rise); c.curve_to(14, -60, 12, -20, 10, 0); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*WHITE); c.arc(hx_, hy_, 62, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffe8a0')); c.arc(hx_ - 10, hy_ + 12, 16, 0, 2 * math.pi); c.fill()   # cheek tint
    c.set_source_rgb(*rgb('#c8dcf0')); c.arc(hx_ - 30, hy_ - 12, 18, 0, 2 * math.pi); c.fill()   # bare blue eye ring
    c.set_source_rgb(0.06, 0.05, 0.05); c.arc(hx_ - 30, hy_ - 12, 9 if mo > 0 else 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(hx_ - 33, hy_ - 15, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#8a8aa0')); c.set_line_width(6); c.move_to(hx_ - 52, hy_ - 36 + (4 if mo > 0 else 0)); c.line_to(hx_ - 14, hy_ - 32); c.stroke()   # grumpy brow
    # big hooked dark beak pointing left
    c.set_source_rgb(*rgb('#2a2830')); c.move_to(hx_ - 46, hy_ - 4); c.curve_to(hx_ - 90, hy_ - 10, hx_ - 104, hy_ + 26, hx_ - 86, hy_ + 46); c.curve_to(hx_ - 80, hy_ + 26, hx_ - 66, hy_ + 22, hx_ - 44, hy_ + 26); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#44424c')); c.move_to(hx_ - 46, hy_ + 26); c.line_to(hx_ - 74, hy_ + 30); c.line_to(hx_ - 50, hy_ + 40); c.close_path(); c.fill()
    c.restore()

def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#e8d8b8')); c.fill()   # pale garden path stones
    c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4)
    for row, y in enumerate(range(GROUND + 30, H, 80)):
        for x in range(-40 + (row % 2) * 60, W, 120): rrect(c, x, y, 104, 64, 18); c.stroke()
    c.set_source_rgb(*rgb('#d4c09a')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: pastel blue plank garden shed
    c.set_source_rgb(*rgb('#9cc8f0')); c.rectangle(-20, 860, x1 + 20, H - 860); c.fill()
    c.set_source_rgb(*rgb('#7aaedc')); c.set_line_width(4)
    for yy in range(880, H, 46): c.move_to(-20, yy); c.line_to(x1, yy); c.stroke()
    c.set_source_rgb(*rgb('#ffffff')); rrect(c, 12, 1100, 64, 80, 6); c.fill()
    c.set_source_rgb(*rgb('#bfe4ff')); c.rectangle(20, 1108, 22, 30); c.fill(); c.rectangle(46, 1108, 22, 30); c.fill(); c.rectangle(20, 1142, 22, 30); c.fill(); c.rectangle(46, 1142, 22, 30); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(x1 - 14, 860, 14, H - 860); c.fill()
    c.set_source_rgb(*rgb('#ff8ab4')); c.move_to(-20, 860); c.line_to(x1 + 20, 860); c.line_to(x1, 820); c.line_to(-20, 820); c.close_path(); c.fill()   # pink roof edge
    x0 = XMAX + R   # right wall: a stack of wicker picnic hampers with pastel gingham lids
    cols = ('#6ab0f0', '#ff8ab4', '#7ad878', '#b898e8', '#40c8c8')
    for k, yy in enumerate(range(GROUND - 92, 860, -96)):
        c.set_source_rgb(*rgb('#c8a878')); c.rectangle(x0 + 4, yy + 20, W - x0, 74); c.fill()
        c.set_source_rgb(*rgb('#a88858')); c.set_line_width(3)
        for xx in range(x0 + 10, W, 18): c.move_to(xx, yy + 22); c.line_to(xx, yy + 92); c.stroke()
        c.set_source_rgb(*rgb(cols[k % len(cols)])); rrect(c, x0, yy, W - x0 + 20, 24, 6); c.fill()
        c.set_source_rgba(1, 1, 1, 0.55)
        for xx in range(x0 + 6, W, 24): c.rectangle(xx, yy + 2, 10, 20); c.fill()
    c.set_source_rgb(*rgb('#d4c09a')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):   # a butterfly fluttering over the far lawn
    k = (t * 0.06) % 1; cx = 220 + k * 600; cy = 1470 + 20 * math.sin(t * 2.2); fl = abs(math.sin(t * 16))
    c.set_source_rgb(*rgb('#6ab0f0'))
    for s_ in (-1, 1):
        c.save(); c.translate(cx, cy); c.scale(s_ * (0.3 + 0.7 * fl), 1); c.arc(12, -6, 12, 0, 2 * math.pi); c.fill(); c.arc(9, 8, 8, 0, 2 * math.pi); c.fill(); c.restore()
    c.set_source_rgb(0.2, 0.2, 0.25); c.rectangle(cx - 2, cy - 10, 4, 22); c.fill()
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
