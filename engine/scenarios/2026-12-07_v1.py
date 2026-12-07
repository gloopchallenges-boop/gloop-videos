"""2026-12-07 v1 — WHO FIRST: the GIANT SNOWMAN (based on 2026-12-05 v1 yeti). Gloop (orange) + two rival blobs bounce as
passive rigid balls on packed snow in a snowy town park at night, between a brick park-gate pillar and a stack of wooden
crates. A giant angry snowman swings its long stick arm down and grabs with a big red mitten at seeded-random times at
where a random remaining blob WAS a moment ago; the mitten snatches whoever it touches and tosses them behind him.
Gloop grabbed = fail (tossed back out snowy & dizzy). Timer ends ungrabbed = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant snowman'
SEED = int(os.environ.get('SEED', 5))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT SNOWMAN?'; S.HOOK2_SIZE = 78; S.FAIL_WORD = 'GRABBED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (640, 1040); TIP_R = 60; T_OUT, T_HOLD, T_BACK = 0.22, 0.08, 0.35
NAMES = ['GLOOP', 'BLUE', 'ROSIE']
SKINS = [('#ffd36b', '#ff8a1f', '#c45a00'), ('#b8dcff', '#4a90d0', '#2a5a8a'), ('#ffd0e4', '#e070a0', '#8a3a5a')]

TER = Terrain(GROUND, seed=SEED, bumps=4, amp=10, soft=False)
xs0 = rng.sample([250, 420, 600, 780], 3)
balls = [Ball(xs0[i], TER, R=R, seed=SEED * 3 + i, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 300)) for i in range(3)]
STR = []; t = 0.45
while t < S.T_END + 1:
    STR.append({'t': t}); t += rng.uniform(1.2, 2.2)
N0 = int(40 * FPS); POS = [], ; POS = []; EATEN_AT = [None, None, None]; T_FAIL = None; HIST = []
caught = {}   # blob -> strike index
def tongue_tip(s, t):
    k = t - s['t']
    if k < 0 or k > T_OUT + T_HOLD + T_BACK: return None
    tx, ty = s['tx'], s['ty']
    if k < T_OUT: a = ease(k / T_OUT)
    elif k < T_OUT + T_HOLD: a = 1
    else: a = 1 - ease((k - T_OUT - T_HOLD) / T_BACK)
    return lerp(MOUTH[0], tx, a), lerp(MOUTH[1], ty, a), k < T_OUT + T_HOLD
for f in range(N0):
    t = f / FPS
    HIST.append([(b.x, b.y) for b in balls])
    for si, s in enumerate(STR):
        if 'tx' not in s and t >= s['t'] - 0.001:
            alive = [i for i in range(3) if EATEN_AT[i] is None and i not in caught.values()]
            if s['t'] < S.T_START or not alive or T_FAIL is not None:
                s['tx'], s['ty'], s['who'] = rng.choice((XMIN + 20, XMAX - 20)), GROUND - 40, None
            else:
                w = rng.choice(alive); lag = int(rng.uniform(0.45, 0.8) * FPS)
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
            for i, b in enumerate(balls):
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
    if s['t'] < S.T_RES + 0.1: S.events.append([s['t'], 'whoosh'])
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
BODY = (850, 1090); ARM0 = (742, 830)
def pine(c, x, y, s, col):
    c.set_source_rgb(*rgb(col))
    for k in range(3):
        w_ = (70 - k * 16) * s; yy = y - k * 55 * s
        c.move_to(x - w_, yy); c.line_to(x, yy - 90 * s); c.line_to(x + w_, yy); c.close_path(); c.fill()
def draw_bg(c, t):   # snowy town park at night: sky, moon, houses with warm windows, pines, one lamppost
    c.set_source_rgb(*rgb('#111a2a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.94, 1, 0.4)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e4e2d2')); c.arc(220, 500, 40, 0, 2 * math.pi); c.fill()
    # row of town houses far behind
    for (hx, hw, hh, roof) in ((-20, 200, 260, '#2a2232'), (170, 170, 320, '#262a3a'), (330, 210, 240, '#2c2434'), (530, 180, 300, '#24283a'), (700, 220, 270, '#2a2232'), (910, 200, 330, '#262a3a')):
        top = 1150 - hh
        c.set_source_rgb(*rgb('#1c2232')); c.rectangle(hx, top, hw, hh); c.fill()
        c.set_source_rgb(*rgb(roof)); c.move_to(hx - 12, top + 2); c.line_to(hx + hw / 2, top - 70); c.line_to(hx + hw + 12, top + 2); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#4a5468')); c.move_to(hx - 12, top + 2); c.line_to(hx + hw / 2, top - 70); c.line_to(hx + hw + 12, top + 2); c.line_to(hx + hw / 2, top - 52); c.close_path(); c.fill()   # snow on roof
        for wy in range(top + 40, 1110, 80):
            for wx in range(int(hx) + 30, int(hx + hw) - 40, 70):
                on = ((wx * 7 + wy * 3) % 5) < 2
                c.set_source_rgba(0.95, 0.75, 0.42, 0.5) if on else c.set_source_rgb(*rgb('#141a28'))
                c.rectangle(wx, wy, 34, 42); c.fill()
    c.set_source_rgb(*rgb('#5a6a82')); c.rectangle(0, 1140, W, 120); c.fill()   # far snow
    c.set_source_rgb(*rgb('#6a7a92')); c.rectangle(0, 1140, W, 6); c.fill()
    for (x, s) in ((60, 0.9), (250, 0.7), (420, 0.8)): pine(c, x, 1170, s, '#18242e')
    c.set_source_rgb(*rgb('#2a2e3a')); c.rectangle(556, 880, 12, 300); c.fill()   # lamppost
    c.set_source_rgb(*rgb('#3a3e4a')); c.rectangle(540, 860, 44, 30); c.fill()
    c.set_source_rgb(*rgb('#f0d28a')); c.rectangle(548, 868, 28, 18); c.fill()
    c.set_source_rgba(0.95, 0.85, 0.55, 0.08); c.move_to(548, 886); c.line_to(470, 1180); c.line_to(654, 1180); c.line_to(576, 886); c.close_path(); c.fill()

def yeti_body(c, t):   # the giant snowman (the grabbing stick arm + mitten are drawn separately)
    bob = 3 * math.sin(t * 1.7); bx, by = BODY[0], BODY[1]
    snow, shade = rgb('#dfe6f0'), rgb('#b4c0d2')
    for (yy, r) in ((by, 175), (by - 250 + bob * 0.5, 128), (by - 445 + bob, 94)):
        c.set_source_rgb(*shade); c.arc(bx, yy, r, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*snow); c.arc(bx - r * 0.08, yy - r * 0.06, r * 0.93, 0, 2 * math.pi); c.fill()
    hy = by - 445 + bob
    c.set_source_rgb(*rgb('#26222c'))   # coal buttons
    for k in range(3): c.arc(bx - 8, by - 300 + k * 50 + bob * 0.5, 11, 0, 2 * math.pi); c.fill()
    # resting right stick arm
    c.set_source_rgb(*rgb('#5a3e2a')); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(bx + 115, by - 270); c.line_to(bx + 215, by - 400 + 6 * math.sin(t * 2)); c.stroke()
    c.set_line_width(9); c.move_to(bx + 185, by - 362); c.line_to(bx + 230, by - 352); c.stroke(); c.move_to(bx + 205, by - 386); c.line_to(bx + 200, by - 440); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    # scarf
    c.set_source_rgb(*rgb('#2e7a5a')); rrect(c, bx - 100, hy + 66, 190, 40, 18); c.fill()
    c.rectangle(bx + 40, hy + 90, 40, 120); c.fill()
    c.set_source_rgb(*rgb('#c8404a'))
    for k in range(4): c.rectangle(bx - 90 + k * 46, hy + 68, 18, 36); c.fill()
    c.rectangle(bx + 40, hy + 140, 40, 16); c.fill(); c.rectangle(bx + 40, hy + 180, 40, 16); c.fill()
    # top hat
    c.set_source_rgb(*rgb('#1c1a22')); rrect(c, bx - 100, hy - 98, 190, 22, 8); c.fill(); c.rectangle(bx - 62, hy - 210, 116, 118); c.fill()
    c.set_source_rgb(*rgb('#8a2a36')); c.rectangle(bx - 62, hy - 124, 116, 20); c.fill()
    c.set_source_rgb(*rgb('#dfe6f0')); rrect(c, bx - 64, hy - 218, 120, 16, 8); c.fill()   # snow on the hat
    # angry coal eyes + brows, carrot nose, coal mouth
    for ex in (-38, 22):
        c.set_source_rgb(*rgb('#26222c')); c.arc(bx + ex, hy - 18, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#26222c')); c.set_line_width(10)
    c.move_to(bx - 62, hy - 52); c.line_to(bx - 22, hy - 38); c.stroke(); c.move_to(bx + 6, hy - 38); c.line_to(bx + 46, hy - 52); c.stroke()
    c.set_source_rgb(*rgb('#d8742a')); c.move_to(bx - 8, hy + 2); c.line_to(bx - 92, hy + 20); c.line_to(bx - 8, hy + 22); c.close_path(); c.fill()
    open_ = 0.5 + 0.5 * math.sin(t * 3)
    c.set_source_rgb(*rgb('#26222c'))
    for k in range(5): c.arc(bx - 44 + k * 20, hy + 44 + 6 * (1 - abs(k - 2) / 2) * (0.5 + open_), 6, 0, 2 * math.pi); c.fill()

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0] + 8 * math.sin(t * 2.1), MOUTH[1] + 6 * math.sin(t * 4.2), 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # snowman's long stick arm from the middle ball, big red mitten centred on (hx, hy)
    sx, sy = ARM0[0], ARM0[1] + 1.5 * math.sin(t * 1.7)
    d = math.hypot(hx - sx, hy - sy); ux, uy = (hx - sx) / max(d, 1), (hy - sy) / max(d, 1)
    wx, wy = hx - ux * 50, hy - uy * 50
    px_, py_ = (uy, -ux) if -ux < 0 else (-uy, ux)
    ex_, ey_ = (sx + wx) / 2 + px_ * 0.08 * d, (sy + wy) / 2 + py_ * 0.08 * d   # slightly crooked stick
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*rgb('#3a2818')); c.set_line_width(30); c.move_to(sx, sy); c.line_to(ex_, ey_); c.line_to(wx, wy); c.stroke()
    c.set_source_rgb(*rgb('#6a4a30')); c.set_line_width(20); c.move_to(sx, sy); c.line_to(ex_, ey_); c.line_to(wx, wy); c.stroke()
    # a little twig off the elbow
    c.set_line_width(10); c.move_to(ex_, ey_); c.line_to(ex_ + px_ * 46 + ux * 20, ey_ + py_ * 46 + uy * 20); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    ang = math.atan2(uy, ux); spread = 1.0 if mo >= 1 else (0.3 if mo > 0 else 0.6)
    c.save(); c.translate(hx, hy); c.rotate(ang)
    c.set_source_rgb(*rgb('#8a2430')); c.save(); c.scale(50, 46); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # mitten outline
    c.set_source_rgb(*rgb('#c8404a')); c.save(); c.scale(44, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # mitten
    c.save(); c.rotate(-1.1 * spread - 0.3); c.set_source_rgb(*rgb('#8a2430')); rrect(c, 6, -16, 52, 32, 16); c.fill()
    c.set_source_rgb(*rgb('#c8404a')); rrect(c, 10, -11, 44, 22, 11); c.fill(); c.restore()   # thumb
    c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4)
    for k in (-14, 0, 14): c.move_to(-20, k); c.line_to(24, k); c.stroke()   # knit lines
    c.set_source_rgb(*rgb('#e8ecf2')); rrect(c, -64, -34, 24, 68, 10); c.fill()   # white cuff
    c.restore()
    c.set_line_join(cairo.LINE_JOIN_MITER)

def draw_floor(c):
    c.set_source_rgb(*rgb('#56667e')); c.rectangle(0, 1245, W, 400); c.fill()   # far snowfield
    c.set_source_rgba(1, 1, 1, 0.08)
    for k in range(12): c.save(); c.translate((k * 157) % W, 1320 + (k * 37) % 240); c.scale(40, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#6e7e96')); c.fill()   # packed snow
    c.set_source_rgba(0.3, 0.36, 0.48, 0.45)
    for k in range(30):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; c.save(); c.translate(x, y); c.scale(22, 4); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#8e9cb2')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: brick park-gate pillar with a lantern on top
    c.set_source_rgb(*rgb('#5a3432')); c.rectangle(-20, 930, x1 + 20, H - 930); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k, yy in enumerate(range(950, GROUND + 200, 40)):
        c.move_to(-20, yy); c.line_to(x1, yy); c.stroke()
        for xx in range(-20 + (30 if k % 2 else 0), x1, 60): c.move_to(xx, yy - 40); c.line_to(xx, yy); c.stroke()
    c.set_source_rgb(*rgb('#6e4442')); c.rectangle(-20, 910, x1 + 34, 26); c.fill()
    c.set_source_rgb(*rgb('#c8d2e0')); rrect(c, -20, 896, x1 + 36, 20, 10); c.fill()   # snow cap
    c.set_source_rgb(*rgb('#2a2e3a')); c.rectangle(x1 / 2 - 22, 830, 44, 66); c.fill()
    c.set_source_rgb(*rgb('#f0d28a')); c.rectangle(x1 / 2 - 14, 840, 28, 44); c.fill()
    x0 = XMAX + R   # right wall: stack of wooden crates with snow on top
    for k, yy in enumerate(range(GROUND - 104, 860, -104)):
        c.set_source_rgb(*rgb('#6a4a30' if k % 2 else '#5e4229')); c.rectangle(x0, yy, W - x0 + 20, 100); c.fill()
        c.set_source_rgb(*rgb('#3e2a1a')); c.set_line_width(5); c.rectangle(x0 + 6, yy + 6, W - x0 + 6, 88); c.stroke()
        c.move_to(x0 + 6, yy + 6); c.line_to(W, yy + 94); c.stroke()
        if yy - 104 < 860: c.set_source_rgb(*rgb('#c8d2e0')); rrect(c, x0 - 6, yy - 12, W - x0 + 20, 18, 9); c.fill()
    c.set_source_rgb(*rgb('#5e4229')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):
    c.set_source_rgba(0.85, 0.9, 1, 0.5)
    for (x, y, r, v) in FLAKES:
        yy = (y + t * v) % (H - HEAD) + HEAD; xx = (x + 20 * math.sin(t + y)) % W
        c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()

def render(f, c):
    t = f / FPS; fi = min(f, len(POS) - 1)
    c.save()
    draw_bg(c, t); yeti_body(c, t); draw_floor(c)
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
            x = lerp(MOUTH[0], 900, k); y = lerp(MOUTH[1], 760, k) - 220 * math.sin(math.pi * k); sc = 1 - 0.6 * k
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
