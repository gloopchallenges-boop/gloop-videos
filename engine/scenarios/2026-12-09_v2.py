"""2026-12-09 v2 — WHO FIRST: the GIANT OWL (based on 2026-12-07 v1 snowman). Gloop (orange) + two rival blobs bounce as
passive rigid balls on packed snow in a snowy pine forest at night, between a huge old tree trunk and a stacked log pile.
A giant snowy owl perched on a branch swoops down talons-first at seeded-random times at where a random remaining blob WAS
a moment ago; the talons snatch whoever they touch and carry them up. Gloop snatched = fail (dropped back feathery & dizzy).
Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant owl'
SEED = int(os.environ.get('SEED', 5))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT OWL?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (420, 872); TIP_R = 52; T_OUT, T_HOLD, T_BACK = 0.32, 0.08, 0.45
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
S.AMB = {'drone': 42, 'wind': 0.03}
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 720), _sr.uniform(1.2, 2.2)) for _ in range(34)]
FLAKES = [(_sr.uniform(0, W), _sr.uniform(0, H), _sr.uniform(2, 4.5), _sr.uniform(40, 90)) for _ in range(46)]
def pine(c, x, y, s, col, snow=None):
    for k in range(3):
        w_ = (70 - k * 16) * s; yy = y - k * 55 * s
        c.set_source_rgb(*rgb(col)); c.move_to(x - w_, yy); c.line_to(x, yy - 90 * s); c.line_to(x + w_, yy); c.close_path(); c.fill()
        if snow: c.set_source_rgb(*rgb(snow)); c.move_to(x - w_ * 0.45, yy - 50 * s); c.line_to(x, yy - 90 * s); c.line_to(x + w_ * 0.45, yy - 50 * s); c.close_path(); c.fill()
PINES_FAR = [(_sr.uniform(-40, W + 40), _sr.uniform(0.9, 1.5)) for _ in range(9)]
PINES_MID = [(_sr.uniform(-40, W + 40), _sr.uniform(1.3, 2.0)) for _ in range(6)]
def draw_bg(c, t):   # snowy pine forest at night: sky, moon, two rows of pines, the old tree with the owl's branch
    c.set_source_rgb(*rgb('#101828')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.94, 1, 0.4)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e4e2d2')); c.arc(820, 520, 54, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#101828')); c.arc(842, 506, 50, 0, 2 * math.pi); c.fill()   # crescent
    for (x, s) in PINES_FAR: pine(c, x, 1150, s, '#1a2636', '#3a4a60')
    c.set_source_rgb(*rgb('#4e5e76')); c.rectangle(0, 1140, W, 120); c.fill()
    for (x, s) in PINES_MID: pine(c, x, 1230, s, '#16202c', '#4a5a72')
    # huge old tree on the left with a long bare branch the owl sits on
    c.set_source_rgb(*rgb('#3a2c24')); c.move_to(XMIN - R, 1200); c.line_to(XMIN - R, 840); c.curve_to(300, 860, 450, 880, 560, 870)
    c.line_to(566, 892); c.curve_to(420, 904, 260, 900, XMIN - R, 940); c.close_path(); c.fill()
    c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(500, 878); c.line_to(560, 830); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*rgb('#c8d2e0')); c.move_to(XMIN - R, 836); c.curve_to(300, 852, 450, 872, 560, 864); c.line_to(560, 872); c.curve_to(450, 880, 300, 862, XMIN - R, 848); c.close_path(); c.fill()   # snow on the branch

def yeti_body(c, t): pass

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant snowy owl, talons at (hx, hy); perched when mo == 0, wings spread while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -175; body, dark, belly = rgb('#c8c4bc'), rgb('#8a8478'), rgb('#ece8e0')
    if fly:   # spread flapping wings
        fl = math.sin(t * 22) * 0.5
        for s_ in (-1, 1):
            c.set_source_rgb(*dark); c.move_to(s_ * 60, by - 30); c.curve_to(s_ * 160, by - 120 - 60 * fl, s_ * 260, by - 90 - 80 * fl, s_ * 300, by - 40 - 90 * fl)
            c.line_to(s_ * 250, by + 10 - 40 * fl); c.line_to(s_ * 200, by - 5 - 30 * fl); c.line_to(s_ * 150, by + 25 - 20 * fl); c.line_to(s_ * 60, by + 40); c.close_path(); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(0, by + 20); c.scale(105, 135); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*belly); c.save(); c.translate(0, by + 50); c.scale(70, 95); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*dark)
    for k in range(3):
        for j in range(3 - (k == 2)): c.move_to(-36 + j * 30 + k * 6, by + 20 + k * 34); c.line_to(-26 + j * 30 + k * 6, by + 30 + k * 34); c.line_to(-16 + j * 30 + k * 6, by + 20 + k * 34); c.set_line_width(5); c.stroke()
    if not fly:
        for s_ in (-1, 1): c.set_source_rgb(*dark); c.save(); c.translate(s_ * 88, by + 40); c.scale(34, 100); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wings
    hy_ = by - 120 + 3 * math.sin(t * 1.6)
    c.set_source_rgb(*body); c.save(); c.translate(0, hy_); c.scale(98, 82); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for s_ in (-1, 1):   # ear tufts
        c.move_to(s_ * 50, hy_ - 64); c.line_to(s_ * 92, hy_ - 116); c.line_to(s_ * 84, hy_ - 50); c.close_path(); c.fill()
    for s_ in (-1, 1):
        c.set_source_rgb(*belly); c.arc(s_ * 40, hy_ + 4, 40, 0, 2 * math.pi); c.fill()   # facial disc
        c.set_source_rgb(*rgb('#f2d64a')); c.arc(s_ * 40, hy_ + 4, 24, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 40, hy_ + 6, 13 if mo > 0 else 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(s_ * 40 - 4, hy_ + 1, 4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(8)   # angry brows
    c.move_to(-78, hy_ - 34); c.line_to(-12, hy_ - 18); c.stroke(); c.move_to(78, hy_ - 34); c.line_to(12, hy_ - 18); c.stroke()
    c.set_source_rgb(*rgb('#5a5650')); c.move_to(-12, hy_ + 22); c.line_to(12, hy_ + 22); c.line_to(0, hy_ + 50); c.close_path(); c.fill()   # beak
    # legs + talons reaching down to (0, 0)
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):
        c.set_source_rgb(*belly); rrect(c, s_ * 30 - 14, by + 120, 28, -by - 140, 12); c.fill()
        c.set_source_rgb(*rgb('#4a4640')); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-1, 0, 1):
            c.move_to(s_ * 30, -16); c.line_to(s_ * 30 + k * 22 * sp + s_ * 6, 4); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.restore()

def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#6e7e96')); c.fill()   # packed snow
    c.set_source_rgba(0.3, 0.36, 0.48, 0.45)
    for k in range(30):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; c.save(); c.translate(x, y); c.scale(22, 4); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#8e9cb2')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: the huge old tree trunk
    c.set_source_rgb(*rgb('#3a2c24')); c.rectangle(-20, 830, x1 + 20, H - 830); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(5)
    for xx in (20, 55, 85): c.move_to(xx, 860); c.curve_to(xx - 10, 1100, xx + 10, 1300, xx, GROUND + 200); c.stroke()
    c.set_source_rgb(*rgb('#24180f')); c.save(); c.translate(50, 1180); c.scale(22, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # knot hole
    x0 = XMAX + R   # right wall: stacked firewood log pile, log ends showing, snow on top
    for k, yy in enumerate(range(GROUND - 52, 900, -100)):
        c.set_source_rgb(*rgb('#5e4229')); c.rectangle(x0, yy - 48, W - x0 + 20, 100); c.fill()
        for j, xx in enumerate(range(int(x0) + 50, W + 60, 100)):
            cx = xx - (50 if k % 2 else 0) + 25
            c.set_source_rgb(*rgb('#3e2a1a')); c.arc(cx, yy, 48, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#a88058')); c.arc(cx, yy, 40, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#8a6440')); c.set_line_width(4); c.arc(cx, yy, 24, 0, 2 * math.pi); c.stroke(); c.arc(cx, yy, 10, 0, 2 * math.pi); c.stroke()
        top = yy
    c.set_source_rgb(*rgb('#c8d2e0')); rrect(c, x0 - 6, top - 60, W - x0 + 20, 22, 11); c.fill()
    c.set_source_rgb(*rgb('#5e4229')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):
    c.set_source_rgba(0.85, 0.9, 1, 0.5)
    for (x, y, r, v) in FLAKES:
        yy = (y + t * v) % (H - HEAD) + HEAD; xx = (x + 20 * math.sin(t + y)) % W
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
