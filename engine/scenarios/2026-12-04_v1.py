"""2026-12-04 v1 — RISING DANGER – SNOW GAP m: the BLIZZARD (normal style; based on 2026-11-28 v3). Gloop is a
passive rigid ball bouncing on a wooden cabin porch deck between two firewood stacks (walls) in a snowy mountain
village at night. Snow piles up from frame 0 at a seeded-random rate: snow slabs avalanche off three cabin roofs behind
(surges) and sometimes a wind gust blows the drift away (gulps). SNOW GAP = distance from the drift up to the deck.
If the snow touches Gloop he's buried = fail (snow-covered & dizzy, claw collects him)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the blizzard'
SEED = int(os.environ.get('SEED', 13))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE BLIZZARD?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'BURIED!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GRATE = 1270; R = 58; XMIN, XMAX = 190, 890; PXM = 100.0
SL0 = 1880; BASE = float(os.environ.get('BASE', 18))

EVS = []; t = rng.uniform(0.0, 0.4)   # pipe surges (+) and drain gulps (-)
while t < S.T_END + 1:
    gulp = rng.random() < 0.3
    EVS.append({'t': t, 'd': rng.uniform(0.8, 1.6), 'a': (-rng.uniform(25, 45) if gulp else rng.uniform(30, 75)), 'pipe': rng.randrange(3)})
    t += rng.uniform(1.0, 2.2)
PIPES = [(250, 900), (830, 860), (540, 1010)]   # roof edges (x, y) snow slides off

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
    if e['t'] < S.T_RES: S.events.append([e['t'], 'thump' if e['a'] > 0 else 'whoosh', 0.3] if e['a'] > 0 else [e['t'], 'whoosh']); S.events.append([e['t'], 'rumble', min(e['d'], 1.2)])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.35])
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.1, 'pop'], [T_FAIL + 0.4, 'thump', 0.6]]
S.AMB = {'drone': 48, 'wind': 0.03, 'rumble': 0.015}
for e in EVS:
    if e['a'] > 0 and e['t'] < S.T_RES: S.events.append([max(0, e['t'] - 0.15), 'creak'])


def draw_bar(c, t, f):
    g = GAP[f]; surge = any(e['t'] <= t < e['t'] + e['d'] and e['a'] > 0 for e in EVS)
    bx = bar(c, g / 6.0, f'SNOW GAP {g:.1f} m', good_bad_col(g / 4.0), 0.12 if surge else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 236); c.set_source_rgb(*rgb('#dfe8f2')); c.set_line_width(6); c.set_line_cap(1)
    for k in range(3):   # snowflake icon
        a = k * math.pi / 3; c.move_to(-20 * math.cos(a), -20 * math.sin(a)); c.line_to(20 * math.cos(a), 20 * math.sin(a))
    c.stroke(); c.restore()
S.draw_bar = draw_bar

PRNG = random.Random(99)
LUMPS = [(PRNG.uniform(0, W), PRNG.uniform(-10, 40), PRNG.uniform(18, 30), PRNG.random()) for _ in range(60)]
FLAKES = [(PRNG.uniform(0, W), PRNG.uniform(0, H), PRNG.uniform(2.5, 6), PRNG.uniform(60, 140), PRNG.random() * 6) for _ in range(140)]
STARS = [(PRNG.uniform(0, W), PRNG.uniform(HEAD, 700), PRNG.uniform(1, 2.5)) for _ in range(40)]
CAB = [(250, 900, 330, '#3a2a28'), (830, 860, 320, '#33262a'), (540, 1010, 300, '#2e2228')]
def draw_bg(c, t, f):
    c.set_source_rgb(*rgb('#141a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (sx, sy, r_) in STARS: c.set_source_rgba(0.8, 0.85, 1, 0.35); c.arc(sx, sy, r_, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8dde8')); c.arc(870, 500, 46, 0, 2 * math.pi); c.fill()   # moon (the one quiet light)
    c.set_source_rgb(*rgb('#141a2c')); c.arc(890, 488, 40, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#232c44'))   # mountains
    c.move_to(0, 900); c.line_to(220, 600); c.line_to(420, 820); c.line_to(640, 560); c.line_to(880, 800); c.line_to(W, 640); c.line_to(W, 1200); c.line_to(0, 1200); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8a96ae'))
    for (px, py) in ((220, 600), (640, 560)):
        c.move_to(px, py); c.line_to(px - 60, py + 80); c.line_to(px - 20, py + 66); c.line_to(px + 10, py + 86); c.line_to(px + 56, py + 70); c.close_path(); c.fill()
    for (cx, ry, w2, col) in CAB:   # log cabins with heavy snow on the roofs (roof edge = where the slabs slide off)
        c.set_source_rgb(*rgb(col)); c.rectangle(cx - w2 / 2 + 20, ry, w2 - 40, 420); c.fill()
        c.set_source_rgb(*rgb('#24181a')); c.set_line_width(3)
        for yy in range(int(ry) + 20, int(ry) + 420, 26): c.move_to(cx - w2 / 2 + 20, yy); c.line_to(cx + w2 / 2 - 20, yy); c.stroke()
        c.set_source_rgb(*rgb('#8a6a40')); c.rectangle(cx - 40, ry + 70, 80, 70); c.fill()   # warm window
        c.set_source_rgb(*rgb('#24181a')); c.rectangle(cx - 3, ry + 70, 6, 70); c.fill(); c.rectangle(cx - 40, ry + 102, 80, 6); c.fill()
        c.set_source_rgb(*rgb('#2a1c1c')); c.move_to(cx - w2 / 2, ry + 4); c.line_to(cx, ry - 150); c.line_to(cx + w2 / 2, ry + 4); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c4cede')); c.move_to(cx - w2 / 2 - 14, ry + 8); c.line_to(cx, ry - 172); c.line_to(cx + w2 / 2 + 14, ry + 8)
        c.curve_to(cx + w2 / 4, ry - 14, cx - w2 / 4, ry + 20, cx - w2 / 2 - 14, ry + 8); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#b0bccf'))
        for k in range(5): c.move_to(cx - w2 / 2 + 10 + k * w2 / 5, ry + 8); c.line_to(cx - w2 / 2 + 18 + k * w2 / 5, ry + 30); c.line_to(cx - w2 / 2 + 26 + k * w2 / 5, ry + 8); c.fill()   # icicles

def clump(c, x, y, r_, sh):
    c.set_source_rgb(*rgb('#b4bfd2' if sh < 0.6 else '#a2aec4'))
    c.arc(x - r_ * 0.4, y, r_ * 0.7, 0, 2 * math.pi); c.fill(); c.arc(x + r_ * 0.4, y + 2, r_ * 0.65, 0, 2 * math.pi); c.fill(); c.arc(x, y - r_ * 0.4, r_ * 0.6, 0, 2 * math.pi); c.fill()

def draw_gush(c, t, f):
    for e in EVS:
        if e['a'] > 0 and e['t'] <= t < e['t'] + e['d'] and (e['t'] < S.T_RES or e['t'] < S.T_START):
            cx, ry, w2, _ = CAB[e['pipe']]; k = min(1, (t - e['t']) / 0.2, (e['t'] + e['d'] - t) / 0.2)
            ly = SL[min(f, len(SL) - 1)]
            for side in (-1, 1):   # snow slabs sliding off both roof edges, tumbling down to the drift
                px = cx + side * (w2 / 2 + 10)
                for j in range(12):
                    q = (t * 1.5 + j / 12) % 1; jx = 26 * math.sin(j * 2.7)
                    if q < 1 - k * 0.999 and k < 1: continue
                    clump(c, px + side * (20 + 70 * q) + jx, ry + 10 + (ly - ry - 10) * q * q, 16 + 6 * ((j * 0.37) % 1), (j * 0.37) % 1)
        if e['a'] < 0 and e['t'] <= t < e['t'] + e['d'] and e['t'] < S.T_RES:   # wind gust blows the drift away
            ly = SL[min(f, len(SL) - 1)]; c.set_source_rgba(0.85, 0.9, 1.0, 0.45); c.set_line_width(5); c.set_line_cap(1)
            for j in range(6):
                q = (t * 1.3 + j / 6) % 1; yy = ly - 30 - 80 * ((j * 0.53) % 1)
                c.move_to(-200 + q * 1500, yy); c.line_to(-60 + q * 1500, yy - 6); c.stroke()

def draw_leaks(c, t):
    pass

def snow_surf(x, t, ly): return ly + 10 * math.sin(x * 0.012 + 0.4) + 6 * math.sin(x * 0.037 - t * 0.3)
def draw_water(c, t, f):
    ly = SL[min(f, len(SL) - 1)]
    c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, snow_surf(x, t, ly) + 10)
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#9eaac0')); c.fill()
    c.set_source_rgb(*rgb('#8592aa')); c.rectangle(0, ly + 120, W, H - ly); c.fill()
    for (x, dy, r_, sh) in LUMPS:
        y = snow_surf(x, t, ly) + dy
        clump(c, x, y + (30 if dy > 25 else 0), r_ * (0.8 if dy > 25 else 1), min(sh, 0.65) if dy > 25 else sh)

def draw_flakes(c, t):
    c.set_source_rgba(0.9, 0.93, 1.0, 0.7)
    for (x, y, r_, sp, ph) in FLAKES:
        yy = HEAD + (y + t * sp) % (H - HEAD); xx = (x + 30 * math.sin(t * 0.8 + ph) - t * 40) % W
        c.arc(xx, yy, r_, 0, 2 * math.pi); c.fill()

def draw_deck(c, t):
    for (x0, x1) in ((0, XMIN - R), (XMAX + R, W)):   # firewood stacks = walls (log ends)
        c.set_source_rgb(*rgb('#2a1c16')); c.rectangle(x0, 760, x1 - x0, H - 760); c.fill()
        for k, yy in enumerate(range(790, H, 56)):
            for j in range(3):
                lx = x0 + 22 + j * (x1 - x0 - 30) / 3 + (14 if k % 2 else 0)
                c.set_source_rgb(*rgb('#6a4a30')); c.arc(lx, yy, 25, 0, 2 * math.pi); c.fill()
                c.set_source_rgb(*rgb('#a07a50')); c.arc(lx, yy, 18, 0, 2 * math.pi); c.fill()
                c.set_source_rgb(*rgb('#6a4a30')); c.set_line_width(2); c.arc(lx, yy, 9, 0, 2 * math.pi); c.stroke()
        c.set_source_rgb(*rgb('#c4cede')); rrect(c, x0 - 10, 744, x1 - x0 + 20, 34, 16); c.fill()   # snow cap
    c.set_source_rgb(*rgb('#7a5236')); c.rectangle(XMIN - R, GRATE, XMAX - XMIN + 2 * R, 24); c.fill()   # porch deck
    c.set_source_rgb(*rgb('#5a3a26')); c.set_line_width(3)
    for x in range(XMIN - R, XMAX + R, 90): c.move_to(x, GRATE); c.line_to(x, GRATE + 24); c.stroke()
    c.set_source_rgb(*rgb('#4a3020')); c.rectangle(XMIN - R, GRATE + 24, XMAX - XMIN + 2 * R, 12); c.fill()
    c.set_line_width(16)
    for x in (XMIN + 20, 450, 680, XMAX - 40):   # wooden posts
        c.move_to(x, GRATE + 36); c.line_to(x, H); c.stroke()
    c.set_source_rgb(*rgb('#4a6a4a')); rrect(c, 640, GRATE - 50, 40, 50, 6); c.fill()   # a lantern-less bucket (decor)
    c.set_source_rgb(*rgb('#c4cede')); rrect(c, 636, GRATE - 58, 48, 12, 6); c.fill()

def draw_ruler(c, f):
    ly = SL[min(f, len(SL) - 1)]; x = 1000
    if ly - GRATE < 10: return
    c.set_source_rgba(0.9, 0.92, 1.0, 0.6); c.set_line_width(4); c.set_dash([10, 8]); c.move_to(x, GRATE + 24); c.line_to(x, ly); c.stroke(); c.set_dash([])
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
        for j in range(5): clump(c, gx - 40 + j * 20, gy - R * 0.6 + 6 * math.sin(j * 2.1), 15, (j * 0.31) % 1)
    draw_ruler(c, f)
    draw_water(c, t, f); draw_gush(c, t, f); draw_flakes(c, t)
    if T_FAIL and abs(t - T_FAIL) < 0.5 / FPS: PS.spawn(FX, SL[fi], 24, (0.85, 0.88, 0.95), 650, 0.7, grav=2000, r=10)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and tl < S.T_RES: PS.spawn(xl, GRATE, 5, (0.8, 0.85, 0.95), 200, 0.35, grav=900, r=4)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        rs = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'mingap', round(min(GAP[int(S.T_START * FPS):rs + 1]), 2), 'final', round(GAP[rs], 2), 'gulps', len([e for e in EVS if e['a'] < 0 and e['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
