"""2026-12-23 v2 — TEMPERATURE – MELT %: the GIANT ESPRESSO MACHINE (based on 2026-12-18 v2 forge). A little coffee shop at night;
a giant chrome espresso machine on the right blasts seeded-random bursts of hot steam from its wand along the counter
(reach + strength + length vary). Gloop is a passive rigid ball bouncing between an open giant milk fridge (left wall, cold)
and the machine. Inside the steam MELT rises (faster deep in it), outside it cools slowly — faster next to the fridge.
The blasts also push him left a little. 100% = melted into a puddle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant espresso machine'
SEED = int(os.environ.get('SEED', 12))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = "THE ESPRESSO MACHINE?"; S.HOOK2_SIZE = 72; S.FAIL_WORD = 'MELTED!'; S.FAIL_SIZE = 150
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
S.events = [[0.05, 'whoosh'], [0.05, 'sizzle']]
for b in BL:
    if b['t'] < S.T_RES and b['s'] > 0.75: S.events.append([max(0, b['t']) + 0.2, 'sizzle'])
for b in BL:
    if b['t'] < S.T_RES: S.events.append([max(0, b['t']), 'whoosh'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_FAIL: S.events += [[T_FAIL, 'sizzle'], [T_FAIL + 0.1, 'splash'], [T_FAIL + 0.95, 'pop']]
S.AMB = {'drone': 52, 'wind': 0.02}

def draw_bar(c, t, f):
    p = FRZ[f]; up = f > 0 and FRZ[f] > FRZ[f - 1]
    bx = bar(c, p / 100, f'MELT {int(p)}%', bad_col(p / 100), 0.12 if up else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb04a'))   # drop icon
    c.move_to(0, -30); c.curve_to(14, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -14, -10, 0, -30); c.fill()
    c.restore()
S.draw_bar = draw_bar

def draw_bg(c, t):
    # little coffee shop at night: tiled wall, menu chalkboard, shelf of cups, a round window with snow, wooden counter top
    c.set_source_rgb(*rgb('#1c1a24')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(1, 1, 1, 0.035); c.set_line_width(2)
    for k, yy in enumerate(range(HEAD + 20, GROUND, 46)):   # subway tiles
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for xx in range(-50 + (46 if k % 2 else 0), W, 92): c.move_to(xx, yy); c.line_to(xx, yy + 46); c.stroke()
    # chalkboard menu
    c.set_source_rgb(*rgb('#4a3424')); rrect(c, 250, 450, 400, 260, 10); c.fill()
    c.set_source_rgb(*rgb('#1e2a26')); rrect(c, 264, 464, 372, 232, 6); c.fill()
    c.set_source_rgba(0.9, 0.92, 0.88, 0.55); c.set_line_width(4)
    for k in range(4):
        y = 510 + k * 48; c.move_to(290, y); c.line_to(290 + 150 + (k * 37) % 70, y); c.stroke()
        c.move_to(560, y); c.line_to(610, y); c.stroke()
    # cup shelf
    c.set_source_rgb(*rgb('#4a3424')); c.rectangle(240, 900, 420, 16); c.fill()
    for k in range(6):
        x = 270 + k * 66; col = ('#d8d2c4', '#7a9ab0', '#c87a6a')[k % 3]
        c.set_source_rgb(*rgb(col)); c.move_to(x, 900); c.line_to(x - 4, 852); c.line_to(x + 44, 852); c.line_to(x + 40, 900); c.close_path(); c.fill()
        c.set_line_width(6); c.arc(x + 46, 876, 12, -1.4, 1.4); c.stroke()
    # round window with snow (moon light)
    c.set_source_rgb(*rgb('#0e1428')); c.arc(460, 1120, 110, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(460, 1120, 110, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*rgb('#d8d4bc')); c.arc(510, 1070, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3448')); c.rectangle(340, 1180, 240, 60); c.fill()
    for i in range(9):
        y = 1010 + ((i * 0.11 + t * 0.12) % 1) * 220; x = 360 + (i * 41) % 200 + 5 * math.sin(t + i)
        c.set_source_rgba(1, 1, 1, 0.6); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#4a3424')); c.set_line_width(14); c.arc(460, 1120, 112, 0, 2 * math.pi); c.stroke()
    c.set_line_width(8); c.move_to(460, 1010); c.line_to(460, 1230); c.stroke(); c.move_to(350, 1120); c.line_to(570, 1120); c.stroke()
    # pendant lamp (the one quiet light)
    c.set_source_rgb(*rgb('#0e0c12')); c.set_line_width(4); c.move_to(700, HEAD); c.line_to(700, 560); c.stroke()
    c.set_source_rgb(*rgb('#3a3640')); c.move_to(660, 600); c.line_to(680, 560); c.line_to(720, 560); c.line_to(740, 600); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f0d8a0')); c.arc(700, 602, 14, 0, math.pi); c.fill()
    # wooden counter top (the floor he bounces on)
    c.set_source_rgb(*rgb('#5a3a28')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(3)
    for yy in range(GROUND + 40, H, 60): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgb(*rgb('#7a5238')); c.rectangle(0, GROUND, W, 12); c.fill()
    # coffee bean scatter on the counter
    c.set_source_rgb(*rgb('#2a1810'))
    for i in range(14):
        x = (i * 151 + 40) % W; y = GROUND + 50 + (i * 83) % (H - GROUND - 80)
        c.save(); c.translate(x, y); c.rotate(i); c.scale(12, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # left wall: open giant milk fridge (the cold side) with milk bottles + cold mist
    c.set_source_rgb(*rgb('#c8ccd4')); c.rectangle(-20, 820, WALL_L + 20, GROUND - 820); c.fill()
    c.set_source_rgb(*rgb('#9ab8d0')); c.rectangle(-10, 840, WALL_L - 4, GROUND - 860); c.fill()
    for yy in (1060, 1320):
        c.set_source_rgb(*rgb('#dce4ec')); c.rectangle(-10, yy, WALL_L - 4, 10); c.fill()
        for k in range(2):
            bx = 18 + k * 64
            c.set_source_rgb(*rgb('#f4f4f0')); rrect(c, bx, yy - 140, 50, 140, 10); c.fill(); c.rectangle(bx + 14, yy - 170, 22, 34); c.fill()
            c.set_source_rgb(*rgb('#4a8ad0')); c.rectangle(bx + 12, yy - 176, 26, 10); c.fill(); c.rectangle(bx, yy - 90, 50, 26); c.fill()
    c.set_source_rgb(*rgb('#8a909c')); c.rectangle(WALL_L - 14, 820, 14, GROUND - 820); c.fill()
    for i in range(5):   # cold mist rolling out
        k = (t * 0.45 + i / 5) % 1; c.set_source_rgba(0.8, 0.92, 1, 0.24 * (1 - k)); c.set_line_width(5)
        x = WALL_L + 6 + k * 100; y = 1250 + i * 66; c.move_to(x, y); c.curve_to(x + 15, y - 12, x + 30, y + 12, x + 45, y); c.stroke()

def ladle_k(t):   # the steam valve knob turns at the start of each blast
    for b in BL:
        if b['t'] - 0.4 <= t < b['t'] + b['d']: return clamp((t - b['t'] + 0.4) / 0.4, 0, 1) if t < b['t'] else 1 - 0.3 * min(1, (t - b['t']) / b['d'])
    return 0.0

def draw_dryer(c, t, f):   # giant chrome espresso machine on the right; its steam wand blasts hot steam along the counter
    P, reach = BP[f], BR[f]
    edge = WALL_R - reach
    if P > 0.03:
        for i in range(6):
            k = i / 5; y = GROUND - 60 - k * 380
            c.set_source_rgba(0.95, 0.95, 1, 0.07 * P * (1.2 - k))
            c.save(); c.translate(WALL_R - reach * 0.5, y); c.scale(reach * 0.55 + 30, 110 - k * 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        for i in range(20):   # steam puffs streaming left
            k = (t * (1.8 + P) + i / 20) % 1; y = GROUND - 50 - (i * 67) % 340 + 14 * math.sin(k * 6 + i) - k * 40
            x = lerp(WALL_R - 20, edge, k)
            c.set_source_rgba(1, 1, 1, 0.42 * P * (1 - k * 0.85)); c.arc(x, y, 14 + 26 * k, 0, 2 * math.pi); c.fill()
    x0 = WALL_R
    # machine body = right wall
    c.set_source_rgb(*rgb('#8a8e98')); c.rectangle(x0 - 30, 700, W - x0 + 50, GROUND - 700); c.fill()
    c.set_source_rgb(*rgb('#b0b4bc')); c.rectangle(x0 - 30, 700, 26, GROUND - 700); c.fill()   # chrome highlight edge
    c.set_source_rgb(*rgb('#a02a2a')); c.rectangle(x0 - 30, 700, W - x0 + 50, 70); c.fill()   # red top band
    c.set_source_rgb(*rgb('#5a5e68')); c.rectangle(x0 - 50, 680, W - x0 + 70, 24); c.fill()   # cup tray on top
    for k in range(3):
        c.set_source_rgb(*rgb('#e8e2d4')); cx = x0 + 10 + k * 56; c.move_to(cx, 680); c.line_to(cx - 4, 640); c.line_to(cx + 40, 640); c.line_to(cx + 36, 680); c.close_path(); c.fill()
    # pressure gauge
    c.set_source_rgb(*rgb('#2a2a30')); c.arc(x0 + 100, 880, 52, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#f0ece0')); c.arc(x0 + 100, 880, 42, 0, 2 * math.pi); c.fill()
    ang = math.pi * (0.85 + 0.9 * min(1, P * 1.2)) + 0.05 * math.sin(t * 20) * P
    c.set_source_rgb(*rgb('#c83a2a')); c.set_line_width(5); c.move_to(x0 + 100, 880); c.line_to(x0 + 100 + 34 * math.cos(ang), 880 + 34 * math.sin(ang)); c.stroke()
    # group head + portafilter
    c.set_source_rgb(*rgb('#5a5e68')); c.rectangle(x0 + 40, 1010, 120, 60); c.fill()
    c.set_source_rgb(*rgb('#2a2a30')); c.rectangle(x0 + 20, 1070, 160, 30); c.fill(); c.rectangle(x0 - 60, 1076, 90, 18); c.fill()
    # drip tray
    c.set_source_rgb(*rgb('#4a4e58')); c.rectangle(x0 - 30, GROUND - 60, W - x0 + 50, 60); c.fill()
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3)
    for xx in range(int(x0) - 20, W, 20): c.move_to(xx, GROUND - 56); c.line_to(xx, GROUND - 6); c.stroke()
    # valve knob + steam wand pointing down-left to the counter
    lk = ladle_k(t)
    c.save(); c.translate(x0 + 60, 1200); c.rotate(lk * 1.6)
    c.set_source_rgb(*rgb('#1e1e24')); c.arc(0, 0, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c83a2a')); c.rectangle(-8, -40, 16, 80); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#c0c4cc')); c.set_line_width(22); c.move_to(x0 + 20, 1260); c.line_to(x0 - 20, 1300); c.line_to(x0 - 20, GROUND - 150); c.stroke()
    c.set_source_rgb(*rgb('#6a6e78')); rrect(c, x0 - 34, GROUND - 160, 28, 30, 6); c.fill()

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
