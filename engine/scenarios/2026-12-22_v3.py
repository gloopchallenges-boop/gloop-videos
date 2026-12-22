"""2026-12-22 v3 — DODGE – HEARTS: the FALLING PEPPERMINTS (based on 2026-12-17 v2 snowballs). Candy village at night under
the long iced roof eave of a giant gingerbread house; giant peppermint candies stuck along the icing wobble loose then drop.
Gloop is a passive rigid ball (Ball) bouncing on the snow between two stacks of iced gingerbread blocks topped with gumdrops.
Seeded-random peppermints drop with gravity (some are chosen near where he is at that moment, none follow him). Every swept
touch is a real momentum-transfer collision; during the countdown each touch costs a heart. Peppermints thud into the snow
(small dent). 0 hearts = fail (bonked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the falling peppermints'
SEED = int(os.environ.get('SEED', 20))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING PEPPERMINTS?'; S.HOOK2_SIZE = 76; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 190, 890; WALL_L, WALL_R = XMIN - R, XMAX + R
HANG = 620; WOB = 0.55; G = 2600.0; CR = 36
AIM = float(os.environ.get('AIM', 0.4)); IV = float(os.environ.get('IV', 0.95))

NUTS = []; t = -0.6
while t < S.T_END:
    NUTS.append({'t': t, 'r': rng.uniform(42, 50), 'aim': rng.random() < AIM, 'x': None, 'hit': False, 'land': None, 'rot': rng.uniform(0, 6)})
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


def blocks(c, x0, y0, x1, y1, seed):   # stacked gingerbread blocks with white icing seams (walls)
    c.set_source_rgb(*rgb('#4a2a16')); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    for j, yy in enumerate(range(int(y0), int(y1), 92)):
        off = (j % 2) * 60
        for xx in range(int(x0) - 120 + off, int(x1), 120):
            c.set_source_rgb(*rgb(('#8a5a30', '#7e522c', '#946236')[(j + xx // 120 + seed) % 3])); rrect(c, xx + 4, yy + 4, 112, 84, 10); c.fill()
            c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(4)
            for q in range(4): c.move_to(xx + 18 + q * 24, yy + 70); c.line_to(xx + 28 + q * 24, yy + 60); c.stroke()   # icing zigzag
    c.restore()
    c.set_source_rgb(*rgb('#f2f0ea')); rrect(c, x0 - 14, y0 - 40, x1 - x0 + 28, 44, 20); c.fill()   # thick icing cap
    for k, gx in enumerate(range(int(x0) + 20, int(x1), 56)):   # gumdrops on top
        c.set_source_rgb(*rgb(('#c04848', '#3a9a5a', '#d0a030')[k % 3])); c.move_to(gx - 20, y0 - 34); c.curve_to(gx - 20, y0 - 74, gx + 20, y0 - 74, gx + 20, y0 - 34); c.close_path(); c.fill()

def draw_bg(c, t, f):   # candy village at night: far gingerbread houses with warm windows + icing trim, snow falling
    c.set_source_rgb(*rgb('#141a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for i in range(26):
        sx = (i * 397 + t * 18 * (1 + i % 3)) % W; sy = (700 + (i * 131) % 600 + t * 60 * (1 + i % 2)) % 900 + 640
        c.set_source_rgba(1, 1, 1, 0.22 + 0.2 * ((i * 7) % 3) / 2); c.arc(sx, sy, 2.4, 0, 2 * math.pi); c.fill()
    for (hx, hw, hh, col) in ((50, 260, 300, '#3a2618'), (330, 220, 380, '#40291a'), (560, 280, 320, '#382416'), (850, 260, 360, '#3e281a')):   # far gingerbread houses
        top = 1420 - hh
        c.set_source_rgb(*rgb(col)); c.rectangle(hx, top, hw, hh); c.fill()
        c.move_to(hx - 20, top); c.line_to(hx + hw / 2, top - 110); c.line_to(hx + hw + 20, top); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8c4bc')); c.set_line_width(7)   # icing trim along the roof
        c.move_to(hx - 20, top); c.line_to(hx + hw / 2, top - 110); c.line_to(hx + hw + 20, top); c.stroke()
        c.set_line_width(4)
        for q in range(int(hw / 26)): c.arc(hx + 13 + q * 26, top + 4, 13, 0, math.pi); c.stroke()   # scallops
        for k in range(2):
            wx = hx + hw * (0.25 + 0.5 * k) - 26
            c.set_source_rgb(*rgb('#c8a060')); c.rectangle(wx, top + 70, 52, 60); c.fill()
            c.set_source_rgb(*rgb(col)); c.rectangle(wx + 24, top + 70, 4, 60); c.fill(); c.rectangle(wx, top + 98, 52, 4); c.fill()
        c.set_source_rgb(*rgb(('#8a3a3a', '#2e6a44')[int(hx) % 2])); c.arc(hx + hw / 2, top - 40, 14, 0, 2 * math.pi); c.fill()   # candy button on the gable
    c.set_source_rgb(*rgb('#2a3446')); c.rectangle(0, 1420, W, GROUND - 1400); c.fill()
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#c4d0de', '#6e7e94', '#eef3f8')   # snow (dented by the peppermints)
    for (x0, x1) in ((-20, WALL_L), (WALL_R, W + 20)): blocks(c, x0, 960, x1, GROUND + 60, int(x0) % 2)

def draw_fronds(c, t):   # the giant gingerbread house roof eave across the top, thick icing with drips; peppermints stuck along its edge
    c.set_source_rgb(*rgb('#5a3418')); c.move_to(-10, HEAD); c.line_to(W + 10, HEAD); c.line_to(W + 10, HANG - 70); c.line_to(-10, HANG - 70); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#6e4020'))
    for j, yy in enumerate(range(HEAD + 10, HANG - 80, 70)):   # gingerbread roof shingles
        for k in range(-1, W // 90 + 2): rrect(c, k * 90 + (45 if j % 2 else 0) + 4, yy, 82, 62, 26); c.fill()
    c.set_source_rgb(*rgb('#f2f0ea')); c.move_to(-10, HANG - 90)   # thick icing along the edge with drips
    for x in range(0, W + 41, 40): c.line_to(x, HANG - 96 - 6 * math.sin(x / 90))
    c.line_to(W + 10, HANG - 2)
    for k in range(W // 60, -2, -1):
        x = k * 60; L = 14 + (k * 23) % 26
        c.line_to(x + 40, HANG - 4); c.curve_to(x + 40, HANG - 4 + L, x + 20, HANG - 4 + L, x + 20, HANG - 4)
    c.line_to(-10, HANG - 4); c.close_path(); c.fill()

def coconut(c, x, y, r, rot, ci=None):   # a giant peppermint candy (red/white swirl disc, collision radius r)
    c.save(); c.translate(x, y); c.rotate(rot * 0.5)
    c.set_source_rgb(*rgb('#c8c0c0')); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#f6f2f0')); c.arc(0, 0, r * 0.92, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d83a3a'))
    for k in range(6):   # pinwheel swirl wedges
        a0 = k * math.pi / 3
        c.move_to(0, 0); c.curve_to(r * 0.5 * math.cos(a0 - 0.5), r * 0.5 * math.sin(a0 - 0.5), r * 0.9 * math.cos(a0 - 0.1), r * 0.9 * math.sin(a0 - 0.1), r * 0.92 * math.cos(a0), r * 0.92 * math.sin(a0))
        c.arc(0, 0, r * 0.92, a0, a0 + 0.42)
        c.curve_to(r * 0.7 * math.cos(a0 + 0.3), r * 0.7 * math.sin(a0 + 0.3), r * 0.3 * math.cos(a0 - 0.1), r * 0.3 * math.sin(a0 - 0.1), 0, 0)
        c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f6f2f0')); c.arc(0, 0, r * 0.14, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.5); c.arc(x - r * 0.4, y - r * 0.45, r * 0.13, 0, 2 * math.pi); c.fill()   # flat highlight (stays upright)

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
                coconut(c, x, y, n['r'], n['rot'] + k * 5); continue
            if k > 1.6: continue
            q = 1 - k / 1.6; gy = TER.y(n['x'])   # splats into a snow pile that slowly settles
            c.set_source_rgb(*rgb('#b8c6d8')); c.save(); c.translate(n['x'], gy); c.scale(n['r'] * (1.5 - 0.3 * q), n['r'] * 0.75 * q + 2); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#eef3f8')); c.save(); c.translate(n['x'] - 4, gy - 2); c.scale(n['r'] * (1.3 - 0.3 * q), n['r'] * 0.6 * q + 1); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            continue
        x, y, _ = nut_pos(n, t)
        wob = 0.25 * math.sin(t * 40) if t < n['t'] + WOB else 0
        fall = max(0, t - n['t'] - WOB)
        coconut(c, x + wob * 20, y, n['r'], wob + fall * (0.8 if int(n['rot'] * 10) % 2 else -0.8))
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

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'hits', [round(h - S.T_START, 1) for h in HITS], 'nuts', len([n for n in NUTS if n['t'] < VIS_END]), 'contacts', len(CONTACTS), 'dur', S.DUR); sys.exit()
    run(S, render)
