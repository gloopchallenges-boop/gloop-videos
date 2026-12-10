"""2026-12-10 v1 — GRIP / TUG – GRIP %: the GIANT SNOW BLOWER (based on 2026-11-29 v2 hippo). Gloop is a passive rigid ball
bouncing on soft snow (every landing dents it) in a suburban driveway at night between a clipped hedge (left) and the guard
bars of a giant red snow blower (right). Its engine revs in seeded-random surges that drag him toward the intake (sideways +
mild lift) and drain his GRIP, faster the closer he is. GRIP 0% = slurped in and shot out of the chute, snowy & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant snow blower'
SEED = int(os.environ.get('SEED', 22))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE SNOW BLOWER?'; S.HOOK2_SIZE = 90; S.FAIL_WORD = 'SLURP!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 230, 800; ROCK_X = XMAX + R
DRAIN, REGEN, PULL, LIFT = float(os.environ.get('DRAIN', 55)), 5.0, 900.0, 300.0
BH = (900, 1440); CHUTE = (800, 930)

BURSTS = []; t = -0.2
while t < S.T_END + 1:
    s = rng.uniform(0.45, 1.0); d = rng.uniform(0.7, 1.6)
    BURSTS.append({'t': t, 'd': d, 's': s}); t += d + rng.uniform(0.8, 2.0)
def burst(t):
    for b in BURSTS:
        if b['t'] <= t < b['t'] + b['d']:
            k = min(1, (t - b['t']) / 0.2, (b['t'] + b['d'] - t) / 0.2); return b['s'] * k
    return 0.0

TER = Terrain(GROUND, seed=SEED, bumps=5, amp=14, soft=True)
N0 = int(40 * FPS); GX, GYS, GRIP, SUCK, HS = [], [], [], [], []
ball = Ball(rng.uniform(300, 560), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 290), dent=0.004)
grip = 100.0; T_FAIL = None; FX = FY = 0
for f in range(N0):
    t = f / FPS; P = burst(t) if T_FAIL is None else 0.0
    prox = clamp(1 - (800 - ball.x) / 760, 0, 1)
    if T_FAIL is None:
        ball.vx += P * PULL * (0.3 + 0.7 * prox) / FPS
        ball.vy -= P * LIFT * (0.3 + 0.7 * prox) / FPS   # steady field toward the hole (never a kick)
    ball.step(t)
    if T_FAIL is None and S.T_START <= t < S.T_END:
        grip = clamp(grip - (DRAIN * P * (0.25 + prox ** 1.5)) / FPS + (REGEN / FPS if P == 0 else 0), 0, 100)
        if grip <= 0: T_FAIL = t; FX, FY = ball.x, ball.y; ball.dent = 0
    GX.append(ball.x); GYS.append(ball.y); GRIP.append(grip); SUCK.append(P); HS.append(TER.snapshot())
SPIN = [0.0]
for f in range(1, N0): SPIN.append(SPIN[-1] + 22 * SUCK[f] / FPS)
def sum_spin(t): return SPIN[min(int(t * FPS), N0 - 1)]
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
SPIT = (520, TER.y(520) - R)
S.GRAB = SPIT if T_FAIL else (540, GROUND - R)
END = S.END = Ending(S)
if not T_FAIL: gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
def gy_at(x, f): return HS[min(f, N0 - 1)][int(clamp(x, 0, W - 1))]
S.events = [[0.05, 'whoosh']]
for b in BURSTS:
    if b['t'] < S.T_RES: S.events.append([max(0, b['t']), 'whoosh']); S.events.append([max(0, b['t']) + 0.3, 'rumble', min(b['d'], S.T_RES - b['t'] + 0.2)])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.4, 'whoosh'], [T_FAIL + 0.85, 'pop'], [T_FAIL + 0.9, 'whoosh'], [T_FAIL + 1.45, 'thump', 0.9]]
S.AMB = {'drone': 46, 'wind': 0.03, 'rumble': 0.03}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar


_sr = random.Random(9)
STARS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 10, 820), _sr.uniform(1.2, 2.6)) for _ in range(50)]
FLAKES = [(_sr.uniform(0, W), _sr.uniform(0, 1400), _sr.uniform(2.5, 5), _sr.uniform(70, 130), _sr.uniform(0, 6)) for _ in range(60)]
PLUME = [(_sr.random(), _sr.uniform(-1, 1), _sr.uniform(4, 12)) for _ in range(90)]
def house(c, x, y, w, h, col, lit):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgb(*rgb('#8d99b4')); c.move_to(x - 30, y + 8); c.line_to(x + w / 2, y - 130); c.line_to(x + w + 30, y + 8); c.close_path(); c.fill()   # snowy roof
    c.set_source_rgb(*rgb(col)); c.move_to(x + 24, y + 8); c.line_to(x + w / 2, y - 92); c.line_to(x + w - 24, y + 8); c.close_path(); c.fill()
    for i, (wx, wy) in enumerate(((0.16, 50), (0.6, 50), (0.16, 190), (0.6, 190))):
        c.set_source_rgb(*rgb('#b59a62' if i in lit else '#1a2136')); c.rectangle(x + w * wx, y + wy, w * 0.24, 80); c.fill()
        c.set_source_rgb(*rgb('#3a4360')); c.rectangle(x + w * wx + w * 0.12 - 3, y + wy, 6, 80); c.fill()
        c.set_source_rgb(*rgb('#8d99b4')); rrect(c, x + w * wx - 8, y + wy + 78, w * 0.24 + 16, 12, 6); c.fill()
def draw_bg(c, t, P):   # suburban driveway on a snowy night: sky, moon, houses, picket fence, falling snow
    c.set_source_rgb(*rgb('#151b30')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.9, 1, 0.35)
    for x, y, r in STARS: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#dcdccf')); c.arc(560, 520, 42, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1b2339'))   # far pines
    for k in range(9):
        x = 40 + k * 130; hh = 150 + (k * 53) % 90
        c.move_to(x - 70, 1150); c.line_to(x, 1010 - hh); c.line_to(x + 70, 1150); c.close_path(); c.fill()
    house(c, 190, 950, 300, 480, '#2c3450', (1, 2)); house(c, 590, 1000, 280, 430, '#343049', (0,))
    c.set_source_rgb(*rgb('#59647f')); c.rectangle(0, 1400, W, 400); c.fill()   # yard snow behind
    c.set_source_rgb(*rgb('#7d88a3'))
    for x in range(150, W, 52): c.move_to(x, 1460); c.line_to(x, 1342); c.line_to(x + 14, 1322); c.line_to(x + 28, 1342); c.line_to(x + 28, 1460); c.close_path(); c.fill()   # picket fence
    c.rectangle(140, 1372, W, 14); c.fill(); c.rectangle(140, 1424, W, 14); c.fill()
    fi = min(int(t * FPS + 0.5), N0 - 1)
    c.set_source_rgb(*rgb('#59647f')); c.rectangle(0, GROUND - 30, W, 90); c.fill()   # darker snow behind the dents
    TER.fill(c, HS[fi], '#aab6cf', '#6b7794', '#c6d0e4')
    c.set_source_rgba(0.35, 0.4, 0.55, 0.25)
    for k in range(10): c.save(); c.translate(80 + k * 100, GROUND + 90 + (k * 67) % 200); c.scale(34, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(0.88, 0.92, 1, 0.55)
    for (x, y, r, v, ph) in FLAKES:
        yy = HEAD + (y + v * t) % (GROUND - HEAD - 20); xx = (x + 16 * math.sin(t + ph)) % W
        c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()

def draw_mast(c, t):   # left wall: tall clipped hedge with a snow cap
    bw = XMIN - R; top = 1060
    c.set_source_rgb(*rgb('#23402f')); rrect(c, -60, top, bw + 60, GROUND + 24 - top, 34); c.fill()
    c.set_source_rgb(*rgb('#2d503b'))
    for k in range(26): c.save(); c.translate(14 + (k * 59) % (bw - 30), top + 70 + (k * 97) % 450); c.scale(15, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#b4c0d8')); rrect(c, -60, top - 26, bw + 64, 60, 30); c.fill()
    for (x, r) in ((30, 26), (84, 34), (140, 24)): c.arc(x, top + 26, r, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(bw / 2 - 20, GROUND + 22); c.scale(bw / 2 + 26, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def draw_hole(c, t, P):   # the giant snow blower on the right: intake housing with a spiral auger, engine, chute on top
    x0 = ROCK_X; top = GROUND - 340; j = 2.5 * math.sin(t * 60) * (0.3 + P)
    red, dred, steel, dark = rgb('#a8323a'), rgb('#7c242e'), rgb('#8a93a6'), rgb('#141722')
    c.save(); c.translate(0, j)
    c.set_source_rgb(*rgb('#3a4054')); rrect(c, 960, top - 190, 200, 240, 24); c.fill()   # engine block
    c.set_source_rgb(*rgb('#2a2f40'))
    for k in range(5): rrect(c, 984, top - 160 + k * 34, 120, 14, 7); c.fill()
    c.set_source_rgb(*dred); c.move_to(905, top + 10); c.line_to(915, 1010); c.line_to(985, 1010); c.line_to(1000, top + 10); c.close_path(); c.fill()   # chute pipe
    c.set_source_rgb(*red); c.move_to(905, 1030); c.curve_to(905, 950, 870, 900, 800, 890); c.line_to(786, 966); c.curve_to(840, 972, 846, 1000, 850, 1030)   # curved spout
    c.line_to(995, 1030); c.curve_to(995, 900, 920, 840, 812, 836); c.line_to(800, 890); c.close_path(); c.fill()
    c.set_source_rgb(*dark); c.save(); c.translate(800, 902); c.rotate(0.17); c.scale(16, 66); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # spout opening
    c.set_source_rgb(*red); rrect(c, x0 - 4, top, W - x0 + 60, GROUND - top + 16, 26); c.fill()   # housing
    c.set_source_rgb(*dark); rrect(c, x0 + 16, top + 44, W - x0 + 30, GROUND - top - 66, 18); c.fill()   # intake
    c.save(); rrect(c, x0 + 16, top + 44, W - x0 + 30, GROUND - top - 66, 18); c.clip()
    off = (sum_spin(t) * 14 + t * 60) % 92   # spiral auger ribbons scrolling
    c.set_source_rgb(*rgb('#5b6478')); c.rectangle(x0, GROUND - 190, 260, 26); c.fill()
    c.set_source_rgb(*steel); c.set_line_width(20)
    for k in range(-2, 5): xx = x0 + k * 92 + off; c.move_to(xx - 34, top + 66); c.curve_to(xx + 30, top + 130, xx + 30, GROUND - 100, xx - 34, GROUND - 40); c.stroke()
    c.restore()
    c.set_source_rgb(*rgb('#c9a03c'))   # front guard bars = the right wall
    for k in range(4): rrect(c, x0 - 4, top + 78 + k * 58, W - x0 + 20, 10, 5); c.fill()
    c.set_source_rgb(*steel); rrect(c, x0 - 4, GROUND - 18, W - x0 + 60, 24, 8); c.fill()
    c.set_source_rgb(*rgb('#b4c0d8')); rrect(c, x0 + 60, top - 14, 60, 24, 12); c.fill()
    c.restore()
    if P > 0.05:
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(5)
        for i in range(12):   # air streaks + snow rushing into the intake
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.93 + (i * 0.37) % 0.75
            d0 = 560 * (1 - k) + 70; tx, ty = x0, GROUND - 160
            sx, sy = tx + math.cos(ang) * d0, ty + math.sin(ang) * d0
            c.set_source_rgba(0.85, 0.9, 1, 0.4 * P * k); c.move_to(sx, sy); c.line_to(tx + math.cos(ang) * (d0 - 70), ty + math.sin(ang) * (d0 - 70)); c.stroke()
            if i % 2 == 0: c.set_source_rgba(0.92, 0.95, 1, 0.8 * P * k); c.arc(sx, sy - 20, 7, 0, 2 * math.pi); c.fill()
    Q = max(P, 0.18) if t < S.T_RES else 0.0   # snow plume out of the spout, up and away behind the hedge
    for i in range(90 if Q else 0):
        u = (t * 1.1 + PLUME[i][0]) % 1; a_, r_ = PLUME[i][1:]; px = 790 - 900 * u * (0.6 + 0.4 * Q); py = 900 - 840 * Q * u * (1 - u) + 150 * u * u + a_ * (18 + 110 * u)
        c.set_source_rgba(0.84, 0.89, 0.98, (0.2 + 0.6 * Q) * (1 - u)); c.arc(px, py, r_ * (0.7 + 0.8 * u), 0, 2 * math.pi); c.fill()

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
        if u < 0.5:   # dragged to the bars, then slurped in
            k = ease(u / 0.5); gx = lerp(FX, 960, k); gy = lerp(FY, GROUND - 170, k) + 14 * math.sin(u * 40) * k
        elif u < 0.85: gx, gy = -900, 900   # inside the machine
        else:          # shot out of the spout on an arc, lands in the snow
            k = clamp((u - 0.85) / 0.6, 0, 1)
            gx = lerp(CHUTE[0], SPIT[0], k); gy = lerp(CHUTE[1] - 30, SPIT[1], k * k) - 60 * 4 * k * (1 - k)
            if u > 1.45: gy = SPIT[1] - 30 * abs(math.sin((u - 1.45) * 8)) * max(0, 1 - (u - 1.45) * 2)
    else:
        gx, gy = GX[fi], GYS[fi]
    if not sucked or t - T_FAIL > 1.3 or END.carried(t):
        if not END.carried(t):
            h = max(0, gy_at(gx, fi) - R - gy); kk = 1 / (1 + h / 220)
            c.set_source_rgba(0, 0, 0, 0.3 * kk); c.save(); c.translate(gx, gy_at(gx, fi) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    draw_mast(c, t); draw_rock(c, t)
    p = GRIP[fi] / 100
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if sucked or P > 0.3 or p < 0.3 else 'worried')
    sc = R
    if sucked and t - T_FAIL < 0.5: sc = R * (1 - 0.75 * ease((t - T_FAIL) / 0.5))
    draw_blob(c, t, gx, gy, mood, 0, R=sc, dizzy=sucked and t > T_FAIL + 1.0)
    if sucked and t > T_FAIL + 0.85:   # snow stuck on him
        c.set_source_rgb(*rgb('#e6edf8'))
        for (dx, dy, r_) in ((-30, -46, 17), (-6, -54, 21), (22, -48, 17), (46, 14, 10), (-48, 20, 9), (-20, 50, 11)): c.arc(gx + dx, gy + dy, r_, 0, 2 * math.pi); c.fill()
    if P > 0.25 and f % 3 == 0 and t < S.T_RES: PS.spawn(rng.uniform(300, 700), GROUND - 10, 1, (0.85, 0.9, 1.0), 160, 0.7, grav=-500, r=4)
    if T_FAIL and abs(t - T_FAIL - 1.45) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 16, (0.85, 0.9, 1.0), 400, 0.5, grav=900, r=7)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and t < END.T_GRAB and not sucked: PS.spawn(xl, gy_at(xl, fi), 7, (0.85, 0.9, 1.0), 230, 0.4, grav=900, r=6)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
