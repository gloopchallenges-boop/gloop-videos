"""2026-12-26 v1 — NOISE – WAKE %: the SLEEPING HIPPO (based on 2026-12-20 v1 reindeer). Zones: soft mud x0.35, dry reeds x2.2, clattering gourds x3. Gloop is a passive
rigid ball (Ball) bouncing across a reindeer stable at night while a giant reindeer snoozes on the straw.
Every landing makes noise proportional to the real impact speed times the ground under him (soft hay pile x0.35,
packed straw x1, creaky loose floorboards x2.2, dropped sleigh bells x3); bumps into the hay-bale stack / stable post
add a little. Noise settles slowly. 100% = WOKEN UP -> the reindeer wakes, snorts and antler-tosses him."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the sleeping hippo'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP SNEAK PAST'; S.HOOK2 = 'THE SLEEPING HIPPO?'; S.HOOK2_SIZE = 78; S.FAIL_WORD = 'WOKEN UP!'; S.FAIL_SIZE = 140
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1610; R = 58; XMIN, XMAX = 150, 930; WALL_L, WALL_R = XMIN - R, XMAX + R
K = 0.0058; DECAY = 9.0; WALL_N = 3.0
ZONES = []   # (x0, x1, mult, kind) — layout randomised per seed
xs = sorted(rng.sample(range(0, 5), 3))
cand = [(150, 330), (330, 480), (480, 640), (640, 790), (790, 940)]
for (a, b), (m, kind) in zip([cand[i] for i in xs], rng.sample([(0.35, 'rug'), (2.2, 'creak'), (3.0, 'pans')], 3)):
    ZONES.append((a, b, m, kind))
def zone(x):
    for (a, b, m, kind) in ZONES:
        if a <= x < b: return m, kind
    return 1.0, 'boards'

TER = Terrain(GROUND, seed=SEED, bumps=6, amp=10, soft=False)
N0 = int(40 * FPS); GX, GYS, WAKE = [], [], []
ball = Ball(rng.uniform(300, 780), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(170, 230))
wake = 0.0; T_FAIL = None; NOISES = []   # (t, x, amount, kind)
nl = nw = 0
for f in range(N0):
    t = f / FPS
    ball.step(t)
    live = T_FAIL is None and S.T_START <= t < S.T_END
    while nl < len(ball.landings):
        tl, xl, imp = ball.landings[nl]; nl += 1
        m, kind = zone(xl); d = round(K * imp * m, 1)
        if live: wake += d
        NOISES.append((tl, xl, d, kind, live))
    while nw < len(ball.walls):
        tw = ball.walls[nw]; nw += 1
        if live: wake += WALL_N
        NOISES.append((tw, ball.x, WALL_N, 'wall', live))
    if live:
        wake = max(0.0, wake - DECAY / FPS)
        if wake >= 100: wake = 100; T_FAIL = t; ball.vx = -1150 if ball.x > 540 else 1150; ball.vy = -1100; ball._pushed = True
    if T_FAIL is not None and t > T_FAIL + 0.05: ball.vmin = 0; ball.e = 0.3; ball.vx *= 0.985
    GX.append(ball.x); GYS.append(ball.y); WAKE.append(wake)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'rumble', 0.5], [0.1, 'snore'], [2.6, 'snore']]
tt = 5.1
while tt < S.T_RES - 0.5: S.events.append([tt, 'snore']); tt += 2.5
for (tn, xn, d, kind, live) in NOISES:
    if tn > S.T_RES + 1.5: continue
    if kind == 'pans': S.events.append([tn, 'blip']); S.events.append([tn, 'pop'])
    elif kind == 'creak': S.events.append([tn, 'crackle']); S.events.append([tn, 'hop'])
    elif kind == 'rug': S.events.append([tn, 'hop'])
    elif kind == 'wall': S.events.append([tn, 'thump', 0.4])
    else: S.events.append([tn, 'noise_hit', 0.6])
if T_FAIL: S.events += [[T_FAIL, 'sizzle'], [T_FAIL + 0.02, 'roar'], [T_FAIL + 0.05, 'whoosh'], [T_FAIL + 0.3, 'thump', 0.8]]
S.AMB = {'drone': 44}

def draw_bar(c, t, f):
    p = WAKE[f]; recent = any(n[0] <= t < n[0] + 0.3 and n[4] for n in NOISES)
    bx = bar(c, p / 100, f'WAKE {int(p)}%', bad_col(p / 100), 0.12 if recent else 0, bw=640, x_off=36)
    text_at(c, 'Z', bx - 52, 231, 54, rgb('#7fe0ff'), lw=8)
S.draw_bar = draw_bar

BEAR_X, BEAR_Y = 640, 1500
def draw_walrus(c, t, awake_k):   # a giant hippo asleep on its belly in the mud, head resting on the bank
    body, dark, belly = rgb('#7a6a86'), rgb('#4e425a'), rgb('#c89aa8')
    br = (1 - awake_k) * 6 * math.sin(t * 1.3)
    c.set_source_rgba(0, 0, 0, 0.28); c.save(); c.translate(BEAR_X + 20, BEAR_Y - 8); c.scale(320, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(BEAR_X, BEAR_Y - 20)
    c.set_source_rgb(*dark)   # stubby legs
    for dx in (-90, 0, 150, 240): rrect(c, dx - 34, -60, 68, 62, 22); c.fill()
    c.set_source_rgb(*rgb('#3a3044'))
    for dx in (-90, 0, 150, 240):
        for q in (-16, 0, 16): c.arc(dx + q, -2, 8, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(90, -150); c.scale(250, 128 + br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # barrel body
    c.set_source_rgba(1, 1, 1, 0.08); c.save(); c.translate(60, -215 - br); c.scale(170, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # moonlit back
    c.set_source_rgb(*dark); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(335, -170); c.curve_to(370, -160, 372, -130, 360, -110); c.stroke()   # little tail
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    lift = 110 * awake_k; hx, hy = -170, -110 - lift
    c.save(); c.translate(hx, hy); c.rotate(0.1 - 0.4 * awake_k)
    c.set_source_rgb(*body); c.save(); c.translate(10, -10); c.scale(110, 90); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    gape = 70 * awake_k
    if gape > 4:   # big yawn-roar mouth
        c.set_source_rgb(*rgb('#8a3a4a')); c.save(); c.translate(-120, 40); c.scale(110, 30 + gape); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#f0ead8'))
        for tx in (-190, -60): c.move_to(tx - 12, 40 - gape * 0.7); c.line_to(tx + 12, 40 - gape * 0.7); c.line_to(tx, 40 - gape * 0.7 + 36); c.close_path(); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(-120, 10 - gape * 0.5); c.scale(118, 64); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # wide muzzle
    c.set_source_rgb(*belly); c.save(); c.translate(-125, 40 - gape * 0.3); c.scale(100, 22); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()   # pink lip
    c.set_source_rgb(*rgb('#3a3044'))
    for nx in (-185, -140): c.save(); c.translate(nx, -36 - gape * 0.5); c.scale(10, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # nostrils on top
    c.set_source_rgb(*dark)
    for ex in (60, 100): c.save(); c.translate(ex, -92); c.scale(16, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # little ears
    c.set_source_rgb(*body); c.arc(-10, -78, 26, 0, 2 * math.pi); c.fill()   # eye bump
    c.set_line_width(5)
    if awake_k < 0.5:
        c.set_source_rgb(*rgb('#2a2230')); c.arc(-10, -80, 13, 0.3, math.pi - 0.3); c.stroke()
    else:
        c.set_source_rgb(1, 1, 1); c.arc(-10, -82, 14, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.08, 0.08); c.arc(-15, -80, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#2a2230')); c.set_line_width(7); c.move_to(-38, -108); c.line_to(14, -98); c.stroke()
    c.restore()
    c.restore()
    if awake_k < 0.5:
        for i in range(3):
            k = (t * 0.45 + i / 3) % 1
            text_at(c, 'Z', BEAR_X - 220 + 50 * k + 20 * math.sin(t * 2 + i), BEAR_Y - 380 - k * 220, 40 + 40 * k, rgb('#7fe0ff'), lw=6)
    elif awake_k > 0.8:
        text_at(c, 'GRUNT!', BEAR_X - 220, BEAR_Y - 600, 110, rgb('#ffd36b'))

FLIES = [(random.Random(i * 7).uniform(80, W - 80), random.Random(i * 11 + 1).uniform(700, 1250), random.Random(i).uniform(0, 6)) for i in range(9)]
def draw_bg(c, t):   # African riverbank at night: moon, acacia silhouettes, river, reeds, fireflies
    c.set_source_rgb(*rgb('#141c30')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#1c2640')); c.rectangle(0, 760, W, 400); c.fill()
    c.set_source_rgb(*rgb('#e8e2c8')); c.arc(800, 560, 70, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#141c30')); c.arc(828, 548, 60, 0, 2 * math.pi); c.fill()   # crescent
    c.set_source_rgb(*rgb('#0e1424'))   # far hills
    c.move_to(0, 1000); c.curve_to(200, 900, 380, 960, 560, 930); c.curve_to(760, 900, 900, 980, W, 940); c.line_to(W, 1100); c.line_to(0, 1100); c.close_path(); c.fill()
    for (ax, s) in ((220, 1.0), (930, 0.8)):   # flat-topped acacias
        c.set_source_rgb(*rgb('#0a0e1a')); c.set_line_width(14 * s)
        c.move_to(ax, 1020); c.line_to(ax + 10 * s, 880 * 1); c.stroke()
        c.move_to(ax + 6 * s, 930); c.line_to(ax - 50 * s, 860); c.stroke(); c.move_to(ax + 8 * s, 920); c.line_to(ax + 60 * s, 870); c.stroke()
        c.save(); c.translate(ax + 4, 850); c.scale(140 * s, 34 * s); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#223452')); c.rectangle(0, 1080, W, 180); c.fill()   # river
    c.set_source_rgba(0.9, 0.9, 0.75, 0.25); c.set_line_width(4)
    for k in range(7):
        y = 1100 + k * 22; x0 = (k * 157 + t * 30 * (1 if k % 2 else -1)) % W
        c.move_to(x0, y); c.line_to(x0 + 70, y); c.stroke()
    c.set_source_rgb(*rgb('#1e2a22'))   # reeds along the far bank
    for k in range(40):
        x = (k * 53) % W; hgt = 70 + (k * 37) % 60; sw = 6 * math.sin(t * 1.5 + k)
        c.set_line_width(5); c.set_source_rgb(*rgb('#24322a')); c.move_to(x, 1270); c.curve_to(x, 1230, x + sw, 1210, x + sw * 1.5, 1270 - hgt); c.stroke()
    c.set_source_rgb(*rgb('#3a3226')); c.rectangle(0, 1260, W, 400); c.fill()   # muddy bank behind
    c.set_source_rgba(0, 0, 0, 0.18)
    for k in range(14): c.save(); c.translate((k * 131) % W, 1300 + (k * 47) % 140); c.scale(40, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for (fx, fy, ph) in FLIES:
        a = 0.3 + 0.5 * max(0, math.sin(t * 2.2 + ph))
        c.set_source_rgba(0.95, 0.95, 0.55, a); c.arc(fx + 20 * math.sin(t * 0.7 + ph), fy + 14 * math.cos(t * 0.9 + ph), 4, 0, 2 * math.pi); c.fill()

def draw_floor(c, t):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#6a5a3e')); c.fill()   # dry packed earth
    c.set_source_rgba(0.2, 0.15, 0.08, 0.35); c.set_line_width(3)
    for k in range(40):
        x0 = (k * 137) % W; y0 = GROUND + 30 + (k * 61) % 260; c.move_to(x0, y0); c.line_to(x0 + 18, y0 + 4); c.stroke()
    for (a, b, m, kind) in ZONES:
        if kind == 'rug':   # soft squelchy mud
            c.set_source_rgb(*rgb('#4a3a2a')); c.move_to(a, TER.y(a) + 2)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 6 * math.sin(math.pi * (x - a) / (b - a)) - 2)
            c.line_to(b, TER.y(b) + 22); c.line_to(a, TER.y(a) + 22); c.close_path(); c.fill()
            c.set_source_rgba(1, 1, 1, 0.12)
            for x in range(int(a) + 20, int(b) - 10, 46): c.save(); c.translate(x, TER.y(x) + 6); c.scale(14, 4); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        elif kind == 'creak':   # dry crackly reeds lying flat
            for j, x in enumerate(range(int(a) + 4, int(b) - 4, 9)):
                c.set_source_rgb(*rgb('#c8b070' if j % 2 else '#a89050')); c.set_line_width(5)
                c.move_to(x, TER.y(x) + 2); c.line_to(x + 30, TER.y(x) - 14 - (j % 3) * 4); c.stroke()
        else:   # scattered dry gourds / calabashes that clatter
            for j, x in enumerate(range(int(a) + 22, int(b) - 10, 38)):
                y = TER.y(x) - 18
                c.set_source_rgb(*rgb('#c8a060' if j % 2 else '#b08848')); c.save(); c.translate(x, y); c.scale(19, 17); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                c.set_source_rgb(*rgb('#6a4a20')); c.set_line_width(4); c.move_to(x, y - 16); c.line_to(x + 5, y - 26); c.stroke()
    c.set_source_rgb(*rgb('#8a7650')); c.set_line_width(5)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x])
    c.stroke()
    x1 = WALL_L   # left wall: big stacked boulders
    for (cx, cy, rx, ry, col) in ((x1 - 70, GROUND - 60, 120, 90, '#5a5660'), (x1 - 40, GROUND - 210, 100, 80, '#4e4a56'), (x1 - 80, GROUND - 340, 90, 70, '#5a5660'), (x1 - 50, GROUND - 450, 70, 55, '#4e4a56')):
        c.set_source_rgb(*rgb(col)); c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.07); c.save(); c.translate(cx + rx * 0.2, cy - ry * 0.4); c.scale(rx * 0.5, ry * 0.25); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#4e4a56')); c.rectangle(-10, GROUND - 120, x1 - 20, 180); c.fill()
    x0 = WALL_R   # right wall: fat baobab trunk
    c.set_source_rgb(*rgb('#5a4a42')); c.move_to(x0, GROUND + 60); c.curve_to(x0 - 10, 1300, x0 + 20, 900, x0 + 40, 600); c.line_to(W + 10, 600); c.line_to(W + 10, GROUND + 60); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(5)
    for xx in (x0 + 45, x0 + 95): c.move_to(xx, 640); c.curve_to(xx - 10, 1000, xx, 1300, xx - 5, GROUND); c.stroke()
    c.set_source_rgb(*rgb('#4a3c36')); c.set_line_width(22); c.move_to(x0 + 60, 640); c.line_to(x0 - 30, 520); c.stroke()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); shake = (0, 0)
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.4: shake = (rng.uniform(-6, 6), rng.uniform(-6, 6))
    c.save(); c.translate(*shake)
    draw_bg(c, t)
    awake = 0 if not T_FAIL or t < T_FAIL else ease((t - T_FAIL) / 0.25)
    draw_walrus(c, t, awake)
    draw_floor(c, t)
    hit = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, TER.y(gx) - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, TER.y(gx) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    p = WAKE[fi] / 100
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if hit or p > 0.6 else 'worried')
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=hit and t > T_FAIL + 0.9)
    for (tn, xn, d, kind, live) in NOISES:
        if tn > S.T_RES + 0.05: break
        if tn <= t < tn + 0.5 and kind != 'rug':   # sound rings from the landing spot
            k = (t - tn) / 0.5; rr = (40 + 160 * k) * (0.6 + 0.4 * min(2, d / 6))
            c.set_source_rgba(1, 0.95, 0.8, 0.45 * (1 - k)); c.set_line_width(5)
            c.save(); c.translate(xn, TER.y(xn) - 10); c.scale(1, 0.5); c.arc(0, 0, rr, math.pi, 2 * math.pi); c.restore(); c.stroke()
        if live and tn <= t < tn + 0.8 and d >= 9:
            k = (t - tn) / 0.8; text_at(c, f'+{d:.0f}%', xn, TER.y(xn) - 430 - 60 * k, 58, rgb('#ffb347'))
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.35:   # head-toss swoosh lines
        k = (t - T_FAIL) / 0.35; px = GX[int(T_FAIL * FPS)]
        c.set_source_rgba(1, 1, 1, 0.6 * (1 - k)); c.set_line_width(6)
        for j in range(3): c.arc(px, GROUND - 60, 90 + 30 * j + 60 * k, math.pi * 1.1, math.pi * 1.6); c.stroke()
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(max(WAKE[:e + 1])), 'final', round(WAKE[e]), [z[3] for z in ZONES], 'dur', S.DUR); sys.exit()
    run(S, render)
