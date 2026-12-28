"""2026-12-28 v1 — GRIP / TUG – GRIP %: the GIANT ANTEATER (reskin of 2026-12-15 v3 elephant). Gloop is a passive rigid ball
bouncing on dry savanna earth (every landing dents it) at night, between a tall termite mound (left) and the giant anteater's
clawed front leg (right). The anteater sniffs/inhales through its long snout in seeded-random surges that drag him (and a stream
of ants) toward the snout tip and drain his GRIP, faster the closer he is. GRIP 0% = slurped up and sneezed back out, sticky & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant anteater'
SEED = int(os.environ.get('SEED', 22))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT ANTEATER?'; S.HOOK2_SIZE = 82; S.FAIL_WORD = 'SLURP!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 230, 800; ROCK_X = XMAX + R
DRAIN, REGEN, PULL, LIFT = float(os.environ.get('DRAIN', 55)), 5.0, 900.0, 300.0
TIP = (868, GROUND - 120); CHUTE = TIP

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
S.AMB = {'drone': 44, 'wind': 0.03, 'rumble': 0.02}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar


_sr = random.Random(9)
PEBBLES = [(_sr.uniform(0, W), _sr.uniform(GROUND + 25, H), _sr.uniform(4, 10)) for _ in range(60)]
GRASS = [(_sr.uniform(0, W), _sr.uniform(26, 60), _sr.uniform(-0.3, 0.3)) for _ in range(34)]
STARS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 10, 1000), _sr.uniform(1.5, 3), _sr.uniform(0, 6)) for _ in range(50)]
FLIES = [(_sr.uniform(0, W), _sr.uniform(900, 1500), _sr.uniform(0, 6)) for _ in range(12)]
ANTS = [(_sr.uniform(0, 1), _sr.uniform(-1, 1)) for _ in range(26)]
def draw_bg(c, t, P):   # African savanna at night: deep blue sky, big moon, acacia silhouettes, dry earth
    c.set_source_rgb(*rgb('#1a2140')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#222a4a')); c.rectangle(0, 900, W, 400); c.fill()
    for (x, y, r, ph) in STARS:
        c.set_source_rgba(0.95, 0.95, 1, 0.35 + 0.3 * math.sin(t * 2 + ph)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e6dfc4')); c.arc(330, 640, 92, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.8, 0.76, 0.6, 0.5); c.arc(300, 620, 16, 0, 2 * math.pi); c.fill(); c.arc(360, 670, 11, 0, 2 * math.pi); c.fill()
    # far hills + acacias
    c.set_source_rgb(*rgb('#161c34')); c.move_to(0, 1250)
    for x in range(0, W + 60, 60): c.line_to(x, 1230 - 40 * math.sin(x / 170.0) - 20 * math.sin(x / 61.0))
    c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    for (ax, ay, s) in ((560, 1215, 1.0), (140, 1250, 0.7)):
        c.set_source_rgb(*rgb('#10142a')); c.set_line_width(14 * s); c.move_to(ax, ay); c.line_to(ax + 6 * s, ay - 150 * s); c.stroke()
        c.set_line_width(8 * s); c.move_to(ax + 4 * s, ay - 110 * s); c.line_to(ax - 60 * s, ay - 170 * s); c.stroke(); c.move_to(ax + 4 * s, ay - 120 * s); c.line_to(ax + 70 * s, ay - 175 * s); c.stroke()
        c.save(); c.translate(ax + 4 * s, ay - 185 * s); c.scale(180 * s, 34 * s); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # tall dry grass line behind the ground
    c.set_source_rgb(*rgb('#2e3040')); c.set_line_width(5)
    for (x, h, a_) in GRASS:
        sway = 4 * math.sin(t * 1.3 + x)
        c.move_to(x, GROUND - 20); c.line_to(x + h * math.sin(a_) + sway, GROUND - 20 - h * 2.2); c.stroke()
    fi = min(int(t * FPS + 0.5), N0 - 1)
    c.set_source_rgb(*rgb('#3a2c22')); c.rectangle(0, GROUND - 30, W, 90); c.fill()
    TER.fill(c, HS[fi], '#6e5236', '#4a3624', '#8a6a46')
    c.set_source_rgba(0.5, 0.38, 0.26, 0.8)
    for (x, y, r) in PEBBLES: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for (x, y, ph) in FLIES:   # a few fireflies
        a = 0.3 + 0.5 * max(0, math.sin(t * 2.5 + ph * 3))
        c.set_source_rgba(0.85, 0.95, 0.5, a); c.arc((x + 25 * math.sin(t * 0.6 + ph)) % W, y + 18 * math.sin(t * 0.9 + ph), 3.5, 0, 2 * math.pi); c.fill()

def draw_mast(c, t):   # left wall: a tall knobbly termite mound
    bw = XMIN - R; top = 820
    c.set_source_rgb(*rgb('#7a5638'))
    c.move_to(-20, GROUND + 24); c.line_to(-20, top + 120); c.curve_to(10, top - 40, 70, top - 60, 100, top + 60)
    c.curve_to(120, top + 160, bw + 20, top + 300, bw + 6, top + 480); c.line_to(bw, GROUND + 24); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8e6644'))
    c.move_to(20, top + 40); c.curve_to(40, top - 20, 70, top - 20, 80, top + 80); c.line_to(60, GROUND); c.line_to(30, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#5e4028'))
    for (x, y, r) in ((50, top + 260, 12), (110, top + 420, 10), (60, top + 560, 14), (130, top + 650, 9), (40, top + 720, 10)): c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.1, 0.06, 0.04, 0.9)
    for (x, y) in ((70, top + 300), (120, top + 500), (90, top + 690)):
        for k in range(3): c.arc(x + 8 * math.sin(t * 3 + k * 2 + y), y + k * 9 + 6 * math.cos(t * 2.4 + k), 2.6, 0, 2 * math.pi); c.fill()

FUR, FUR_D, FUR_L = rgb('#6a5a4c'), rgb('#4e4238'), rgb('#857262')
def draw_hole(c, t, P):   # the giant anteater on the right: shaggy body + tail, clawed front leg = right wall, long snout curving down to TIP
    x0 = ROCK_X; br = 1 + 0.02 * math.sin(t * 2)
    c.set_source_rgb(*FUR_D); c.save(); c.translate(1170, 1060); c.scale(260 * br, 300 * br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    c.set_source_rgb(*rgb('#2a2420'))   # dark diagonal shoulder stripe
    c.move_to(940, 930); c.curve_to(1020, 960, 1080, 1060, 1090, 1180); c.line_to(1130, 1180); c.curve_to(1110, 1040, 1060, 940, 980, 900); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d8ccb4'))
    c.move_to(960, 940); c.curve_to(1030, 975, 1066, 1060, 1072, 1150); c.line_to(1092, 1150); c.curve_to(1084, 1050, 1044, 960, 984, 920); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a3e34')); rrect(c, x0 + 26, 1170, 220, GROUND - 1170 + 20, 40); c.fill()   # front leg
    c.set_source_rgb(*rgb('#e8e0cc'))
    for k in range(3):   # big curved claws
        cx_ = x0 + 50 + k * 34
        c.move_to(cx_, GROUND - 30); c.curve_to(cx_ - 30, GROUND - 20, cx_ - 40, GROUND + 4, cx_ - 30, GROUND + 14); c.line_to(cx_ + 6, GROUND - 6); c.close_path(); c.fill()
    sw = 8 * math.sin(t * 2.2) * (1 - P)
    tx, ty = TIP[0] + sw * 0.3, TIP[1]
    # head + long tapering snout as one shape, lowered to the ground
    c.set_source_rgb(*FUR)
    c.move_to(1060, 840); c.curve_to(1000, 770, 900, 780, 880, 860)
    c.curve_to(870 + sw, 1000, 855 + sw, 1250, tx - 4, ty - 26)
    c.curve_to(tx + 6, ty + 30, tx + 40, ty + 24, tx + 40, ty + 4)
    c.curve_to(910 + sw, 1240, 920 + sw, 1020, 990, 950); c.curve_to(1030, 925, 1070, 900, 1060, 840); c.close_path(); c.fill()
    c.set_source_rgb(*FUR_L)   # lighter upper ridge of the snout
    c.move_to(905, 880); c.curve_to(880 + sw, 1000, 870 + sw, 1240, tx + 6, ty - 30); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*FUR_D); c.save(); c.translate(1020, 800); c.scale(24, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # small round ear
    c.set_source_rgb(0.08, 0.07, 0.08); c.arc(950, 860, 10, 0, 2 * math.pi); c.fill()   # small eye
    c.set_source_rgb(1, 1, 1); c.arc(947, 857, 3.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a3028')); c.set_line_width(5); c.move_to(932, 840 - 5 * P); c.line_to(966, 842); c.stroke()   # brow
    op = 1 + 0.3 * P   # snout tip: dark nose pad + tiny mouth
    c.set_source_rgb(*rgb('#2a2420')); c.save(); c.translate(tx + 10, ty); c.scale(24 * op, 26 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#120c0a')); c.save(); c.translate(tx - 8, ty); c.scale(10 * op, 18 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if P > 0.05:
        c.set_source_rgb(*rgb('#c86a7a')); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)   # flicking tongue
        lt = 40 + 30 * abs(math.sin(t * 14)); c.move_to(tx - 12, ty + 4); c.curve_to(tx - 30, ty + 20, tx - lt, ty + 10, tx - lt - 10, ty + 24); c.stroke()
        c.set_line_width(5)
        for i in range(12):   # air streaks rushing into the snout
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.85 + (i * 0.37) % 0.6
            d0 = 560 * (1 - k) + 70; ox, oy = tx - 16, ty
            sx, sy = ox + math.cos(ang) * d0, oy + math.sin(ang) * d0
            c.set_source_rgba(0.95, 0.9, 0.8, 0.35 * P * k); c.move_to(sx, sy); c.line_to(ox + math.cos(ang) * (d0 - 70), oy + math.sin(ang) * (d0 - 70)); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        for (u0, off) in ANTS:   # ants whisked off the ground into the snout
            k = (t * (1.2 + P) + u0) % 1; ax_ = lerp(260 + 200 * (off + 1), tx - 18, k); ay_ = lerp(GROUND - 8, ty, k * k) + 20 * off * math.sin(k * 3)
            c.set_source_rgba(0.12, 0.05, 0.04, P); c.arc(ax_, ay_, 4, 0, 2 * math.pi); c.fill(); c.arc(ax_ + 6, ay_, 3, 0, 2 * math.pi); c.fill()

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
    if sucked and t > T_FAIL + 0.85:   # sticky: drips + ants stuck on him
        c.set_source_rgba(0.95, 0.7, 0.75, 0.8)
        for j in range(5): dx = -44 + j * 22; c.arc(gx + dx, gy + R * 0.5 + 40 * ((t * 1.4 + j * 0.31) % 1), 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.12, 0.05, 0.04)
        for (dx, dy) in ((-30, -44), (14, -52), (36, -30), (-40, 10)): c.arc(gx + dx, gy + dy, 5, 0, 2 * math.pi); c.fill(); c.arc(gx + dx + 7, gy + dy, 4, 0, 2 * math.pi); c.fill()
    if P > 0.25 and f % 3 == 0 and t < S.T_RES: PS.spawn(rng.uniform(300, 700), GROUND - 10, 1, (0.55, 0.42, 0.28), 160, 0.7, grav=-500, r=4)
    if T_FAIL and abs(t - T_FAIL - 1.45) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 16, (0.95, 0.7, 0.75), 400, 0.5, grav=900, r=7)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and t < END.T_GRAB and not sucked: PS.spawn(xl, gy_at(xl, fi), 7, (0.55, 0.42, 0.28), 230, 0.4, grav=900, r=6)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
