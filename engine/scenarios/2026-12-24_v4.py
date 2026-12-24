"""2026-12-24 v4 — RISING DANGER – COCOA GAP m: the HOT COCOA FLOOD (Christmas Eve special; reskin of 2026-12-20 v2 soup).
Santa's North Pole kitchen at night: log walls, a snowy window, shelves of gingerbread men. The taps on three giant copper
cocoa pots got stuck open. Gloop (orange, gift-wrapped skin) is a passive rigid ball (Ball) bouncing on the wooden counter
between a stack of giant gingerbread blocks and a tower of mugs (walls). Hot cocoa with floating mini marshmallows rises from
frame 0 at a seeded-random rate: pots gush (surges), the sink drain sometimes gulps it back. COCOA GAP = distance from the
cocoa up to the counter. If the cocoa touches Gloop he's soaked = fail (cocoa-covered & dizzy, claw collects him)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('gift')

SAY = 'the hot cocoa flood'
SEED = int(os.environ.get('SEED', 11))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE HOT COCOA FLOOD?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SOAKED!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GRATE = 1270; R = 58; XMIN, XMAX = 190, 890; PXM = 100.0
SL0 = 1880; BASE = float(os.environ.get('BASE', 18))

EVS = []; t = rng.uniform(0.0, 0.4)   # pipe surges (+) and drain gulps (-)
while t < S.T_END + 1:
    gulp = rng.random() < 0.3
    EVS.append({'t': t, 'd': rng.uniform(0.8, 1.6), 'a': (-rng.uniform(25, 45) if gulp else rng.uniform(30, 75)), 'pipe': rng.randrange(3)})
    t += rng.uniform(1.0, 2.2)
PIPES = [(300, 820), (790, 760), (560, 1000)]   # outflow pipes (x, y) on the back wall

TER = Terrain(GRATE, seed=SEED, bumps=0, amp=0, soft=False)
N0 = int(40 * FPS); GX, GYS, SL, GAP = [], [], [], []
ball = Ball(rng.uniform(320, 760), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(230, 300))
sl = SL0; T_FAIL = None
for f in range(N0):
    t = f / FPS
    if T_FAIL is None and t < S.T_END:
        rate = BASE + sum(e['a'] for e in EVS if e['t'] <= t < e['t'] + e['d'])
        sl -= rate / FPS
    elif t >= S.T_END and T_FAIL is None:
        sl -= BASE * max(0, 1 - (t - S.T_END) / 0.6) / FPS
    if T_FAIL is None: ball.step(t)
    if T_FAIL is None and S.T_START <= t < S.T_END and ball.y + R > sl + 4:
        T_FAIL = t; FX, FY = ball.x, ball.y
    GX.append(ball.x); GYS.append(ball.y); SL.append(sl); GAP.append(max(0.0, (sl - GRATE) / PXM))
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
END = S.END = Ending(S)
if T_FAIL: S.GRAB = (FX, SL[int(T_FAIL * FPS)] - R * 0.45)
else: gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'rumble', 1.2], [0.3, 'creak']]
for e in EVS:
    if e['t'] < S.T_RES: S.events.append([e['t'], 'splash' if e['a'] > 0 else 'whoosh']); S.events.append([e['t'], 'rumble', min(e['d'], 1.2)])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.35])
if T_FAIL: S.events += [[T_FAIL, 'splash'], [T_FAIL + 0.1, 'pop'], [T_FAIL + 0.4, 'splash']]
S.AMB = {'drone': 44, 'rumble': 0.025}
for e in EVS:
    if e['a'] > 0 and e['t'] < S.T_RES: S.events.append([max(0, e['t'] - 0.15), 'creak'])

def draw_bar(c, t, f):
    g = GAP[f]; surge = any(e['t'] <= t < e['t'] + e['d'] and e['a'] > 0 for e in EVS)
    bx = bar(c, g / 6.0, f'COCOA GAP {g:.1f} m', good_bad_col(g / 4.0), 0.12 if surge else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#7a4a2e'))
    c.move_to(0, -28); c.curve_to(10, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -10, -10, 0, -28); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(-8, 12, 6, 0, 2 * math.pi); c.fill(); c.restore()
S.draw_bar = draw_bar

PIPES = [(300, 820), (790, 760), (560, 1000)]   # giant soup urns (x, y) on the back shelf
SY_D, SY_L = (0.46, 0.27, 0.16), (0.68, 0.45, 0.30)
_xr = random.Random(3)
SNOWF = [(_xr.uniform(0, 260), _xr.uniform(0, 300), _xr.uniform(2, 4)) for _ in range(16)]
def gingerman(c, x, y, s_):
    c.set_source_rgb(*rgb('#b0703a'))
    c.arc(x, y - s_ * 0.7, s_ * 0.28, 0, 2 * math.pi); c.fill()
    rrect(c, x - s_ * 0.26, y - s_ * 0.46, s_ * 0.52, s_ * 0.5, s_ * 0.12); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(s_ * 0.18); c.set_source_rgb(*rgb('#b0703a'))
    for sd in (-1, 1):
        c.move_to(x + sd * s_ * 0.2, y - s_ * 0.36); c.line_to(x + sd * s_ * 0.48, y - s_ * 0.22); c.stroke()
        c.move_to(x + sd * s_ * 0.14, y - s_ * 0.05); c.line_to(x + sd * s_ * 0.26, y + s_ * 0.0); c.stroke()
    c.set_source_rgb(*rgb('#f4f0ea'))
    for k in range(2): c.arc(x, y - s_ * 0.34 + k * s_ * 0.16, s_ * 0.04, 0, 2 * math.pi); c.fill()
    c.set_line_width(s_ * 0.04); c.arc(x, y - s_ * 0.68, s_ * 0.12, 0.3, math.pi - 0.3); c.stroke()
def draw_bg(c, t, f):
    # Santa's North Pole kitchen at night: log wall, snowy window, shelves of gingerbread men, string lights, a sign
    c.set_source_rgb(*rgb('#2a1c18')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k, yy in enumerate(range(HEAD, 1300, 64)):   # logs
        c.set_source_rgb(*rgb(('#2c1e1a', '#271a16')[k % 2])); rrect(c, -20, yy + 2, W + 40, 60, 28); c.fill()
        c.set_source_rgb(*rgb('#3a2820')); c.arc(-4 if k % 2 else W + 4, yy + 32, 24, 0, 2 * math.pi); c.fill()
    # snowy window (left)
    wx, wy = 70, HEAD + 40
    c.set_source_rgb(*rgb('#5a3a26')); rrect(c, wx - 14, wy - 14, 288, 328, 10); c.fill()
    c.set_source_rgb(*rgb('#1a2440')); c.rectangle(wx, wy, 260, 300); c.fill()
    c.save(); c.rectangle(wx, wy, 260, 300); c.clip()
    c.set_source_rgb(*rgb('#e8e4d4')); c.arc(wx + 190, wy + 60, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8e0ec')); c.move_to(wx, wy + 250); c.curve_to(wx + 80, wy + 220, wx + 170, wy + 240, wx + 260, wy + 215); c.line_to(wx + 260, wy + 300); c.line_to(wx, wy + 300); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#1e3a2c'))
    for px in (wx + 50, wx + 150): c.move_to(px, wy + 130); c.line_to(px + 34, wy + 240); c.line_to(px - 34, wy + 240); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.85)
    for (x, y, r) in SNOWF: c.arc(wx + x, wy + (y + t * 50) % 300, r, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#5a3a26')); c.rectangle(wx + 124, wy, 12, 300); c.fill(); c.rectangle(wx, wy + 144, 260, 12); c.fill()
    c.set_source_rgb(*rgb('#f4f8fc')); rrect(c, wx - 20, wy + 296, 300, 20, 8); c.fill()   # snow on sill
    # wooden sign (right)
    c.set_source_rgb(*rgb('#6a4428')); rrect(c, 420, HEAD + 60, 560, 120, 14); c.fill()
    c.set_source_rgb(*rgb('#c83a3a')); c.set_line_width(5); rrect(c, 432, HEAD + 72, 536, 96, 10); c.stroke()
    text_at(c, "SANTA'S COCOA", 700, HEAD + 120, 56, rgb('#f4ecd8'), lw=0)
    # shelf with gingerbread men
    c.set_source_rgb(*rgb('#6a4428')); c.rectangle(420, HEAD + 300, 600, 18); c.fill()
    for k in range(6): gingerman(c, 460 + k * 96, HEAD + 300, 76)
    # string lights along the top
    c.set_source_rgb(*rgb('#1a1210')); c.set_line_width(3)
    c.move_to(0, HEAD + 18); c.curve_to(300, HEAD + 60, 700, HEAD + 60, W, HEAD + 18); c.stroke()
    for k in range(14):
        u = k / 13; x = u * W; y = HEAD + 18 + 32 * math.sin(math.pi * u) + 8
        on = 0.55 + 0.45 * (math.sin(t * 3 + k * 1.7) > -0.3)
        cr, cg, cb = rgb(('#ff5a5a', '#ffd84a', '#5ad0ff', '#7dff8a')[k % 4]); c.set_source_rgb(cr * on, cg * on, cb * on); c.arc(x, y, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a2a22')); c.rectangle(0, 1130, W, 26); c.fill()   # back shelf for the pots

def draw_gush(c, t, f):
    for e in EVS:
        if e['a'] > 0 and e['t'] <= t < e['t'] + e['d'] and (e['t'] < S.T_RES or e['t'] < S.T_START):
            px, py = PIPES[e['pipe']]; k = min(1, (t - e['t']) / 0.2, (e['t'] + e['d'] - t) / 0.2, (S.T_RES + 0.25 - t) / 0.25)
            if k <= 0: continue
            ly = SL[min(f, len(SL) - 1)]; sx, sy = px, py + 120
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for wdt, col in ((40, SY_D), (16, SY_L)):
                c.set_source_rgba(*col, 0.97); c.set_line_width(wdt * k)
                c.move_to(sx, sy); c.line_to(sx + 3 * math.sin(t * 7), ly + 10); c.stroke()
            c.set_source_rgba(*SY_L, 0.9 * k)
            for j in range(4): c.save(); c.translate(sx + (j - 1.5) * 28, ly - 4 - 14 * abs(math.sin(t * 8 + j))); c.scale(14, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        if e['a'] < 0 and e['t'] <= t < e['t'] + e['d'] and e['t'] < S.T_RES:   # floor drain gulp: swirl
            ly = SL[min(f, len(SL) - 1)]; c.set_source_rgba(0.55, 0.6, 0.7, 0.7); c.set_line_width(5)
            for j in range(3): c.save(); c.translate(560, ly + 30); c.scale(1, 0.3); c.arc(0, 0, 50 + j * 45, t * 6 + j, t * 6 + j + 4); c.restore(); c.stroke()

def draw_leaks(c, t):
    for i, (px, py) in enumerate(PIPES):   # giant copper cocoa pots with rattling lids + stuck taps
        c.set_source_rgb(*rgb('#b0603a')); rrect(c, px - 95, py - 100, 190, 200, 40); c.fill()   # pot body
        c.set_source_rgb(*rgb('#c87a4a')); c.rectangle(px - 74, py - 84, 18, 160); c.fill()   # flat highlight stripe
        c.set_source_rgb(*rgb('#8a4428')); c.rectangle(px - 95, py - 60, 190, 10); c.fill()
        c.set_source_rgb(*rgb('#2e7a48')); c.rectangle(px - 95, py - 2, 190, 22); c.fill()   # holly ribbon
        c.set_source_rgb(*rgb('#c83a3a')); [c.arc(px + dx, py + 9, 7, 0, 2 * math.pi) or c.fill() for dx in (-8, 8)]
        for sd in (-1, 1): c.set_source_rgb(*rgb('#6a3420')); rrect(c, px + sd * 95 - (18 if sd < 0 else 0), py - 70, 18, 46, 8); c.fill()   # handles
        jig = 5 * abs(math.sin(t * 9 + i * 2)); c.save(); c.translate(px, py - 104 - jig); c.rotate(0.05 * math.sin(t * 11 + i))
        c.set_source_rgb(*rgb('#8a4428')); rrect(c, -100, -10, 200, 20, 8); c.fill(); c.arc(0, -16, 16, 0, 2 * math.pi); c.fill(); c.restore()   # rattling lid
        c.set_source_rgb(*SY_D)   # cocoa dribbling over the rim
        c.move_to(px - 60, py - 96); c.curve_to(px - 60, py - 58, px - 44, py - 58, px - 44, py - 96); c.fill()
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5)   # steam
        for j in range(2): c.move_to(px + 30 + j * 30, py - 130); c.curve_to(px + 15 + j * 30, py - 160 - 10 * math.sin(t * 3 + j), px + 45 + j * 30, py - 180, px + 30 + j * 30, py - 210); c.stroke()
        c.set_source_rgb(*rgb('#6a3420')); c.rectangle(px - 14, py + 100, 28, 14); c.fill()
        c.move_to(px - 22, py + 110); c.line_to(px + 22, py + 110); c.line_to(px + 12, py + 128); c.line_to(px - 12, py + 128); c.close_path(); c.fill()   # tap
        c.set_source_rgb(*rgb('#2e7a48')); rrect(c, px + 10, py + 98, 40, 12, 5); c.fill()   # green tap handle
        q = (t * 0.9 + i * 0.37) % 1; c.set_source_rgba(*SY_L, 0.9 * (1 - q)); c.arc(px, py + 134 + q * 100, 8, 0, 2 * math.pi); c.fill()   # drip

def choc_surf(x, t, ly): return ly + 6 * math.sin(x * 0.010 + t * 0.9) + 3 * math.sin(x * 0.03 - t * 1.2)
def draw_water(c, t, f):
    ly = SL[min(f, len(SL) - 1)]
    c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, choc_surf(x, t, ly))
    c.line_to(W, H); c.close_path(); c.set_source_rgba(*SY_L, 1); c.fill()
    c.set_source_rgb(*SY_D); c.rectangle(0, ly + 40, W, H - ly); c.fill()
    c.set_source_rgba(0.85, 0.66, 0.50, 0.8); c.set_line_width(5)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, choc_surf(x, t, ly) + 3)
    c.stroke()
    c.set_source_rgba(0.95, 0.85, 0.75, 0.25); c.set_line_width(4)   # slow swirls
    for j in range(4):
        c.save(); c.translate(150 + j * 260, ly + 60); c.scale(1, 0.25); c.arc(0, 0, 50, t * 0.6 + j, t * 0.6 + j + 3.5); c.restore(); c.stroke()
    for j, x0 in enumerate((180, 420, 620, 930, 760, 60, 300, 520)):   # floating mini marshmallows
        x = (x0 + t * 10) % W; y = choc_surf(x, t, ly) - 4
        c.save(); c.translate(x, y); c.rotate(0.3 * math.sin(t + j))
        c.set_source_rgb(*rgb(('#f4f0ea', '#f8d8e4')[j % 2])); rrect(c, -20, -18, 40, 30, 10); c.fill()   # mini marshmallow
        c.set_source_rgb(*rgb('#d8d0c8')); rrect(c, -20, 2, 40, 10, 5); c.fill()
        c.restore()

def draw_deck(c, t):
    x0, x1 = 0, XMIN - R   # left wall: stack of giant iced gingerbread blocks with gumdrops
    for k, yy in enumerate(range(H - 150, 640, -150)):
        c.set_source_rgb(*rgb(('#a8662e', '#9a5c28')[k % 2])); rrect(c, x0 - 20, yy, x1 - x0 + 20, 146, 12); c.fill()
        c.set_source_rgb(*rgb('#f4f0ea')); c.set_line_width(7)
        c.move_to(x0 - 20, yy + 14)
        for q in range(6): c.curve_to(x0 + q * 24 - 8, yy + 34, x0 + q * 24 + 4, yy + 34, x0 + q * 24 + 4, yy + 14)
        c.stroke()
        c.set_source_rgb(*rgb(('#d83a4a', '#3aa05a', '#e8c040')[k % 3])); c.arc((x1 - x0) / 2, yy + 84, 16, math.pi, 0); c.fill()
    x0, x1 = XMAX + R, W   # right wall: tower of big Christmas mugs
    for k, yy in enumerate(range(720, H, 130)):
        col = ('#c83a3a', '#f0ece4', '#2e7a48')[k % 3]
        c.set_source_rgb(*rgb(col)); rrect(c, x0 + 6, yy + 6, x1 - x0 + 30, 120, 14); c.fill()
        c.set_source_rgb(*rgb(col)); c.set_line_width(14); c.arc(x0 + 6, yy + 66, 30, math.pi * 0.5, math.pi * 1.5); c.stroke()   # handle
        c.set_source_rgb(*rgb('#f0ece4' if col != '#f0ece4' else '#c83a3a'))
        for q in range(3): c.arc(x0 + 40 + q * 26, yy + 60 + (q % 2) * 18, 6, 0, 2 * math.pi); c.fill()   # dots
    c.set_source_rgb(*rgb('#8a5a3a')); c.rectangle(XMIN - R, GRATE, XMAX - XMIN + 2 * R, 26); c.fill()   # wooden counter
    c.set_source_rgb(*rgb('#6a4028')); c.rectangle(XMIN - R, GRATE + 26, XMAX - XMIN + 2 * R, 60); c.fill()
    c.set_source_rgb(*rgb('#4a2c1c')); c.rectangle(XMIN - R, GRATE + 80, XMAX - XMIN + 2 * R, 6); c.fill()
    c.set_source_rgb(*rgb('#4a2c1c')); c.set_line_width(12)
    for x in (XMIN + 20, 450, 680, XMAX - 40):
        c.move_to(x, GRATE + 86); c.line_to(x, H); c.stroke()
    c.set_source_rgb(*rgb('#c83a3a')); rrect(c, 640, GRATE - 44, 50, 44, 8); c.fill()   # a small mug (decor)
    c.set_source_rgb(*rgb('#f4f0ea')); c.arc(665, GRATE - 46, 14, math.pi, 0); c.fill()

def draw_ruler(c, f):
    ly = SL[min(f, len(SL) - 1)]; x = 1000
    if ly - GRATE < 10: return
    c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(4); c.set_dash([10, 8]); c.move_to(x, GRATE + 24); c.line_to(x, ly); c.stroke(); c.set_dash([])
    for yy in (GRATE + 24, ly): c.move_to(x - 16, yy); c.line_to(x + 16, yy); c.stroke()

PS = Particles(4)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); shake = (0, 0)
    if any(e['t'] <= t < e['t'] + 0.25 and e['a'] > 0 for e in EVS) and t < S.T_RES: shake = (rng.uniform(-3, 3), rng.uniform(-3, 3))
    c.save(); c.translate(*shake)
    draw_bg(c, t, f); draw_leaks(c, t); draw_deck(c, t)
    soaked = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    elif soaked: k = ease((t - T_FAIL) / 0.35); gx = FX; gy = lerp(FY, S.GRAB[1], k) + 6 * math.sin(t * 3) * k
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, GRATE - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.3 * kk); c.save(); c.translate(gx, GRATE + 2); c.scale(R * (0.5 + 0.4 * kk), 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    g = GAP[fi]
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if soaked or g < 1.5 else 'worried')
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=soaked and t > T_FAIL + 0.5)
    if soaked and t > T_FAIL + 0.2:
        c.set_source_rgba(*SY_D, 0.95); c.save(); c.translate(gx, gy - R * 0.55); c.scale(R * 0.8, R * 0.35); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
        for j in range(4): c.save(); c.translate(gx - 36 + j * 24, gy - R * 0.4 + 40 * ((t * 0.8 + j * 0.27) % 1)); c.scale(7, 11); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#f4f0ea')); rrect(c, gx - 10, gy - R * 0.95, 28, 22, 7); c.fill()   # a marshmallow stuck on his head
    draw_ruler(c, f)
    draw_water(c, t, f); draw_gush(c, t, f)
    if T_FAIL and abs(t - T_FAIL) < 0.5 / FPS: PS.spawn(FX, SL[fi], 24, SY_L, 650, 0.7, grav=2000, r=9)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and tl < S.T_RES: PS.spawn(xl, GRATE, 5, (0.6, 0.62, 0.66), 200, 0.35, grav=900, r=4)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        rs = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'mingap', round(min(GAP[int(S.T_START * FPS):rs + 1]), 2), 'final', round(GAP[rs], 2), 'gulps', len([e for e in EVS if e['a'] < 0 and e['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
