"""2026-12-14 v1 — NOISE – WAKE %: the SLEEPING MOOSE (based on 2026-12-08 v2 rhino). Gloop is a passive
rigid ball (Ball) bouncing across a snowy forest camp at night while a giant moose snoozes in the snow.
Every landing makes noise proportional to the real impact speed times the ground under him (soft snow drift x0.35,
packed snow x1, creaky wooden boardwalk x2.2, camp pots & pans x3); bumps into the firewood stack / pine trunk add a
little. Noise settles slowly. 100% = WOKEN UP -> the moose wakes, snorts and antler-tosses him across the camp."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the sleeping moose'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP SNEAK PAST'; S.HOOK2 = 'THE SLEEPING MOOSE?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'WOKEN UP!'; S.FAIL_SIZE = 140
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
def draw_walrus(c, t, awake_k):   # a giant moose lying asleep in the snow, legs tucked, head resting low
    body, dark, light = rgb('#6a4a34'), rgb('#4a3222'), rgb('#8a6a4e')
    br = (1 - awake_k) * 6 * math.sin(t * 1.4)
    c.set_source_rgba(0, 0, 0, 0.25); c.save(); c.translate(BEAR_X + 30, BEAR_Y - 10); c.scale(320, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(BEAR_X, BEAR_Y - 20)
    c.set_source_rgb(*dark)   # tucked legs + hooves
    for dx in (-80, 190): c.save(); c.translate(dx, -22); c.scale(70, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2e2018'))
    for dx in (-140, 250): c.save(); c.translate(dx, -14); c.scale(20, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(70, -130); c.scale(240, 120 + br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # huge body
    c.set_source_rgb(*rgb('#5e4230')); c.save(); c.translate(-50, -205 - br * 0.6); c.scale(120, 50); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # shoulder hump
    c.set_source_rgba(1, 1, 1, 0.7); c.save(); c.translate(90, -246 - br); c.scale(150, 16); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # snow on its back
    lift = 120 * awake_k; hx, hy = -200, -70 - lift
    c.save(); c.translate(hx, hy); c.rotate(0.25 - 0.45 * awake_k)
    c.set_source_rgb(*rgb('#c8b48a'))   # big palmate antlers growing up out of the top of the head
    for sd in (-1, 1):
        c.save(); c.translate(-20 + sd * 34, -50)
        c.move_to(-8, 0); c.line_to(8, 0); c.curve_to(sd * 30, -30, sd * 60, -40, sd * 100, -44)
        for k in range(4): c.line_to(sd * (100 - k * 22), -96 + 6 * (k % 2)); c.line_to(sd * (90 - k * 22), -60)
        c.line_to(sd * 20, -66); c.line_to(sd * 10, -88); c.curve_to(sd * 0, -50, -sd * 4, -20, -8, 0); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*body); c.save(); c.translate(-40, 0); c.scale(110, 66); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    c.set_source_rgb(*light); c.save(); c.translate(-140, 22); c.scale(62, 50); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # long droopy muzzle
    c.set_source_rgb(*dark); c.save(); c.translate(-40, 70); c.scale(18, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # dewlap
    c.set_source_rgb(*dark); c.move_to(40, -30); c.line_to(90, -64); c.line_to(76, -10); c.close_path(); c.fill()   # ear
    c.set_source_rgb(*rgb('#2e2018')); c.arc(-180, 30, 7, 0, 2 * math.pi); c.fill()   # nostril
    c.set_line_width(5)
    if awake_k < 0.5:
        c.set_source_rgb(*rgb('#2e2018')); c.arc(-40, -16, 13, 0.3, math.pi - 0.3); c.stroke()   # closed eye
    else:
        c.set_source_rgb(1, 1, 1); c.arc(-40, -20, 14, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.08, 0.08); c.arc(-44, -18, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#2e2018')); c.set_line_width(7); c.move_to(-66, -48); c.line_to(-16, -38); c.stroke()   # grumpy brow
    c.restore()
    c.restore()
    if awake_k < 0.5:
        for i in range(3):
            k = (t * 0.45 + i / 3) % 1
            text_at(c, 'Z', BEAR_X - 140 + 50 * k + 20 * math.sin(t * 2 + i), BEAR_Y - 380 - k * 240, 40 + 40 * k, rgb('#7fe0ff'), lw=6)
    elif awake_k > 0.8:
        text_at(c, 'SNORT!', BEAR_X - 260, BEAR_Y - 620, 110, rgb('#ffd36b'))

STARS = [(random.Random(i * 3).uniform(0, W), random.Random(i * 5 + 2).uniform(HEAD + 20, 900), 1.0 + (i % 3) * 0.6) for i in range(45)]
FLAKES = [(random.Random(i * 7).uniform(0, W), random.Random(i * 11 + 1).uniform(0, H), random.Random(i).uniform(30, 70)) for i in range(40)]
def draw_bg(c, t):   # snowy forest camp at night: pines, a log cabin with one warm window, the moon
    c.set_source_rgb(*rgb('#121a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (sx, sy, r) in STARS:
        c.set_source_rgba(1, 1, 0.95, 0.25 + 0.2 * math.sin(t * 1.5 + sx)); c.arc(sx, sy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(860, 560, 40, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3448')); c.move_to(0, 1000); c.line_to(260, 860); c.line_to(520, 990); c.line_to(800, 880); c.line_to(W, 980); c.line_to(W, 1460); c.line_to(0, 1460); c.close_path(); c.fill()   # far hills
    for (x, h) in ((40, 300), (150, 360), (930, 330), (1040, 290), (700, 250)):   # pine silhouettes
        c.set_source_rgb(*rgb('#16241e')); c.move_to(x, 1120 - h); c.line_to(x + 80, 1120); c.line_to(x - 80, 1120); c.close_path(); c.fill()
        c.set_source_rgba(0.85, 0.9, 1, 0.55); c.move_to(x, 1120 - h); c.line_to(x + 22, 1120 - h + 70); c.line_to(x - 22, 1120 - h + 70); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a2a20')); c.rectangle(250, 960, 330, 170); c.fill()   # log cabin
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)
    for yy in range(980, 1130, 28): c.move_to(250, yy); c.line_to(580, yy); c.stroke()
    c.set_source_rgb(*rgb('#e8eef6')); c.move_to(220, 970); c.line_to(415, 860); c.line_to(610, 970); c.close_path(); c.fill()   # snowy roof
    c.set_source_rgba(0.98, 0.8, 0.45, 0.85); c.rectangle(440, 1010, 70, 60); c.fill()
    c.set_source_rgb(*rgb('#3a2a20')); c.rectangle(472, 1010, 6, 60); c.fill(); c.rectangle(440, 1038, 70, 5); c.fill()
    c.set_source_rgb(*rgb('#c8d2e0')); c.rectangle(0, 1130, W, 330); c.fill()   # snowy field behind
    c.set_source_rgb(*rgb('#b4bfd0')); c.rectangle(0, 1440, W, 200); c.fill()
    for (fx, fy, sp) in FLAKES:
        y = HEAD + (fy + t * sp) % (H - HEAD); c.set_source_rgba(1, 1, 1, 0.5); c.arc(fx + 10 * math.sin(t + fx), y, 3, 0, 2 * math.pi); c.fill()

def draw_floor(c, t):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#8a96ac')); c.fill()   # packed snow
    c.set_source_rgba(1, 1, 1, 0.18)
    for k in range(40): c.arc((k * 137) % W, GROUND + 40 + (k * 61) % 260, 4, 0, 2 * math.pi); c.fill()
    for (a, b, m, kind) in ZONES:
        if kind == 'rug':   # soft fresh snow drift
            c.set_source_rgb(*rgb('#e4eaf4')); c.move_to(a, TER.y(a) + 4)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 18 * math.sin(math.pi * (x - a) / (b - a)) - 4)
            c.line_to(b, TER.y(b) + 22); c.line_to(a, TER.y(a) + 22); c.close_path(); c.fill()
        elif kind == 'creak':   # creaky wooden boardwalk planks
            c.set_source_rgb(*rgb('#7a5236')); c.move_to(a, TER.y(a) - 8)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 8)
            c.line_to(b, TER.y(b) + 26); c.line_to(a, TER.y(a) + 26); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#4a3020')); c.set_line_width(3)
            for x in range(int(a) + 30, int(b), 40): c.move_to(x, TER.y(x) - 8); c.line_to(x, TER.y(x) + 24); c.stroke()
            c.set_source_rgba(1, 1, 1, 0.7); c.rectangle(a, TER.y(a) - 12, b - a, 5); c.fill()
        else:   # camp pots and pans left out in the snow
            for j, x in enumerate(range(int(a) + 10, int(b) - 30, 56)):
                y = TER.y(x) - 2
                c.save(); c.translate(x + 20, y)
                if j % 2 == 0:
                    c.set_source_rgb(*rgb('#8a9098')); c.move_to(-24, -34); c.line_to(24, -34); c.line_to(22, 0); c.line_to(-22, 0); c.close_path(); c.fill()
                    c.set_source_rgb(*rgb('#5a6068')); c.rectangle(-30, -36, 60, 6); c.fill(); c.rectangle(24, -30, 14, 6); c.fill()
                else:
                    c.set_source_rgb(*rgb('#6a7078')); c.save(); c.translate(0, -8); c.scale(26, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                    c.set_source_rgb(*rgb('#4a5058')); c.rectangle(24, -12, 30, 6); c.fill()
                c.restore()
    c.set_source_rgb(*rgb('#e8eef6')); c.set_line_width(5)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x])
    c.stroke()
    x1 = WALL_L   # left wall: stacked firewood logs
    for k in range(7):
        yy = 1100 + k * 74
        c.set_source_rgb(*rgb('#6a4a30' if k % 2 else '#5e4229')); rrect(c, -30, yy, x1 + 30, 70, 30); c.fill()
        c.set_source_rgb(*rgb('#b08a5a')); c.arc(x1 - 32, yy + 35, 26, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(0.4, 0.25, 0.1, 0.6); c.set_line_width(3); c.arc(x1 - 32, yy + 35, 14, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*rgb('#e8eef6')); rrect(c, -30, 1080, x1 + 34, 28, 14); c.fill()
    x0 = WALL_R   # right wall: huge pine trunk
    c.set_source_rgb(*rgb('#4a3424')); c.move_to(x0, GROUND + 40); c.line_to(x0 + 10, 700); c.line_to(W + 10, 700); c.line_to(W + 10, GROUND + 40); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5)
    for xx in (x0 + 40, x0 + 90): c.move_to(xx, 720); c.line_to(xx - 6, GROUND); c.stroke()
    c.set_source_rgb(*rgb('#1e3428')); c.move_to(x0 - 120, 820); c.line_to(W + 20, 600); c.line_to(W + 20, 840); c.close_path(); c.fill()
    c.set_source_rgba(0.9, 0.94, 1, 0.8); c.move_to(x0 - 120, 820); c.line_to(W + 20, 600); c.line_to(W + 20, 630); c.close_path(); c.fill()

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
