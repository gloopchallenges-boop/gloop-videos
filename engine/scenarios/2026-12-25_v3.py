"""2026-12-25 v3 — TEMPERATURE – MELT %: the CHRISTMAS OVEN (Christmas special; reskin of 2026-12-23 v2 espresso machine).
Farmhouse kitchen on Christmas night; a giant cream range on the right drops its oven door open (roast turkey inside) and
blasts roasting-hot air of varying reach along the floor; the open snowy back door on the left is the cool side. Skin elf.
Base notes follow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('elf')

SAY = 'the Christmas oven'
SEED = int(os.environ.get('SEED', 12))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = "THE CHRISTMAS OVEN?"; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'MELTED!'; S.FAIL_SIZE = 150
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
    # big farmhouse kitchen on Christmas night: plaster wall, holly garland, plate rack, window with snow + wreath, checker tile floor
    c.set_source_rgb(*rgb('#221c22')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#2a2228')); c.rectangle(0, 1180, W, GROUND - 1180); c.fill()   # wainscot
    c.set_source_rgb(*rgb('#3a2e30')); c.rectangle(0, 1170, W, 14); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for xx in range(30, W, 70): c.move_to(xx, 1190); c.line_to(xx, GROUND); c.stroke()
    # holly garland swags along the top with red bows
    for k in range(4):
        x0 = k * 270 - 20; c.set_source_rgb(*rgb('#1e4a30')); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, 420); c.curve_to(x0 + 90, 500, x0 + 180, 500, x0 + 270, 420); c.stroke()
        c.set_source_rgb(*rgb('#2a6040'))
        for j in range(7): c.arc(x0 + 20 + j * 38, 430 + 50 * math.sin(j / 6 * math.pi), 8, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#b0282e'))
        for sd in (-1, 1): c.save(); c.translate(x0 + 270 + sd * 16, 414); c.rotate(sd * 0.4); c.scale(20, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # plate rack with Christmas plates
    c.set_source_rgb(*rgb('#4a3424')); c.rectangle(250, 640, 420, 16); c.fill(); c.rectangle(250, 780, 420, 16); c.fill()
    for k in range(5):
        x = 290 + k * 82; col = ('#d8d2c4', '#b84a4a', '#d8d2c4', '#3a7a50', '#d8d2c4')[k]
        c.set_source_rgb(*rgb(col)); c.arc(x, 600, 34, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(0, 0, 0, 0.15); c.arc(x, 600, 22, 0, 2 * math.pi); c.fill()
    for k in range(6):   # gingerbread men + mugs on the lower shelf
        x = 280 + k * 66
        if k % 2:
            c.set_source_rgb(*rgb('#a8683a')); c.arc(x, 732, 12, 0, 2 * math.pi); c.fill(); rrect(c, x - 14, 742, 28, 34, 8); c.fill()
            c.set_source_rgb(*rgb('#f0ece4')); c.arc(x - 4, 730, 2.5, 0, 2 * math.pi); c.fill(); c.arc(x + 4, 730, 2.5, 0, 2 * math.pi); c.fill()
        else:
            c.set_source_rgb(*rgb('#c83a3a')); rrect(c, x - 18, 740, 36, 40, 5); c.fill(); c.set_line_width(5); c.arc(x + 20, 758, 9, -1.4, 1.4); c.stroke()
    # window with snow, moon + a wreath
    wx, wy, ww, wh = 330, 900, 260, 230
    c.set_source_rgb(*rgb('#0e1428')); c.rectangle(wx, wy, ww, wh); c.fill()
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    c.set_source_rgb(*rgb('#d8d4bc')); c.arc(wx + 190, wy + 60, 24, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8dee8')); c.rectangle(wx, wy + 180, ww, 60); c.fill()
    c.set_source_rgb(*rgb('#1a2a22'))
    for k in range(3): px = wx + 40 + k * 90; c.move_to(px, wy + 110); c.line_to(px - 30, wy + 185); c.line_to(px + 30, wy + 185); c.close_path(); c.fill()
    for i in range(10):
        y = wy + ((i * 0.11 + t * 0.12) % 1) * wh; x = wx + 10 + (i * 41) % (ww - 20) + 5 * math.sin(t + i)
        c.set_source_rgba(1, 1, 1, 0.6); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#d8d0c0')); c.set_line_width(12); c.rectangle(wx, wy, ww, wh); c.stroke()
    c.set_line_width(7); c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke(); c.move_to(wx, wy + wh / 2); c.line_to(wx + ww, wy + wh / 2); c.stroke()
    c.set_source_rgb(*rgb('#d8d0c0')); c.rectangle(wx - 20, wy + wh, ww + 40, 18); c.fill()
    c.set_source_rgb(*rgb('#1e4a30')); c.set_line_width(20); c.arc(wx + ww / 2, wy + wh / 2, 46, 0, 2 * math.pi); c.stroke()   # wreath
    c.set_source_rgb(*rgb('#b0282e')); c.save(); c.translate(wx + ww / 2, wy + wh / 2 + 46); c.scale(18, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # pendant lamp (the one quiet light)
    c.set_source_rgb(*rgb('#0e0c12')); c.set_line_width(4); c.move_to(720, HEAD); c.line_to(720, 560); c.stroke()
    c.set_source_rgb(*rgb('#3a3640')); c.move_to(680, 600); c.line_to(700, 560); c.line_to(740, 560); c.line_to(760, 600); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f0d8a0')); c.arc(720, 602, 14, 0, math.pi); c.fill()
    # checker tile floor
    c.set_source_rgb(*rgb('#4a4048')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    for j, yy in enumerate(range(GROUND, H, 64)):
        for k, xx in enumerate(range(-64 + (j % 2) * 64, W, 128)):
            c.set_source_rgb(*rgb('#2e282e')); c.rectangle(xx, yy, 64, 64); c.fill()
    c.set_source_rgb(*rgb('#5a5058')); c.rectangle(0, GROUND, W, 10); c.fill()
    # left wall: open back door onto the snowy garden (the cold side) + cold mist
    c.set_source_rgb(*rgb('#0e1428')); c.rectangle(-20, 860, WALL_L + 20, GROUND - 860); c.fill()
    c.set_source_rgb(*rgb('#d8e0ea')); c.rectangle(-20, 1420, WALL_L + 20, GROUND - 1420); c.fill()   # snow outside
    for i in range(6):
        y = 870 + ((i * 0.17 + t * 0.15) % 1) * 540; x = 10 + (i * 37) % (WALL_L - 20)
        c.set_source_rgba(1, 1, 1, 0.7); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2a22')); c.move_to(40, 1250); c.line_to(0, 1420); c.line_to(80, 1420); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d8d0c0')); c.rectangle(WALL_L - 18, 840, 18, GROUND - 840); c.fill(); c.rectangle(-20, 840, WALL_L + 20, 22); c.fill()   # door frame
    c.set_source_rgb(*rgb('#5a3a2a')); c.move_to(-20, 862); c.line_to(40, 880); c.line_to(40, GROUND - 10); c.line_to(-20, GROUND); c.close_path(); c.fill()   # door swung open (edge-on)
    for i in range(5):   # cold mist rolling in
        k = (t * 0.45 + i / 5) % 1; c.set_source_rgba(0.8, 0.92, 1, 0.24 * (1 - k)); c.set_line_width(5)
        x = WALL_L + 6 + k * 100; y = 1250 + i * 66; c.move_to(x, y); c.curve_to(x + 15, y - 12, x + 30, y + 12, x + 45, y); c.stroke()

def ladle_k(t):   # the oven door drops open at the start of each blast
    for b in BL:
        if b['t'] - 0.4 <= t < b['t'] + b['d']: return clamp((t - b['t'] + 0.4) / 0.4, 0, 1) if t < b['t'] else 1 - 0.3 * min(1, (t - b['t']) / b['d'])
    return 0.0

def draw_dryer(c, t, f):   # giant cream kitchen range on the right; its oven door drops open and blasts roasting-hot air along the floor
    P, reach = BP[f], BR[f]
    edge = WALL_R - reach
    if P > 0.03:
        for i in range(6):
            k = i / 5; y = GROUND - 60 - k * 380
            c.set_source_rgba(1, 0.7, 0.4, 0.035 * P * (1.2 - k))
            c.save(); c.translate(WALL_R - reach * 0.5, y); c.scale(reach * 0.55 + 30, 110 - k * 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(14):   # heat shimmer ribbons streaming left
            k = (t * (1.6 + P) + i / 14) % 1; y = GROUND - 60 - (i * 61) % 360 - k * 30
            x = lerp(WALL_R - 10, edge, k)
            c.set_source_rgba(1, 0.78, 0.5, 0.5 * P * (1 - k * 0.8))
            c.move_to(x, y); c.curve_to(x - 20, y - 12, x - 40, y + 12, x - 60, y); c.stroke()
        for i in range(10):   # a few roasting-steam puffs
            k = (t * (1.8 + P) + i / 10) % 1; y = GROUND - 80 - (i * 83) % 300 + 12 * math.sin(k * 6 + i) - k * 50
            x = lerp(WALL_R - 20, edge, k)
            c.set_source_rgba(1, 0.95, 0.9, 0.3 * P * (1 - k * 0.85)); c.arc(x, y, 12 + 24 * k, 0, 2 * math.pi); c.fill()
    x0 = WALL_R
    c.set_source_rgb(*rgb('#d8ccb4')); c.rectangle(x0 - 30, 940, W - x0 + 50, GROUND - 940); c.fill()   # range body = right wall
    c.set_source_rgb(*rgb('#efe6d2')); c.rectangle(x0 - 30, 940, 24, GROUND - 940); c.fill()
    c.set_source_rgb(*rgb('#2a2628')); c.rectangle(x0 - 44, 920, W - x0 + 70, 26); c.fill()   # hob top
    c.set_source_rgb(*rgb('#d8ccb4')); c.rectangle(x0 + 20, 640, W - x0, 280); c.fill()   # backsplash hood
    c.set_source_rgb(*rgb('#8a7a64')); c.rectangle(x0 + 20, 640, W - x0, 20); c.fill()
    c.set_source_rgb(*rgb('#3a3a42')); rrect(c, x0 - 10, 830, 120, 90, 10); c.fill()   # big pot on the hob
    c.set_source_rgb(*rgb('#2a2a30')); c.rectangle(x0 - 20, 822, 140, 14); c.fill()
    for i in range(3):
        k = (t * 0.6 + i / 3) % 1; c.set_source_rgba(1, 1, 1, 0.25 * (1 - k)); c.arc(x0 + 50 + 10 * math.sin(t + i), 800 - 120 * k, 12 + 14 * k, 0, 2 * math.pi); c.fill()
    for k in range(3):   # knobs
        c.set_source_rgb(*rgb('#2a2628')); c.arc(x0 + 20 + k * 64, 990, 18, 0, 2 * math.pi); c.fill()
    lk = ladle_k(t)
    dx0, dy0, dw, dh = x0 - 10, GROUND - 470, W - x0 + 10, 360   # oven door frame
    c.set_source_rgb(*rgb('#1a1214')); c.rectangle(dx0, dy0, dw, dh); c.fill()
    # oven inside: glowing elements + a giant roast turkey on a tray
    glow = 0.55 + 0.45 * lk
    c.set_source_rgb(0.9 * glow, 0.45 * glow, 0.18 * glow); c.rectangle(dx0 + 12, dy0 + 12, dw - 24, dh - 24); c.fill()
    c.set_source_rgb(*rgb('#3a2a24')); c.rectangle(dx0 + 12, dy0 + dh - 90, dw - 24, 10); c.fill()
    tx, ty = dx0 + dw / 2, dy0 + dh - 140
    c.set_source_rgb(*rgb('#8a4a1e')); c.save(); c.translate(tx, ty); c.scale(80, 50); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#a8642a')); c.save(); c.translate(tx - 10, ty - 14); c.scale(52, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for sd in (-1, 1):
        c.set_source_rgb(*rgb('#8a4a1e')); c.save(); c.translate(tx + sd * 70, ty + 20); c.rotate(sd * 0.6); c.scale(30, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#f0ece4')); c.arc(tx + sd * 96, ty + 2, 9, 0, 2 * math.pi); c.fill()
    # the door: drops open (foreshortened, hinged at the bottom) -> the face shrinks down to a thin slab
    dhh = dh * (1 - 0.82 * lk)
    c.set_source_rgb(*rgb('#cfc2a8')); c.rectangle(dx0, dy0 + dh - dhh, dw, dhh); c.fill()
    if dhh > 60:
        c.set_source_rgba(0.12, 0.08, 0.06, 0.85); c.rectangle(dx0 + 30, dy0 + dh - dhh + dhh * 0.22, dw - 60, dhh * 0.56); c.fill()   # door glass
        c.set_source_rgba(0.9 * glow, 0.45 * glow, 0.18 * glow, 0.35); c.rectangle(dx0 + 30, dy0 + dh - dhh + dhh * 0.22, dw - 60, dhh * 0.56); c.fill()
    c.set_source_rgb(*rgb('#8a7a64')); c.rectangle(dx0 + 20, dy0 + dh - dhh + 8, dw - 40, 12); c.fill()   # handle
    c.set_source_rgb(*rgb('#2a2628')); c.rectangle(x0 - 30, GROUND - 80, W - x0 + 50, 80); c.fill()   # kick plate / drawer
    c.set_source_rgb(*rgb('#8a7a64')); c.rectangle(x0 + 20, GROUND - 50, 100, 10); c.fill()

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
    draw_blob(c, t, gx, gy, mood, sq, R=R, skin=skin, dizzy=melted and t > T_FAIL + 0.6, gloop=True)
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
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(max(FRZ[:e + 1])), 'final', round(FRZ[e]), 'dur', S.DUR, [round(FRZ[min(e, int((S.T_START + k) * FPS))]) for k in range(13)]); sys.exit()
    run(S, render)
