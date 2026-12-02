"""2026-12-02 v1 — TEMPERATURE – FREEZE %: the ICE CREAM MACHINE. An ice cream parlor at night; a giant soft-serve
machine on the right blasts seeded-random bursts of freezing mist out of its floor vent (reach + strength + length
vary). Gloop is a passive rigid ball (Ball) bouncing between the counter with a hot waffle-cone iron (left wall, warm)
and the machine (right wall). Inside the blast FREEZE rises (faster deep in it), outside it thaws slowly — faster next
to the waffle iron. The blasts also push him left a little. 100% = frozen solid in an ice cube."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the ice cream machine'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE ICE CREAM MACHINE?'; S.HOOK2_SIZE = 74; S.FAIL_WORD = 'FROZEN!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 200, 800; WALL_L, WALL_R = XMIN - R, XMAX + R
UP = float(os.environ.get('UP', 55)); DOWN = 9.0; BLOW = 260.0

BL = []; t = -0.4
while t < S.T_END + 1:
    s = rng.uniform(0.5, 1.0); d = rng.uniform(0.9, 2.0); reach = rng.uniform(260, 720)
    BL.append({'t': t, 'd': d, 's': s, 'reach': reach}); t += d + rng.uniform(0.7, 1.8)
def blast(t):
    for b in BL:
        if b['t'] <= t < b['t'] + b['d']:
            k = min(1, (t - b['t']) / 0.3, (b['t'] + b['d'] - t) / 0.3); return b['s'] * k, b['reach'] * min(1, (t - b['t']) / 0.4 + 0.2)
    return 0.0, 0.0

TER = Terrain(GROUND, seed=SEED, bumps=0, amp=0, soft=False)
N0 = int(40 * FPS); GX, GYS, FRZ, BP, BR, INB = [], [], [], [], [], []
ball = Ball(rng.uniform(300, 700), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(240, 300))
frz = 0.0; T_FAIL = None
for f in range(N0):
    t = f / FPS; P, reach = blast(t) if T_FAIL is None else (0.0, 0.0)
    edge = WALL_R - reach
    inside = P > 0.08 and ball.x + R * 0.6 > edge and ball.y > GROUND - 520
    if inside and T_FAIL is None: ball.vx -= P * BLOW / FPS
    ball.step(t)
    if T_FAIL is None and S.T_START <= t < S.T_END:
        depth = clamp((ball.x - edge) / max(1, reach), 0, 1) if inside else 0
        warm = 1.8 if ball.x < XMIN + 120 else 1.0
        frz = clamp(frz + (UP * P * (0.5 + depth) if inside else -DOWN * warm) / FPS, 0, 100)
        if frz >= 100: T_FAIL = t
    if T_FAIL is not None: ball.frozen = t > T_FAIL + 0.0; ball.y = min(ball.y, GROUND - R)
    GX.append(ball.x); GYS.append(ball.y); FRZ.append(frz); BP.append(P); BR.append(reach); INB.append(inside)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
if T_FAIL:
    FXp = GX[int(T_FAIL * FPS)]; S.GRAB = (FXp, GROUND - R)
else:
    gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'whoosh']]
for b in BL:
    if b['t'] < S.T_RES and b['s'] > 0.75: S.events.append([max(0, b['t']) + 0.2, 'wind_gust' if False else 'whoosh'])
for b in BL:
    if b['t'] < S.T_RES: S.events.append([max(0, b['t']), 'whoosh'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_FAIL: S.events += [[T_FAIL, 'freeze'], [T_FAIL + 0.1, 'crackle']]
S.AMB = {'drone': 58, 'wind': 0.02}

def draw_bar(c, t, f):
    p = FRZ[f]; up = f > 0 and FRZ[f] > FRZ[f - 1]
    bx = bar(c, p / 100, f'FREEZE {int(p)}%', bad_col(p / 100), 0.12 if up else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#9ad8ff')); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)   # snowflake icon
    for k in range(3):
        a = k * math.pi / 3; c.move_to(-26 * math.cos(a), -26 * math.sin(a)); c.line_to(26 * math.cos(a), 26 * math.sin(a)); c.stroke()
    c.restore()
S.draw_bar = draw_bar

CONES = [(150 + i * 190, 1040 + (i % 2) * 20, ('#f6c8d8', '#fff4dc', '#c8e8d4', '#f4d8b0')[i % 4]) for i in range(5)]
def draw_bg(c, t):
    # ice cream parlor at night: dark tiled walls, menu board, big shop window with the street outside
    c.set_source_rgb(*rgb('#16141e')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#201c2a')); c.rectangle(0, 900, W, GROUND - 900); c.fill()   # tiled lower wall
    c.set_source_rgba(1, 1, 1, 0.035); c.set_line_width(2)
    for yy in range(930, GROUND, 60): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    for i, yy in enumerate(range(900, GROUND, 60)):
        for xx in range(30 * (i % 2), W, 60): c.move_to(xx, yy); c.line_to(xx, yy + 60); c.stroke()
    c.set_source_rgb(*rgb('#3a2a3a')); c.rectangle(0, 890, W, 16); c.fill()   # trim
    # shop window: night street, moon, falling snow
    c.set_source_rgb(*rgb('#0e1428')); rrect(c, 330, 470, 420, 340, 12); c.fill()
    c.save(); rrect(c, 330, 470, 420, 340, 12); c.clip()
    c.set_source_rgb(*rgb('#d8dccc')); c.arc(660, 540, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2240')); c.rectangle(330, 700, 420, 110); c.fill()
    for xx in (360, 470, 600): c.rectangle(xx, 640, 80, 70); c.fill()
    c.set_source_rgba(0.95, 0.75, 0.4, 0.45)
    for xx in (380, 500, 630): c.rectangle(xx, 660, 18, 20); c.fill()
    for i in range(14):
        y = 470 + ((i * 0.071 + t * 0.12) % 1) * 340; x = 340 + (i * 89) % 400 + 8 * math.sin(t + i)
        c.set_source_rgba(1, 1, 1, 0.5); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#2e2638')); c.set_line_width(14); rrect(c, 330, 470, 420, 340, 12); c.stroke(); c.move_to(540, 470); c.line_to(540, 810); c.stroke()
    # pastel menu board with cone icons (muted)
    c.set_source_rgb(*rgb('#2a2434')); rrect(c, 70, 960, 940, 170, 16); c.fill()
    for (x, y, col) in CONES:
        c.set_source_rgb(*rgb('#8a6a4a')); c.move_to(x - 22, y); c.line_to(x + 22, y); c.line_to(x, y + 60); c.close_path(); c.fill()
        c.set_source_rgb(*rgb(col)); c.arc(x, y - 6, 26, math.pi, 2 * math.pi); c.fill(); c.arc(x, y - 22, 16, 0, 2 * math.pi); c.fill()
    # one quiet pendant lamp
    c.set_source_rgb(*rgb('#2a2a34')); c.rectangle(538, HEAD, 4, 90); c.fill()
    c.set_source_rgb(*rgb('#3a3442')); c.move_to(500, HEAD + 130); c.line_to(580, HEAD + 130); c.line_to(556, HEAD + 88); c.line_to(524, HEAD + 88); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f0d28a')); c.arc(540, HEAD + 132, 12, 0, math.pi); c.fill()
    # checkered floor
    c.set_source_rgb(*rgb('#2c2834')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#3c3846'))
    for i, yy in enumerate(range(GROUND + 10, H, 70)):
        for xx in range(70 * (i % 2), W, 140): c.rectangle(xx, yy, 70, 70); c.fill()
    c.set_source_rgb(*rgb('#4a4456')); c.rectangle(0, GROUND, W, 12); c.fill()
    # left wall: counter with a hot waffle-cone iron (the warm side)
    c.set_source_rgb(*rgb('#5a3a3a')); c.rectangle(-20, 1180, WALL_L + 20, GROUND - 1180); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22)
    for yy in range(1230, GROUND, 70): c.rectangle(-20, yy, WALL_L + 20, 5); c.fill()
    c.set_source_rgb(*rgb('#d8ccd0')); c.rectangle(-20, 1170, WALL_L + 30, 20); c.fill()   # countertop
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, 4, 1090, WALL_L - 20, 82, 12); c.fill()   # waffle iron
    c.set_source_rgb(*rgb('#c06a2a')); rrect(c, 14, 1100, WALL_L - 40, 22, 6); c.fill()
    gl = 0.6 + 0.4 * math.sin(t * 5)
    c.set_source_rgba(1, 0.55, 0.2, 0.7 * gl); c.arc(WALL_L - 30, 1150, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c8a060'))   # a stack of fresh cones
    for k in range(3): c.move_to(20 + k * 30, 1088); c.line_to(44 + k * 30, 1088); c.line_to(32 + k * 30, 1040); c.close_path(); c.fill()
    for i in range(5):   # warm shimmer
        k = (t * 0.5 + i / 5) % 1; c.set_source_rgba(1, 0.7, 0.4, 0.22 * (1 - k)); c.set_line_width(4)
        x = WALL_L + 6 + k * 70; y = 1220 + i * 75; c.move_to(x, y); c.curve_to(x + 15, y - 12, x + 30, y + 12, x + 45, y); c.stroke()

def draw_dryer(c, t, f):   # the giant soft-serve machine on the right + its freezing blast along the floor
    P, reach = BP[f], BR[f]
    edge = WALL_R - reach
    if P > 0.03:
        for i in range(6):
            k = i / 5; y = GROUND - 60 - k * 380
            c.set_source_rgba(0.85, 0.94, 1.0, 0.14 * P * (1.2 - k))
            c.save(); c.translate(WALL_R - reach * 0.5, y); c.scale(reach * 0.55 + 30, 110 - k * 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(26):   # icy mist streaks + frost flakes streaming left
            k = (t * (2.2 + P) + i / 26) % 1; y = GROUND - 50 - (i * 67) % 360 + 18 * math.sin(k * 6 + i)
            x = lerp(WALL_R - 30, edge, k)
            if i % 3:
                c.set_source_rgba(0.85, 0.96, 1, 0.45 * P * (1 - k * 0.8)); c.move_to(x, y); c.line_to(x + 46 + 30 * P, y); c.stroke()
            else:
                c.set_source_rgba(0.98, 0.99, 1, 0.75 * P * (1 - k * 0.8)); c.save(); c.translate(x, y); c.rotate(t * 4 + i)
                c.move_to(0, -9); c.line_to(6, 0); c.line_to(0, 9); c.line_to(-6, 0); c.close_path(); c.fill(); c.restore()
    x0 = WALL_R
    # machine cabinet (pastel mint, muted) = right wall
    c.set_source_rgb(*rgb('#5a8a80')); rrect(c, x0, 760, W - x0 + 30, GROUND - 760, 30); c.fill()
    c.set_source_rgb(*rgb('#4a7870')); c.rectangle(x0, 1360, W - x0 + 30, 16); c.fill()
    c.set_source_rgba(1, 1, 1, 0.1); rrect(c, x0 + 20, 790, 26, GROUND - 840, 13); c.fill()
    # two hoppers on top with soft-serve swirls (vanilla + strawberry)
    for (hx, col) in ((x0 + 70, '#f4ecd8'), (x0 + 170, '#f0b8c8')):
        c.set_source_rgb(*rgb('#3a5a54')); rrect(c, hx - 40, 680, 80, 90, 12); c.fill()
        c.set_source_rgb(*rgb(col))
        for k in range(3): c.save(); c.translate(hx, 676 - k * 26); c.scale(36 - k * 9, 15); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.move_to(hx - 6, 616); c.line_to(hx, 594); c.line_to(hx + 8, 618); c.close_path(); c.fill()
    # control panel with a frost dial
    c.set_source_rgb(*rgb('#2a3a38')); rrect(c, x0 + 40, 840, 140, 110, 12); c.fill()
    c.set_source_rgb(*rgb('#d8ecf0')); c.arc(x0 + 110, 895, 34, 0, 2 * math.pi); c.fill()
    a = math.pi * (0.8 + 1.4 * min(1, 0.2 + P)); c.set_source_rgb(*rgb('#3a7ac0')); c.set_line_width(5)
    c.move_to(x0 + 110, 895); c.line_to(x0 + 110 + 26 * math.cos(a), 895 + 26 * math.sin(a)); c.stroke()
    # dispensing levers + spout
    c.set_source_rgb(*rgb('#c8ccd4')); c.rectangle(x0 + 60, 1010, 18, 90); c.fill(); c.rectangle(x0 + 150, 1010, 18, 90); c.fill()
    c.set_source_rgb(*rgb('#d8dce4')); rrect(c, x0 + 80, 1100, 70, 46, 10); c.fill()
    # the frost vent low at the floor, facing left (where the blasts come from)
    c.set_source_rgb(*rgb('#2a3a38')); rrect(c, x0 - 30, GROUND - 330, 60, 280, 16); c.fill()
    c.set_source_rgb(*rgb('#1a2624'))
    for k in range(6): c.rectangle(x0 - 22, GROUND - 312 + k * 44, 44, 18); c.fill()
    g = min(1, P * 1.4)
    c.set_source_rgba(0.75, 0.92, 1, 0.65 * g)
    for k in range(6): c.rectangle(x0 - 22, GROUND - 312 + k * 44, 44, 18); c.fill()
    # frost creeping on the cabinet
    c.set_source_rgba(0.9, 0.97, 1, 0.5); c.move_to(x0, GROUND); c.line_to(x0, GROUND - 60); c.line_to(x0 + 40, GROUND - 30); c.line_to(x0 + 90, GROUND - 70); c.line_to(x0 + 140, GROUND - 26); c.line_to(W + 20, GROUND - 50); c.line_to(W + 20, GROUND); c.close_path(); c.fill()

STARS = [(random.Random(i * 7 + 1).uniform(0, W), random.Random(i).uniform(HEAD, 1000), 1.2 + (i % 3) * 0.6) for i in range(50)]

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); P = BP[fi]
    c.save(); c.translate(rng.uniform(-1.5, 1.5) * P, 0)
    draw_bg(c, t)
    frozen = T_FAIL is not None and t >= T_FAIL
    p = FRZ[fi] / 100
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        if frozen: k = ease((t - T_FAIL) / 0.25); gy = lerp(GYS[int(T_FAIL * FPS)], GROUND - R, k)
        h = max(0, GROUND - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, GROUND + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    mix = lambda a, b: '#%02x%02x%02x' % tuple(int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), min(1, p) * 0.55)) for i in (1, 3, 5))
    skin = ('#ffd36b', '#ff8a1f', '#c45a00')
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if INB[fi] or frozen or p > 0.7 else 'worried')
    draw_dryer(c, t, fi)
    draw_blob(c, t, gx, gy, mood, 0, R=R, skin=skin, dizzy=frozen and t > END.T_GRAB - 0.3)
    fr = min(1, p) if not END.carried(t) else 0
    if fr > 0.05:   # frost layer over him
        c.set_source_rgba(0.78, 0.92, 1.0, 0.42 * fr); c.arc(gx, gy, R * 1.02, 0, 2 * math.pi); c.fill()
    # frozen in an ice cube after the fail; it cracks off just before the claw grabs
    if frozen and not END.carried(t):
        a_ = 1 - ease((t - (END.T_GRAB - 0.5)) / 0.3); gr = ease((t - T_FAIL) / 0.2)
        if a_ > 0.02:
            s_ = R * 1.35 * gr
            c.set_source_rgba(0.75, 0.9, 1.0, 0.45 * a_); rrect(c, gx - s_, gy - s_, 2 * s_, 2 * s_, 14); c.fill()
            c.set_source_rgba(0.92, 0.97, 1.0, 0.8 * a_); c.set_line_width(5); rrect(c, gx - s_, gy - s_, 2 * s_, 2 * s_, 14); c.stroke()
            c.set_source_rgba(1, 1, 1, 0.6 * a_); c.rectangle(gx - s_ + 14, gy - s_ + 12, s_ * 0.5, 10); c.fill()
        if abs(t - (END.T_GRAB - 0.5)) < 0.5 / FPS: PS.spawn(gx, gy, 18, (0.85, 0.95, 1.0), 420, 0.6, grav=1400, r=7)
    if not END.carried(t) and not frozen and p > 0.35 and f % 5 == 0:   # frost sparkles when cold
        PS.spawn(gx + rng.uniform(-40, 40), gy + rng.uniform(-40, 30), 1, (0.9, 0.97, 1.0), 60, 0.5, grav=0, r=5)
    if INB[fi] and f % 4 == 0 and not END.carried(t) and not frozen: PS.spawn(gx + rng.uniform(-30, 30), gy - R * 0.6, 1, (0.95, 0.98, 1.0), 110, 0.7, grav=300, r=7)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(max(FRZ[:e + 1])), 'final', round(FRZ[e]), 'dur', S.DUR, [round(FRZ[min(e, int((S.T_START + k) * FPS))]) for k in range(13)]); sys.exit()
    run(S, render)
