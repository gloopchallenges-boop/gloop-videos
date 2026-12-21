"""2026-12-21 v1 [STYLE] — GRIP / TUG – GRIP %: the GIANT STRAW (reskin of 2026-12-15 v3 elephant). Sunny pastel milkshake cafe terrace. Gloop is a passive rigid ball
bouncing on soft straw (every landing dents it) inside a zoo elephant house at night, between a brick pillar (left) and the giant
elephant's front leg (right). The elephant inhales through its trunk in seeded-random surges that drag him toward the trunk tip
(sideways + mild lift) and drain his GRIP, faster the closer he is. GRIP 0% = slurped up and sneezed back out, soggy & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant straw'
SEED = int(os.environ.get('SEED', 27))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT STRAW?'; S.HOOK2_SIZE = 82; S.FAIL_WORD = 'SLURP!'; S.FAIL_SIZE = 150
S.CARD = ['The straw *SLURPS* in bursts', 'Will Gloop *HOLD ON*?']; S.STREAK = int(os.environ.get('STREAK', 2)); S.CTA = True
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 230, 800; ROCK_X = XMAX + R
DRAIN, REGEN, PULL, LIFT = float(os.environ.get('DRAIN', 55)), 5.0, 900.0, 300.0
TIP = (872, GROUND - 150); CHUTE = TIP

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
S.AMB = {'drone': 52, 'wind': 0.012, 'rumble': 0.015}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar


_sr = random.Random(9)
SPRK = [(_sr.uniform(0, W), _sr.uniform(GROUND + 30, H - 10), _sr.uniform(0, math.pi), _sr.choice(['#ff6fa8', '#5cc8f0', '#ffe066', '#8be08a', '#b48cf0'])) for _ in range(60)]
CLOUDS = [(_sr.uniform(-100, W), _sr.uniform(HEAD + 60, 640), _sr.uniform(0.7, 1.2), _sr.uniform(6, 14)) for _ in range(5)]
def cloud(c, x, y, k):
    c.set_source_rgb(*rgb('#ffffff'))
    for (dx, dy, r) in ((0, 0, 50), (55, -20, 60), (115, 0, 48), (55, 18, 50)): c.arc(x + dx * k, y + dy * k, r * k, 0, 2 * math.pi); c.fill()
def draw_bg(c, t, P):   # sunny pastel milkshake cafe terrace: blue sky, pastel shop fronts, striped awning, tiled floor
    c.set_source_rgb(*rgb('#8fd3f4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, k, v) in CLOUDS: cloud(c, (x + v * t) % (W + 300) - 150, y, k)
    # pastel shop fronts behind
    for (x0, w0, top, col, roof) in ((-20, 300, 700, '#f7c6d9', '#e48fb0'), (280, 260, 640, '#c9ecd6', '#7cc8a0'), (540, 320, 720, '#fbe7a8', '#e6c24c')):
        c.set_source_rgb(*rgb(col)); c.rectangle(x0, top, w0, GROUND - top); c.fill()
        c.set_source_rgb(*rgb(roof)); c.rectangle(x0 - 10, top - 26, w0 + 20, 30); c.fill()
        c.set_source_rgb(*rgb('#6fb6e0'))
        for wx in range(int(x0) + 40, int(x0 + w0) - 80, 110):
            rrect(c, wx, top + 60, 76, 110, 10); c.fill()
        c.set_source_rgb(1, 1, 1); c.set_line_width(5)
        for wx in range(int(x0) + 40, int(x0 + w0) - 80, 110):
            c.move_to(wx + 38, top + 60); c.line_to(wx + 38, top + 170); c.stroke()
    # striped awning across the cafe front
    ay = 1080
    for i, x in enumerate(range(-40, W + 40, 90)):
        c.set_source_rgb(*rgb('#ff8fb8' if i % 2 == 0 else '#ffffff'))
        c.move_to(x, ay); c.line_to(x + 90, ay); c.line_to(x + 90, ay + 70); c.arc(x + 45, ay + 70, 45, 0, math.pi); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d9668f')); c.rectangle(-10, ay - 14, W + 20, 16); c.fill()
    # cafe wall + menu board
    c.set_source_rgb(*rgb('#fff3e6')); c.rectangle(0, ay + 115, W, GROUND - ay - 115); c.fill()
    c.set_source_rgb(*rgb('#3d6b8f')); rrect(c, 330, 1240, 240, 180, 14); c.fill()
    c.set_source_rgb(1, 1, 1)
    for k in range(4): rrect(c, 360, 1272 + k * 36, 120 + (k * 37) % 60, 12, 6); c.fill()
    c.set_source_rgb(*rgb('#ff8fb8')); c.arc(530, 1290, 18, 0, 2 * math.pi); c.fill()
    fi = min(int(t * FPS + 0.5), N0 - 1)
    c.set_source_rgb(*rgb('#9fc7c0')); c.rectangle(0, GROUND - 30, W, 90); c.fill()   # darker tiles behind the dents
    TER.fill(c, HS[fi], '#d4f0ea', '#a8d4cc', '#eafaf6')
    c.set_source_rgba(0.55, 0.78, 0.74, 0.5); c.set_line_width(3)
    for x in range(0, W, 90): c.move_to(x, GROUND + 40); c.line_to(x - 40, H); c.stroke()
    for (x, y, a_, col) in SPRK:
        c.set_source_rgb(*rgb(col)); c.save(); c.translate(x, y); c.rotate(a_); rrect(c, -10, -3, 20, 7, 3.5); c.fill(); c.restore()

def draw_mast(c, t):   # left wall: a tall stack of giant pastel macarons
    bw = XMIN - R; top = 900
    cols = ['#f7a8c8', '#b6e3c6', '#c9b8f0', '#fbe08a', '#a8d8f0', '#f7a8c8', '#b6e3c6']
    hgt = (GROUND - top) / len(cols)
    for i, col in enumerate(cols):
        y = top + i * hgt
        c.set_source_rgb(*rgb(col)); rrect(c, -30, y + 4, bw + 30, hgt * 0.42, 22); c.fill(); rrect(c, -30, y + hgt * 0.58 - 4, bw + 30, hgt * 0.42, 22); c.fill()
        c.set_source_rgb(*rgb('#fffaf0')); rrect(c, -20, y + hgt * 0.40, bw + 14, hgt * 0.2, 10); c.fill()
        c.set_source_rgba(1, 1, 1, 0.35); rrect(c, 10, y + 12, bw - 60, 10, 5); c.fill()

CUP_X = 905
def draw_hole(c, t, P):   # giant milkshake cup on the right (= right wall) with a striped straw bending down to TIP
    x0 = CUP_X; top = 1060
    c.set_source_rgb(*rgb('#e6f4fb')); c.move_to(x0, top); c.line_to(x0 + 340, top); c.line_to(x0 + 300, GROUND + 20); c.line_to(x0 + 24, GROUND + 20); c.close_path(); c.fill()
    lvl = top + 80 + 30 * (t / 20)   # pink shake slowly going down as it slurps
    c.set_source_rgb(*rgb('#f78fb6')); c.move_to(x0 + 6 + (lvl - top) * 0.045, lvl); c.line_to(x0 + 334, lvl); c.line_to(x0 + 300, GROUND + 20); c.line_to(x0 + 24, GROUND + 20); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#ffffff'))   # whipped cream + cherry
    for (dx, dy, r) in ((40, 0, 50), (110, -34, 64), (175, -8, 56)): c.arc(x0 + dx, top + dy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e0304a')); c.arc(x0 + 118, top - 110, 30, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a7a3a')); c.set_line_width(5); c.move_to(x0 + 122, top - 138); c.curve_to(x0 + 128, top - 170, x0 + 148, top - 180, x0 + 158, top - 182); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.5); c.move_to(x0 + 40, top + 110); c.line_to(x0 + 62, top + 110); c.line_to(x0 + 70, GROUND - 40); c.line_to(x0 + 50, GROUND - 40); c.close_path(); c.fill()
    # straw: up out of the cream, over, down to the floor; opening faces left at TIP
    sw = 6 * math.sin(t * 2.0) * (1 - P)
    tx, ty = TIP[0] + sw * 0.3, TIP[1]
    path = lambda: (c.move_to(x0 + 200, top + 200), c.line_to(x0 + 200, top - 180), c.curve_to(x0 + 200, top - 300, x0 + 40 + sw, top - 300, x0 + 40 + sw, top - 180), c.line_to(tx + 50, ty - 80), c.curve_to(tx + 40, ty - 10, tx + 20, ty, tx - 10, ty))
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*rgb('#ffffff')); c.set_line_width(64); path(); c.stroke()
    c.set_source_rgb(*rgb('#3fa9e0')); c.set_line_width(64); c.set_dash([34, 34], (t * 120 * P) % 68); path(); c.stroke(); c.set_dash([])
    op = 1 + 0.2 * P   # straw opening
    c.set_source_rgb(*rgb('#2d7fb0')); c.save(); c.translate(tx - 10, ty); c.scale(14 * op, 34 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#1a3a52')); c.save(); c.translate(tx - 12, ty); c.scale(8 * op, 26 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if P > 0.05:
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(5)
        for i in range(12):   # air streaks + sprinkles rushing into the straw
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.85 + (i * 0.37) % 0.6
            d0 = 560 * (1 - k) + 70; ox, oy = tx - 20, ty
            sx, sy = ox + math.cos(ang) * d0, oy + math.sin(ang) * d0
            c.set_source_rgba(1, 1, 1, 0.6 * P * k); c.move_to(sx, sy); c.line_to(ox + math.cos(ang) * (d0 - 70), oy + math.sin(ang) * (d0 - 70)); c.stroke()
            if i % 2 == 0: c.set_source_rgba(*(rgb(['#ff6fa8', '#5cc8f0', '#8be08a'][i % 3]) + (0.9 * P * k,))); c.move_to(sx - 8, sy - 6); c.line_to(sx + 8, sy - 12); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)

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
            k = ease(u / 0.5); gx = lerp(FX, TIP[0] - 10, k); gy = lerp(FY, TIP[1], k) + 14 * math.sin(u * 40) * k
        elif u < 0.85: gx, gy = -900, 900   # inside the trunk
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
    if sucked and t > T_FAIL + 0.85:   # soggy: water drips + straw stuck on him
        c.set_source_rgba(0.97, 0.56, 0.71, 0.9)
        for j in range(5): dx = -44 + j * 22; c.arc(gx + dx, gy + R * 0.5 + 40 * ((t * 1.4 + j * 0.31) % 1), 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#5cc8f0')); c.set_line_width(5)
        for (dx, dy, a_) in ((-30, -50, 0.4), (10, -56, -0.3), (34, -40, 0.9)): c.move_to(gx + dx, gy + dy); c.line_to(gx + dx + 22 * math.cos(a_), gy + dy - 22 * math.sin(a_)); c.stroke()
    if P > 0.25 and f % 3 == 0 and t < S.T_RES: PS.spawn(rng.uniform(300, 700), GROUND - 10, 1, (1.0, 0.55, 0.72), 160, 0.7, grav=-500, r=4)
    if T_FAIL and abs(t - T_FAIL - 1.45) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 16, (0.97, 0.56, 0.71), 400, 0.5, grav=900, r=7)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and t < END.T_GRAB and not sucked: PS.spawn(xl, gy_at(xl, fi), 7, (0.7, 0.85, 0.82), 230, 0.4, grav=900, r=6)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
