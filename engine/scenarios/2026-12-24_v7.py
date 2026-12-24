"""2026-12-24 v7 — GRIP / TUG – GRIP % (CHRISTMAS EVE special, skin antlers; reskin of 2026-12-10 v1 snow blower). Gloop is a
passive rigid ball bouncing on a soft rug (every landing dents it) in a living room on Christmas Eve night, between a stack of
wrapped presents (left) and the floor nozzle of a giant upright VACUUM CLEANER (right) that is tidying up torn wrapping paper.
Its motor revs in seeded-random suction surges that drag him toward the nozzle (sideways + mild lift) and drain his GRIP,
faster the closer he is; wrapping-paper scraps and ribbons stream into the nozzle too. GRIP 0% = slurped in and puffed back
out of the dust bag, covered in paper confetti & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('antlers')

SAY = 'the Christmas vacuum'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE CHRISTMAS VACUUM?'; S.HOOK2_SIZE = 70; S.FAIL_WORD = 'SLURP!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 230, 800; ROCK_X = XMAX + R
DRAIN, REGEN, PULL, LIFT = float(os.environ.get('DRAIN', 55)), 5.0, 900.0, 300.0
CHUTE = (900, 900)

BURSTS = []; t = -0.2
while t < S.T_END + 1:
    s = rng.uniform(0.45, 1.0); d = rng.uniform(0.7, 1.6)
    BURSTS.append({'t': t, 'd': d, 's': s}); t += d + rng.uniform(0.8, 2.0)
def burst(t):
    for b in BURSTS:
        if b['t'] <= t < b['t'] + b['d']:
            k = min(1, (t - b['t']) / 0.2, (b['t'] + b['d'] - t) / 0.2); return b['s'] * k
    return 0.0

TER = Terrain(GROUND, seed=SEED, bumps=5, amp=14, soft=True)
N0 = int(40 * FPS); GX, GYS, GRIP, SUCK, HS = [], [], [], [], []
ball = Ball(rng.uniform(300, 560), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 290), dent=0.004)
grip = 100.0; T_FAIL = None; FX = FY = 0
for f in range(N0):
    t = f / FPS; P = burst(t) if T_FAIL is None else 0.0
    prox = clamp(1 - (800 - ball.x) / 760, 0, 1)
    if T_FAIL is None:
        ball.vx += P * PULL * (0.3 + 0.7 * prox) / FPS
        ball.vy -= P * LIFT * (0.3 + 0.7 * prox) / FPS   # steady field toward the hole (never a kick)
    ball.step(t)
    if T_FAIL is None and S.T_START <= t < S.T_END:
        grip = clamp(grip - (DRAIN * P * (0.25 + prox ** 1.5)) / FPS + (REGEN / FPS if P == 0 else 0), 0, 100)
        if grip <= 0: T_FAIL = t; FX, FY = ball.x, ball.y; ball.dent = 0
    GX.append(ball.x); GYS.append(ball.y); GRIP.append(grip); SUCK.append(P); HS.append(TER.snapshot())
SPIN = [0.0]
for f in range(1, N0): SPIN.append(SPIN[-1] + 22 * SUCK[f] / FPS)
def sum_spin(t): return SPIN[min(int(t * FPS), N0 - 1)]
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
SPIT = (520, TER.y(520) - R)
S.GRAB = SPIT if T_FAIL else (540, GROUND - R)
END = S.END = Ending(S)
if not T_FAIL: gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
def gy_at(x, f): return HS[min(f, N0 - 1)][int(clamp(x, 0, W - 1))]
S.events = [[0.05, 'whoosh']]
for b in BURSTS:
    if b['t'] < S.T_RES: S.events.append([max(0, b['t']), 'whoosh']); S.events.append([max(0, b['t']) + 0.3, 'rumble', min(b['d'], S.T_RES - b['t'] + 0.2)])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.4, 'whoosh'], [T_FAIL + 0.85, 'pop'], [T_FAIL + 0.9, 'whoosh'], [T_FAIL + 1.45, 'thump', 0.9]]
S.AMB = {'drone': 46, 'wind': 0.0, 'rumble': 0.04}

def draw_bar(c, t, f):
    p = GRIP[f] / 100; down = SUCK[f] > 0.05 and t < S.T_RES
    bx = bar(c, p, f'GRIP {int(math.ceil(GRIP[f]))}%', good_bad_col(p), 0.1 if down else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231); c.set_source_rgb(*rgb('#ffb347')); c.arc(0, 6, 18, 0, 2 * math.pi); c.fill()
    for dx in (-16, -5, 6, 17): c.arc(dx, -16, 7, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar



_sr = random.Random(9)
FLAKES = [(_sr.uniform(0, 1), _sr.uniform(0, 1), _sr.uniform(2, 4), _sr.uniform(30, 60), _sr.uniform(0, 6)) for _ in range(30)]
PAPER = [(_sr.random(), _sr.uniform(-1, 1), _sr.choice(('#c83a44', '#3a9a5a', '#d8b84a', '#4a7ad0', '#e8e0d0')), _sr.uniform(0, 6)) for _ in range(26)]
SCRAPS = [(_sr.uniform(160, 760), _sr.choice(('#c83a44', '#3a9a5a', '#d8b84a', '#4a7ad0')), _sr.uniform(0, 3), _sr.uniform(14, 24)) for _ in range(14)]
BULBS = ('#ff5a5a', '#ffd84a', '#5ad0ff', '#7dff8a', '#ff8ad8')
WIN = (110, 470, 300, 330)   # window x, y, w, h
def draw_tree(c, t, cx, base, hgt):
    c.set_source_rgb(*rgb('#4a2e1e')); c.rectangle(cx - 16, base - 40, 32, 40); c.fill()
    c.set_source_rgb(*rgb('#7a2a30')); rrect(c, cx - 50, base - 30, 100, 40, 8); c.fill()   # pot
    for k in range(4):
        y0 = base - 40 - k * hgt * 0.22; w0 = (1 - k * 0.2) * hgt * 0.36
        c.set_source_rgb(*rgb(('#1e4a32', '#22543a', '#265c40', '#2a6446')[k])); c.move_to(cx - w0, y0); c.line_to(cx, y0 - hgt * 0.36); c.line_to(cx + w0, y0); c.close_path(); c.fill()
    for i in range(22):   # string lights, twinkling
        u = i / 22; yy = base - 60 - u * hgt * 0.78; ww = (1 - u) * hgt * 0.32
        xx = cx + ww * math.sin(i * 2.1)
        on = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7)
        c.set_source_rgba(*rgb(BULBS[i % 5]), on); c.arc(xx, yy, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffd84a')); star_path(c, cx, base - 40 - hgt * 0.9, 26); c.fill()
def draw_bg(c, t, P):   # living room on Christmas Eve: wallpaper, snowy window, fireplace with stockings, tree, rug
    c.set_source_rgb(*rgb('#2a1c24')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#30202a'))
    for x in range(0, W, 80): c.rectangle(x, HEAD, 34, 1150 - HEAD); c.fill()   # striped wallpaper
    c.set_source_rgb(*rgb('#3e2820')); c.rectangle(0, 1150, W, 40); c.fill()   # dado rail
    c.set_source_rgb(*rgb('#24181e')); c.rectangle(0, 1190, W, GROUND - 1190); c.fill()
    # window with falling snow
    x, y, w, h = WIN
    c.set_source_rgb(*rgb('#161c34')); c.rectangle(x, y, w, h); c.fill()
    c.save(); c.rectangle(x, y, w, h); c.clip()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(x + w * 0.7, y + 70, 30, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a4462')); c.move_to(x, y + h); c.curve_to(x + 80, y + h - 70, x + 180, y + h - 40, x + w, y + h - 80); c.line_to(x + w, y + h); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8)
    for (fx, fy, r, v, ph) in FLAKES: c.arc(x + (fx * w + 10 * math.sin(t + ph)) % w, y + (fy * h + v * t) % h, r, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#5a3e2e')); c.set_line_width(14); c.rectangle(x, y, w, h); c.stroke()
    c.set_line_width(8); c.move_to(x + w / 2, y); c.line_to(x + w / 2, y + h); c.stroke(); c.move_to(x, y + h / 2); c.line_to(x + w, y + h / 2); c.stroke()
    c.set_source_rgb(*rgb('#e6edf8')); rrect(c, x - 6, y + h - 14, w + 12, 18, 8); c.fill()   # snow on the sill
    # wreath above the fireplace
    c.set_source_rgb(*rgb('#2a6446')); c.set_line_width(22); c.arc(610, 600, 62, 0, 2 * math.pi); c.stroke()
    for k in range(8): c.set_source_rgb(*rgb('#c83a44')); c.arc(610 + 62 * math.cos(k * 0.8), 600 + 62 * math.sin(k * 0.8), 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c83a44')); c.move_to(610, 662); c.line_to(586, 700); c.line_to(610, 690); c.line_to(634, 700); c.close_path(); c.fill()
    # fireplace with a low fire and stockings
    c.set_source_rgb(*rgb('#5a3a34')); c.rectangle(440, 760, 340, 430); c.fill()
    c.set_source_rgb(*rgb('#6e4a3e'))
    for yy in range(770, 1190, 38):
        for xx in range(440 + (yy // 38 % 2) * 30, 780, 60): c.rectangle(xx + 2, yy, 54, 34); c.fill()
    c.set_source_rgb(*rgb('#120c10')); rrect(c, 510, 900, 200, 290, 30); c.fill()
    fl = 0.8 + 0.2 * math.sin(t * 9)
    c.set_source_rgb(*rgb('#b8541e')); c.move_to(560, 1180); c.curve_to(570, 1120, 600, 1100 - 20 * fl, 610, 1060 - 30 * fl); c.curve_to(630, 1110, 660, 1130, 660, 1180); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d89a3a')); c.move_to(590, 1180); c.curve_to(595, 1140, 610, 1130, 612, 1110 - 15 * fl); c.curve_to(625, 1140, 635, 1150, 632, 1180); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a2e22')); rrect(c, 548, 1170, 130, 18, 8); c.fill()
    c.set_source_rgb(*rgb('#7a5444')); rrect(c, 420, 740, 380, 32, 6); c.fill()   # mantel
    for k, sx in enumerate((470, 560, 650, 740)):
        sw = math.sin(t * 1.5 + k) * 0.04 * (1 + 2 * P)
        c.save(); c.translate(sx, 772); c.rotate(sw)
        col = ('#c83a44', '#2a8a50', '#c83a44', '#2a8a50')[k]
        c.set_source_rgb(*rgb(col)); c.move_to(-18, 0); c.line_to(18, 0); c.line_to(18, 70); c.curve_to(18, 92, 30, 96, 44, 96); c.curve_to(52, 110, 40, 120, 20, 118); c.line_to(-6, 118); c.curve_to(-20, 118, -18, 104, -18, 92); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#f4f0ea')); rrect(c, -22, -4, 44, 22, 6); c.fill()
        c.restore()
    draw_tree(c, t, 250, 1180, 360)
    # small presents under the tree
    for (px, pw, ph, col) in ((150, 70, 50, '#3a7ad0'), (310, 60, 44, '#c83a44'), (370, 50, 36, '#d8b84a')):
        c.set_source_rgb(*rgb(col)); c.rectangle(px, 1180 - ph, pw, ph); c.fill()
        c.set_source_rgb(*rgb('#f4f0ea')); c.rectangle(px + pw / 2 - 4, 1180 - ph, 8, ph); c.fill()
    # floor + rug
    fi = min(int(t * FPS + 0.5), N0 - 1)
    c.set_source_rgb(*rgb('#3a2620')); c.rectangle(0, 1190, W, H); c.fill()
    c.set_source_rgb(*rgb('#2c1c18')); c.rectangle(0, GROUND - 30, W, 90); c.fill()
    TER.fill(c, HS[fi], '#8a2e36', '#4a1a22', '#a8424a')
    c.set_source_rgba(0.9, 0.8, 0.5, 0.35); c.set_line_width(5)
    for yy in (GROUND + 60, GROUND + 230): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    for k in range(9):   # rug diamond pattern
        cx = 60 + k * 120; cy = GROUND + 145
        c.set_source_rgba(0.95, 0.85, 0.55, 0.3); c.move_to(cx, cy - 50); c.line_to(cx + 40, cy); c.line_to(cx, cy + 50); c.line_to(cx - 40, cy); c.close_path(); c.fill()
    # leftover wrapping-paper scraps on the rug
    for (sx, col, rot, sz) in SCRAPS:
        c.save(); c.translate(sx, GROUND + 26 + (sx * 7) % 40); c.rotate(rot); c.set_source_rgb(*rgb(col)); c.move_to(-sz, -sz * 0.4); c.line_to(sz * 0.8, -sz * 0.6); c.line_to(sz, sz * 0.5); c.line_to(-sz * 0.6, sz * 0.4); c.close_path(); c.fill(); c.restore()

def draw_mast(c, t):   # left wall: a tall stack of wrapped presents
    bw = XMIN - R
    cols = (('#c83a44', '#f4f0ea'), ('#2a8a50', '#d8b84a'), ('#3a6ac0', '#f4f0ea'), ('#d8b84a', '#c83a44'), ('#8a4ac0', '#7dff8a'), ('#c83a44', '#2a8a50'))
    y = GROUND + 20
    for k, hh in enumerate((140, 120, 130, 110, 120, 100)):
        off = (k * 37) % 30 - 15; x0 = -30 + off; ww = bw + 30 - abs(off)
        y -= hh; col, rib = cols[k]
        c.set_source_rgb(*rgb(col)); rrect(c, x0, y, ww, hh, 6); c.fill()
        c.set_source_rgb(*rgb(rib)); c.rectangle(x0 + ww / 2 - 9, y, 18, hh); c.fill(); c.rectangle(x0, y + hh / 2 - 9, ww, 18); c.fill()
        c.set_source_rgba(0, 0, 0, 0.18); c.rectangle(x0, y + hh - 10, ww, 10); c.fill()
    c.set_source_rgb(*rgb('#d8b84a'))   # big bow on top
    for sd in (-1, 1): c.save(); c.translate(bw / 2 - 15 + sd * 34, y - 18); c.rotate(sd * 0.4); c.scale(40, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.arc(bw / 2 - 15, y - 16, 16, 0, 2 * math.pi); c.fill()

def draw_hole(c, t, P):   # the giant upright vacuum: floor nozzle (the right wall), tall body with dust bag, handle
    x0 = ROCK_X; j = 2.5 * math.sin(t * 60) * (0.3 + P)
    body, dbody, steel, dark = rgb('#5a6ac8'), rgb('#3a4688'), rgb('#9aa3b5'), rgb('#120e16')
    c.save(); c.translate(0, j)
    # handle + tall body
    c.set_source_rgb(*steel); c.rectangle(960, 560, 26, 400); c.fill()
    c.set_source_rgb(*rgb('#2a2a34')); rrect(c, 920, 520, 110, 60, 26); c.fill()   # grip
    c.set_source_rgb(*rgb('#2a2a34')); c.set_line_width(10); c.move_to(1040, 600); c.curve_to(1090, 700, 1060, 1200, 1100, 1500); c.stroke()   # cord
    infl = 1 + 0.06 * P
    c.set_source_rgb(*dbody); rrect(c, 900 - 10 * infl, 880, 160 * infl, 420, 50); c.fill()   # dust bag
    c.set_source_rgb(*body); rrect(c, 910 - 10 * infl, 890, 140 * infl, 400, 44); c.fill()
    c.set_source_rgba(1, 1, 1, 0.12); rrect(c, 930, 920, 26, 300, 13); c.fill()
    c.set_source_rgb(*rgb('#c83a44')); c.arc(980, 980, 22, 0, 2 * math.pi); c.fill()   # power light / button
    on = P > 0.05 and (t * 6) % 1 < 0.6
    c.set_source_rgb(*rgb('#7dff8a' if on else '#2a4a30')); c.arc(980, 1040, 10, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); rrect(c, CHUTE[0] - 30, CHUTE[1] - 10, 60, 20, 8); c.fill()   # bag zip / exhaust slot
    # holly sprig tied to the handle
    for sd in (-1, 1): c.save(); c.translate(973 + sd * 18, 610); c.rotate(sd * 0.5); c.scale(20, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*rgb('#2a8a50')); c.fill()
    c.set_source_rgb(*rgb('#c83a44')); c.arc(973, 610, 9, 0, 2 * math.pi); c.fill()
    # neck + floor nozzle housing (right wall)
    c.set_source_rgb(*dbody); c.rectangle(940, 1290, 90, 120); c.fill()
    top = GROUND - 200
    c.set_source_rgb(*body); rrect(c, x0 - 4, top, W - x0 + 60, GROUND - top + 16, 30); c.fill()
    c.set_source_rgb(*dark); rrect(c, x0 + 14, top + 40, W - x0 + 30, GROUND - top - 58, 18); c.fill()   # intake mouth
    c.save(); rrect(c, x0 + 14, top + 40, W - x0 + 30, GROUND - top - 58, 18); c.clip()
    off = (sum_spin(t) * 14 + t * 30) % 60   # spinning brush roll bristles
    c.set_source_rgb(*rgb('#4a4a58')); c.set_line_width(8)
    for k in range(-2, 8): xx = x0 + k * 60 + off; c.move_to(xx, GROUND - 22); c.line_to(xx + 22, top + 50); c.stroke()
    c.restore()
    c.set_source_rgb(*steel)   # front grille bars = the right wall
    for k in range(3): rrect(c, x0 - 4, top + 66 + k * 40, 30, 10, 5); c.fill()
    c.set_source_rgb(*rgb('#2a2a34')); rrect(c, x0 - 4, GROUND - 16, W - x0 + 60, 22, 8); c.fill()
    c.set_source_rgb(*rgb('#1a1a20')); c.arc(x0 + 60, GROUND + 10, 18, 0, 2 * math.pi); c.fill()   # wheel
    c.restore()
    if P > 0.05:
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(5)
        for i in range(12):   # air streaks into the nozzle
            k = (t * (1.5 + P) + i / 12) % 1; ang = math.pi * 0.93 + (i * 0.37) % 0.75
            d0 = 560 * (1 - k) + 70; tx, ty = x0, GROUND - 110
            sx, sy = tx + math.cos(ang) * d0, ty + math.sin(ang) * d0
            c.set_source_rgba(0.95, 0.92, 1, 0.35 * P * k); c.move_to(sx, sy); c.line_to(tx + math.cos(ang) * (d0 - 70), ty + math.sin(ang) * (d0 - 70)); c.stroke()
    if t < S.T_RES:   # wrapping paper scraps + ribbon curls streaming into the nozzle during surges
        for i, (u0, a_, col, ph) in enumerate(PAPER):
            u = (t * (0.4 + 1.4 * P) + u0) % 1
            if P < 0.1: continue
            px = 120 + u * (x0 + 30 - 120); py = GROUND - 30 - 160 * (1 - u) * abs(a_) - 40 * math.sin(u * 6 + ph) * (1 - u)
            c.save(); c.translate(px, py); c.rotate(t * 8 + ph); c.set_source_rgba(*rgb(col), min(1, P * 2) * (1 - u * 0.4))
            if i % 4 == 0:
                c.set_line_width(5); c.move_to(-16, 0); c.curve_to(-6, -14, 6, 14, 16, 0); c.stroke()
            else:
                c.rectangle(-13, -8, 26, 16); c.fill()
            c.restore()

def draw_rock(c, t):
    pass

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); P = SUCK[fi] if t < S.T_RES + 0.01 else 0.0
    shake = (rng.uniform(-2, 2) * P, rng.uniform(-2, 2) * P)
    c.save(); c.translate(*shake)
    draw_bg(c, t, P)
    draw_hole(c, t, P)
    sucked = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or (t >= END.T_GRAB):
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    elif sucked:
        u = t - T_FAIL
        if u < 0.5:   # dragged to the nozzle, then slurped in
            k = ease(u / 0.5); gx = lerp(FX, 960, k); gy = lerp(FY, GROUND - 110, k) + 14 * math.sin(u * 40) * k
        elif u < 0.85: gx, gy = -900, 900   # inside the bag
        else:          # puffed out of the bag slot on an arc, lands on the rug
            k = clamp((u - 0.85) / 0.6, 0, 1)
            gx = lerp(CHUTE[0], SPIT[0], k); gy = lerp(CHUTE[1] - 30, SPIT[1], k * k) - 60 * 4 * k * (1 - k)
            if u > 1.45: gy = SPIT[1] - 30 * abs(math.sin((u - 1.45) * 8)) * max(0, 1 - (u - 1.45) * 2)
    else:
        gx, gy = GX[fi], GYS[fi]
    if not sucked or t - T_FAIL > 1.3 or END.carried(t):
        if not END.carried(t):
            h = max(0, gy_at(gx, fi) - R - gy); kk = 1 / (1 + h / 220)
            c.set_source_rgba(0, 0, 0, 0.3 * kk); c.save(); c.translate(gx, gy_at(gx, fi) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    draw_mast(c, t); draw_rock(c, t)
    p = GRIP[fi] / 100
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if sucked or P > 0.3 or p < 0.3 else 'worried')
    sc = R
    if sucked and t - T_FAIL < 0.5: sc = R * (1 - 0.75 * ease((t - T_FAIL) / 0.5))
    draw_blob(c, t, gx, gy, mood, 0, R=sc, dizzy=sucked and t > T_FAIL + 1.0)
    if sucked and t > T_FAIL + 0.85:   # paper confetti + dust stuck on him
        for i, (dx, dy, r_) in enumerate(((-30, -46, 12), (-6, -54, 14), (22, -48, 12), (46, 14, 9), (-48, 20, 9), (-20, 50, 10))):
            c.set_source_rgb(*rgb(('#c83a44', '#3a9a5a', '#d8b84a', '#4a7ad0', '#b8b0b8', '#c83a44')[i])); c.rectangle(gx + dx - r_, gy + dy - r_ * 0.6, r_ * 2, r_ * 1.2); c.fill()
    if T_FAIL and abs(t - T_FAIL - 0.85) < 0.5 / FPS: PS.spawn(CHUTE[0], CHUTE[1], 18, (0.6, 0.56, 0.6), 300, 0.7, grav=200, r=12)
    if T_FAIL and abs(t - T_FAIL - 1.45) < 0.5 / FPS: PS.spawn(SPIT[0], GROUND, 14, (0.85, 0.3, 0.35), 400, 0.5, grav=900, r=7)
    for (tl, xl, imp) in ball.landings:
        if abs(t - tl) < 0.5 / FPS and t < END.T_GRAB and not sucked: PS.spawn(xl, gy_at(xl, fi), 6, (0.75, 0.35, 0.4), 200, 0.35, grav=900, r=5)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'min', round(min(GRIP[:e + 1])), 'final', round(GRIP[e]), 'bursts', len([b for b in BURSTS if b['t'] < S.T_END]), 'dur', S.DUR); sys.exit()
    run(S, render)
