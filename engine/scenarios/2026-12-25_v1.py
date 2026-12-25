"""2026-12-25 v1 — DODGE – HEARTS: the FALLING ORNAMENTS (Christmas special; reskin of 2026-12-22 v3). Giant glass baubles hang
from the lowest snowy boughs of a giant Christmas tree over a snowy village green, wobble loose and drop.
Old notes of the base: (based on 2026-12-17 v2 snowballs). Candy village at night under
the long iced roof eave of a giant gingerbread house; giant peppermint candies stuck along the icing wobble loose then drop.
Gloop is a passive rigid ball (Ball) bouncing on the snow between two stacks of iced gingerbread blocks topped with gumdrops.
Seeded-random peppermints drop with gravity (some are chosen near where he is at that moment, none follow him). Every swept
touch is a real momentum-transfer collision; during the countdown each touch costs a heart. Peppermints thud into the snow
(small dent). 0 hearts = fail (bonked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('santa')

SAY = 'the falling ornaments'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING ORNAMENTS?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 190, 890; WALL_L, WALL_R = XMIN - R, XMAX + R
HANG = 620; WOB = 0.55; G = 2600.0; CR = 36
AIM = float(os.environ.get('AIM', 0.4)); IV = float(os.environ.get('IV', 0.95))

NUTS = []; t = -0.6
while t < S.T_END:
    NUTS.append({'t': t, 'r': rng.uniform(42, 50), 'aim': rng.random() < AIM, 'x': None, 'hit': False, 'land': None, 'rot': rng.uniform(0, 6), 'ci': rng.randrange(6)})
    t += rng.uniform(0.6, 1.4) * IV
def nut_pos(n, t):
    k = max(0, t - n['t'] - WOB); return n['x'], HANG + n['r'] + 0.5 * G * k * k, G * k

TER = Terrain(GROUND, seed=SEED, bumps=3, amp=10, soft=True)
N0 = int(40 * FPS); GX, GYS, HEARTS, SNAP = [], [], [], []
ball = Ball(rng.uniform(350, 730), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(300, 380), dent=0.004)
hearts = 3; HITS = []; T_FAIL = None; CONTACTS = []; SUB = 8
for f in range(N0):
    t = f / FPS
    live = T_FAIL is None and S.T_START <= t < S.T_END
    for n in NUTS:
        if n['x'] is None and t >= n['t']:
            n['x'] = clamp(ball.x + rng.uniform(-70, 70), XMIN - 20, XMAX + 20) if n['aim'] else rng.uniform(XMIN - 20, XMAX + 20)
            if n['t'] < S.T_START - WOB - 0.5: n['x'] = clamp(ball.x + rng.choice((-1, 1)) * rng.uniform(300, 450), XMIN, XMAX) if abs(ball.x - 540) < 200 else (XMIN + 60 if ball.x > 540 else XMAX - 60)
    px, py = ball.x, ball.y
    ball.step(t)
    for n in NUTS:
        if n['x'] is None or n['land'] is not None or t < n['t'] + WOB: continue
        if T_FAIL is not None and n['t'] > T_FAIL: continue
        for k in range(1, SUB + 1):
            ts = t - 1 / FPS + k / (SUB * FPS)
            if ts < n['t'] + WOB: continue
            nx_, ny_, vy = nut_pos(n, ts)
            if ny_ + n['r'] >= TER.y(nx_):
                n['land'] = ts; n['sy'] = TER.y(nx_) - n['r'] * 0.6; TER.dig(nx_, 26, 46); break
            bx, by = lerp(px, ball.x, k / SUB), lerp(py, ball.y, k / SUB)
            dd = math.hypot(bx - nx_, by - ny_)
            if dd < R + n['r']:
                n['hit'] = True; n['land'] = ts; n['sy'] = ny_
                nx, ny = (bx - nx_) / (dd or 1), (by - ny_) / (dd or 1)
                rel = (vy - ball.vy) * ny
                j = min(0.9 * max(rel, 200), 800); ball.push(nx * max(260, j * 0.6), 0); ball.vy = max(ball.vy, j * max(0.3, ny))
                n['bounce'] = (-nx * 300 + rng.uniform(-80, 80), -500)
                CONTACTS.append((ts, bx - nx * R, by - ny * R))
                if live:
                    hearts -= 1; HITS.append(ts)
                    if hearts == 0: T_FAIL = ts
                break
    if T_FAIL is not None and t > T_FAIL: ball.vmin = 0; ball.e = 0.4; ball.vx *= 0.96
    GX.append(ball.x); GYS.append(ball.y); HEARTS.append(hearts); SNAP.append(TER.snapshot())
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
VIS_END = S.T_RES if T_FAIL else S.T_END
S.events = [[0.05, 'rumble', 0.6]]
for n in NUTS:
    if n['t'] < VIS_END:
        S.events.append([max(0, n['t']), 'creak'])
        if n['land'] is not None and not n['hit']: S.events.append([n['land'], 'thump', 0.9])
for h in HITS: S.events.append([h, 'heart']); S.events.append([h, 'thump', 1.0])
for (tc, _, _) in CONTACTS:
    if tc not in HITS: S.events.append([tc, 'thump', 0.7])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.5: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES + 1.5: S.events.append([tw, 'thump', 0.4])
S.AMB = {'drone': 58, 'wind': 0.0, 'rumble': 0.0}

def draw_bar(c, t, f):
    hp = HEARTS[f]; lost = [h for h in HITS if h <= t]
    pop = max(0, 1 - (t - lost[-1]) / 0.35) if lost else 0
    for i in range(3):
        x = W / 2 - 150 + i * 150; y = 235; full = i < hp
        sc = 1.0 + (0.35 * pop if i == hp and pop > 0 else 0)
        c.save(); c.translate(x, y); c.scale(sc, sc); heart_path(c, 0, 0, 40)
        c.set_source_rgb(0, 0, 0); c.set_line_width(10); c.stroke_preserve()
        c.set_source_rgb(*(rgb('#ff3b5c') if full else rgb('#3a3446'))); c.fill()
        if full: c.set_source_rgba(1, 1, 1, 0.5); c.arc(-14, -10, 8, 0, 2 * math.pi); c.fill()
        c.restore()
S.draw_bar = draw_bar


BCOLS = [('#b8303a', '#7e1e26'), ('#d2a43a', '#8e6a1c'), ('#3a68b0', '#22427a'), ('#2e8a52', '#1c5a34'), ('#c0c6d0', '#7e8696'), ('#8a3aa0', '#5a2268')]

def presents(c, x0, x1, y1):   # left wall: a tall stack of giant wrapped presents with snow on the lids
    specs = [(330, '#a8323a', '#e8c870'), (300, '#2e7a4a', '#d8d0c4'), (260, '#3a5a9a', '#d8283a'), (240, '#c8a040', '#2e7a4a')]
    y = y1
    for k, (hh, col, rib) in enumerate(specs):
        top = y - hh; w = x1 - x0; inset = 10 * (k % 2)
        c.set_source_rgb(*rgb(col)); c.rectangle(x0 - 20 + inset, top, w + 20 - inset, hh); c.fill()
        c.set_source_rgba(0, 0, 0, 0.18); c.rectangle(x0 - 20 + inset, top, w + 20 - inset, 18); c.fill()
        c.set_source_rgb(*rgb(rib)); c.rectangle(x0 + w * 0.45, top, 26, hh); c.fill()
        c.set_source_rgb(*rgb('#eef3f8')); rrect(c, x0 - 30 + inset, top - 14, w + 40 - inset, 22, 10); c.fill()
        y = top
    c.set_source_rgb(*rgb('#d8283a'))   # bow on the top present
    for sd in (-1, 1):
        c.save(); c.translate(x0 + (x1 - x0) * 0.5 + sd * 34, y - 30); c.rotate(sd * 0.4); c.scale(40, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    return y

def postbox(c, x0, x1, y1):   # right wall: a tall red "letters to Santa" post box with a snow cap
    top = y1 - 900
    c.set_source_rgb(*rgb('#9a2228')); c.rectangle(x0, top + 60, x1 - x0 + 20, y1 - top - 60); c.fill()
    c.arc(x0 + (x1 - x0 + 20) / 2, top + 60, (x1 - x0 + 20) / 2, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#7a1a20')); c.rectangle(x0, top + 120, x1 - x0 + 20, 22); c.fill(); c.rectangle(x0, y1 - 120, x1 - x0 + 20, 120); c.fill()
    c.set_source_rgb(*rgb('#1e1418')); rrect(c, x0 + 26, top + 200, x1 - x0 - 30, 22, 10); c.fill()   # letter slot
    c.set_source_rgb(*rgb('#e8e0c8')); c.save(); c.translate(x0 + 60, top + 196); c.rotate(-0.15); c.rectangle(0, -26, 60, 34); c.restore(); c.fill()   # a letter poking out
    c.set_source_rgb(*rgb('#c8b04a')); c.arc(x0 + (x1 - x0) / 2 + 10, top + 330, 26, 0, 2 * math.pi); c.fill()   # little gold star plate
    c.set_source_rgb(*rgb('#eef3f8')); c.move_to(x0 - 10, top + 20)
    c.curve_to(x0 + 20, top - 40, x1 + 10, top - 50, x1 + 40, top + 10); c.line_to(x1 + 40, top + 30); c.line_to(x0 - 10, top + 40); c.close_path(); c.fill()

def draw_bg(c, t, f):   # snowy village green on Christmas night: far cottages with warm windows, church spire, falling snow
    c.set_source_rgb(*rgb('#121a2e')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for i in range(26):
        sx = (i * 397 + t * 18 * (1 + i % 3)) % W; sy = (700 + (i * 131) % 600 + t * 60 * (1 + i % 2)) % 900 + 640
        c.set_source_rgba(1, 1, 1, 0.22 + 0.2 * ((i * 7) % 3) / 2); c.arc(sx, sy, 2.4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#222c44')); c.rectangle(500, 980, 70, 440); c.fill()   # church tower + spire
    c.move_to(490, 980); c.line_to(535, 800); c.line_to(580, 980); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#b89850')); c.arc(535, 1060, 20, 0, 2 * math.pi); c.fill()
    for (hx, hw, hh, col) in ((40, 230, 260, '#2a2c40'), (290, 190, 320, '#30304a'), (610, 230, 280, '#2c2e44'), (860, 230, 300, '#2e3048')):
        top = 1420 - hh
        c.set_source_rgb(*rgb(col)); c.rectangle(hx, top, hw, hh); c.fill()
        c.move_to(hx - 20, top); c.line_to(hx + hw / 2, top - 100); c.line_to(hx + hw + 20, top); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8d0dc')); c.move_to(hx - 24, top + 4); c.line_to(hx + hw / 2, top - 104); c.line_to(hx + hw + 24, top + 4); c.line_to(hx + hw + 10, top + 14); c.line_to(hx + hw / 2, top - 84); c.line_to(hx - 10, top + 14); c.close_path(); c.fill()   # snow on the roof
        for k in range(2):
            wx = hx + hw * (0.25 + 0.5 * k) - 24
            c.set_source_rgb(*rgb('#c8a060')); c.rectangle(wx, top + 70, 48, 56); c.fill()
            c.set_source_rgb(*rgb(col)); c.rectangle(wx + 22, top + 70, 4, 56); c.fill(); c.rectangle(wx, top + 96, 48, 4); c.fill()
        c.set_source_rgb(*rgb('#2a5a3a')); c.arc(hx + hw / 2, top + 180, 22, 0, 2 * math.pi); c.set_line_width(9); c.stroke()   # wreath on the door
    c.set_source_rgb(*rgb('#2a3446')); c.rectangle(0, 1420, W, GROUND - 1400); c.fill()
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#c4d0de', '#6e7e94', '#eef3f8')   # snow (dented by the baubles)
    presents(c, -20, WALL_L, GROUND + 60)
    postbox(c, WALL_R, W, GROUND + 60)

def draw_fronds(c, t):   # the lowest boughs of a giant Christmas tree across the top, snow on top, a string of warm bulbs
    c.set_source_rgb(*rgb('#14301e')); c.rectangle(-10, HEAD, W + 20, HANG - 160 - HEAD); c.fill()
    for row, (yy, col) in enumerate(((HEAD + 120, '#1a3a26'), (HANG - 230, '#1e4430'), (HANG - 150, '#235036'))):
        c.set_source_rgb(*rgb(col)); c.move_to(-20, yy - 80)
        for k in range(-1, W // 120 + 2):
            x = k * 120 + (60 if row % 2 else 0)
            c.line_to(x, yy - 80); c.line_to(x + 60, yy + 40 + 8 * math.sin(k * 1.7)); c.line_to(x + 120, yy - 80)
        c.line_to(W + 20, yy - 200); c.line_to(-20, yy - 200); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e6eef4'))   # snow lying on the lowest bough tips
    for k in range(-1, W // 120 + 2):
        x = k * 120; c.save(); c.translate(x + 60, HANG - 160); c.scale(46, 12); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2a2a2a')); c.set_line_width(3); c.move_to(-10, HANG - 250)   # light string
    for x in range(0, W + 61, 60): c.line_to(x, HANG - 250 + 26 * abs(math.sin(x / 120 * math.pi)))
    c.stroke()
    for i, x in enumerate(range(30, W, 60)):
        on = 0.75 + 0.25 * math.sin(t * 3 + i * 1.3)
        cc = rgb(('#e8b84a', '#d85a4a', '#6a9ad8', '#5ab070')[i % 4]); c.set_source_rgb(*(v * on for v in cc))
        c.save(); c.translate(x, HANG - 250 + 26 * abs(math.sin(x / 120 * math.pi)) + 12); c.scale(8, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def coconut(c, x, y, r, rot, ci=0):   # a giant glass Christmas bauble (collision radius r): flat colored ball, gold cap, highlight
    col, dk = BCOLS[ci % len(BCOLS)]
    c.save(); c.translate(x, y); c.rotate(rot * 0.3)
    c.set_source_rgb(*rgb(col)); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb(dk)); c.arc(0, 0, r, 0.3, math.pi - 0.3); c.arc_negative(0, -r * 0.5, r * 1.05, math.pi - 0.62, 0.62); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5)
    c.move_to(-r * 0.9, r * 0.05); c.curve_to(-r * 0.3, r * 0.3, r * 0.3, r * 0.3, r * 0.9, r * 0.05); c.stroke()   # band
    c.set_source_rgb(*rgb('#c8a040')); c.rectangle(-r * 0.26, -r - 12, r * 0.52, 16); c.fill()   # cap
    c.set_source_rgb(*rgb('#8e6a1c')); c.set_line_width(3); c.arc(0, -r - 16, 7, math.pi, 2 * math.pi); c.stroke()
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.55); c.arc(x - r * 0.4, y - r * 0.4, r * 0.16, 0, 2 * math.pi); c.fill()   # flat highlight (stays upright)

def draw_nuts(c, t):
    for n in NUTS:
        if n['x'] is None or n['t'] > t or n['t'] >= VIS_END: continue
        if n['land'] is not None and t >= n['land']:
            k = t - n['land']
            if n['hit']:
                if k > 1.2: continue
                bvx, bvy = n['bounce']; x = n['x'] + bvx * k; y = n['sy'] + bvy * k + 0.5 * G * k * k
                gy = TER.y(x) - n['r'] * 0.8
                if y > gy: y = gy
                coconut(c, x, y, n['r'], n['rot'] + k * 5, n['ci']); continue
            if k > 1.6: continue
            q = 1 - k / 1.6; gy = TER.y(n['x'])   # splats into a snow pile that slowly settles
            c.set_source_rgb(*rgb('#b8c6d8')); c.save(); c.translate(n['x'], gy); c.scale(n['r'] * (1.5 - 0.3 * q), n['r'] * 0.75 * q + 2); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#eef3f8')); c.save(); c.translate(n['x'] - 4, gy - 2); c.scale(n['r'] * (1.3 - 0.3 * q), n['r'] * 0.6 * q + 1); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            continue
        x, y, _ = nut_pos(n, t)
        wob = 0.25 * math.sin(t * 40) if t < n['t'] + WOB else 0
        fall = max(0, t - n['t'] - WOB)
        coconut(c, x + wob * 20, y, n['r'], wob + fall * (0.8 if int(n['rot'] * 10) % 2 else -0.8), n['ci'])
        if t < n['t'] + WOB: c.set_source_rgb(*rgb('#8e6a1c')); c.set_line_width(2); c.move_to(x + wob * 20, y - n['r'] - 22); c.line_to(x, HANG - 140); c.stroke()   # hanging thread
        if t >= n['t'] + WOB:
            gy = TER.y(x); k = clamp(1 - (gy - y) / 1000, 0.2, 1)
            c.set_source_rgba(0, 0, 0, 0.25 * k); c.save(); c.translate(x, gy + 4); c.scale(n['r'] * 1.1 * k + 5, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()


PS = Particles(9)
def render(f, c):
    t = f / FPS; shake = (0, 0)
    if any(abs(t - h) < 0.2 for h in HITS): shake = (rng.uniform(-4, 4), rng.uniform(-4, 4))
    c.save(); c.translate(*shake)
    fi = min(f, len(GX) - 1); TER.h = SNAP[fi]   # render against this frame's ground
    draw_bg(c, t, fi)
    flat = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, TER.y(gx) - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, TER.y(gx) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    danger = any(n['x'] is not None and n['t'] <= t < n['t'] + WOB + 0.6 and abs(n['x'] - GX[fi]) < 160 for n in NUTS)
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if danger or flat else 'worried')
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=flat and t > T_FAIL + 0.3)
    draw_nuts(c, t)
    draw_fronds(c, t)
    for n in NUTS:
        if n['land'] is not None and not n['hit'] and abs(t - n['land']) < 0.5 / FPS and n['t'] < VIS_END:
            PS.spawn(n['x'], n['sy'] + n['r'] * 0.6, 16, (0.95, 0.97, 1.0), 360, 0.55, grav=1400, r=7)
    for (tc, cx, cy) in CONTACTS:
        if abs(t - tc) < 0.5 / FPS: PS.spawn(cx, cy, 12, (0.95, 0.95, 1.0), 340, 0.45, grav=900, r=6)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, min(f, len(HEARTS) - 1))
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'hits', [round(h - S.T_START, 1) for h in HITS], 'nuts', len([n for n in NUTS if n['t'] < VIS_END]), 'contacts', len(CONTACTS), 'dur', S.DUR); sys.exit()
    run(S, render)
