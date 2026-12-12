"""2026-12-12 v2 — DODGE – HEARTS: the FALLING PINE CONES (based on 2026-12-06 v2 cans). Snowy pine forest at night,
snow-capped log piles as walls, giant pine cones wobble under the low boughs then drop. Gloop is a passive rigid ball
(Ball) bouncing on the polished floor of a supermarket aisle at night between two stacks of cardboard boxes. Seeded-random
big tin cans teeter on the edge of the high top shelf, then drop with gravity (some are chosen near where he is at that
moment, none follow him). Every swept touch of a falling bauble is a real momentum-transfer collision; during the
countdown each touch costs a heart. Cans thud into the floor (small dent). 0 hearts = fail (bonked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the falling pine cones'
SEED = int(os.environ.get('SEED', 16))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING PINE CONES?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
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


def blocks(c, x0, y0, x1, y1, seed):   # snow-capped stacked log piles (walls)
    for j, yy in enumerate(range(int(y0), int(y1), 92)):
        off = (j % 2) * 10
        c.set_source_rgb(*rgb(('#5a3e2c', '#4e3626')[(j + seed) % 2])); rrect(c, x0 + off, yy, x1 - x0 - 10, 86, 30); c.fill()
        for ex in (x0 + off + 4, x1 - 10 + off - 4):   # log end rings
            if 0 < ex < W:
                c.set_source_rgb(*rgb('#a07a54')); c.arc(ex, yy + 43, 38, 0, 2 * math.pi); c.fill()
                c.set_source_rgb(*rgb('#7a5a3c')); c.set_line_width(4); c.arc(ex, yy + 43, 22, 0, 2 * math.pi); c.stroke(); c.arc(ex, yy + 43, 9, 0, 2 * math.pi); c.stroke()
        c.set_source_rgba(0, 0, 0, 0.3); c.rectangle(x0, yy + 82, x1 - x0, 6); c.fill()
    c.set_source_rgb(*rgb('#dfe7f0')); rrect(c, x0 - 6, y0 - 26, x1 - x0 + 12, 40, 20); c.fill()   # snow cap

def pine(c, x, y, s, col):
    c.set_source_rgb(*rgb(col))
    for k in range(4):
        w = s * (0.9 - k * 0.18); yy = y - k * s * 0.42
        c.move_to(x - w, yy); c.line_to(x, yy - s * 0.7); c.line_to(x + w, yy); c.close_path(); c.fill()

def draw_bg(c, t, f):
    c.set_source_rgb(*rgb('#0e1424')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#e8ecf4')); c.arc(800, 760, 46, 0, 2 * math.pi); c.fill()   # the one quiet light: the moon
    c.set_source_rgb(*rgb('#0e1424')); c.arc(822, 748, 40, 0, 2 * math.pi); c.fill()
    for i in range(28):   # stars
        sx = (i * 397) % W; sy = 660 + (i * 131) % 380
        c.set_source_rgba(1, 1, 1, 0.25 + 0.2 * ((i * 7) % 3) / 2); c.arc(sx, sy, 2.2, 0, 2 * math.pi); c.fill()
    for k in range(9): pine(c, 40 + k * 130, 1330 + (k % 3) * 18, 150, '#1a2a30')   # far pines
    c.set_source_rgb(*rgb('#2a3644')); c.rectangle(0, 1320, W, GROUND - 1300); c.fill()   # far snow field
    for k in range(7): pine(c, 100 + k * 160, 1470, 110, '#203640')
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#c8d4e2', '#7a8aa0', '#eef3f8')   # packed snow (dented by cones)
    for (x0, x1) in ((-20, WALL_L), (WALL_R, W + 20)): blocks(c, x0, 900, x1, GROUND + 60, int(x0) % 2)

def draw_fronds(c, t):   # low, heavy fir boughs across the top: cones dangle under them
    c.set_source_rgb(*rgb('#122620')); c.rectangle(-10, HEAD, W + 20, 90); c.fill()
    for layer, (yb, col, sc) in enumerate(((HEAD + 150, '#173029', 1.0), (HANG - 30, '#1f3d34', 1.0))):
        for k in range(-1, 9):
            x = k * 140 + (70 if layer else 0); y = yb + ((k * 37) % 3) * 12
            c.set_source_rgb(*rgb(col))   # drooping bough: wide triangle with jagged lower edge
            c.move_to(x - 110, y - 60); c.line_to(x, y - 150)
            c.line_to(x + 110, y - 60)
            for i in range(6, -1, -1):
                c.line_to(x - 110 + i * 36.6, y - 10 + (18 if i % 2 else 0))
            c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#dfe7f0'))   # lumpy snow on top
            c.move_to(x - 60, y - 98); c.curve_to(x - 40, y - 140, x + 20, y - 150, x + 60, y - 100)
            c.curve_to(x + 30, y - 110, x - 20, y - 108, x - 60, y - 98); c.close_path(); c.fill()

def coconut(c, x, y, r, rot, ci=None):   # a giant pine cone (collision radius r), hangs point-down
    c.save(); c.translate(x, y); c.rotate(rot * 0.5)
    c.set_source_rgb(*rgb('#4a2e18'))
    c.move_to(0, r * 1.15); c.curve_to(r * 0.95, r * 0.4, r * 0.95, -r * 0.8, 0, -r * 1.05)
    c.curve_to(-r * 0.95, -r * 0.8, -r * 0.95, r * 0.4, 0, r * 1.15); c.close_path(); c.fill()
    for row in range(6):   # chevron scales
        yy = -r * 0.85 + row * r * 0.36
        half = r * (0.75 - abs(row - 2) * 0.1) * (1 - max(0, row - 3) * 0.15)
        for i in (-1, 0, 1):
            xx = i * half * 0.62
            c.set_source_rgb(*rgb(('#b07a46', '#96643a')[(row + i) % 2]))
            c.move_to(xx - r * 0.24, yy); c.line_to(xx, yy + r * 0.3); c.line_to(xx + r * 0.24, yy); c.line_to(xx, yy + r * 0.12); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a2412')); c.rectangle(-4, -r * 1.3, 8, r * 0.3); c.fill()   # stem
    c.set_source_rgb(*rgb('#eef3f8')); c.save(); c.translate(0, -r * 0.82); c.scale(r * 0.52, r * 0.2); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # snow cap
    c.restore()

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
            c.push_group(); coconut(c, n['x'], n['sy'] - n['r'] * 0.0, n['r'], n['rot']); c.pop_group_to_source(); c.paint_with_alpha(min(1, (1.6 - k) / 0.4))   # lands flat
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
    fi = min(f, len(GX) - 1)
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
            PS.spawn(n['x'], n['sy'] + n['r'] * 0.6, 10, (0.9, 0.93, 0.97), 300, 0.5, grav=1400, r=6)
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
