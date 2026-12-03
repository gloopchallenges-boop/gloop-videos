"""2026-12-03 v3 — NOISE – WAKE %: the SLEEPING CIRCUS ELEPHANT (based on 2026-11-28 v1 walrus). Gloop is a passive
rigid ball (Ball) bouncing across the ring of an empty circus big top at night while a giant elephant snoozes on the
sawdust. Every landing makes noise proportional to the real impact speed times the ground under him (soft sawdust
pile x0.35, packed ring floor x1, creaky wooden stage boards x2.2, toy drums + tin cymbals x3); bumps into the podium
stack / prop crate add a little. Noise settles slowly. 100% = WOKEN UP -> the elephant wakes, trumpets and
trunk-swats him across the ring."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the sleeping elephant'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP SNEAK PAST'; S.HOOK2 = 'THE SLEEPING ELEPHANT?'; S.HOOK2_SIZE = 78; S.FAIL_WORD = 'WOKEN UP!'; S.FAIL_SIZE = 140
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 12.5)); S.T_END = S.T_START + S.TL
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
def draw_walrus(c, t, awake_k):   # a giant circus elephant asleep on its side on the sawdust
    body, dark, light = rgb('#7c7a88'), rgb('#62606e'), rgb('#9492a0')
    br = (1 - awake_k) * 6 * math.sin(t * 1.4)
    c.set_source_rgba(0, 0, 0, 0.25); c.save(); c.translate(BEAR_X + 30, BEAR_Y - 10); c.scale(330, 36); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(BEAR_X, BEAR_Y - 20)
    c.set_source_rgb(*dark)   # legs tucked + tail
    for dx in (-80, 190): c.save(); c.translate(dx, -26); c.scale(56, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_width(8); c.move_to(300, -120); c.curve_to(340, -100, 330, -60, 350, -40); c.stroke()
    c.set_source_rgb(*body); c.save(); c.translate(80, -140); c.scale(240, 140 + br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # huge body
    c.set_source_rgb(*rgb('#8a3a40')); c.save(); c.translate(80, -190 - br * 0.5); c.scale(130, 72); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # circus blanket
    c.set_source_rgb(*rgb('#c8a44a')); c.set_line_width(8); c.save(); c.translate(80, -190 - br * 0.5); c.scale(130, 72); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.stroke()
    for k in range(5): c.arc(-20 + k * 50, -128, 7, 0, 2 * math.pi); c.fill()   # gold tassels
    c.set_source_rgba(0.3, 0.3, 0.36, 0.35); c.set_line_width(4)
    for k in range(3): c.arc(200 + k * 30, -110, 70, 2.2, 3.4); c.stroke()   # skin folds
    lift = 120 * awake_k; hx, hy = -170, -130 - lift
    c.set_source_rgb(*body); c.save(); c.translate(hx, hy); c.scale(120, 105); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    c.set_source_rgb(*dark); c.save(); c.translate(hx + 70, hy + 10); c.rotate(0.2); c.scale(80, 105); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # big ear
    c.set_source_rgb(*rgb('#a07a80')); c.save(); c.translate(hx + 74, hy + 12); c.rotate(0.2); c.scale(56, 80); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#c8a44a')); c.move_to(hx - 30, hy - 100); c.line_to(hx - 10, hy - 150 - 10 * awake_k); c.line_to(hx + 10, hy - 100); c.close_path(); c.fill()   # little headdress
    c.set_source_rgb(*rgb('#8a3a40')); c.arc(hx - 10, hy - 152 - 10 * awake_k, 12, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*body); c.set_line_width(50); c.set_line_cap(cairo.LINE_CAP_ROUND)   # trunk
    if awake_k < 0.5:
        c.move_to(hx - 70, hy + 40); c.curve_to(hx - 140, hy + 110, hx - 130, hy + 180, hx - 60, hy + 160); c.stroke()
    else:
        c.move_to(hx - 70, hy + 20); c.curve_to(hx - 160, hy - 20, hx - 190, hy - 140, hx - 150, hy - 220); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*rgb('#eee6d6'))   # tusk
    c.move_to(hx - 50, hy + 50); c.curve_to(hx - 80, hy + 100, hx - 110, hy + 100, hx - 120, hy + 80); c.line_to(hx - 50, hy + 66); c.close_path(); c.fill()
    c.set_line_width(5)
    if awake_k < 0.5:
        c.set_source_rgb(*rgb('#2e2c36')); c.arc(hx - 40, hy - 20, 13, 0.3, math.pi - 0.3); c.stroke()   # closed eye
    else:
        c.set_source_rgb(1, 1, 1); c.arc(hx - 40, hy - 22, 15, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.08, 0.08); c.arc(hx - 44, hy - 20, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#2e2c36')); c.set_line_width(7); c.move_to(hx - 66, hy - 48); c.line_to(hx - 16, hy - 40); c.stroke()   # grumpy brow
    c.restore()
    if awake_k < 0.5:
        for i in range(3):
            k = (t * 0.45 + i / 3) % 1
            text_at(c, 'Z', BEAR_X - 60 + 50 * k + 20 * math.sin(t * 2 + i), BEAR_Y - 380 - k * 240, 40 + 40 * k, rgb('#7fe0ff'), lw=6)
    elif awake_k > 0.8:
        text_at(c, 'TOOT!', BEAR_X - 300, BEAR_Y - 620, 110, rgb('#ffd36b'))

STARS = []
def draw_bg(c, t):   # inside an empty circus big top at night: muted striped canvas, one spotlight
    c.set_source_rgb(*rgb('#1a1420')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k in range(-1, 9):   # striped tent canvas converging to the top
        c.set_source_rgb(*rgb('#4a2228' if k % 2 else '#2e2630'))
        x0 = k * 135; c.move_to(540 + (x0 - 540) * 0.25, HEAD); c.line_to(540 + (x0 + 135 - 540) * 0.25, HEAD); c.line_to(x0 + 135, 1200); c.line_to(x0, 1200); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a3038')); c.set_line_width(10)   # tent pole + rope
    c.move_to(540, HEAD); c.line_to(540, 1200); c.stroke()
    c.set_source_rgb(*rgb('#c8a44a'))   # bunting flags
    for k in range(12):
        x = 40 + k * 90; y = 720 + 30 * math.sin(k * 0.5 + 1)
        c.set_source_rgb(*rgb(('#8a3a40', '#c8a44a', '#3a6a8a')[k % 3])); c.move_to(x - 22, y); c.line_to(x + 22, y); c.line_to(x, y + 40); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#2a2028')); c.rectangle(0, 1180, W, 120); c.fill()   # audience stands (empty)
    c.set_source_rgb(*rgb('#3a2e34'))
    for r in range(3):
        for k in range(14): c.rectangle(k * 80 + (r % 2) * 40, 1190 + r * 36, 60, 22); c.fill()
    c.set_source_rgb(*rgb('#5a2a30')); c.rectangle(0, 1300, W, 140); c.fill()   # ring wall
    c.set_source_rgb(*rgb('#c8a44a'))
    for k in range(10): star_path(c, 60 + k * 110, 1370, 20); c.fill()
    c.set_source_rgb(*rgb('#6e6450')); c.rectangle(0, 1440, W, 200); c.fill()   # back ring sawdust
    c.set_source_rgba(1.0, 0.95, 0.8, 0.05); c.move_to(470, HEAD + 30); c.line_to(610, HEAD + 30); c.line_to(900, 1560); c.line_to(180, 1560); c.close_path(); c.fill()   # faint spotlight

def draw_floor(c, t):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#8a7a5c')); c.fill()   # packed ring floor
    c.set_source_rgba(0, 0, 0, 0.08)
    for k in range(40): c.arc((k * 137) % W, GROUND + 40 + (k * 61) % 260, 3, 0, 2 * math.pi); c.fill()
    for (a, b, m, kind) in ZONES:
        if kind == 'rug':   # soft fluffy sawdust pile
            c.set_source_rgb(*rgb('#c8b080')); c.move_to(a, TER.y(a) + 4)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 12 * math.sin(math.pi * (x - a) / (b - a)) - 4)
            c.line_to(b, TER.y(b) + 22); c.line_to(a, TER.y(a) + 22); c.close_path(); c.fill()
        elif kind == 'creak':   # creaky wooden stage boards
            c.set_source_rgb(*rgb('#7a5236')); c.move_to(a, TER.y(a) - 8)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 8)
            c.line_to(b, TER.y(b) + 26); c.line_to(a, TER.y(a) + 26); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#4a3020')); c.set_line_width(3)
            for x in range(int(a) + 30, int(b), 40): c.move_to(x, TER.y(x) - 8); c.line_to(x, TER.y(x) + 24); c.stroke()
            for x in range(int(a) + 12, int(b), 40): c.arc(x, TER.y(x) + 2, 3, 0, 2 * math.pi); c.fill()
        else:   # toy drums + tin cymbals lying around
            for j, x in enumerate(range(int(a) + 10, int(b) - 30, 56)):
                y = TER.y(x) - 2
                c.save(); c.translate(x + 20, y)
                if j % 2 == 0:
                    c.set_source_rgb(*rgb('#8a3a40')); c.rectangle(-22, -38, 44, 38); c.fill()
                    c.set_source_rgb(*rgb('#d8d0c0')); c.save(); c.translate(0, -38); c.scale(22, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                    c.set_source_rgb(*rgb('#c8a44a')); c.set_line_width(3); c.move_to(-22, -34); c.line_to(0, -4); c.line_to(22, -34); c.stroke()
                else:
                    c.set_source_rgb(*rgb('#b89a4a')); c.save(); c.translate(0, -8); c.scale(26, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                    c.set_source_rgb(*rgb('#8a7234')); c.arc(0, -10, 4, 0, 2 * math.pi); c.fill()
                c.restore()
    c.set_source_rgb(*rgb('#a8987a')); c.set_line_width(4)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x])
    c.stroke()
    x1 = WALL_L   # left wall: stacked star podiums
    for k in range(6):
        yy = 1120 + k * 84
        c.set_source_rgb(*rgb('#3a5a7a' if k % 2 else '#7a3a44')); rrect(c, -30, yy, x1 + 30, 80, 8); c.fill()
        c.set_source_rgb(*rgb('#c8a44a')); c.rectangle(-30, yy + 6, x1 + 26, 6); c.fill(); star_path(c, x1 / 2, yy + 46, 16); c.fill()
    x0 = WALL_R   # right wall: tall wooden prop crate
    c.set_source_rgb(*rgb('#6a4a34')); c.rectangle(x0, 1000, W - x0 + 10, GROUND + 40 - 1000); c.fill()
    c.set_source_rgb(*rgb('#54382a'))
    for yy in range(1010, GROUND, 60): c.rectangle(x0, yy, W - x0 + 10, 5); c.fill()
    c.set_source_rgb(*rgb('#c8a44a')); c.rectangle(x0, 1000, W - x0 + 10, 10); c.fill()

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
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.35:   # big trunk swat
        k = (t - T_FAIL) / 0.35; px = lerp(BEAR_X - 200, GX[int(T_FAIL * FPS)], k)
        c.set_source_rgb(*rgb('#7c7a88')); c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(BEAR_X - 240, BEAR_Y - 140); c.curve_to(BEAR_X - 300, GROUND - 40, px + 120, GROUND - 60, px, GROUND - 90); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(max(WAKE[:e + 1])), 'final', round(WAKE[e]), [z[3] for z in ZONES], 'dur', S.DUR); sys.exit()
    run(S, render)
