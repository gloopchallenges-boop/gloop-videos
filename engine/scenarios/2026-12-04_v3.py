"""2026-12-04 v3 — GRIP / TUG – GRIP %: the BATHTUB DRAIN (based on 2026-11-29 v2 hippo). Gloop is a passive rigid ball
bouncing on the floor of a giant bathtub (cutaway) in a bathroom at night, between the faucet end (left) and the right
tub end. Someone pulled the plug: the big overflow drain on the right tub wall gurgles in seeded-random suction surges that
drag him toward it (sideways + mild lift) and drain his GRIP, faster the closer he is. GRIP 0% = slurped into the drain and
burped back out, soaked & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the bathtub drain'
SEED = int(os.environ.get('SEED', 23))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE BATHTUB DRAIN?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'GURGLE!'; S.FAIL_SIZE = 140
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 230, 800; ROCK_X = XMAX + R
DRAIN, REGEN, PULL, LIFT = float(os.environ.get('DRAIN', 55)), 5.0, 900.0, float(os.environ.get('LIFT', 420))
BH = (850, 1120)

BURSTS = []; t = -0.2
while t < S.T_END + 1:
    s = rng.uniform(0.45, 1.0); d = rng.uniform(0.7, 1.6)
    BURSTS.append({'t': t, 'd': d, 's': s}); t += d + rng.uniform(0.8, 2.0)
def burst(t):
    for b in BURSTS:
        if b['t'] <= t < b['t'] + b['d']:
            k = min(1, (t - b['t']) / 0.2, (b['t'] + b['d'] - t) / 0.2); return b['s'] * k
    return 0.0

TER = Terrain(GROUND, seed=SEED, bumps=0, amp=0, soft=False)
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
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.4, 'splash'], [T_FAIL + 0.85, 'pop'], [T_FAIL + 0.9, 'splash'], [T_FAIL + 1.2, 'thump', 0.9]]
S.AMB = {'drone': 46, 'rumble': 0.02}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar


_sr = random.Random(9)
RIM = 1000
def draw_bg(c, t, P):   # bathroom at night: dark teal tiles, small window with the moon, towel rack, cutaway tub
    c.set_source_rgb(*rgb('#16222a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#1c2c34'))
    for yy in range(HEAD + 10, RIM, 96):
        for xx in range(-40 + (48 if (yy // 96) % 2 else 0), W, 96): rrect(c, xx + 4, yy + 4, 88, 88, 8); c.fill()
    c.set_source_rgb(*rgb('#0e161c')); rrect(c, 380, 480, 260, 300, 12); c.fill()   # window
    c.set_source_rgb(*rgb('#1a2640')); c.rectangle(396, 496, 228, 268); c.fill()
    c.set_source_rgb(*rgb('#dcd8c6')); c.arc(560, 570, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#0e161c')); c.rectangle(506, 496, 8, 268); c.fill(); c.rectangle(396, 626, 228, 8); c.fill()
    c.set_source_rgb(*rgb('#6a7480')); c.rectangle(720, 600, 200, 10); c.fill()   # towel rack + towel
    c.set_source_rgb(*rgb('#4a6a8a')); rrect(c, 750, 604, 130, 200, 10); c.fill()
    c.set_source_rgb(*rgb('#3a5a7a')); c.rectangle(750, 760, 130, 14); c.fill()
    c.set_source_rgb(*rgb('#9aa2b0')); rrect(c, 10, RIM - 20, W - 20, 40, 18); c.fill()   # tub rim
    c.set_source_rgb(*rgb('#2e3a46')); c.rectangle(40, RIM + 20, W - 80, GROUND - RIM - 20); c.fill()   # inside back wall of the tub
    c.set_source_rgba(1, 1, 1, 0.05)
    for k in range(4): c.rectangle(40, RIM + 40 + k * 140, W - 80, 50); c.fill()
    TER.fill(c, TER.h, '#7a8494', '#3a4250', '#8a94a4')   # tub floor (porcelain)
    c.set_source_rgb(*rgb('#5a6474')); c.rectangle(0, GROUND + 60, W, H - GROUND); c.fill()   # tub outer front
    c.set_source_rgb(*rgb('#4a5262'))
    for x in (120, W - 120): c.save(); c.translate(x, H - 30); c.scale(60, 40); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # clawfeet
    # shallow draining bath water on the floor
    lvl = 26 + 4 * math.sin(t * 2)
    c.set_source_rgba(0.35, 0.55, 0.72, 0.45); c.move_to(0, GROUND - lvl)
    for x in range(0, W + 20, 20): c.line_to(x, GROUND - lvl + 4 * math.sin(x * 0.04 + t * (3 + 6 * P)))
    c.line_to(W, GROUND + 12); c.line_to(0, GROUND + 12); c.close_path(); c.fill()
    c.set_source_rgba(0.85, 0.9, 1.0, 0.22)   # soap bubbles
    for k in range(9):
        bx = (130 + k * 97 + 20 * math.sin(t + k)) ; c.arc(bx, GROUND - lvl - 6, 7 + (k % 3) * 4, 0, 2 * math.pi); c.fill()

def draw_mast(c, t):   # left wall: the tub's faucet end with a chrome tap
    bw = XMIN - R
    c.set_source_rgb(*rgb('#9aa2b0')); c.rectangle(0, RIM - 10, bw, GROUND + 60 - RIM + 10); c.fill()
    c.set_source_rgb(*rgb('#7a8494')); c.rectangle(bw - 18, RIM + 10, 18, GROUND + 50 - RIM); c.fill()
    c.set_source_rgb(*rgb('#b8c0cc')); rrect(c, 50, RIM - 120, 40, 110, 12); c.fill()   # tap
    c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(70, RIM - 110); c.curve_to(70, RIM - 200, 200, RIM - 200, 200, RIM - 120); c.stroke()
    c.set_source_rgb(*rgb('#8a92a0')); rrect(c, 30, RIM - 150, 80, 22, 8); c.fill()
    q = (t * 1.2) % 1; c.set_source_rgba(0.6, 0.75, 0.9, 0.8); c.arc(200, RIM - 100 + q * 560, 7, 0, 2 * math.pi); c.fill()   # drip

def draw_hole(c, t, P):   # the big round overflow drain on the right tub wall
    x, y = BH
    c.set_source_rgb(*rgb('#9aa2b0')); c.rectangle(ROCK_X, RIM - 10, W - ROCK_X, GROUND + 60 - RIM + 10); c.fill()   # right tub end
    c.set_source_rgb(*rgb('#7a8494')); c.rectangle(ROCK_X, RIM + 10, 18, GROUND + 50 - RIM); c.fill()
    c.set_source_rgb(*rgb('#c4ccd8')); c.arc(x + 40, y, 120, 0, 2 * math.pi); c.fill()   # chrome plate
    c.set_source_rgb(*rgb('#8a94a4')); c.set_line_width(6); c.arc(x + 40, y, 120, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*rgb('#0a0e14')); c.arc(x + 40, y, 84, 0, 2 * math.pi); c.fill()   # dark hole
    c.save(); c.translate(x + 40, y); c.rotate(sum_spin(t) * 0.25)
    c.set_source_rgb(*rgb('#b0b8c4')); c.set_line_width(10)
    for k in range(6):   # cross bars
        a = k * math.pi / 3; c.move_to(0, 0); c.line_to(84 * math.cos(a), 84 * math.sin(a)); c.stroke()
    c.arc(0, 0, 22, 0, 2 * math.pi); c.fill()
    c.restore()
    if P > 0.05:   # swirl + water streaks rushing into the drain
        c.set_line_width(5)
        for j in range(3):
            c.set_source_rgba(0.6, 0.75, 0.9, 0.35 * P); c.arc(x + 40, y, 140 + j * 40, -sum_spin(t) + j, -sum_spin(t) + j + 2.4); c.stroke()
        for i in range(12):
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.72 + (i * 0.37) % 1.1
            d0 = 520 * (1 - k) + 110
            sx, sy = x + math.cos(ang) * d0, y + math.sin(ang) * d0
            ex2, ey2 = x + math.cos(ang) * (d0 - 70), y + math.sin(ang) * (d0 - 70)
            c.set_source_rgba(0.7, 0.82, 0.95, 0.4 * P * k); c.move_to(sx, sy); c.line_to(ex2, ey2); c.stroke()
            if i % 3 == 0: c.set_source_rgba(0.85, 0.9, 1.0, 0.5 * P * k); c.arc(sx, sy - 20, 8, 0, 2 * math.pi); c.fill()

def draw_rock(c, t):
    pass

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
    if P > 0.25 and f % 3 == 0 and t < S.T_RES: PS.spawn(rng.uniform(300, 700), GROUND - 10, 1, (0.7, 0.82, 0.95), 160, 0.7, grav=-500, r=4)
    if T_FAIL and abs(t - T_FAIL - 1.2) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 16, (0.7, 0.82, 0.95), 400, 0.5, grav=900, r=7)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
