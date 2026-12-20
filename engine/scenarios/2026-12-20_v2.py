"""2026-12-20 v2 — RISING DANGER – SOUP GAP m: the SOUP FLOOD (based on 2026-12-14 v2 milk flood). In a soup kitchen at
night the taps on the giant soup urns got stuck open. Gloop is a passive rigid ball (Ball) bouncing on the long steel prep
counter between a stack of giant soup cans and a stack of bread loaves (walls). Tomato soup rises from frame 0 at a
seeded-random rate: the urns gush (surges) and the floor drain sometimes gulps it back. SOUP GAP = distance from the soup
up to the counter. If the soup touches Gloop he's soaked = fail (soupy & dizzy, claw collects him)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the soup flood'
SEED = int(os.environ.get('SEED', 11))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE SOUP FLOOD?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'SOAKED!'; S.FAIL_SIZE = 150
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
    bx = bar(c, g / 6.0, f'SOUP GAP {g:.1f} m', good_bad_col(g / 4.0), 0.12 if surge else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#d8553a'))
    c.move_to(0, -28); c.curve_to(10, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -10, -10, 0, -28); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(-8, 12, 6, 0, 2 * math.pi); c.fill(); c.restore()
S.draw_bar = draw_bar

PIPES = [(300, 820), (790, 760), (560, 1000)]   # giant soup urns (x, y) on the back shelf
SY_D, SY_L = (0.62, 0.20, 0.14), (0.80, 0.33, 0.22)
def draw_bg(c, t, f):
    # soup kitchen at night: white subway-tile wall, a chalkboard SOUP OF THE DAY sign, one hanging lamp
    c.set_source_rgb(*rgb('#1c2430')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k, yy in enumerate(range(HEAD, 1300, 54)):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for xx in range((k % 2) * 60, W, 120): c.move_to(xx, yy); c.line_to(xx, yy + 54); c.stroke()
    c.set_source_rgb(*rgb('#3a3e46')); c.rectangle(0, 1130, W, 26); c.fill()   # steel shelf rail
    c.set_source_rgb(*rgb('#4a3626')); rrect(c, 250, HEAD + 34, 580, 120, 12); c.fill()
    c.set_source_rgb(*rgb('#22302a')); rrect(c, 262, HEAD + 46, 556, 96, 8); c.fill()
    c.set_source_rgb(*rgb('#e8e4d8')); font(c, 52); c.move_to(296, HEAD + 112); c.show_text('SOUP OF THE DAY')
    c.set_source_rgb(*rgb('#2a2a30')); c.rectangle(538, HEAD + 154, 4, 130); c.fill()
    c.set_source_rgb(*rgb('#3a3a42')); c.move_to(490, HEAD + 320); c.line_to(590, HEAD + 320); c.line_to(560, HEAD + 280); c.line_to(520, HEAD + 280); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e8c880')); c.save(); c.translate(540, HEAD + 320); c.scale(40, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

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
    for i, (px, py) in enumerate(PIPES):   # giant steel soup urns with rattling lids + taps
        c.set_source_rgb(*rgb('#6a7480')); rrect(c, px - 90, py - 110, 180, 210, 20); c.fill()   # urn body
        c.set_source_rgb(*rgb('#8a94a0')); c.rectangle(px - 70, py - 100, 18, 190); c.fill()   # flat highlight stripe
        c.set_source_rgb(*rgb('#4a525c')); c.rectangle(px - 90, py - 40, 180, 10); c.fill(); c.rectangle(px - 90, py + 50, 180, 10); c.fill()
        for sd in (-1, 1): c.set_source_rgb(*rgb('#3a424c')); rrect(c, px + sd * 90 - (16 if sd < 0 else 0), py - 70, 16, 40, 6); c.fill()   # handles
        jig = 5 * abs(math.sin(t * 9 + i * 2)); c.save(); c.translate(px, py - 116 - jig); c.rotate(0.05 * math.sin(t * 11 + i))
        c.set_source_rgb(*rgb('#4a525c')); rrect(c, -96, -10, 192, 20, 8); c.fill(); rrect(c, -16, -30, 32, 22, 6); c.fill(); c.restore()   # rattling lid
        c.set_source_rgb(*SY_D)   # soup dribbling over the rim
        c.move_to(px - 60, py - 108); c.curve_to(px - 60, py - 70, px - 44, py - 70, px - 44, py - 108); c.fill()
        c.set_source_rgb(*rgb('#3a424c')); c.rectangle(px - 14, py + 100, 28, 14); c.fill()
        c.move_to(px - 22, py + 110); c.line_to(px + 22, py + 110); c.line_to(px + 12, py + 128); c.line_to(px - 12, py + 128); c.close_path(); c.fill()   # tap
        c.set_source_rgb(*rgb('#c8343a')); rrect(c, px + 10, py + 98, 40, 12, 5); c.fill()   # red tap handle
        q = (t * 0.9 + i * 0.37) % 1; c.set_source_rgba(*SY_L, 0.9 * (1 - q)); c.arc(px, py + 134 + q * 100, 8, 0, 2 * math.pi); c.fill()   # drip

def choc_surf(x, t, ly): return ly + 6 * math.sin(x * 0.010 + t * 0.9) + 3 * math.sin(x * 0.03 - t * 1.2)
def draw_water(c, t, f):
    ly = SL[min(f, len(SL) - 1)]
    c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, choc_surf(x, t, ly))
    c.line_to(W, H); c.close_path(); c.set_source_rgba(*SY_L, 1); c.fill()
    c.set_source_rgb(*SY_D); c.rectangle(0, ly + 40, W, H - ly); c.fill()
    c.set_source_rgba(0.92, 0.50, 0.36, 0.7); c.set_line_width(5)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, choc_surf(x, t, ly) + 3)
    c.stroke()
    c.set_source_rgba(0.95, 0.85, 0.75, 0.25); c.set_line_width(4)   # slow swirls
    for j in range(4):
        c.save(); c.translate(150 + j * 260, ly + 60); c.scale(1, 0.25); c.arc(0, 0, 50, t * 0.6 + j, t * 0.6 + j + 3.5); c.restore(); c.stroke()
    for j, x0 in enumerate((180, 420, 620, 930, 760)):   # a few floating croutons + basil leaves
        x = (x0 + t * 10) % W; y = choc_surf(x, t, ly) - 4
        c.save(); c.translate(x, y); c.rotate(0.3 * math.sin(t + j))
        if j % 2 == 0: c.set_source_rgb(*rgb('#d8a84a')); rrect(c, -18, -14, 36, 26, 6); c.fill(); c.set_source_rgb(*rgb('#b08030')); c.rectangle(-18, 4, 36, 8); c.fill()
        else: c.set_source_rgb(*rgb('#4a8a4a')); c.scale(1, 0.5); c.arc(0, 0, 18, 0, 2 * math.pi); c.fill()
        c.restore()

def draw_deck(c, t):
    x0, x1 = 0, XMIN - R   # left wall: stack of giant soup cans
    for k, yy in enumerate(range(H - 170, 640, -170)):
        c.set_source_rgb(*rgb('#9aa2aa')); rrect(c, x0 - 20, yy, x1 - x0 + 20, 166, 8); c.fill()
        c.set_source_rgb(*rgb(('#b83a32', '#c8a040')[k % 2])); c.rectangle(x0 - 20, yy + 30, x1 - x0 + 20, 106); c.fill()   # label
        c.set_source_rgb(*rgb('#f0ead8')); c.rectangle(x0 - 20, yy + 66, x1 - x0 + 20, 32); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
        for q in (8, 18, 148, 158): c.move_to(x0 - 20, yy + q); c.line_to(x1, yy + q); c.stroke()
    x0, x1 = XMAX + R, W   # right wall: stacked bread loaves
    for k, yy in enumerate(range(720, H, 120)):
        c.set_source_rgb(*rgb('#a8682e')); rrect(c, x0 + 4, yy + 4, x1 - x0 + 30, 112, 40); c.fill()
        c.set_source_rgb(*rgb('#c88a44')); rrect(c, x0 + 14, yy + 10, x1 - x0 + 30, 60, 30); c.fill()
        c.set_source_rgb(*rgb('#7a4a1e')); c.set_line_width(5)
        for q in range(3): c.move_to(x0 + 40 + q * 40, yy + 20); c.line_to(x0 + 60 + q * 40, yy + 56); c.stroke()   # crust slashes
    c.set_source_rgb(*rgb('#b8c0c8')); c.rectangle(XMIN - R, GRATE, XMAX - XMIN + 2 * R, 26); c.fill()   # steel prep counter
    c.set_source_rgb(*rgb('#7a848e')); c.rectangle(XMIN - R, GRATE + 26, XMAX - XMIN + 2 * R, 60); c.fill()
    c.set_source_rgb(*rgb('#5a626c')); c.rectangle(XMIN - R, GRATE + 80, XMAX - XMIN + 2 * R, 6); c.fill()
    c.set_source_rgb(*rgb('#4a4e58')); c.set_line_width(10)
    for x in (XMIN + 20, 450, 680, XMAX - 40):
        c.move_to(x, GRATE + 86); c.line_to(x, H); c.stroke()
    c.set_source_rgb(*rgb('#e8e4dc')); c.save(); c.translate(660, GRATE - 10); c.scale(54, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # a soup bowl (decor)
    c.set_source_rgb(*SY_L); c.save(); c.translate(660, GRATE - 18); c.scale(44, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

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
    draw_ruler(c, f)
    draw_water(c, t, f); draw_gush(c, t, f)
    if T_FAIL and abs(t - T_FAIL) < 0.5 / FPS: PS.spawn(FX, SL[fi], 24, SY_L, 650, 0.7, grav=2000, r=9)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and tl < S.T_RES: PS.spawn(xl, GRATE, 5, (0.6, 0.62, 0.66), 200, 0.35, grav=900, r=4)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        rs = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'mingap', round(min(GAP[int(S.T_START * FPS):rs + 1]), 2), 'final', round(GAP[rs], 2), 'gulps', len([e for e in EVS if e['a'] < 0 and e['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
