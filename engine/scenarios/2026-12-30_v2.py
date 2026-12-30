"""2026-12-30 v2 — TEMPERATURE – MELT %: the GIANT STEAM IRON (reskin of 2026-12-23 v2 espresso machine). A laundry room at
night; a giant teal steam iron stands on its heel on the right with its chrome soleplate facing left and blasts seeded-random
bursts of hot steam along the lino floor (reach + strength + length vary). Gloop is a passive rigid ball bouncing between a
stack of laundry baskets with a little desk fan on top (left wall, cool side) and the iron. Inside the steam MELT rises
(faster deep in it), outside it cools slowly — faster next to the fan. The blasts also push him left a little.
100% = melted into a puddle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant steam iron'
SEED = int(os.environ.get('SEED', 12))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = "THE GIANT STEAM IRON?"; S.HOOK2_SIZE = 76; S.FAIL_WORD = 'MELTED!'; S.FAIL_SIZE = 150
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
    # laundry room at night: tiled wall, little moonlit window, shelf of detergent bottles, a clothesline with socks + a shirt, checker lino floor
    c.set_source_rgb(*rgb('#1a1e26')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(1, 1, 1, 0.035); c.set_line_width(2)
    for yy in range(HEAD + 20, GROUND, 60): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    for xx in range(0, W, 60): c.move_to(xx, HEAD); c.line_to(xx, GROUND); c.stroke()
    # small window with moon
    c.set_source_rgb(*rgb('#0e1428')); c.rectangle(320, 450, 240, 200); c.fill()
    c.set_source_rgb(*rgb('#d8d4bc')); c.arc(500, 500, 24, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3448')); c.move_to(320, 650); c.line_to(320, 600); c.line_to(400, 580); c.line_to(480, 610); c.line_to(560, 590); c.line_to(560, 650); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a4e5a')); c.set_line_width(12); c.rectangle(320, 450, 240, 200); c.stroke()
    c.set_line_width(6); c.move_to(440, 450); c.line_to(440, 650); c.stroke()
    # clothesline with socks + a shirt swaying
    c.set_source_rgb(*rgb('#8a8e98')); c.set_line_width(3); c.move_to(0, 760); c.curve_to(300, 800, 600, 800, W, 760); c.stroke()
    for k, (x, col, kind) in enumerate(((240, '#c86a6a', 'sock'), (330, '#6a8ab8', 'sock'), (470, '#d8d2c4', 'shirt'), (640, '#7aa880', 'sock'))):
        sw = 0.05 * math.sin(t * 1.3 + k); y = 790
        c.save(); c.translate(x, y); c.rotate(sw); c.set_source_rgb(*rgb(col))
        if kind == 'sock':
            c.rectangle(-16, 0, 32, 90); c.fill(); c.save(); c.translate(6, 96); c.scale(30, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        else:
            c.move_to(-70, 0); c.line_to(70, 0); c.line_to(100, 50); c.line_to(70, 64); c.line_to(60, 40); c.line_to(60, 150); c.line_to(-60, 150); c.line_to(-60, 40); c.line_to(-70, 64); c.line_to(-100, 50); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8b090')); c.rectangle(-4, -8, 8, 16); c.fill()   # peg
        c.restore()
    # shelf of detergent bottles
    c.set_source_rgb(*rgb('#4a3a2c')); c.rectangle(260, 1080, 400, 16); c.fill()
    for k, col in enumerate(('#4a8ad0', '#7ac0a0', '#d87a9a', '#e8e0c8', '#8a7ad8')):
        x = 280 + k * 76; hgt = 90 + (k % 2) * 30
        c.set_source_rgb(*rgb(col)); rrect(c, x, 1080 - hgt, 54, hgt, 10); c.fill(); c.rectangle(x + 18, 1080 - hgt - 18, 18, 20); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5); c.rectangle(x + 8, 1080 - hgt + 30, 38, 26); c.fill()
    # pendant bulb (the one quiet light)
    c.set_source_rgb(*rgb('#0e0c12')); c.set_line_width(4)
    c.move_to(150, HEAD); c.line_to(150, 560); c.stroke()
    c.set_source_rgb(*rgb('#f0d8a0')); c.arc(150, 575, 16, 0, 2 * math.pi); c.fill()
    # checker lino floor
    c.set_source_rgb(*rgb('#3a3e4a')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#2a2d36'))
    for r_, yy in enumerate(range(GROUND, H, 70)):
        for xx in range((r_ % 2) * 70, W, 140): c.rectangle(xx, yy, 70, 70); c.fill()
    c.set_source_rgb(*rgb('#5a5e6a')); c.rectangle(0, GROUND, W, 10); c.fill()
    # left wall: stack of white laundry baskets with folded towels, a little desk fan on top blowing cool air (the cool side)
    for k, yy in enumerate(range(GROUND - 150, 870, -150)):
        c.set_source_rgb(*rgb(('#7ab0d8', '#e0a0b0', '#a0d0a8', '#e8e0c8', '#b0a0e0')[k % 5])); rrect(c, -10, yy - 26, WALL_L, 40, 10); c.fill()   # towel
        c.set_source_rgb(*rgb('#d8dce4')); c.rectangle(-20, yy, WALL_L + 6, 146); c.fill()
        c.set_source_rgb(*rgb('#a8aeb8'))
        for xx in range(4, int(WALL_L) - 10, 30):
            for yy2 in range(yy + 20, yy + 130, 36): rrect(c, xx, yy2, 18, 24, 4); c.fill()
    fx, fy = WALL_L - 70, 872
    c.set_source_rgb(*rgb('#c8ccd4')); c.rectangle(fx - 6, fy, 12, 90); c.fill(); c.rectangle(fx - 40, fy + 84, 80, 14); c.fill()
    c.set_source_rgb(*rgb('#8a909c')); c.arc(fx, fy, 56, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8dce4'))
    for b in range(3):
        a = t * 18 + b * 2.094; c.save(); c.translate(fx, fy); c.rotate(a); c.scale(48, 14); c.arc(0.5, 0, 0.5, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#5a5e6a')); c.arc(fx, fy, 10, 0, 2 * math.pi); c.fill()
    for i in range(5):   # cool breeze lines
        k = (t * 0.6 + i / 5) % 1; c.set_source_rgba(0.75, 0.9, 1, 0.28 * (1 - k)); c.set_line_width(5)
        x = WALL_L + 6 + k * 120; y = 1180 + i * 80; c.move_to(x, y); c.curve_to(x + 15, y - 12, x + 30, y + 12, x + 45, y); c.stroke()

def ladle_k(t):   # the steam button on the handle is pressed at the start of each blast
    for b in BL:
        if b['t'] - 0.3 <= t < b['t'] + b['d']: return 1.0
    return 0.0

def draw_dryer(c, t, f):   # giant steam iron standing on its heel on the right; soleplate faces left and blasts hot steam along the floor
    P, reach = BP[f], BR[f]
    edge = WALL_R - reach
    if P > 0.03:
        for i in range(6):
            k = i / 5; y = GROUND - 60 - k * 380
            c.set_source_rgba(0.95, 0.95, 1, 0.07 * P * (1.2 - k))
            c.save(); c.translate(WALL_R - reach * 0.5, y); c.scale(reach * 0.55 + 30, 110 - k * 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        for i in range(20):
            k = (t * (1.8 + P) + i / 20) % 1; y = GROUND - 50 - (i * 67) % 340 + 14 * math.sin(k * 6 + i) - k * 40
            x = lerp(WALL_R - 20, edge, k)
            c.set_source_rgba(1, 1, 1, 0.42 * P * (1 - k * 0.85)); c.arc(x, y, 14 + 26 * k, 0, 2 * math.pi); c.fill()
    x0 = WALL_R
    TOP = 640
    # plastic shell (teal) behind the soleplate, tapering to the iron tip at the top
    c.set_source_rgb(*rgb('#2a8a9a')); c.move_to(x0 - 4, GROUND); c.line_to(x0 - 4, TOP + 60); c.curve_to(x0 + 10, TOP, x0 + 60, TOP - 20, x0 + 90, TOP + 40)
    c.line_to(W + 20, TOP + 300); c.line_to(W + 20, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3aa8b8')); c.move_to(x0 + 40, GROUND - 40); c.line_to(x0 + 40, TOP + 120); c.curve_to(x0 + 60, TOP + 80, x0 + 90, TOP + 90, x0 + 110, TOP + 130); c.line_to(x0 + 110, GROUND - 40); c.close_path(); c.fill()
    # water tank window
    c.set_source_rgba(0.75, 0.9, 1, 0.5); rrect(c, x0 + 60, 1050, 60, 260, 20); c.fill()
    c.set_source_rgba(0.5, 0.75, 0.95, 0.6); rrect(c, x0 + 60, 1180 + 6 * math.sin(t * 2), 60, 130 - 6 * math.sin(t * 2), 20); c.fill()
    # handle loop on the right edge + steam button
    c.set_source_rgb(*rgb('#1e5a66')); c.set_line_width(40); c.move_to(x0 + 150, 860); c.curve_to(W + 10, 880, W + 10, 1300, x0 + 150, 1340); c.stroke()
    lk = ladle_k(t)
    c.set_source_rgb(*rgb('#e8e4d8')); rrect(c, x0 + 150 + 10 * lk, 900, 34, 46, 8); c.fill()
    # temperature dial
    c.set_source_rgb(*rgb('#e8e4d8')); c.arc(x0 + 90, 1420, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c83a2a')); c.set_line_width(6); c.move_to(x0 + 90, 1420); c.line_to(x0 + 90 + 26 * math.cos(-0.6), 1420 + 26 * math.sin(-0.6)); c.stroke()
    # heel rest on the floor
    c.set_source_rgb(*rgb('#1e5a66')); c.rectangle(x0 - 10, GROUND - 30, W - x0 + 30, 30); c.fill()
    # chrome soleplate facing left with steam holes
    c.set_source_rgb(*rgb('#a8acb6')); c.move_to(x0 - 30, GROUND); c.line_to(x0 - 30, TOP + 70); c.curve_to(x0 - 20, TOP + 20, x0 + 10, TOP + 10, x0 + 20, TOP + 20); c.line_to(x0, TOP + 70); c.line_to(x0, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d0d4dc')); c.rectangle(x0 - 30, TOP + 80, 8, GROUND - TOP - 90); c.fill()
    glow = 0.25 + 0.6 * P
    for yy in range(GROUND - 60, GROUND - 440, -44):
        c.set_source_rgb(0.2 + 0.4 * glow, 0.2, 0.22); c.arc(x0 - 16, yy, 7, 0, 2 * math.pi); c.fill()
    # cord going off the bottom right
    c.set_source_rgb(*rgb('#202228')); c.set_line_width(12); c.move_to(W - 30, 1500); c.curve_to(W - 10, 1560, W - 60, 1640, W - 20, H); c.stroke()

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
