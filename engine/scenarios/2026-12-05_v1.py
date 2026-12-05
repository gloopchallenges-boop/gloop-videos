"""2026-12-05 v1 — WHO FIRST: the GIANT YETI (based on 2026-12-03 v2 ostrich). Gloop (orange) + two rival blobs bounce as
passive rigid balls on packed snow in front of an ice cave on a snowy mountain at night, between a stack of ice blocks and a
stack of pine logs. A giant yeti standing in the cave mouth swings its long furry arm down and grabs at seeded-random times
at where a random remaining blob WAS a moment ago; the big hand snatches whoever it touches. Gloop grabbed = fail (tossed
back out snowy & dizzy). Timer ends ungrabbed = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant yeti'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT YETI?'; S.HOOK2_SIZE = 96; S.FAIL_WORD = 'GRABBED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (660, 1060); TIP_R = 60; T_OUT, T_HOLD, T_BACK = 0.22, 0.08, 0.35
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 700), _sr.uniform(1.2, 2.2)) for _ in range(30)]

_sr = random.Random(5)
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 720), _sr.uniform(1.2, 2.2)) for _ in range(34)]
FLAKES = [(_sr.uniform(0, W), _sr.uniform(0, H), _sr.uniform(2, 4.5), _sr.uniform(40, 90)) for _ in range(46)]
BODY = (850, 870); ARM0 = (760, 830)
def pine(c, x, y, s, col):
    c.set_source_rgb(*rgb(col))
    for k in range(3):
        w_ = (70 - k * 16) * s; yy = y - k * 55 * s
        c.move_to(x - w_, yy); c.line_to(x, yy - 90 * s); c.line_to(x + w_, yy); c.close_path(); c.fill()
def draw_bg(c, t):   # snowy mountain at night: sky, moon, peaks, pines, ice cave in a cliff
    c.set_source_rgb(*rgb('#111a2a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.94, 1, 0.4)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e4e2d2')); c.arc(200, 520, 42, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1c2638')); c.move_to(0, 980); c.line_to(170, 760); c.line_to(330, 900); c.line_to(520, 700); c.line_to(700, 920); c.line_to(W, 860); c.line_to(W, 1260); c.line_to(0, 1260); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a4658'))   # snow caps
    for (px, py) in ((170, 760), (520, 700)):
        c.move_to(px - 60, py + 70); c.line_to(px, py); c.line_to(px + 60, py + 70); c.line_to(px + 20, py + 56); c.line_to(px, py + 74); c.line_to(px - 24, py + 56); c.close_path(); c.fill()
    for (x, s) in ((60, 0.9), (150, 0.7), (380, 0.8), (460, 0.6)): pine(c, x, 1120, s, '#18242e')
    # cliff with the ice-cave mouth on the right
    c.set_source_rgb(*rgb('#2a3446')); c.move_to(560, 1260); c.curve_to(560, 900, 620, 640, 760, 600); c.line_to(W, 560); c.line_to(W, 1260); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#0a0e18')); c.move_to(640, 1250); c.curve_to(630, 880, 720, 690, 860, 690); c.curve_to(990, 690, 1060, 860, 1060, 1250); c.close_path(); c.fill()   # cave
    c.set_source_rgb(*rgb('#6a8aa4'))   # icicles on the cave lip
    for k in range(8):
        x = 690 + k * 46; y = 700 + 30 * abs(math.sin(k * 1.3)) + (40 if k in (0, 7) else 0)
        c.move_to(x - 12, y); c.line_to(x, y + 40 + 18 * (k % 3)); c.line_to(x + 12, y); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#5a6a82')); c.rectangle(0, 1140, W, 120); c.fill()   # far snow
    c.set_source_rgb(*rgb('#6a7a92')); c.rectangle(0, 1140, W, 6); c.fill()

def yeti_body(c, t):   # giant yeti standing in the cave mouth (the reaching arm + hand are drawn separately)
    bob = 4 * math.sin(t * 1.7); bx, by = BODY[0], BODY[1] + bob
    fur, shade = rgb('#9aa8bc'), rgb('#7a889e')
    c.set_source_rgb(*shade)   # legs
    c.save(); c.translate(bx - 60, by + 250); c.scale(62, 120); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(bx + 70, by + 250); c.scale(62, 120); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*fur); c.save(); c.translate(bx, by + 60); c.scale(170, 220); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    c.set_source_rgb(*shade)   # fur tufts on the edges
    for k in range(7):
        a = -0.4 + k * 0.5; c.save(); c.translate(bx + 160 * math.cos(a), by + 60 + 200 * math.sin(a)); c.rotate(a); c.scale(26, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*shade); c.save(); c.translate(bx + 150, by + 120); c.rotate(-0.2); c.scale(46, 140); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # resting right arm
    c.set_source_rgb(*fur); c.arc(bx - 10, by - 170, 110, 0, 2 * math.pi); c.fill()   # head
    for k in range(5): c.save(); c.translate(bx - 80 + k * 38, by - 270 + 8 * (k % 2)); c.scale(24, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head tufts
    c.set_source_rgb(*rgb('#4e5a74')); c.save(); c.translate(bx - 24, by - 150); c.scale(74, 64); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # face
    for ex in (-54, 6):   # angry eyes
        c.set_source_rgb(1, 1, 1); c.arc(bx + ex, by - 170, 15, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.05, 0.05, 0.08); c.arc(bx + ex - 6, by - 166, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a4458')); c.set_line_width(9)
    c.move_to(bx - 76, by - 196); c.line_to(bx - 34, by - 184); c.stroke(); c.move_to(bx - 12, by - 184); c.line_to(bx + 28, by - 196); c.stroke()
    open_ = 10 + 6 * math.sin(t * 3)
    c.set_source_rgb(*rgb('#2a2236')); c.save(); c.translate(bx - 24, by - 118); c.scale(34, open_); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(1, 1, 1)
    for tx in (-44, -4): c.move_to(bx + tx, by - 118 - open_ + 2); c.line_to(bx + tx + 6, by - 106 - open_ + 12); c.line_to(bx + tx + 12, by - 118 - open_ + 2); c.close_path(); c.fill()   # fangs

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0] + 8 * math.sin(t * 2.1), MOUTH[1] + 6 * math.sin(t * 4.2), 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # yeti's long furry arm from the shoulder, big hand centred on (hx, hy)
    sx, sy = ARM0[0], ARM0[1] + 4 * math.sin(t * 1.7)
    d = math.hypot(hx - sx, hy - sy); ux, uy = (hx - sx) / max(d, 1), (hy - sy) / max(d, 1)
    wx, wy = hx - ux * 52, hy - uy * 52   # wrist
    px_, py_ = (uy, -ux) if -ux < 0 else (-uy, ux)   # perpendicular pointing up
    ex_, ey_ = (sx + wx) / 2 + px_ * 0.2 * d, (sy + wy) / 2 + py_ * 0.2 * d   # elbow bends up/out
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*rgb('#7a889e')); c.set_line_width(78 + 20 * bulge); c.move_to(sx, sy); c.curve_to(ex_, ey_, ex_, ey_, wx, wy); c.stroke()
    c.set_source_rgb(*rgb('#9aa8bc')); c.set_line_width(62 + 20 * bulge); c.move_to(sx, sy); c.curve_to(ex_, ey_, ex_, ey_, wx, wy); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    ang = math.atan2(uy, ux); spread = 0.55 if mo >= 1 else (0.12 if mo > 0 else 0.3)
    c.save(); c.translate(hx, hy); c.rotate(ang)
    c.set_source_rgb(*rgb('#4e5a74'))
    for k in range(4):   # fingers
        a = (k - 1.5) * spread; c.save(); c.rotate(a); rrect(c, 10, -11, 46, 22, 11); c.fill(); c.restore()
    c.save(); c.rotate(1.25 * (1 if spread > 0.2 else 0.6)); rrect(c, 4, -11, 40, 22, 11); c.fill(); c.restore()   # thumb
    c.arc(0, 0, 42, 0, 2 * math.pi); c.fill()   # palm
    c.set_source_rgb(*rgb('#9aa8bc')); c.save(); c.translate(-44, 0); c.scale(26, 44); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # furry cuff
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
    x1 = XMIN - R   # left wall: stacked ice blocks
    for k, yy in enumerate(range(GROUND - 110, 900, -110)):
        off = 8 if k % 2 else -8
        c.set_source_rgb(*rgb('#4e7490' if k % 2 else '#466a86')); c.rectangle(-20 + off, yy, x1 + 20 - off, 106); c.fill()
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(5); c.move_to(-10 + off, yy + 16); c.line_to(x1 - 20, yy + 16); c.stroke()
        c.move_to(x1 - 30, yy + 30); c.line_to(x1 - 50, yy + 70); c.stroke()
    c.set_source_rgb(*rgb('#466a86')); c.rectangle(0, GROUND, x1, H - GROUND); c.fill()
    x0 = XMAX + R   # right wall: stacked pine logs (end-on rounds)
    for k, yy in enumerate(range(GROUND - 92, 880, -92)):
        for j, xx in enumerate(range(x0 + 46 - (23 if k % 2 else 0), W + 50, 92)):
            c.set_source_rgb(*rgb('#4a3424')); c.arc(xx, yy + 46, 44, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#8a6c4a')); c.arc(xx, yy + 46, 34, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#6e543a')); c.set_line_width(3); c.arc(xx, yy + 46, 20, 0, 2 * math.pi); c.stroke(); c.arc(xx, yy + 46, 8, 0, 2 * math.pi); c.stroke()
        c.set_source_rgb(*rgb('#a8b6ca')); rrect(c, x0 - 6, yy - 8, W - x0 + 10, 14, 7); c.fill()   # snow on top
    c.set_source_rgb(*rgb('#4a3424')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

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
            x = lerp(MOUTH[0], 860, k); y = lerp(MOUTH[1], 960, k) - 220 * math.sin(math.pi * k); sc = 1 - 0.6 * k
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
