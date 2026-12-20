"""2026-12-20 v1 — NOISE – WAKE %: the SLEEPING REINDEER (based on 2026-12-14 v1 moose). Gloop is a passive
rigid ball (Ball) bouncing across a reindeer stable at night while a giant reindeer snoozes on the straw.
Every landing makes noise proportional to the real impact speed times the ground under him (soft hay pile x0.35,
packed straw x1, creaky loose floorboards x2.2, dropped sleigh bells x3); bumps into the hay-bale stack / stable post
add a little. Noise settles slowly. 100% = WOKEN UP -> the reindeer wakes, snorts and antler-tosses him."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the sleeping reindeer'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP SNEAK PAST'; S.HOOK2 = 'THE SLEEPING REINDEER?'; S.HOOK2_SIZE = 78; S.FAIL_WORD = 'WOKEN UP!'; S.FAIL_SIZE = 140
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

BEAR_X, BEAR_Y = 620, 1490
def draw_walrus(c, t, awake_k):   # a giant reindeer lying asleep on the straw, legs tucked, head resting low
    body, dark, light = rgb('#8a6446'), rgb('#5a3e2a'), rgb('#e8dcc4')
    br = (1 - awake_k) * 6 * math.sin(t * 1.4)
    c.set_source_rgba(0, 0, 0, 0.25); c.save(); c.translate(BEAR_X + 30, BEAR_Y - 10); c.scale(300, 32); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(BEAR_X, BEAR_Y - 20)
    c.set_source_rgb(*dark)   # tucked legs
    for dx in (-70, 180): c.save(); c.translate(dx, -22); c.scale(66, 24); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2e2018'))
    for dx in (-128, 236): c.save(); c.translate(dx, -14); c.scale(18, 13); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(70, -120); c.scale(225, 108 + br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    c.set_source_rgb(*light); c.save(); c.translate(-80, -110 - br * 0.5); c.scale(80, 92); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # shaggy pale neck ruff
    c.set_source_rgb(*light); c.save(); c.translate(270, -150); c.scale(26, 20); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # tail tuft
    c.set_source_rgb(*rgb('#b0303a')); c.set_line_width(16); c.save(); c.translate(-80, -112 - br * 0.5); c.scale(1, 1.1); c.arc(0, 0, 70, 0.4, 2.6); c.restore(); c.stroke()   # red collar
    c.set_source_rgb(*rgb('#d8b040'))
    for ang in (0.9, 1.5, 2.1): c.arc(-80 + 70 * math.cos(ang), -112 + 77 * math.sin(ang) + 10, 11, 0, 2 * math.pi); c.fill()   # little bells
    lift = 120 * awake_k; hx, hy = -210, -60 - lift
    c.save(); c.translate(hx, hy); c.rotate(0.25 - 0.45 * awake_k)
    c.set_source_rgb(*rgb('#d6c6a2')); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(13)   # branching reindeer antlers
    for sd in (-1, 1):
        bx0 = -10 + sd * 26
        c.move_to(bx0, -44); c.curve_to(bx0 + sd * 20, -110, bx0 + sd * 70, -150, bx0 + sd * 60, -220); c.stroke()
        for (u, L, a) in ((0.3, 60, -0.9), (0.55, 70, -0.5), (0.8, 50, -0.2)):
            px = bx0 + sd * (20 + 40 * u); py = -44 - 170 * u
            c.move_to(px, py); c.line_to(px - sd * L * math.cos(a) * 0.6, py - L * 0.9); c.stroke()
        c.move_to(bx0 + sd * 8, -60); c.line_to(bx0 - sd * 30, -90); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*body); c.save(); c.translate(-30, 0); c.scale(96, 60); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    c.set_source_rgb(*rgb('#7a5a40')); c.save(); c.translate(-118, 20); c.scale(52, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # muzzle
    c.set_source_rgb(*rgb('#3a2a20')); c.arc(-162, 14, 15, 0, 2 * math.pi); c.fill()   # dark nose
    c.set_source_rgb(*dark); c.move_to(40, -24); c.line_to(96, -50); c.line_to(70, -4); c.close_path(); c.fill()   # ear
    c.set_line_width(5)
    if awake_k < 0.5:
        c.set_source_rgb(*rgb('#2e2018')); c.arc(-40, -14, 13, 0.3, math.pi - 0.3); c.stroke()   # closed eye
    else:
        c.set_source_rgb(1, 1, 1); c.arc(-40, -18, 14, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.08, 0.08); c.arc(-44, -16, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#2e2018')); c.set_line_width(7); c.move_to(-66, -46); c.line_to(-16, -36); c.stroke()   # grumpy brow
    c.restore()
    c.restore()
    if awake_k < 0.5:
        for i in range(3):
            k = (t * 0.45 + i / 3) % 1
            text_at(c, 'Z', BEAR_X - 150 + 50 * k + 20 * math.sin(t * 2 + i), BEAR_Y - 420 - k * 220, 40 + 40 * k, rgb('#7fe0ff'), lw=6)
    elif awake_k > 0.8:
        text_at(c, 'SNORT!', BEAR_X - 260, BEAR_Y - 620, 110, rgb('#ffd36b'))

FLAKES = [(random.Random(i * 7).uniform(0, W), random.Random(i * 11 + 1).uniform(0, 400), random.Random(i).uniform(30, 70)) for i in range(18)]
def draw_bg(c, t):   # reindeer stable at night: plank walls, a moonlit snowy window, a parked wooden sleigh, hanging lantern
    c.set_source_rgb(*rgb('#2a1e1a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(4)
    for xx in range(60, W, 120): c.move_to(xx, HEAD); c.line_to(xx, 1460); c.stroke()   # wall planks
    c.set_source_rgb(*rgb('#3a2820')); c.rectangle(0, 560, W, 34); c.fill()   # cross beam
    c.set_source_rgb(*rgb('#1a2238')); c.rectangle(170, 680, 260, 230); c.fill()   # window: night + snow
    c.save(); c.rectangle(170, 680, 260, 230); c.clip()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(380, 730, 28, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c8d2e0')); c.move_to(170, 870); c.line_to(300, 830); c.line_to(430, 860); c.line_to(430, 910); c.line_to(170, 910); c.close_path(); c.fill()
    for (fx, fy, sp) in FLAKES:
        y = 680 + (fy + t * sp) % 230; c.set_source_rgba(1, 1, 1, 0.7); c.arc(170 + fx * 260 / W, y, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#4a3428')); c.set_line_width(12); c.rectangle(170, 680, 260, 230); c.stroke(); c.move_to(300, 680); c.line_to(300, 910); c.stroke(); c.move_to(170, 795); c.line_to(430, 795); c.stroke()
    c.set_source_rgb(*rgb('#e8eef6')); c.rectangle(158, 910, 284, 14); c.fill()   # snow on the sill
    c.set_source_rgb(*rgb('#3a2820')); c.set_line_width(3); c.move_to(760, 594); c.line_to(760, 680); c.stroke()   # lantern
    c.set_source_rgb(*rgb('#30241c')); c.rectangle(738, 680, 44, 60); c.fill()
    c.set_source_rgb(*rgb('#e8b860')); c.rectangle(746, 690, 28, 40); c.fill()
    c.set_source_rgb(*rgb('#5a2a28')); c.move_to(560, 1180); c.line_to(980, 1180); c.curve_to(1040, 1180, 1040, 1040, 1000, 1040); c.line_to(960, 1120); c.line_to(600, 1120); c.curve_to(560, 1060, 540, 1060, 560, 1180); c.close_path(); c.fill()   # parked sleigh
    c.set_source_rgb(*rgb('#a08040')); c.set_line_width(8); c.move_to(540, 1230); c.line_to(1000, 1230); c.curve_to(1060, 1230, 1060, 1190, 1040, 1180); c.stroke()
    for xx in (620, 900): c.move_to(xx, 1180); c.line_to(xx, 1230); c.stroke()
    c.set_source_rgb(*rgb('#3a2a1e')); c.rectangle(0, 1300, W, 160); c.fill()   # stall boards behind
    c.set_source_rgba(0, 0, 0, 0.25)
    for xx in range(0, W, 90): c.rectangle(xx, 1300, 6, 160); c.fill()
    c.set_source_rgb(*rgb('#4a3626')); c.rectangle(0, 1290, W, 16); c.fill()
    c.set_source_rgb(*rgb('#6a5838')); c.rectangle(0, 1440, W, 200); c.fill()   # straw floor of the stall behind
    c.set_source_rgba(0.9, 0.8, 0.45, 0.3); c.set_line_width(3)
    for k in range(24): x0 = (k * 173) % W; y0 = 1450 + (k * 37) % 120; c.move_to(x0, y0); c.line_to(x0 + 24, y0 - 5); c.stroke()

def draw_floor(c, t):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#8a7448')); c.fill()   # packed straw
    c.set_source_rgba(0.95, 0.85, 0.5, 0.35); c.set_line_width(3)
    for k in range(50):
        x0 = (k * 137) % W; y0 = GROUND + 30 + (k * 61) % 260; c.move_to(x0, y0); c.line_to(x0 + 26, y0 - 6 + (k % 3) * 4); c.stroke()
    for (a, b, m, kind) in ZONES:
        if kind == 'rug':   # soft fluffy hay pile
            c.set_source_rgb(*rgb('#d8b85a')); c.move_to(a, TER.y(a) + 4)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 18 * math.sin(math.pi * (x - a) / (b - a)) - 4)
            c.line_to(b, TER.y(b) + 22); c.line_to(a, TER.y(a) + 22); c.close_path(); c.fill()
            c.set_source_rgba(0.6, 0.45, 0.15, 0.6); c.set_line_width(3)
            for x in range(int(a) + 12, int(b) - 10, 22): c.move_to(x, TER.y(x) - 6); c.line_to(x + 14, TER.y(x) - 16); c.stroke()
        elif kind == 'creak':   # creaky loose floorboards
            c.set_source_rgb(*rgb('#6a4a30')); c.move_to(a, TER.y(a) - 8)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 8)
            c.line_to(b, TER.y(b) + 26); c.line_to(a, TER.y(a) + 26); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#3a2618')); c.set_line_width(3)
            for x in range(int(a) + 30, int(b), 40): c.move_to(x, TER.y(x) - 8); c.line_to(x, TER.y(x) + 24); c.stroke()
            c.set_source_rgb(*rgb('#c0c4c8'))
            for x in range(int(a) + 12, int(b), 40): c.arc(x, TER.y(x) - 2, 3, 0, 2 * math.pi); c.fill()   # loose nails
        else:   # dropped sleigh bells on a leather strap
            c.set_source_rgb(*rgb('#6a3a22')); c.set_line_width(8)
            c.move_to(a + 4, TER.y(a) - 6)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 6)
            c.stroke()
            for j, x in enumerate(range(int(a) + 22, int(b) - 10, 38)):
                y = TER.y(x) - 22
                c.set_source_rgb(*rgb('#d8b040')); c.arc(x, y, 17, 0, 2 * math.pi); c.fill()
                c.set_source_rgb(*rgb('#8a6a20')); c.set_line_width(3); c.move_to(x - 10, y + 4); c.line_to(x + 10, y + 4); c.stroke()
                c.arc(x, y + 9, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c0a060')); c.set_line_width(5)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x])
    c.stroke()
    x1 = WALL_L   # left wall: stacked hay bales
    for k in range(6):
        yy = 1150 + k * 80
        c.set_source_rgb(*rgb('#c8a450' if k % 2 else '#b89440')); rrect(c, -30, yy, x1 + 30, 76, 10); c.fill()
        c.set_source_rgb(*rgb('#7a3a20')); c.rectangle(x1 - 40, yy, 8, 76); c.fill()
        c.set_source_rgba(0.5, 0.35, 0.1, 0.5); c.set_line_width(3)
        for q in range(3): c.move_to(0, yy + 18 + q * 20); c.line_to(x1 - 46, yy + 14 + q * 20); c.stroke()
    x0 = WALL_R   # right wall: thick stable post with a hanging harness
    c.set_source_rgb(*rgb('#4a3424')); c.rectangle(x0, 594, W - x0 + 10, GROUND + 60 - 594); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5)
    for xx in (x0 + 40, x0 + 90): c.move_to(xx, 620); c.line_to(xx, GROUND); c.stroke()
    c.set_source_rgb(*rgb('#6a3a22')); c.set_line_width(10); c.arc(x0 + 70, 900, 50, 0.2, math.pi - 0.2); c.stroke()
    c.set_source_rgb(*rgb('#d8b040')); c.arc(x0 + 30, 940, 12, 0, 2 * math.pi); c.fill(); c.arc(x0 + 110, 940, 12, 0, 2 * math.pi); c.fill()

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
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.35:   # antler-toss swoosh lines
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
