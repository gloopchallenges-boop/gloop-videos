"""2026-12-26 v2 — RISING DANGER – TIDE GAP m: the RISING TIDE (based on 2026-12-20 v2 soup flood). In a sea cave at
night the tide is coming in. Gloop is a passive rigid ball (Ball) bouncing on a flat rock ledge between a barnacled rock
pillar and a stack of washed-up shipwreck barrels (walls). Sea water rises from frame 0 at a seeded-random rate: waves
crash in through holes in the cave wall (surges) and backwash sometimes pulls it down. TIDE GAP = distance from the water
up to the ledge. If the water touches Gloop he's soaked = fail (seaweedy & dizzy, claw collects him)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the rising tide'
SEED = int(os.environ.get('SEED', 11))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE RISING TIDE?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'SOAKED!'; S.FAIL_SIZE = 150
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
S.events = [[0.05, 'rumble', 1.2], [0.3, 'splash']]
for e in EVS:
    if e['t'] < S.T_RES: S.events.append([e['t'], 'splash' if e['a'] > 0 else 'whoosh']); S.events.append([e['t'], 'rumble', min(e['d'], 1.2)])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.35])
if T_FAIL: S.events += [[T_FAIL, 'splash'], [T_FAIL + 0.1, 'pop'], [T_FAIL + 0.4, 'splash']]
S.AMB = {'drone': 44, 'rumble': 0.025}
for e in EVS:
    if e['a'] > 0 and e['t'] < S.T_RES: S.events.append([max(0, e['t'] - 0.15), 'rumble', 0.5])

def draw_bar(c, t, f):
    g = GAP[f]; surge = any(e['t'] <= t < e['t'] + e['d'] and e['a'] > 0 for e in EVS)
    bx = bar(c, g / 6.0, f'TIDE GAP {g:.1f} m', good_bad_col(g / 4.0), 0.12 if surge else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#3aa0d8'))
    c.move_to(0, -28); c.curve_to(10, -10, 24, 2, 24, 12); c.curve_to(24, 26, 12, 32, 0, 32); c.curve_to(-12, 32, -24, 26, -24, 12); c.curve_to(-24, 2, -10, -10, 0, -28); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(-8, 12, 6, 0, 2 * math.pi); c.fill(); c.restore()
S.draw_bar = draw_bar

PIPES = [(250, 800), (830, 760), (250, 1080)]   # holes in the cave wall where waves crash in (x, y)
SY_D, SY_L = (0.10, 0.30, 0.40), (0.20, 0.48, 0.58)
def draw_bg(c, t, f):
    # sea cave at night: dark rock walls, the cave mouth opening onto a moonlit sea, hanging stalactites
    c.set_source_rgb(*rgb('#1a1e26')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#141822'))
    for (x0, w0, y0) in ((0, 260, 420), (380, 200, 380), (700, 380, 440)):
        c.move_to(x0, HEAD); c.line_to(x0 + w0, HEAD); c.line_to(x0 + w0 * 0.6, y0 + 120); c.line_to(x0 + w0 * 0.3, y0); c.close_path(); c.fill()
    c.save(); c.move_to(410, 1240); c.curve_to(410, 900, 470, 660, 570, 640); c.curve_to(670, 660, 730, 900, 730, 1240); c.close_path(); c.clip()   # cave mouth
    c.set_source_rgb(*rgb('#1e3050')); c.paint()
    c.set_source_rgb(*rgb('#e8e4cc')); c.arc(640, 740, 44, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#24406a')); c.rectangle(300, 980, 520, 300); c.fill()
    c.set_source_rgba(0.9, 0.9, 0.75, 0.35); c.set_line_width(4)
    for k in range(6): y = 1000 + k * 26; xo = 560 + 30 * math.sin(t * 0.8 + k); c.move_to(xo + 40 + k * 6, y); c.line_to(xo + 90 - k * 4, y); c.stroke()
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)   # rock strata
    for yy in (520, 700, 900, 1100): c.move_to(0, yy); c.curve_to(250, yy + 30, 500, yy - 20, 330, yy + 10); c.stroke(); c.move_to(780, yy - 10); c.curve_to(900, yy + 20, 1000, yy - 10, W, yy + 15); c.stroke()
    for (sx, sl) in ((120, 90), (470, 60), (880, 110), (1000, 70)):   # stalactites
        c.set_source_rgb(*rgb('#2a2e38')); c.move_to(sx - 26, HEAD); c.line_to(sx + 26, HEAD); c.line_to(sx, HEAD + sl); c.close_path(); c.fill()
        q = (t * 0.6 + sx * 0.01) % 1; c.set_source_rgba(0.6, 0.8, 0.9, 0.7 * (1 - q)); c.arc(sx, HEAD + sl + q * 500, 5, 0, 2 * math.pi); c.fill()   # drip

def draw_gush(c, t, f):
    for e in EVS:
        if e['a'] > 0 and e['t'] <= t < e['t'] + e['d'] and (e['t'] < S.T_RES or e['t'] < S.T_START):
            px, py = PIPES[e['pipe']]; k = min(1, (t - e['t']) / 0.2, (e['t'] + e['d'] - t) / 0.2, (S.T_RES + 0.25 - t) / 0.25)
            if k <= 0: continue
            ly = SL[min(f, len(SL) - 1)]; sx, sy = px, py + 40
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for wdt, col in ((48, SY_L), (18, (0.75, 0.88, 0.92))):
                c.set_source_rgba(*col, 0.95); c.set_line_width(wdt * k)
                c.move_to(sx, sy); c.curve_to(sx + 40, sy + 40, sx + 30 + 3 * math.sin(t * 7), ly - 80, sx + 30, ly + 10); c.stroke()
            c.set_source_rgba(0.9, 0.95, 0.97, 0.9 * k)   # foam spray burst at the hole + splash at the surface
            for j in range(6):
                a = -0.6 + j * 0.35; rr = 50 + 30 * abs(math.sin(t * 9 + j))
                c.arc(sx + rr * math.cos(a), sy - 10 + rr * math.sin(a) * 0.6, 9, 0, 2 * math.pi); c.fill()
            for j in range(4): c.save(); c.translate(sx + 30 + (j - 1.5) * 30, ly - 6 - 16 * abs(math.sin(t * 8 + j))); c.scale(15, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        if e['a'] < 0 and e['t'] <= t < e['t'] + e['d'] and e['t'] < S.T_RES:   # backwash: water pulling out toward the cave mouth
            ly = SL[min(f, len(SL) - 1)]; c.set_source_rgba(0.8, 0.9, 0.95, 0.6); c.set_line_width(5)
            for j in range(4):
                x0 = 200 + ((t * 260 + j * 200) % 700); c.move_to(x0, ly + 30 + j * 14); c.line_to(x0 + 60, ly + 30 + j * 14); c.line_to(x0 + 46, ly + 20 + j * 14); c.stroke()

def draw_leaks(c, t):
    for i, (px, py) in enumerate(PIPES):   # dark holes in the cave wall, dripping, with barnacles + seaweed around them
        c.set_source_rgb(*rgb('#2c303a')); c.save(); c.translate(px, py); c.scale(100, 74); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#080a10')); c.save(); c.translate(px, py + 6); c.scale(76, 54); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#2a5a3a')); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in (-50, -10, 34):
            sw = 8 * math.sin(t * 2 + j + i); c.move_to(px + j, py + 52); c.curve_to(px + j + sw, py + 80, px + j - sw, py + 100, px + j + sw, py + 128); c.stroke()
        c.set_source_rgb(*rgb('#c8c0b0'))
        for j in range(5): a = math.pi * (1.05 + j * 0.2); c.arc(px + 96 * math.cos(a), py + 70 * math.sin(a), 8, 0, 2 * math.pi); c.fill()
        q = (t * 0.9 + i * 0.37) % 1; c.set_source_rgba(*SY_L, 0.9 * (1 - q)); c.arc(px, py + 60 + q * 120, 7, 0, 2 * math.pi); c.fill()

def choc_surf(x, t, ly): return ly + 6 * math.sin(x * 0.010 + t * 0.9) + 3 * math.sin(x * 0.03 - t * 1.2)
def draw_water(c, t, f):
    ly = SL[min(f, len(SL) - 1)]
    c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, choc_surf(x, t, ly))
    c.line_to(W, H); c.close_path(); c.set_source_rgba(*SY_L, 1); c.fill()
    c.set_source_rgb(*SY_D); c.rectangle(0, ly + 40, W, H - ly); c.fill()
    c.set_source_rgba(0.85, 0.94, 0.96, 0.8); c.set_line_width(6)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, choc_surf(x, t, ly) + 3)
    c.stroke()
    c.set_source_rgba(0.8, 0.92, 0.95, 0.25); c.set_line_width(4)   # slow swirls
    for j in range(4):
        c.save(); c.translate(150 + j * 260, ly + 60); c.scale(1, 0.25); c.arc(0, 0, 50, t * 0.6 + j, t * 0.6 + j + 3.5); c.restore(); c.stroke()
    for j, x0 in enumerate((180, 420, 620, 930, 760)):   # a few floating croutons + basil leaves
        x = (x0 + t * 10) % W; y = choc_surf(x, t, ly) - 4
        c.save(); c.translate(x, y); c.rotate(0.3 * math.sin(t + j))
        if j % 2 == 0: c.set_source_rgba(0.9, 0.96, 0.98, 0.85); c.scale(1.6, 0.5); c.arc(0, 0, 16, 0, 2 * math.pi); c.fill()   # foam patch
        else: c.set_source_rgb(*rgb('#2a6a3a')); c.scale(1, 0.35); c.arc(0, 0, 22, 0, 2 * math.pi); c.fill()   # floating kelp
        c.restore()

def draw_deck(c, t):
    x1 = XMIN - R   # left wall: tall barnacled rock pillar
    c.set_source_rgb(*rgb('#3a3e48')); c.move_to(-10, 560); c.curve_to(x1 + 20, 600, x1 - 10, 900, x1 + 4, 1100); c.line_to(x1, H); c.line_to(-10, H); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.06); c.rectangle(20, 620, 30, 1200); c.fill()
    c.set_source_rgb(*rgb('#c8c0b0'))
    for j in range(16): c.arc(18 + (j * 37) % (x1 - 30), 1000 + (j * 83) % 700, 7 + j % 3 * 2, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a5a3a')); c.set_line_width(8)
    for j in range(5): x = 20 + j * 24; c.move_to(x, 1250); c.curve_to(x + 8 * math.sin(t * 2 + j), 1300, x - 6, 1340, x + 6 * math.sin(t * 2 + j), 1380); c.stroke()
    x0 = XMAX + R   # right wall: stack of washed-up shipwreck barrels
    for k, yy in enumerate(range(H - 190, 640, -190)):
        c.set_source_rgb(*rgb('#6a4a30' if k % 2 else '#5a3e28')); rrect(c, x0 + 2, yy, W - x0 + 40, 186, 30); c.fill()
        c.set_source_rgb(*rgb('#3a3e44'))
        for q in (30, 146): c.rectangle(x0 + 2, yy + q, W - x0 + 40, 12); c.fill()
        c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
        for xx in range(int(x0) + 24, W, 24): c.move_to(xx, yy + 6); c.line_to(xx, yy + 180); c.stroke()
    c.set_source_rgb(*rgb('#4a4e58')); c.move_to(XMIN - R, GRATE); c.line_to(XMAX + R, GRATE); c.line_to(XMAX + R - 20, GRATE + 110); c.curve_to(700, GRATE + 160, 300, GRATE + 140, XMIN - R + 10, GRATE + 100); c.close_path(); c.fill()   # flat rock ledge
    c.set_source_rgb(*rgb('#6a6e78')); c.rectangle(XMIN - R, GRATE, XMAX - XMIN + 2 * R, 14); c.fill()
    c.set_source_rgb(*rgb('#3a3e46')); c.move_to(420, GRATE + 130); c.line_to(480, H); c.line_to(640, H); c.line_to(700, GRATE + 140); c.close_path(); c.fill()   # rock stem below the ledge
    c.set_source_rgb(*rgb('#d86a5a'))   # a little starfish (decor)
    c.save(); c.translate(700, GRATE + 50); c.rotate(0.3)
    for j in range(5): a = j * 2 * math.pi / 5 - math.pi / 2; c.move_to(0, 0); c.line_to(22 * math.cos(a - 0.3), 22 * math.sin(a - 0.3)); c.line_to(40 * math.cos(a), 40 * math.sin(a)); c.line_to(22 * math.cos(a + 0.3), 22 * math.sin(a + 0.3)); c.close_path(); c.fill()
    c.restore()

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
        if abs(t - tl) < 0.5 / FPS and tl < S.T_RES: PS.spawn(xl, GRATE, 5, (0.55, 0.58, 0.62), 200, 0.35, grav=900, r=4)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        rs = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'mingap', round(min(GAP[int(S.T_START * FPS):rs + 1]), 2), 'final', round(GAP[rs], 2), 'gulps', len([e for e in EVS if e['a'] < 0 and e['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
