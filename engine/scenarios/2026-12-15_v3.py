"""2026-12-15 v3 — GRIP / TUG – GRIP %: the THIRSTY ELEPHANT (based on 2026-12-10 v1 snow blower). Gloop is a passive rigid ball
bouncing on soft straw (every landing dents it) inside a zoo elephant house at night, between a brick pillar (left) and the giant
elephant's front leg (right). The elephant inhales through its trunk in seeded-random surges that drag him toward the trunk tip
(sideways + mild lift) and drain his GRIP, faster the closer he is. GRIP 0% = slurped up and sneezed back out, soggy & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the thirsty elephant'
SEED = int(os.environ.get('SEED', 22))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE THIRSTY ELEPHANT?'; S.HOOK2_SIZE = 78; S.FAIL_WORD = 'SLURP!'; S.FAIL_SIZE = 150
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
S.AMB = {'drone': 44, 'wind': 0.02, 'rumble': 0.02}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar


_sr = random.Random(9)
STRAW = [(_sr.uniform(0, W), _sr.uniform(GROUND + 20, H), _sr.uniform(-0.8, 0.8), _sr.uniform(14, 30)) for _ in range(70)]
DUST = [(_sr.uniform(0, W), _sr.uniform(0, 1400), _sr.uniform(1.5, 3.5), _sr.uniform(10, 30), _sr.uniform(0, 6)) for _ in range(40)]
def draw_bg(c, t, P):   # zoo elephant house at night: brick wall, arched moonlit window, hanging lamp, straw floor
    c.set_source_rgb(*rgb('#2a2230')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#322838'))
    for row, y in enumerate(range(HEAD + 10, GROUND, 52)):
        for x in range(-60 + (row % 2) * 60, W, 120): rrect(c, x + 4, y + 4, 112, 44, 6); c.fill()
    # big arched window with the moon
    wx, wy, ww, wh = 300, 560, 380, 470
    c.set_source_rgb(*rgb('#3e3444')); rrect(c, wx - 24, wy - 24, ww + 48, wh + 48, 20); c.fill(); c.arc(wx + ww / 2, wy, ww / 2 + 24, math.pi, 0); c.fill()
    c.set_source_rgb(*rgb('#16203a')); c.rectangle(wx, wy, ww, wh); c.fill(); c.arc(wx + ww / 2, wy, ww / 2, math.pi, 0); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(wx + 260, wy + 40, 46, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.9, 0.9, 1, 0.5)
    for (sx, sy) in ((40, 120), (120, 30), (90, 300), (300, 260), (200, 380)): c.arc(wx + sx, wy + sy, 2.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3e3444')); c.set_line_width(14)
    c.move_to(wx + ww / 2, wy - ww / 2); c.line_to(wx + ww / 2, wy + wh); c.stroke(); c.move_to(wx, wy + wh / 2 - 40); c.line_to(wx + ww, wy + wh / 2 - 40); c.stroke()
    # hanging lamp with a soft warm pool
    c.set_source_rgb(*rgb('#1a1620')); c.set_line_width(4); c.move_to(600, HEAD); c.line_to(600, 470); c.stroke()
    c.move_to(560, 510); c.line_to(640, 510); c.line_to(620, 470); c.line_to(580, 470); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e8c878')); c.arc(600, 514, 12, 0, 2 * math.pi); c.fill()
    # wooden rail behind the yard
    c.set_source_rgb(*rgb('#4a3a34')); c.rectangle(0, 1330, W, 18); c.fill(); c.rectangle(0, 1410, W, 18); c.fill()
    for x in range(40, W, 160): c.rectangle(x, 1300, 20, GROUND - 1300); c.fill()
    fi = min(int(t * FPS + 0.5), N0 - 1)
    c.set_source_rgb(*rgb('#5a4a30')); c.rectangle(0, GROUND - 30, W, 90); c.fill()   # darker straw behind the dents
    TER.fill(c, HS[fi], '#8a7444', '#5e4e2e', '#a88e54')
    c.set_line_width(4)
    for (x, y, a_, l) in STRAW:
        c.set_source_rgba(0.75, 0.62, 0.34, 0.6); c.move_to(x, y); c.line_to(x + l * math.cos(a_), y + l * math.sin(a_)); c.stroke()
    c.set_source_rgba(0.95, 0.85, 0.6, 0.25)
    for (x, y, r, v, ph) in DUST:
        yy = HEAD + (y + v * t) % (GROUND - HEAD - 20); xx = (x + 20 * math.sin(t * 0.7 + ph)) % W
        c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()

def draw_mast(c, t):   # left wall: a thick brick pillar with a hay rack
    bw = XMIN - R; top = 900
    c.set_source_rgb(*rgb('#4a3438')); c.rectangle(-20, top, bw + 20, GROUND + 24 - top); c.fill()
    c.set_source_rgb(*rgb('#5a3e42'))
    for row, y in enumerate(range(top + 8, GROUND, 46)):
        for x in range(-50 + (row % 2) * 45, int(bw), 90): rrect(c, x + 3, y + 3, 84, 40, 5); c.fill()
    c.set_source_rgb(*rgb('#3a2a2e')); c.rectangle(-20, top - 26, bw + 34, 30); c.fill()
    c.set_source_rgb(*rgb('#2a2026')); c.rectangle(bw - 4, top + 140, 18, 200); c.fill()   # hay rack bracket
    c.set_source_rgb(*rgb('#a08a50'))
    for (x, y, r) in ((bw - 30, top + 150, 30), (bw - 6, top + 130, 26), (bw - 50, top + 120, 22)): c.arc(x, y, r, 0, 2 * math.pi); c.fill()

GREY, GREY_D, GREY_L = rgb('#6e6a7a'), rgb('#5a5666'), rgb('#86828f')
def draw_hole(c, t, P):   # the giant elephant on the right: body off-screen, big ear, front leg = right wall, trunk curling down to TIP
    x0 = ROCK_X; br = 1 + 0.02 * math.sin(t * 2)
    c.set_source_rgb(*GREY_D); c.save(); c.translate(1180, 980); c.scale(300 * br, 330 * br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    c.set_source_rgb(*rgb('#4c4858')); rrect(c, x0 + 30, 1180, 230, GROUND - 1180 + 20, 40); c.fill()   # front leg
    c.set_source_rgb(*rgb('#d8d2c4'))
    for k in range(3): c.arc(x0 + 80 + k * 60, GROUND + 6, 20, math.pi, 0); c.fill()   # toenails
    c.set_source_rgb(*rgb('#3e3a48')); c.set_line_width(4)
    for k in range(4): c.move_to(x0 + 60, 1300 + k * 70); c.curve_to(x0 + 80, 1310 + k * 70, x0 + 150, 1310 + k * 70, x0 + 200, 1300 + k * 70); c.stroke()
    hx, hy = 960, 930   # head
    c.set_source_rgb(*GREY); c.save(); c.translate(hx, hy); c.scale(170, 160); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    flap = 0.06 * math.sin(t * 3) + 0.08 * P
    c.save(); c.translate(1010, 860); c.rotate(flap)   # big ear
    c.set_source_rgb(*GREY_D); c.move_to(0, -170); c.curve_to(170, -200, 220, 60, 120, 220); c.curve_to(60, 270, -10, 160, 0, 60); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8a6a78')); c.move_to(20, -130); c.curve_to(150, -150, 180, 50, 110, 180); c.curve_to(60, 210, 20, 140, 20, 60); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(0.08, 0.07, 0.08); c.arc(900, 880, 13, 0, 2 * math.pi); c.fill()   # eye
    c.set_source_rgb(1, 1, 1); c.arc(896, 876, 4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a3644')); c.set_line_width(6); c.move_to(872, 852 - 6 * P); c.line_to(924, 846); c.stroke()   # brow
    c.set_source_rgb(*rgb('#ece4d0')); c.move_to(900, 1030); c.curve_to(860, 1090, 820, 1110, 780, 1100); c.curve_to(820, 1080, 850, 1060, 870, 1020); c.close_path(); c.fill()   # tusk
    # trunk: from the face down to the tip opening facing left
    sw = 10 * math.sin(t * 2.2) * (1 - P)
    tx, ty = TIP[0] + sw * 0.3, TIP[1]
    for col, lw in (('#3e3a48', 104), ('#7e7a8a', 90)):
        c.set_source_rgb(*rgb(col)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(880, 960); c.curve_to(860 + sw, 1120, 930 + sw, 1260, tx + 50, ty - 20); c.stroke()
        c.set_line_width(lw - 28); c.move_to(tx + 50, ty - 20); c.line_to(tx + 14, ty); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*GREY_D); c.set_line_width(4)
    for k in range(7):
        yy = 1030 + k * 50; c.move_to(860 + sw * k / 7, yy); c.line_to(920 + sw * k / 7, yy + 6); c.stroke()
    op = 1 + 0.25 * P   # trunk-tip opening
    c.set_source_rgb(*rgb('#8a8696')); c.save(); c.translate(tx - 14, ty); c.scale(22 * op, 38 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#141018')); c.save(); c.translate(tx - 18, ty); c.scale(12 * op, 26 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if P > 0.05:
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(5)
        for i in range(12):   # air streaks + straw bits rushing into the trunk
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.85 + (i * 0.37) % 0.6
            d0 = 560 * (1 - k) + 70; ox, oy = tx - 20, ty
            sx, sy = ox + math.cos(ang) * d0, oy + math.sin(ang) * d0
            c.set_source_rgba(0.95, 0.9, 0.8, 0.4 * P * k); c.move_to(sx, sy); c.line_to(ox + math.cos(ang) * (d0 - 70), oy + math.sin(ang) * (d0 - 70)); c.stroke()
            if i % 2 == 0: c.set_source_rgba(0.8, 0.66, 0.36, 0.85 * P * k); c.move_to(sx - 8, sy - 14); c.line_to(sx + 8, sy - 26); c.stroke()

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
        c.set_source_rgba(0.6, 0.8, 1.0, 0.85)
        for j in range(5): dx = -44 + j * 22; c.arc(gx + dx, gy + R * 0.5 + 40 * ((t * 1.4 + j * 0.31) % 1), 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#c8a860')); c.set_line_width(5)
        for (dx, dy, a_) in ((-30, -50, 0.4), (10, -56, -0.3), (34, -40, 0.9)): c.move_to(gx + dx, gy + dy); c.line_to(gx + dx + 22 * math.cos(a_), gy + dy - 22 * math.sin(a_)); c.stroke()
    if P > 0.25 and f % 3 == 0 and t < S.T_RES: PS.spawn(rng.uniform(300, 700), GROUND - 10, 1, (0.8, 0.68, 0.4), 160, 0.7, grav=-500, r=4)
    if T_FAIL and abs(t - T_FAIL - 1.45) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 16, (0.6, 0.8, 1.0), 400, 0.5, grav=900, r=7)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and t < END.T_GRAB and not sucked: PS.spawn(xl, gy_at(xl, fi), 7, (0.78, 0.66, 0.4), 230, 0.4, grav=900, r=6)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
