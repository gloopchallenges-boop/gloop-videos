"""2026-12-07 v3 — TEMPERATURE – MELT %: the GIANT FIREPLACE (based on 2026-11-26 v1 steam train). A cozy living room
at night; a giant stone fireplace on the right blasts seeded-random bursts of hot air out of its firebox along the floor
(reach + strength + length vary). Gloop is a passive rigid ball (Ball) bouncing between an open snowy patio door (left
wall, cold) and the fireplace (right wall). Inside the blast MELT rises (faster deep in it), outside it cools slowly —
faster next to the patio door. The blasts also push him left a little. 100% = melted into a puddle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant fireplace'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT FIREPLACE?'; S.HOOK2_SIZE = 82; S.FAIL_WORD = 'MELTED!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.5)); S.T_END = S.T_START + S.TL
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
        warm = 1.8 if ball.x < XMIN + 120 else 1.0   # cools faster next to the open patio door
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
    if b['t'] < S.T_RES and b['s'] > 0.75: S.events.append([max(0, b['t']) + 0.2, 'sizzle'])
for b in BL:
    if b['t'] < S.T_RES: S.events.append([max(0, b['t']), 'whoosh'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_FAIL: S.events += [[T_FAIL, 'sizzle'], [T_FAIL + 0.1, 'splash'], [T_FAIL + 0.95, 'pop']]
S.AMB = {'drone': 55, 'wind': 0.025}

def draw_bar(c, t, f):
    p = FRZ[f]; up = f > 0 and FRZ[f] > FRZ[f - 1]
    bx = bar(c, p / 100, f'MELT {int(p)}%', bad_col(p / 100), 0.12 if up else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb04a'))   # drop icon
    c.move_to(0, -30); c.curve_to(14, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -14, -10, 0, -30); c.fill()
    c.restore()
S.draw_bar = draw_bar

def draw_bg(c, t):
    # cozy living room at night: dark striped wallpaper, a window with falling snow, a picture frame, plank floor
    c.set_source_rgb(*rgb('#1c1822')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(1, 1, 1, 0.025)
    for xx in range(0, W, 60): c.rectangle(xx, HEAD, 22, GROUND - HEAD); c.fill()
    c.set_source_rgb(*rgb('#2a2230')); c.rectangle(0, 1300, W, GROUND - 1300); c.fill()   # wainscot
    c.set_source_rgba(0, 0, 0, 0.2)
    for xx in range(40, W, 160): rrect(c, xx, 1330, 120, GROUND - 1370, 8); c.fill()
    c.set_source_rgb(*rgb('#3a2e38')); c.rectangle(0, 1292, W, 14); c.fill()
    # window with a snowy night outside
    c.set_source_rgb(*rgb('#0e1428')); rrect(c, 300, 520, 360, 420, 10); c.fill()
    c.save(); rrect(c, 300, 520, 360, 420, 10); c.clip()
    c.set_source_rgb(*rgb('#d8dccc')); c.arc(560, 600, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#18203a'))
    for (px, ph) in ((330, 120), (420, 170), (520, 140), (610, 190)): c.move_to(px - 50, 940); c.line_to(px, 940 - ph); c.line_to(px + 50, 940); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a5670')); c.rectangle(300, 900, 360, 40); c.fill()
    for i in range(16):
        y = 520 + ((i * 0.067 + t * 0.12) % 1) * 420; x = 310 + (i * 83) % 340 + 8 * math.sin(t + i)
        c.set_source_rgba(1, 1, 1, 0.55); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#3e3040')); c.set_line_width(14); rrect(c, 300, 520, 360, 420, 10); c.stroke()
    c.move_to(480, 520); c.line_to(480, 940); c.stroke(); c.move_to(300, 730); c.line_to(660, 730); c.stroke()
    c.set_source_rgb(*rgb('#4a3a44')); c.rectangle(280, 944, 400, 18); c.fill()   # sill
    # dark green curtains
    c.set_source_rgb(*rgb('#24382e')); c.rectangle(250, 490, 60, 500); c.fill(); c.rectangle(650, 490, 60, 500); c.fill()
    c.set_source_rgb(*rgb('#3a2e2a')); c.rectangle(230, 478, 500, 16); c.fill()
    # picture frame
    c.set_source_rgb(*rgb('#5a4630')); c.rectangle(110, 600, 120, 150); c.fill()
    c.set_source_rgb(*rgb('#2a3a4a')); c.rectangle(122, 612, 96, 126); c.fill()
    c.set_source_rgb(*rgb('#3a5a48')); c.move_to(122, 738); c.line_to(170, 660); c.line_to(218, 738); c.close_path(); c.fill()
    # plank floor
    c.set_source_rgb(*rgb('#3a2a22')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3)
    for i, yy in enumerate(range(GROUND + 50, H, 50)):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for xx in range(80 + (i % 3) * 90, W, 270): c.move_to(xx, yy - 50); c.line_to(xx, yy); c.stroke()
    c.set_source_rgb(*rgb('#4a3a30')); c.rectangle(0, GROUND, W, 12); c.fill()
    # rug in the middle
    c.set_source_rgb(*rgb('#3a2a40')); c.rectangle(200, GROUND + 2, 600, 14); c.fill()
    # left wall: open glass patio door with snow blowing in (the cold side)
    c.set_source_rgb(*rgb('#0e1428')); c.rectangle(-20, 860, WALL_L + 20, GROUND - 860); c.fill()
    c.save(); c.rectangle(-20, 860, WALL_L + 20, GROUND - 860); c.clip()
    for i in range(12):
        y = 860 + ((i * 0.083 + t * 0.2) % 1) * (GROUND - 860); x = 10 + (i * 53) % (WALL_L - 20)
        c.set_source_rgba(1, 1, 1, 0.6); c.arc(x, y, 3.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a4660')); c.rectangle(-20, GROUND - 50, WALL_L + 20, 50); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#4e4252')); c.set_line_width(16); c.rectangle(-20, 860, WALL_L + 12, GROUND - 860); c.stroke()
    c.set_source_rgb(*rgb('#d8e0ec')); c.move_to(WALL_L - 4, GROUND); c.curve_to(WALL_L + 20, GROUND - 30, WALL_L + 60, GROUND - 6, WALL_L + 80, GROUND); c.close_path(); c.fill()   # little snow drift
    for i in range(5):   # cold air wisps drifting in
        k = (t * 0.45 + i / 5) % 1; c.set_source_rgba(0.75, 0.88, 1, 0.22 * (1 - k)); c.set_line_width(4)
        x = WALL_L + 6 + k * 90; y = 1240 + i * 70; c.move_to(x, y); c.curve_to(x + 15, y - 12, x + 30, y + 12, x + 45, y); c.stroke()

def draw_dryer(c, t, f):   # the giant stone fireplace on the right + hot air blasting out along the floor
    P, reach = BP[f], BR[f]
    edge = WALL_R - reach
    if P > 0.03:
        for i in range(6):
            k = i / 5; y = GROUND - 60 - k * 380
            c.set_source_rgba(1.0, 0.7, 0.45, 0.1 * P * (1.2 - k))
            c.save(); c.translate(WALL_R - reach * 0.5, y); c.scale(reach * 0.55 + 30, 110 - k * 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(24):   # heat-shimmer waves + embers streaming left
            k = (t * (2.0 + P) + i / 24) % 1; y = GROUND - 50 - (i * 67) % 360 + 14 * math.sin(k * 6 + i)
            x = lerp(WALL_R - 30, edge, k)
            if i % 3:
                c.set_source_rgba(1, 0.82, 0.62, 0.45 * P * (1 - k * 0.8))
                c.move_to(x, y); c.curve_to(x + 14, y - 10, x + 28, y + 10, x + 44 + 20 * P, y); c.stroke()
            else:
                c.set_source_rgba(1, 0.55, 0.3, 0.7 * P * (1 - k * 0.8)); c.arc(x, y, 4, 0, 2 * math.pi); c.fill()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
    x0 = WALL_R
    # stone chimney breast = right wall
    c.set_source_rgb(*rgb('#4a4450')); c.rectangle(x0 - 40, 640, W - x0 + 60, GROUND - 640); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(4)
    for k, yy in enumerate(range(660, GROUND, 70)):
        c.move_to(x0 - 40, yy); c.line_to(W, yy); c.stroke()
        for xx in range(int(x0) - 40 + (45 if k % 2 else 0), W, 90): c.move_to(xx, yy - 70); c.line_to(xx, yy); c.stroke()
    # mantel shelf with stockings + a clock
    c.set_source_rgb(*rgb('#5a3e2a')); c.rectangle(x0 - 70, 1010, W - x0 + 90, 30); c.fill()
    c.set_source_rgb(*rgb('#3a2a22')); rrect(c, x0 + 40, 930, 70, 80, 10); c.fill()
    c.set_source_rgb(*rgb('#d8d0c0')); c.arc(x0 + 75, 962, 22, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a2228')); c.set_line_width(4); c.move_to(x0 + 75, 962); c.line_to(x0 + 75, 946); c.stroke(); c.move_to(x0 + 75, 962); c.line_to(x0 + 88, 966); c.stroke()
    for k, col in enumerate(('#a83a44', '#2e6a52')):
        sx = x0 - 40 + k * 110; sw = 3 * math.sin(t * 2 + k)
        c.set_source_rgb(*rgb(col)); c.save(); c.translate(sx, 1040); c.rotate(sw * 0.01)
        c.rectangle(0, 0, 44, 90); c.fill(); rrect(c, -22, 70, 66, 40, 18); c.fill()
        c.set_source_rgb(*rgb('#e8e4dc')); c.rectangle(-4, 0, 52, 20); c.fill(); c.restore()
    # firebox at the floor, its mouth facing left (where the hot blasts come from)
    c.set_source_rgb(*rgb('#2e2a32')); rrect(c, x0 - 50, GROUND - 360, W - x0 + 70, 360, 26); c.fill()
    c.set_source_rgb(*rgb('#120c10')); c.move_to(x0 - 30, GROUND); c.line_to(x0 - 30, GROUND - 220); c.curve_to(x0 - 30, GROUND - 320, W, GROUND - 320, W, GROUND - 220); c.line_to(W, GROUND); c.close_path(); c.fill()
    g = 0.45 + 0.55 * min(1, P * 1.4)
    c.set_source_rgb(*rgb('#4a2a1a')); rrect(c, x0 - 10, GROUND - 46, 200, 34, 14); c.fill()   # logs
    c.set_source_rgb(*rgb('#3a2014')); rrect(c, x0 + 30, GROUND - 70, 160, 30, 14); c.fill()
    for i in range(5):   # flames (muted), bigger during a blast
        fx = x0 + 10 + i * 40; fh = (70 + 40 * math.sin(t * 7 + i * 1.7)) * g
        c.set_source_rgba(0.78, 0.28, 0.12, 0.85); c.move_to(fx - 22, GROUND - 56); c.curve_to(fx - 22, GROUND - 56 - fh * 0.6, fx, GROUND - 56 - fh * 0.8, fx + 2, GROUND - 56 - fh); c.curve_to(fx + 6, GROUND - 56 - fh * 0.6, fx + 22, GROUND - 56 - fh * 0.5, fx + 22, GROUND - 56); c.close_path(); c.fill()
        fh2 = fh * 0.55; c.set_source_rgba(0.95, 0.62, 0.25, 0.8); c.move_to(fx - 11, GROUND - 56); c.curve_to(fx - 11, GROUND - 56 - fh2 * 0.6, fx, GROUND - 56 - fh2 * 0.8, fx + 1, GROUND - 56 - fh2); c.curve_to(fx + 3, GROUND - 56 - fh2 * 0.6, fx + 11, GROUND - 56 - fh2 * 0.5, fx + 11, GROUND - 56); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#2a2228')); c.rectangle(x0 - 44, GROUND - 16, 60, 16); c.fill()   # hearth step

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); P = BP[fi]
    c.save(); c.translate(rng.uniform(-1.5, 1.5) * P, 0)
    draw_bg(c, t)
    melted = T_FAIL is not None and t >= T_FAIL
    p = FRZ[fi] / 100
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        if melted: k = ease((t - T_FAIL) / 0.25); gy = lerp(GYS[int(T_FAIL * FPS)], GROUND - R, k)
        h = max(0, GROUND - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, GROUND + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    mix = lambda a, b: '#%02x%02x%02x' % tuple(int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), min(1, p) * 0.5)) for i in (1, 3, 5))
    skin = (mix('#ffd36b', '#ff9a5a'), mix('#ff8a1f', '#e8501a'), mix('#c45a00', '#9a2a00'))
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if INB[fi] or melted or p > 0.7 else 'worried')
    draw_dryer(c, t, fi)
    # melt puddle: flatten after the fail, re-form just before the claw grabs
    sq = 0.0
    if melted and not END.carried(t):
        down = ease((t - T_FAIL) / 0.45); upk = ease((t - (END.T_GRAB - 0.45)) / 0.4)
        sq = 0.62 * down * (1 - upk)
        if sq > 0.02:
            c.set_source_rgba(*rgb(skin[1]), 0.85); c.save(); c.translate(gx, GROUND - 4); c.scale(R * (1 + 1.6 * sq), 14 * sq + 2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        gy = gy + R * sq * 0.95
    draw_blob(c, t, gx, gy, mood, sq, R=R, skin=skin, dizzy=melted and t > T_FAIL + 0.6)
    # drips when hot
    if not END.carried(t) and not melted and p > 0.35:
        for i in range(2):
            k = (t * 1.6 + i * 0.5) % 1; dx = gx + (-0.5 + i) * R * 0.9
            c.set_source_rgba(*rgb(skin[1]), 0.9 * (1 - k)); c.arc(dx, gy + R * 0.7 + k * 40, 7, 0, 2 * math.pi); c.fill()
    if INB[fi] and f % 4 == 0 and not END.carried(t) and not melted: PS.spawn(gx + rng.uniform(-30, 30), gy - R * 0.6, 1, (0.85, 0.85, 0.9), 110, 0.7, grav=-150, r=8)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(max(FRZ[:e + 1])), 'final', round(FRZ[e]), 'dur', S.DUR, [round(FRZ[min(e, int((S.T_START + k) * FPS))]) for k in range(13)]); sys.exit()
    run(S, render)
