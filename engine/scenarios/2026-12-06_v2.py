"""2026-12-06 v2 — DODGE – HEARTS: the FALLING CANS (based on 2026-11-30 v3 ornaments). Gloop is a passive rigid ball
(Ball) bouncing on the polished floor of a supermarket aisle at night between two stacks of cardboard boxes. Seeded-random
big tin cans teeter on the edge of the high top shelf, then drop with gravity (some are chosen near where he is at that
moment, none follow him). Every swept touch of a falling bauble is a real momentum-transfer collision; during the
countdown each touch costs a heart. Cans thud into the floor (small dent). 0 hearts = fail (bonked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the falling cans'
SEED = int(os.environ.get('SEED', 13))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING CANS?'; S.HOOK2_SIZE = 92; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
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


def blocks(c, x0, y0, x1, y1, seed):   # stacked cardboard shipping boxes (walls)
    for j, yy in enumerate(range(int(y0), int(y1), 130)):
        c.set_source_rgb(*rgb(('#8a6a48', '#7a5c3e')[(j + seed) % 2])); c.rectangle(x0 + (j % 2) * 6, yy, x1 - x0 - 6, 126); c.fill()
        c.set_source_rgb(*rgb('#c8b48a')); cx = (x0 + x1) / 2 + (j % 2) * 6
        c.rectangle(cx - 12, yy, 24, 126); c.fill()   # packing tape
        c.set_source_rgba(0, 0, 0, 0.3); c.rectangle(x0, yy + 120, x1 - x0, 6); c.fill()
        c.set_source_rgba(0.1, 0.1, 0.1, 0.35); c.set_line_width(3); c.move_to(x0 + 14 + (j % 2) * 6, yy + 30); c.line_to(x0 + 14 + (j % 2) * 6 + 22, yy + 30); c.stroke()   # arrow mark
        c.move_to(x0 + 25 + (j % 2) * 6, yy + 20); c.line_to(x0 + 25 + (j % 2) * 6, yy + 42); c.stroke()

def draw_bg(c, t, f):
    c.set_source_rgb(*rgb('#12141c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    # far end of the aisle: dim shelves with products in perspective
    c.set_source_rgb(*rgb('#1a1e2a')); c.rectangle(240, 760, 600, GROUND - 760); c.fill()
    for j, yy in enumerate(range(800, int(GROUND) - 40, 110)):
        c.set_source_rgb(*rgb('#2a3040')); c.rectangle(240, yy + 80, 600, 10); c.fill()
        for k in range(12):
            pc = ('#3a3248', '#2e3a44', '#40382c', '#2c3a32')[(k + j) % 4]
            hh = 50 + 16 * ((k * 7 + j * 3) % 3)
            c.set_source_rgb(*rgb(pc)); c.rectangle(252 + k * 49, yy + 80 - hh, 40, hh); c.fill()
    # floor tiles
    c.set_source_rgb(*rgb('#1c2030')); c.rectangle(0, GROUND - 40, W, H - GROUND + 40); c.fill()
    # the one quiet light: a dim fluorescent tube above the aisle end
    c.set_source_rgb(*rgb('#cfd8e0')); rrect(c, 420, 720, 240, 14, 6); c.fill()
    c.set_source_rgba(0.8, 0.85, 0.9, 0.05); c.move_to(420, 734); c.line_to(660, 734); c.line_to(800, GROUND); c.line_to(280, GROUND); c.close_path(); c.fill()
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#5a6474', '#3a4252', '#7a8494')   # polished floor (dented by cans)
    c.set_source_rgba(1, 1, 1, 0.06); c.set_line_width(2)
    for x in range(0, W, 120): c.move_to(x, GROUND + 10); c.line_to(x - 60, H); c.stroke()
    for (x0, x1) in ((-20, WALL_L), (WALL_R, W + 20)): blocks(c, x0, 820, x1, GROUND + 60, int(x0) % 2)

CANC = ('#c83a3a', '#3a6ad0', '#2e9a5e', '#d8a83a', '#8a4ac0', '#e8e8e0')
def draw_fronds(c, t):   # the high top shelf across the top: cans teeter on its edge
    c.set_source_rgb(*rgb('#1e2433')); c.rectangle(-10, HEAD, W + 20, HANG - HEAD - 6); c.fill()
    c.set_source_rgb(*rgb('#2a3244')); c.rectangle(-10, HEAD + 120, W + 20, 12); c.fill()
    for k in range(13):   # boxes on the upper shelf level
        c.set_source_rgb(*rgb(('#3a3a52', '#34424a', '#4a3e34')[k % 3])); c.rectangle(10 + k * 82, HEAD + 40, 70, 80); c.fill()
    for k in range(9):   # resting cans on the shelf
        coconut(c, 70 + k * 118, HANG - 60, 30, 0, k + 1)
    c.set_source_rgb(*rgb('#8a96aa')); c.rectangle(-10, HANG - 22, W + 20, 22); c.fill()   # steel shelf lip
    c.set_source_rgb(*rgb('#5a6476')); c.rectangle(-10, HANG - 4, W + 20, 6); c.fill()
    c.set_source_rgb(*rgb('#f0e8c8'))
    for k in range(6): rrect(c, 60 + k * 175, HANG - 18, 60, 14, 3); c.fill()   # price tags
    c.set_source_rgb(*rgb('#c83a3a'))
    for k in range(6): c.rectangle(64 + k * 175, HANG - 14, 18, 6); c.fill()

def coconut(c, x, y, r, rot, ci=None):   # a big tin can (collision radius r)
    if ci is None: ci = int(rot * 10)
    col = rgb(CANC[ci % len(CANC)])
    c.save(); c.translate(x, y); c.rotate(rot * 0.6)
    w2, h2 = r * 0.9, r * 0.95
    c.set_source_rgb(*rgb('#b8c0cc')); rrect(c, -w2, -h2, 2 * w2, 2 * h2, 8); c.fill()   # tin
    c.set_source_rgb(*col); c.rectangle(-w2, -h2 * 0.62, 2 * w2, h2 * 1.24); c.fill()   # label
    c.set_source_rgba(1, 1, 1, 0.85); c.save(); c.scale(w2 * 0.5, h2 * 0.32); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # label oval
    c.set_source_rgb(*[v * 0.7 for v in col]); c.save(); c.scale(w2 * 0.28, h2 * 0.16); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#8a94a4')); c.set_line_width(3)
    for yy in (-h2 * 0.8, h2 * 0.8): c.move_to(-w2, yy); c.line_to(w2, yy); c.stroke()   # ridges
    c.set_source_rgba(1, 1, 1, 0.35); c.rectangle(-w2 * 0.75, -h2 * 0.95, w2 * 0.22, h2 * 1.9); c.fill()   # shine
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
            PS.spawn(n['x'], n['sy'] + n['r'] * 0.6, 10, (0.7, 0.72, 0.78), 300, 0.5, grav=1400, r=6)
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
