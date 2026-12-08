"""2026-12-08 v2 — NOISE – WAKE %: the SLEEPING RHINO (based on 2026-12-03 v3 circus elephant). Gloop is a passive
rigid ball (Ball) bouncing across a zoo rhino enclosure at night while a giant rhino snoozes on the packed dirt.
Every landing makes noise proportional to the real impact speed times the ground under him (soft hay pile x0.35,
packed dirt x1, creaky wooden boardwalk x2.2, tin feed buckets x3); bumps into the hay-bale stack / rock wall add a
little. Noise settles slowly. 100% = WOKEN UP -> the rhino wakes, snorts and horn-tosses him across the pen."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the sleeping rhino'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP SNEAK PAST'; S.HOOK2 = 'THE SLEEPING RHINO?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'WOKEN UP!'; S.FAIL_SIZE = 140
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

BEAR_X, BEAR_Y = 600, 1490
def draw_walrus(c, t, awake_k):   # a giant rhino asleep on its belly on the packed dirt
    body, dark, light = rgb('#7a7470'), rgb('#5e5854'), rgb('#948e88')
    br = (1 - awake_k) * 6 * math.sin(t * 1.4)
    c.set_source_rgba(0, 0, 0, 0.25); c.save(); c.translate(BEAR_X + 30, BEAR_Y - 10); c.scale(330, 36); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(BEAR_X, BEAR_Y - 20)
    c.set_source_rgb(*dark)   # legs tucked + tail
    for dx in (-60, 200): c.save(); c.translate(dx, -24); c.scale(60, 32); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_width(7); c.move_to(310, -130); c.curve_to(345, -110, 335, -70, 352, -54); c.stroke()
    c.set_source_rgb(*body); c.save(); c.translate(80, -135); c.scale(250, 130 + br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # huge body
    c.set_source_rgb(*light); c.save(); c.translate(-40, -230 - br * 0.6); c.scale(90, 42); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # shoulder hump
    c.set_source_rgba(0.25, 0.22, 0.2, 0.4); c.set_line_width(5)
    for xx in (-20, 120, 230): c.save(); c.translate(xx, -135); c.scale(0.5, 1); c.arc(0, 0, 120, 2.0, 4.3); c.restore(); c.stroke()   # armour folds
    lift = 110 * awake_k; hx, hy = -190, -110 - lift
    c.save(); c.translate(hx, hy); c.rotate(-0.15 - 0.35 * awake_k)
    c.set_source_rgb(*body); c.save(); c.translate(-30, 10); c.scale(150, 82); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # long head
    c.set_source_rgb(*light); c.save(); c.translate(-150, 30); c.scale(46, 52); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # muzzle
    c.set_source_rgb(*rgb('#d8ccb4'))   # two horns
    c.move_to(-180, -10); c.curve_to(-200, -80, -190, -130, -170, -170); c.curve_to(-150, -110, -130, -50, -120, -20); c.close_path(); c.fill()
    c.move_to(-90, -50); c.curve_to(-100, -90, -95, -110, -85, -125); c.curve_to(-70, -90, -60, -70, -55, -55); c.close_path(); c.fill()
    c.set_source_rgb(*dark); c.move_to(70, -40); c.line_to(90, -120); c.line_to(120, -40); c.close_path(); c.fill()   # ear
    c.set_source_rgb(*rgb('#2e2a28')); c.arc(-170, 40, 6, 0, 2 * math.pi); c.fill()   # nostril
    c.set_line_width(5)
    if awake_k < 0.5:
        c.set_source_rgb(*rgb('#2e2a28')); c.arc(-20, -10, 13, 0.3, math.pi - 0.3); c.stroke()   # closed eye
    else:
        c.set_source_rgb(1, 1, 1); c.arc(-20, -14, 14, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.08, 0.08); c.arc(-24, -12, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#2e2a28')); c.set_line_width(7); c.move_to(-46, -42); c.line_to(4, -32); c.stroke()   # grumpy brow
    c.restore()
    c.restore()
    if awake_k < 0.5:
        for i in range(3):
            k = (t * 0.45 + i / 3) % 1
            text_at(c, 'Z', BEAR_X - 120 + 50 * k + 20 * math.sin(t * 2 + i), BEAR_Y - 360 - k * 240, 40 + 40 * k, rgb('#7fe0ff'), lw=6)
    elif awake_k > 0.8:
        text_at(c, 'SNORT!', BEAR_X - 260, BEAR_Y - 600, 110, rgb('#ffd36b'))

STARS = [(random.Random(i * 3).uniform(0, W), random.Random(i * 5 + 2).uniform(HEAD + 20, 900), 1.0 + (i % 3) * 0.6) for i in range(45)]
def draw_bg(c, t):   # zoo rhino enclosure at night: rock wall, fence, one lamp post
    c.set_source_rgb(*rgb('#121a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (sx, sy, r) in STARS:
        c.set_source_rgba(1, 1, 0.95, 0.25 + 0.2 * math.sin(t * 1.5 + sx)); c.arc(sx, sy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(200, 560, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2a24'))   # tree silhouettes behind the zoo
    for (x, r) in ((80, 150), (300, 120), (760, 170), (1010, 130)): c.arc(x, 960, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a3634')); c.move_to(0, 1080)   # back rock wall of the pen
    for k, x in enumerate(range(0, W + 1, 90)): c.line_to(x, 1000 + 40 * math.sin(k * 1.7) + 25 * math.sin(k * 0.6))
    c.line_to(W, 1460); c.line_to(0, 1460); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(4)
    for (x, y, w) in ((120, 1150, 140), (420, 1120, 180), (760, 1170, 150), (300, 1300, 160), (640, 1330, 170), (900, 1280, 120)):
        c.move_to(x, y); c.line_to(x + w, y + 14); c.stroke()
    c.set_source_rgb(*rgb('#4a4a50')); c.set_line_width(5)   # zoo fence on top of the wall
    c.move_to(0, 990); c.line_to(W, 990); c.stroke()
    for x in range(20, W, 70): c.move_to(x, 990); c.line_to(x, 1040); c.stroke()
    c.set_source_rgb(*rgb('#2a2a30')); c.rectangle(842, 720, 14, 300); c.fill()   # lamp post
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, 820, 700, 58, 26, 6); c.fill()
    c.set_source_rgba(0.98, 0.85, 0.55, 0.9); rrect(c, 828, 724, 42, 16, 4); c.fill()
    c.set_source_rgb(*rgb('#3a5a3a')); rrect(c, 60, 940, 220, 70, 8); c.fill()   # enclosure sign
    c.set_source_rgb(*rgb('#d8d0b8')); c.select_font_face('Poppins', 0, 1); c.set_font_size(38); c.move_to(84, 990); c.show_text('RHINO')
    c.set_source_rgb(*rgb('#5a4c3c')); c.rectangle(0, 1440, W, 200); c.fill()   # back dirt

def draw_floor(c, t):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#6e5a44')); c.fill()   # packed dirt
    c.set_source_rgba(0, 0, 0, 0.1)
    for k in range(40): c.arc((k * 137) % W, GROUND + 40 + (k * 61) % 260, 4, 0, 2 * math.pi); c.fill()
    for (a, b, m, kind) in ZONES:
        if kind == 'rug':   # soft hay pile
            c.set_source_rgb(*rgb('#b89a50')); c.move_to(a, TER.y(a) + 4)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 14 * math.sin(math.pi * (x - a) / (b - a)) - 4)
            c.line_to(b, TER.y(b) + 22); c.line_to(a, TER.y(a) + 22); c.close_path(); c.fill()
            c.set_source_rgba(0.95, 0.85, 0.5, 0.6); c.set_line_width(3)
            for x in range(int(a) + 8, int(b) - 8, 18): c.move_to(x, TER.y(x) - 6); c.line_to(x + 12, TER.y(x) - 16); c.stroke()
        elif kind == 'creak':   # creaky wooden boardwalk
            c.set_source_rgb(*rgb('#7a5236')); c.move_to(a, TER.y(a) - 8)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 8)
            c.line_to(b, TER.y(b) + 26); c.line_to(a, TER.y(a) + 26); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#4a3020')); c.set_line_width(3)
            for x in range(int(a) + 30, int(b), 40): c.move_to(x, TER.y(x) - 8); c.line_to(x, TER.y(x) + 24); c.stroke()
            for x in range(int(a) + 12, int(b), 40): c.arc(x, TER.y(x) + 2, 3, 0, 2 * math.pi); c.fill()
        else:   # tin feed buckets lying around
            for j, x in enumerate(range(int(a) + 10, int(b) - 30, 56)):
                y = TER.y(x) - 2
                c.save(); c.translate(x + 20, y)
                if j % 2 == 0:
                    c.set_source_rgb(*rgb('#8a9098')); c.move_to(-22, -40); c.line_to(22, -40); c.line_to(17, 0); c.line_to(-17, 0); c.close_path(); c.fill()
                    c.set_source_rgb(*rgb('#6a7078')); c.save(); c.translate(0, -40); c.scale(22, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                    c.set_source_rgb(*rgb('#5a6068')); c.set_line_width(3); c.arc(0, -40, 20, math.pi, 2 * math.pi); c.stroke()
                else:
                    c.set_source_rgb(*rgb('#8a9098')); c.save(); c.translate(0, -10); c.scale(26, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                    c.set_source_rgb(*rgb('#6a7078')); c.save(); c.translate(0, -14); c.scale(20, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                c.restore()
    c.set_source_rgb(*rgb('#8a7458')); c.set_line_width(4)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x])
    c.stroke()
    x1 = WALL_L   # left wall: stacked hay bales
    for k in range(6):
        yy = 1120 + k * 84
        c.set_source_rgb(*rgb('#a08848' if k % 2 else '#94803e')); rrect(c, -30, yy, x1 + 30, 80, 10); c.fill()
        c.set_source_rgba(0.3, 0.2, 0.1, 0.5); c.rectangle(-30, yy + 24, x1 + 30, 5); c.fill(); c.rectangle(-30, yy + 52, x1 + 30, 5); c.fill()
    x0 = WALL_R   # right wall: big boulder pillar
    c.set_source_rgb(*rgb('#4e4a48')); c.move_to(x0, GROUND + 40); c.line_to(x0, 1060); c.line_to(x0 + 40, 990); c.line_to(W + 10, 960); c.line_to(W + 10, GROUND + 40); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(4)
    for yy in (1150, 1300, 1450): c.move_to(x0 + 10, yy); c.line_to(W, yy + 20); c.stroke()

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
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.35:   # horn-toss swoosh lines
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
