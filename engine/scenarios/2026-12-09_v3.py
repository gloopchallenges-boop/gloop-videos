"""2026-12-09 v3 — RISING DANGER – SYRUP GAP m: the SYRUP FLOOD (based on 2026-11-18 v2 foam flood). In a pancake diner
at night the giant maple-syrup dispensers got stuck open. Gloop is a passive rigid ball (Ball) bouncing on the long diner
counter between a giant pancake stack and a stack of syrup crates (walls). Syrup rises from frame 0 at a seeded-random
rate: the wall dispensers gush (surges) and the floor drain sometimes gulps it back. SYRUP GAP = distance from the syrup
up to the counter. If the syrup touches Gloop he's stuck = fail (sticky & dizzy, claw collects him)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the syrup flood'
SEED = int(os.environ.get('SEED', 11))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE SYRUP FLOOD?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'STUCK!'; S.FAIL_SIZE = 150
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
    bx = bar(c, g / 6.0, f'SYRUP GAP {g:.1f} m', good_bad_col(g / 4.0), 0.12 if surge else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#a8601f'))
    c.move_to(0, -28); c.curve_to(10, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -10, -10, 0, -28); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(-8, 12, 6, 0, 2 * math.pi); c.fill(); c.restore()
S.draw_bar = draw_bar

PANC = ['#d8a868', '#cf9c5c']
PIPES = [(300, 820), (790, 760), (560, 1000)]   # giant syrup dispenser spouts (x, y) on the back wall
SY_D, SY_L = (0.40, 0.19, 0.07), (0.58, 0.30, 0.11)
def draw_bg(c, t, f):
    # pancake diner at night: checkered wall, a flat painted PANCAKES sign, one hanging lamp
    c.set_source_rgb(*rgb('#1c2a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#223234'))
    for yy in range(HEAD, H, 80):
        for xx in range(((yy - HEAD) // 80 % 2) * 80, W, 160): c.rectangle(xx, yy, 80, 80); c.fill()
    c.set_source_rgb(*rgb('#3a2a24')); c.rectangle(0, 1080, W, 30); c.fill()   # chair rail
    c.set_source_rgb(*rgb('#2e2622')); rrect(c, 300, HEAD + 40, 480, 96, 14); c.fill()
    c.set_source_rgb(*rgb('#c8a46a')); font(c, 60); c.move_to(338, HEAD + 110); c.show_text('PANCAKES')
    c.set_source_rgb(*rgb('#2a2a30')); c.rectangle(538, HEAD, 4, 260); c.fill()
    c.set_source_rgb(*rgb('#3a3a42')); c.move_to(490, HEAD + 300); c.line_to(590, HEAD + 300); c.line_to(560, HEAD + 258); c.line_to(520, HEAD + 258); c.close_path(); c.fill()
    c.set_source_rgba(0.95, 0.8, 0.5, 0.06); c.move_to(490, HEAD + 300); c.line_to(590, HEAD + 300); c.line_to(820, 1250); c.line_to(260, 1250); c.close_path(); c.fill()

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
            ly = SL[min(f, len(SL) - 1)]; c.set_source_rgba(0.75, 0.48, 0.2, 0.7); c.set_line_width(5)
            for j in range(3): c.save(); c.translate(560, ly + 30); c.scale(1, 0.3); c.arc(0, 0, 50 + j * 45, t * 6 + j, t * 6 + j + 4); c.restore(); c.stroke()

def draw_leaks(c, t):
    for i, (px, py) in enumerate(PIPES):   # giant glass syrup dispensers with chrome lids + spouts
        c.set_source_rgb(*rgb('#3a4048')); rrect(c, px - 80, py - 130, 160, 30, 10); c.fill()   # chrome lid
        c.set_source_rgb(*rgb('#556070')); rrect(c, px - 12, py - 154, 24, 28, 6); c.fill()
        c.set_source_rgba(0.55, 0.62, 0.68, 0.35); rrect(c, px - 76, py - 100, 152, 200, 22); c.fill()   # glass
        lvl = py - 60 + 10 * math.sin(t * 1.3 + i)
        c.set_source_rgb(*SY_D); rrect(c, px - 70, lvl, 140, py + 94 - lvl, 18); c.fill()
        c.set_source_rgb(*SY_L); c.rectangle(px - 56, lvl + 10, 12, py + 70 - lvl); c.fill()
        c.set_source_rgb(*rgb('#3a4048')); c.move_to(px - 26, py + 100); c.line_to(px + 26, py + 100); c.line_to(px + 12, py + 124); c.line_to(px - 12, py + 124); c.close_path(); c.fill()   # spout
        q = (t * 0.9 + i * 0.37) % 1; c.set_source_rgba(*SY_L, 0.9 * (1 - q)); c.arc(px, py + 130 + q * 100, 8, 0, 2 * math.pi); c.fill()   # drip

def choc_surf(x, t, ly): return ly + 6 * math.sin(x * 0.010 + t * 0.9) + 3 * math.sin(x * 0.03 - t * 1.2)
def draw_water(c, t, f):
    ly = SL[min(f, len(SL) - 1)]
    c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, choc_surf(x, t, ly))
    c.line_to(W, H); c.close_path(); c.set_source_rgba(*SY_L, 1); c.fill()
    c.set_source_rgb(*SY_D); c.rectangle(0, ly + 40, W, H - ly); c.fill()
    c.set_source_rgba(0.85, 0.6, 0.3, 0.6); c.set_line_width(5)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, choc_surf(x, t, ly) + 3)
    c.stroke()
    c.set_source_rgba(0.85, 0.6, 0.3, 0.3); c.set_line_width(4)   # slow swirls
    for j in range(4):
        c.save(); c.translate(150 + j * 260, ly + 60); c.scale(1, 0.25); c.arc(0, 0, 50, t * 0.6 + j, t * 0.6 + j + 3.5); c.restore(); c.stroke()
    c.set_source_rgba(0.95, 0.85, 0.5, 0.9)   # a few floating butter pats
    for j, x0 in enumerate((180, 620, 930)):
        x = (x0 + t * 10) % W; y = choc_surf(x, t, ly) - 6; rrect(c, x - 22, y - 10, 44, 18, 4); c.fill()

def draw_deck(c, t):
    x0, x1 = 0, XMIN - R   # left wall: giant pancake stack with butter on top
    for k, yy in enumerate(range(H - 60, 740, -58)):
        c.set_source_rgb(*rgb('#8a5a2a')); rrect(c, x0 - 20, yy, x1 - x0 + 20, 56, 26); c.fill()
        c.set_source_rgb(*rgb(PANC[k % 2])); rrect(c, x0 - 20, yy, x1 - x0 + 20, 44, 22); c.fill()
        top = yy
    c.set_source_rgb(*rgb('#f0d878')); rrect(c, x1 / 2 - 30, top - 30, 60, 34, 6); c.fill()
    c.set_source_rgb(*SY_D); c.move_to(x0 - 20, top + 10); c.line_to(x1, top + 10); c.line_to(x1, top + 60); c.curve_to(x1 - 20, top + 100, x1 - 40, top + 40, x1 - 60, top + 50); c.line_to(x0 - 20, top + 30); c.close_path(); c.fill()
    x0, x1 = XMAX + R, W   # right wall: stacked wooden syrup crates
    for k, yy in enumerate(range(760, H, 110)):
        c.set_source_rgb(*rgb('#5e4229' if k % 2 else '#6a4a30')); rrect(c, x0 + 4, yy + 4, x1 - x0, 104, 6); c.fill()
        c.set_source_rgb(*rgb('#3e2a1a')); c.set_line_width(5); c.rectangle(x0 + 10, yy + 10, x1 - x0 - 10, 92); c.stroke()
        c.set_source_rgb(*rgb('#c8a46a')); c.arc((x0 + x1) / 2 + 4, yy + 56, 22, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#8a3a2a')); c.move_to((x0 + x1) / 2 + 4, yy + 40); c.line_to((x0 + x1) / 2 + 18, yy + 62); c.line_to((x0 + x1) / 2 - 10, yy + 62); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#b8c0c8')); c.rectangle(XMIN - R, GRATE, XMAX - XMIN + 2 * R, 26); c.fill()   # chrome-edged diner counter
    c.set_source_rgb(*rgb('#8a3a3a')); c.rectangle(XMIN - R, GRATE + 26, XMAX - XMIN + 2 * R, 60); c.fill()
    c.set_source_rgb(*rgb('#6a2a2a')); c.rectangle(XMIN - R, GRATE + 80, XMAX - XMIN + 2 * R, 6); c.fill()
    c.set_source_rgb(*rgb('#4a4e58')); c.set_line_width(10)
    for x in (XMIN + 20, 450, 680, XMAX - 40):
        c.move_to(x, GRATE + 86); c.line_to(x, H); c.stroke()
    c.set_source_rgb(*rgb('#e8e4dc')); c.save(); c.translate(660, GRATE - 8); c.scale(60, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # a plate on the counter (decor)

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
