"""2026-11-29 v2 — GRIP / TUG – GRIP %: the YAWNING HIPPO (based on 2026-11-23 v2 anglerfish). Gloop is a passive rigid
ball bouncing on the muddy riverbank of a savanna river at night between a baobab trunk (left) and a pile of river rocks
(right). A giant hippo in the river on the right keeps yawning and inhaling: seeded-random surges drag him toward its
mouth (sideways + mild lift) and drain his GRIP, faster the closer he is. GRIP 0% = gulped and spat back out, muddy & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the yawning hippo'
SEED = int(os.environ.get('SEED', 23))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE YAWNING HIPPO?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'GULP!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 230, 800; ROCK_X = XMAX + R
DRAIN, REGEN, PULL, LIFT = float(os.environ.get('DRAIN', 55)), 5.0, 900.0, 520.0
BH = (800, 880)

BURSTS = []; t = -0.2
while t < S.T_END + 1:
    s = rng.uniform(0.45, 1.0); d = rng.uniform(0.7, 1.6)
    BURSTS.append({'t': t, 'd': d, 's': s}); t += d + rng.uniform(0.8, 2.0)
def burst(t):
    for b in BURSTS:
        if b['t'] <= t < b['t'] + b['d']:
            k = min(1, (t - b['t']) / 0.2, (b['t'] + b['d'] - t) / 0.2); return b['s'] * k
    return 0.0

TER = Terrain(GROUND, seed=SEED, bumps=5, amp=12, soft=False)
N0 = int(40 * FPS); GX, GYS, GRIP, SUCK = [], [], [], []
ball = Ball(rng.uniform(300, 560), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 290))
grip = 100.0; T_FAIL = None; FX = FY = 0
for f in range(N0):
    t = f / FPS; P = burst(t) if T_FAIL is None else 0.0
    prox = clamp(1 - (BH[0] - ball.x) / 760, 0, 1)
    if T_FAIL is None:
        ball.vx += P * PULL * (0.3 + 0.7 * prox) / FPS
        ball.vy -= P * LIFT * (0.3 + 0.7 * prox) / FPS   # steady field toward the hole (never a kick)
    ball.step(t)
    if T_FAIL is None and S.T_START <= t < S.T_END:
        grip = clamp(grip - (DRAIN * P * (0.25 + prox ** 1.5)) / FPS + (REGEN / FPS if P == 0 else 0), 0, 100)
        if grip <= 0: T_FAIL = t; FX, FY = ball.x, ball.y
    GX.append(ball.x); GYS.append(ball.y); GRIP.append(grip); SUCK.append(P)
SPIN = [0.0]
for f in range(1, N0): SPIN.append(SPIN[-1] + 22 * SUCK[f] / FPS)
def sum_spin(t): return SPIN[min(int(t * FPS), N0 - 1)]
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
SPIT = (520, TER.y(520) - R)
S.GRAB = SPIT if T_FAIL else (540, GROUND - R)
END = S.END = Ending(S)
if not T_FAIL: gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'whoosh']]
for b in BURSTS:
    if b['t'] < S.T_RES: S.events.append([max(0, b['t']), 'whoosh']); S.events.append([max(0, b['t']) + 0.3, 'rumble', min(b['d'], S.T_RES - b['t'] + 0.2)])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.4, 'whoosh'], [T_FAIL + 0.85, 'pop'], [T_FAIL + 0.9, 'splash'], [T_FAIL + 1.2, 'thump', 0.9]]
S.AMB = {'drone': 46, 'wind': 0.03, 'rumble': 0.015}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar


_sr = random.Random(9)
STARS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 10, 820), _sr.uniform(1.2, 2.6)) for _ in range(50)]
def draw_bg(c, t, P):   # savanna river at night: starry sky, moon, acacia silhouettes, dark river, muddy bank
    c.set_source_rgb(*rgb('#141a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.9, 1, 0.35)
    for x, y, r in STARS: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e2dcc2')); c.arc(380, 560, 40, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1c2234'))   # far hills
    c.move_to(0, 1000); c.curve_to(200, 900, 380, 940, 520, 960); c.curve_to(700, 900, 900, 920, W, 960); c.line_to(W, 1100); c.line_to(0, 1100); c.close_path(); c.fill()
    for (x, s) in ((180, 1.0), (560, 0.7)):   # acacia trees
        c.set_source_rgb(*rgb('#161c2a')); c.set_line_width(14 * s); c.move_to(x, 1060); c.line_to(x + 10 * s, 960 - 40 * s); c.stroke()
        c.save(); c.translate(x + 10 * s, 930 - 40 * s); c.scale(130 * s, 34 * s); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#16283a')); c.rectangle(0, 1060, W, 420); c.fill()   # river
    c.set_source_rgba(0.85, 0.85, 0.75, 0.15)
    for k in range(5): c.rectangle(340 + 10 * math.sin(t * 2 + k), 1080 + k * 26, 90 - k * 10, 5); c.fill()
    c.set_source_rgba(0.7, 0.8, 0.9, 0.1); c.set_line_width(4)
    for k in range(5):
        y = 1100 + k * 70; off = (t * 25 + k * 70) % 200
        for x in range(-200, W, 200): c.move_to(x + off, y); c.curve_to(x + off + 40, y - 7, x + off + 90, y - 7, x + off + 130, y); c.stroke()
    TER.fill(c, TER.h, '#4e4232', '#2a2420', '#665640')   # muddy bank
    c.set_source_rgba(0, 0, 0, 0.18)
    for k in range(10): c.save(); c.translate(80 + k * 100, GROUND + 70 + (k * 67) % 220); c.scale(26, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#3a5a3a')); c.set_line_width(5)   # reed tufts
    for k in range(6):
        x = 120 + k * 150
        for j in range(3): c.move_to(x + j * 8, GROUND + 6); c.line_to(x - 10 + j * 14 + 4 * math.sin(t + k), GROUND - 34 - j * 6); c.stroke()

def draw_mast(c, t):   # left wall: thick baobab trunk
    bw = XMIN - R
    c.set_source_rgb(*rgb('#4a3e38')); c.move_to(-10, GROUND + 40); c.line_to(-10, 760); c.curve_to(40, 740, bw - 30, 760, bw - 10, 820); c.curve_to(bw + 10, 1100, bw - 6, 1400, bw, GROUND + 40); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a302c')); c.set_line_width(6)
    for k in range(4): x = 20 + k * 38; c.move_to(x, 800); c.curve_to(x + 10, 1100, x - 10, 1300, x + 4, GROUND); c.stroke()
    c.set_source_rgb(*rgb('#3a302c')); c.set_line_width(16)   # bare branches
    c.move_to(60, 780); c.line_to(20, 660); c.stroke(); c.move_to(120, 790); c.line_to(170, 680); c.stroke()

def draw_hole(c, t, P):   # giant hippo half in the river on the right, yawning jaws at BH
    x, y = BH; op = 0.25 + 0.75 * P
    body, dark, pink = rgb('#6a5c6e'), rgb('#4e4252'), rgb('#c47a86')
    c.save()
    # head + body silhouette coming from the right
    c.set_source_rgb(*body)
    c.move_to(W + 60, y - 330); c.curve_to(980, y - 360, 900, y - 300, x + 60, y - 120 - 150 * op)   # brow -> upper jaw
    c.line_to(x - 30, y - 150 * op - 30); c.curve_to(x - 60, y - 140 * op - 10, x - 50, y - 40 * op, x + 40, y - 20 * op)
    c.line_to(x + 40, y + 20 * op); c.curve_to(x - 50, y + 40 * op + 20, x - 60, y + 110 * op + 50, x - 20, y + 120 * op + 80)
    c.curve_to(860, y + 320, 960, y + 380, W + 60, y + 400); c.close_path(); c.fill()
    # mouth cavity (pink)
    c.set_source_rgb(*pink); c.move_to(x - 20, y - 140 * op - 20); c.curve_to(x + 120, y - 120 * op, x + 220, y - 40 * op, W + 40, y - 20)
    c.line_to(W + 40, y + 40); c.curve_to(x + 220, y + 60 * op + 40, x + 120, y + 100 * op + 60, x - 10, y + 110 * op + 60); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8a4a58')); c.save(); c.translate(x + 200, y + 20); c.scale(140, 30 + 50 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # throat
    c.set_source_rgb(*rgb('#e8e2d0'))   # tusks
    c.move_to(x + 10, y + 100 * op + 50); c.line_to(x + 30, y + 20 * op - 10); c.line_to(x + 52, y + 100 * op + 46); c.close_path(); c.fill()
    c.move_to(x + 130, y + 90 * op + 50); c.line_to(x + 146, y + 30 * op + 10); c.line_to(x + 164, y + 90 * op + 46); c.close_path(); c.fill()
    c.move_to(x + 20, y - 130 * op - 10); c.line_to(x + 36, y - 60 * op); c.line_to(x + 54, y - 128 * op - 8); c.close_path(); c.fill()
    # nostrils on the snout top, eye + small ear up on the head
    c.set_source_rgb(*dark)
    c.arc(x + 10, y - 150 * op - 34, 9, 0, 2 * math.pi); c.fill(); c.arc(x + 46, y - 150 * op - 42, 9, 0, 2 * math.pi); c.fill()
    ex, ey = 930, y - 300
    c.set_source_rgb(*body); c.arc(ex, ey + 10, 40, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e0dccc')); c.arc(ex, ey, 18, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.08); c.arc(ex - 5, ey + 3, 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.save(); c.translate(1010, y - 350); c.rotate(-0.4); c.scale(18, 28); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # river water line across its body
    c.set_source_rgba(0.09, 0.16, 0.23, 0.9); c.rectangle(x + 60, y + 260, W - x, 200); c.fill()
    c.restore()
    if P > 0.05:   # air streaks + leaves rushing into the mouth
        c.set_line_width(5)
        for i in range(12):
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.72 + (i * 0.37) % 1.1
            d0 = 520 * (1 - k) + 110
            sx, sy = x + math.cos(ang) * d0, y + math.sin(ang) * d0
            ex2, ey2 = x + math.cos(ang) * (d0 - 70), y + math.sin(ang) * (d0 - 70)
            c.set_source_rgba(0.8, 0.85, 0.9, 0.35 * P * k); c.move_to(sx, sy); c.line_to(ex2, ey2); c.stroke()
            if i % 3 == 0: c.set_source_rgba(0.45, 0.6, 0.35, 0.6 * P * k); c.arc(sx, sy - 20, 7, 0, 2 * math.pi); c.fill()

def draw_rock(c, t):   # right wall: pile of river rocks at the water's edge
    x0 = ROCK_X
    c.set_source_rgb(*rgb('#363a40'))
    for (bx, by, br) in ((x0 + 70, GROUND - 40, 90), (x0 + 150, GROUND - 160, 80), (x0 + 60, GROUND - 230, 60)): c.arc(bx, by, br, 0, 2 * math.pi); c.fill()
    c.rectangle(x0, GROUND - 200, W - x0 + 10, 260); c.fill()
    c.set_source_rgb(*rgb('#42464c'))
    for (bx, by, br) in ((x0 + 50, GROUND - 90, 24), (x0 + 140, GROUND - 190, 20)): c.arc(bx, by, br, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2e4a34'))
    for k in range(3): c.arc(x0 + 30 + k * 60, GROUND - 250 + k * 30, 14, math.pi, 2 * math.pi); c.fill()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); P = SUCK[fi] if t < S.T_RES + 0.01 else 0.0
    shake = (rng.uniform(-2, 2) * P, rng.uniform(-2, 2) * P)
    c.save(); c.translate(*shake)
    draw_bg(c, t, P)
    draw_hole(c, t, P)
    sucked = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or (t >= END.T_GRAB):
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    elif sucked:
        u = t - T_FAIL
        if u < 0.85:   # spiral in toward the hole
            k = ease(u / 0.85); a = u * 11; rr = 260 * (1 - k) + 140 * k
            cx, cy = lerp(FX, BH[0], k), lerp(FY, BH[1], k)
            gx = cx + math.cos(a) * rr * k * 0.9; gy = cy + math.sin(a) * rr * k * 0.3
        else:          # spat back out on an arc, lands on the ground
            k = clamp((u - 0.85) / 0.35, 0, 1)
            sx, sy = BH[0] - 150, BH[1] + 60
            gx = lerp(sx, SPIT[0], k); gy = lerp(sy, SPIT[1], k) - 260 * 4 * k * (1 - k)
            if u > 1.2: gy = SPIT[1] - 30 * abs(math.sin((u - 1.2) * 8)) * max(0, 1 - (u - 1.2) * 2)
    else:
        gx, gy = GX[fi], GYS[fi]
    if not sucked or t - T_FAIL > 1.1 or END.carried(t):
        if not END.carried(t):
            h = max(0, TER.y(gx) - R - gy); kk = 1 / (1 + h / 220)
            c.set_source_rgba(0, 0, 0, 0.3 * kk); c.save(); c.translate(gx, TER.y(gx) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    draw_mast(c, t); draw_rock(c, t)
    p = GRIP[fi] / 100
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if sucked or P > 0.3 or p < 0.3 else 'worried')
    sc = R
    if sucked and t - T_FAIL < 1.0: sc = R * (1 - 0.35 * math.sin(math.pi * clamp((t - T_FAIL) / 1.0, 0, 1)))
    draw_blob(c, t, gx, gy, mood, 0, R=sc, dizzy=sucked and t > T_FAIL + 1.0)
    if P > 0.25 and f % 3 == 0 and t < S.T_RES: PS.spawn(rng.uniform(300, 700), GROUND - 10, 1, (0.6, 0.55, 0.45), 160, 0.7, grav=-500, r=4)
    if T_FAIL and abs(t - T_FAIL - 1.2) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 16, (0.45, 0.38, 0.28), 400, 0.5, grav=900, r=7)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
