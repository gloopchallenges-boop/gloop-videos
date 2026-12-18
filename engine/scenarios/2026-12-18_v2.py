"""2026-12-18 v2 — TEMPERATURE – MELT %: the BLACKSMITH'S FORGE (based on 2026-12-12 v3 sauna). A village blacksmith's forge
at night; giant leather bellows pump the brick forge on the right, blasting seeded-random bursts of scorching air along the
floor (reach + strength + length vary). Gloop is a passive rigid ball (Ball) bouncing between an open snowy stable door (left
wall, cold) and the forge (right wall). Inside the blast MELT rises (faster deep in it), outside it cools slowly — faster
next to the door. The blasts also push him left a little. 100% = melted into a puddle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the blacksmith’s forge'
SEED = int(os.environ.get('SEED', 12))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = "THE BLACKSMITH'S FORGE?"; S.HOOK2_SIZE = 70; S.FAIL_WORD = 'MELTED!'; S.FAIL_SIZE = 150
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
S.AMB = {'drone': 55, 'wind': 0.025}

def draw_bar(c, t, f):
    p = FRZ[f]; up = f > 0 and FRZ[f] > FRZ[f - 1]
    bx = bar(c, p / 100, f'MELT {int(p)}%', bad_col(p / 100), 0.12 if up else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb04a'))   # drop icon
    c.move_to(0, -30); c.curve_to(14, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -14, -10, 0, -30); c.fill()
    c.restore()
S.draw_bar = draw_bar

def draw_bg(c, t):
    # village blacksmith's forge at night: rough stone walls, timber beams, tools hanging on a rack, a small arched window, packed-earth floor
    c.set_source_rgb(*rgb('#221c20')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k, yy in enumerate(range(HEAD + 30, GROUND, 70)):   # rough stone courses
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for xx in range(-40 + (60 if k % 2 else 0), W, 120): c.move_to(xx, yy); c.line_to(xx, yy + 70); c.stroke()
    c.set_source_rgb(*rgb('#3a2a20'))   # timber beams
    c.rectangle(0, 440, W, 34); c.fill(); c.rectangle(140, 474, 26, GROUND - 474); c.fill()
    # arched window with snowy night
    c.set_source_rgb(*rgb('#0e1428')); c.move_to(420, 820); c.line_to(420, 680); c.arc(510, 680, 90, math.pi, 2 * math.pi); c.line_to(600, 820); c.close_path(); c.fill()
    c.save(); c.move_to(420, 820); c.line_to(420, 680); c.arc(510, 680, 90, math.pi, 2 * math.pi); c.line_to(600, 820); c.close_path(); c.clip()
    c.set_source_rgb(*rgb('#3a4660')); c.rectangle(420, 790, 180, 30); c.fill()
    for i in range(8):
        y = 590 + ((i * 0.125 + t * 0.12) % 1) * 230; x = 430 + (i * 47) % 160 + 5 * math.sin(t + i)
        c.set_source_rgba(1, 1, 1, 0.55); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#3a2a20')); c.set_line_width(10); c.move_to(510, 590); c.line_to(510, 820); c.stroke(); c.move_to(420, 720); c.line_to(600, 720); c.stroke()
    # tool rack: tongs, hammers, horseshoes
    c.set_source_rgb(*rgb('#4a3424')); c.rectangle(250, 980, 520, 18); c.fill()
    c.set_source_rgb(*rgb('#55525c')); c.set_line_width(7)
    for k, xx in enumerate((300, 380, 470, 560, 650, 720)):
        if k % 3 == 0: c.move_to(xx, 998); c.line_to(xx - 8, 1150); c.stroke(); c.move_to(xx + 8, 998); c.line_to(xx + 16, 1150); c.stroke()   # tongs
        elif k % 3 == 1: c.move_to(xx, 998); c.line_to(xx, 1120); c.stroke(); rrect(c, xx - 22, 1110, 44, 26, 4); c.fill()   # hammer
        else: c.arc(xx, 1040, 24, 0.3, math.pi - 0.3); c.set_line_width(10); c.stroke(); c.set_line_width(7)   # horseshoe
    # water trough + coal sacks along the back wall
    c.set_source_rgb(*rgb('#3a2a20')); c.rectangle(420, 1250, 240, 26); c.fill()
    c.set_source_rgb(*rgb('#2a3448')); c.rectangle(430, 1226, 220, 24); c.fill()
    for (sx, sh) in ((700, 90), (770, 70)):
        c.set_source_rgb(*rgb('#4a4038')); c.move_to(sx - 34, 1276); c.curve_to(sx - 40, 1276 - sh, sx + 40, 1276 - sh, sx + 34, 1276); c.close_path(); c.fill()
    # hanging lantern (the one quiet light)
    c.set_source_rgb(*rgb('#1a120e')); c.set_line_width(4); c.move_to(320, 474); c.line_to(320, 560); c.stroke()
    c.set_source_rgb(*rgb('#e8c890')); rrect(c, 302, 560, 36, 46, 6); c.fill()
    c.set_source_rgb(*rgb('#2a2228')); c.rectangle(298, 556, 44, 8); c.fill(); c.rectangle(298, 602, 44, 8); c.fill()
    # packed-earth floor
    c.set_source_rgb(*rgb('#3a2c24')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25)
    for i in range(18): c.arc((i * 137) % W, GROUND + 40 + (i * 71) % (H - GROUND - 60), 6 + i % 4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#4a3a2e')); c.rectangle(0, GROUND, W, 10); c.fill()
    # left wall: open stable door with the snowy night outside (the cold side) + a quench barrel
    c.set_source_rgb(*rgb('#0e1428')); c.rectangle(-20, 860, WALL_L + 20, GROUND - 860); c.fill()
    c.save(); c.rectangle(-20, 860, WALL_L + 20, GROUND - 860); c.clip()
    for i in range(12):
        y = 860 + ((i * 0.083 + t * 0.2) % 1) * (GROUND - 860); x = 10 + (i * 53) % (WALL_L - 20)
        c.set_source_rgba(1, 1, 1, 0.6); c.arc(x, y, 3.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a4660')); c.rectangle(-20, GROUND - 50, WALL_L + 20, 50); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#4a3424')); c.set_line_width(16); c.rectangle(-20, 860, WALL_L + 12, GROUND - 860); c.stroke()
    c.set_source_rgb(*rgb('#d8e0ec')); c.move_to(WALL_L - 4, GROUND); c.curve_to(WALL_L + 20, GROUND - 30, WALL_L + 60, GROUND - 6, WALL_L + 80, GROUND); c.close_path(); c.fill()
    for i in range(5):   # cold air wisps drifting in
        k = (t * 0.45 + i / 5) % 1; c.set_source_rgba(0.75, 0.88, 1, 0.22 * (1 - k)); c.set_line_width(4)
        x = WALL_L + 6 + k * 90; y = 1240 + i * 70; c.move_to(x, y); c.curve_to(x + 15, y - 12, x + 30, y + 12, x + 45, y); c.stroke()

def ladle_k(t):   # the giant bellows squeeze shut at the start of each blast
    for b in BL:
        if b['t'] - 0.4 <= t < b['t'] + b['d']: return clamp((t - b['t'] + 0.4) / 0.4, 0, 1) if t < b['t'] else 1 - 0.3 * min(1, (t - b['t']) / b['d'])
    return 0.0

def draw_dryer(c, t, f):   # the giant brick forge on the right + blasts of scorching air rolling out along the floor
    P, reach = BP[f], BR[f]
    edge = WALL_R - reach
    if P > 0.03:
        for i in range(6):
            k = i / 5; y = GROUND - 60 - k * 380
            c.set_source_rgba(1, 0.55, 0.25, 0.08 * P * (1.2 - k))
            c.save(); c.translate(WALL_R - reach * 0.5, y); c.scale(reach * 0.55 + 30, 110 - k * 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        for i in range(18):   # heat-shimmer streaks + sparks streaming left
            k = (t * (1.8 + P) + i / 18) % 1; y = GROUND - 50 - (i * 67) % 360 + 14 * math.sin(k * 6 + i)
            x = lerp(WALL_R - 30, edge, k)
            c.set_source_rgba(1, 0.7, 0.4, 0.3 * P * (1 - k * 0.8)); c.set_line_width(5); c.move_to(x, y); c.curve_to(x - 20, y - 10, x - 40, y + 10, x - 60, y); c.stroke()
            if i % 3 == 0: c.set_source_rgba(1, 0.85, 0.4, 0.8 * P * (1 - k)); c.arc(x - 10, y - 20, 4, 0, 2 * math.pi); c.fill()
    x0 = WALL_R
    # brick forge = right wall, with a chimney hood
    c.set_source_rgb(*rgb('#6a3a2e')); c.rectangle(x0 - 40, 760, W - x0 + 60, GROUND - 760); c.fill()
    c.set_source_rgba(0, 0, 0, 0.28); c.set_line_width(3)
    for k, yy in enumerate(range(800, GROUND, 40)):
        c.move_to(x0 - 40, yy); c.line_to(W, yy); c.stroke()
        for xx in range(int(x0) - 40 + (40 if k % 2 else 0), W, 80): c.move_to(xx, yy - 40); c.line_to(xx, yy); c.stroke()
    c.set_source_rgb(*rgb('#2e2a30')); c.move_to(x0 - 90, 760); c.line_to(W + 20, 760); c.line_to(W + 20, 600); c.line_to(x0 + 30, 600); c.close_path(); c.fill()   # hood
    c.rectangle(x0 + 30, HEAD, 130, 600 - HEAD); c.fill()   # chimney
    # firepit opening with glowing coals
    g = 0.5 + 0.5 * min(1, P * 1.4)
    c.set_source_rgb(*rgb('#140c0c')); rrect(c, x0 - 50, GROUND - 330, 200, 170, 14); c.fill()
    for i in range(7):
        cx = x0 - 30 + i * 26; cy = GROUND - 180 - (i % 2) * 10
        c.set_source_rgba(0.95, 0.4 + 0.2 * g * ((i + int(t * 6)) % 2), 0.1, 0.6 + 0.4 * g); c.arc(cx, cy, 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 0.75, 0.3, 0.5 * g)
    for i in range(3):
        fl = 30 + 30 * g + 10 * math.sin(t * 9 + i * 2); c.move_to(x0 - 20 + i * 50, GROUND - 190); c.curve_to(x0 - 10 + i * 50, GROUND - 190 - fl, x0 + 10 + i * 50, GROUND - 200 - fl, x0 + 20 + i * 50, GROUND - 190); c.fill()
    # giant leather bellows on the forge side, squeezing on each blast
    lk = ladle_k(t); hgt = 120 - 70 * lk
    c.save(); c.translate(x0 + 40, GROUND - 470)
    c.set_source_rgb(*rgb('#5a3a22')); c.move_to(-110, 0); c.line_to(80, -20); c.line_to(80, 20); c.close_path(); c.fill()   # bottom board
    c.set_source_rgb(*rgb('#7a4a2e')); c.move_to(-110, 0); c.line_to(80, -20 - hgt); c.line_to(80, -20); c.close_path(); c.fill()   # leather
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)
    for k in (0.33, 0.66): c.move_to(-110 + 190 * k, -20 * k); c.line_to(-110 + 190 * k, -20 * k - hgt * k); c.stroke()   # folds
    c.set_source_rgb(*rgb('#5a3a22')); c.move_to(-110, 0); c.line_to(90, -26 - hgt); c.line_to(90, -10 - hgt); c.close_path(); c.fill()   # top board
    c.set_source_rgb(*rgb('#3a2418')); c.set_line_width(12); c.move_to(80, -20 - hgt); c.line_to(170, -60 - hgt); c.stroke()   # handle
    c.set_source_rgb(*rgb('#55525c')); c.move_to(-110, -6); c.line_to(-150, 6); c.line_to(-110, 10); c.close_path(); c.fill()   # nozzle into the fire
    c.restore()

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
