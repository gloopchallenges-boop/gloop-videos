"""2026-11-30 v3 — DODGE – HEARTS: the FALLING ORNAMENTS (based on 2026-11-25 v1 bricks). Gloop is a passive rigid ball
(Ball) bouncing on packed snow in a town square at night between two stacks of giant wrapped gift boxes. Seeded-random glass
baubles wobble on the low branches of a giant Christmas tree above, then drop with gravity (some are chosen near where he is
at that moment, none follow him). Every swept touch of a falling bauble is a real momentum-transfer collision; during the
countdown each touch costs a heart. Baubles thud into the snow (small dent). 0 hearts = fail (bonked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the falling ornaments'
SEED = int(os.environ.get('SEED', 13))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING ORNAMENTS?'; S.HOOK2_SIZE = 78; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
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
S.AMB = {'drone': 60, 'wind': 0.03, 'rumble': 0.0}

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


def blocks(c, x0, y0, x1, y1, seed):   # stacked giant wrapped gift boxes (walls)
    cols = (('#3a6aa0', '#e8e0d0'), ('#2e7a52', '#d84a5a'), ('#7a4a9a', '#e8d070'), ('#c8384a', '#f0f0f0'))
    for j, yy in enumerate(range(int(y0), int(y1), 150)):
        bc, rc = cols[(j + seed) % 4]
        c.set_source_rgb(*rgb(bc)); c.rectangle(x0 + (j % 2) * 6, yy, x1 - x0 - 6, 146); c.fill()
        c.set_source_rgb(*rgb(rc)); cx = (x0 + x1) / 2 + (j % 2) * 6
        c.rectangle(cx - 9, yy, 18, 146); c.fill(); c.rectangle(x0, yy + 64, x1 - x0, 18); c.fill()   # ribbon
        c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(x0, yy + 140, x1 - x0, 6); c.fill()
    c.set_source_rgb(1, 1, 1); c.move_to(x0 - 10, y0 + 8); c.curve_to(x0 + 30, y0 - 22, x1 - 30, y0 - 22, x1 + 10, y0 + 8); c.close_path(); c.fill()   # snow cap

FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 4.5), rng.uniform(40, 90)) for _ in range(50)]
def draw_bg(c, t, f):
    c.set_source_rgb(*rgb('#111827')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    # town-square houses in the back (dim), warm lit windows
    for (hx, hw, hh, col) in ((180, 240, 420, '#1e2638'), (430, 220, 500, '#232a3e'), (660, 230, 440, '#1e2638'), (900, 260, 470, '#232a3e')):
        c.set_source_rgb(*rgb(col)); c.rectangle(hx - hw / 2, GROUND - hh, hw, hh); c.fill()
        c.move_to(hx - hw / 2 - 14, GROUND - hh); c.line_to(hx, GROUND - hh - 110); c.line_to(hx + hw / 2 + 14, GROUND - hh); c.close_path(); c.fill()
        c.set_source_rgb(1, 1, 1); c.move_to(hx - hw / 2 - 14, GROUND - hh); c.line_to(hx, GROUND - hh - 110); c.line_to(hx + hw / 2 + 14, GROUND - hh); c.line_to(hx + hw / 2 + 14, GROUND - hh + 10); c.line_to(hx, GROUND - hh - 96); c.line_to(hx - hw / 2 - 14, GROUND - hh + 10); c.close_path(); c.fill()   # snowy roof edge
        for k in range(2):
            for j in range(2):
                c.set_source_rgb(*rgb('#6a5a3a' if (k + j + int(hx)) % 3 else '#8a7444')); c.rectangle(hx - 70 + k * 90, GROUND - hh + 60 + j * 120, 50, 64); c.fill()
    # the one quiet light: a street lamp
    c.set_source_rgb(*rgb('#2a2e3a')); c.rectangle(536, 1200, 10, GROUND - 1200); c.fill()
    c.set_source_rgb(*rgb('#e8d9a0')); rrect(c, 522, 1176, 38, 30, 6); c.fill()
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#c8d4e2', '#8a9cb2', '#e8eef6')   # packed snow
    for (x0, x1) in ((-20, WALL_L), (WALL_R, W + 20)): blocks(c, x0, 760, x1, GROUND + 60, int(x0) % 4)
    c.set_source_rgba(1, 1, 1, 0.75)
    for (x, y, r, v) in FLAKES:   # light snowfall
        c.arc((x + 20 * math.sin(t + y)) % W, HEAD + (y + v * t) % (H - HEAD), r, 0, 2 * math.pi); c.fill()

BAUB = ('#d83a4a', '#3a7ad8', '#2e9a5e', '#c8ccd8', '#8a4ac0', '#e0c040')
def draw_fronds(c, t):   # the lowest branches of a giant Christmas tree across the top: baubles hang from them
    c.set_source_rgb(*rgb('#1c4a32'))
    for k in range(-1, 10):
        x0 = k * 120 + 20 * math.sin(k * 1.7)
        c.move_to(x0 - 30, HANG - 10); c.line_to(x0 + 70, HANG + 30); c.line_to(x0 + 170, HANG - 10); c.line_to(x0 + 70, HEAD); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#245c3e')); c.rectangle(-10, HEAD, W + 20, HANG - HEAD - 30); c.fill()
    c.set_source_rgb(*rgb('#2e6e4a'))
    for k in range(-1, 12):
        x0 = k * 100 + 50; c.move_to(x0 - 70, HANG - 30); c.line_to(x0, HANG - 4); c.line_to(x0 + 70, HANG - 30); c.line_to(x0, HANG - 120); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.85)
    for k in range(-1, 12): x0 = k * 100 + 50; c.move_to(x0 - 40, HANG - 46); c.curve_to(x0 - 10, HANG - 60, x0 + 10, HANG - 60, x0 + 40, HANG - 46); c.line_to(x0, HANG - 52); c.close_path(); c.fill()   # snow on the boughs
    for k in range(14):   # string of small fairy lights (dim, flat)
        lx = 30 + k * 76; ly = HANG - 70 + 18 * math.sin(k * 0.9)
        c.set_source_rgb(*rgb(('#e8d070', '#d86a7a', '#7ab0e8')[k % 3])); c.arc(lx, ly, 7, 0, 2 * math.pi); c.fill()
    for k in range(7):   # resting baubles on the branches
        coconut(c, 110 + k * 145, HANG - 160 + 40 * (k % 2), 26, 0, k + 2)

def coconut(c, x, y, r, rot, ci=None):   # a glass Christmas bauble (collision radius r)
    if ci is None: ci = int(rot * 10)
    col = rgb(BAUB[ci % len(BAUB)])
    c.save(); c.translate(x, y)
    c.set_source_rgba(0.85, 0.75, 0.4, 0.9); c.set_line_width(3); c.move_to(0, -r - 8); c.line_to(0, -r - 26); c.stroke()   # hook
    c.set_source_rgb(*rgb('#b8b0a0')); c.rectangle(-r * 0.28, -r - 10, r * 0.56, 14); c.fill()   # cap
    c.set_source_rgb(*col); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*[v * 0.72 for v in col]); c.set_line_width(5)
    c.save(); c.rotate(rot * 0.15); c.scale(1, 0.32); c.arc(0, 0, r * 0.96, 0, math.pi); c.restore(); c.stroke()   # band
    c.set_source_rgba(1, 1, 1, 0.45); c.save(); c.translate(-r * 0.35, -r * 0.35); c.scale(r * 0.22, r * 0.14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # shine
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
            PS.spawn(n['x'], n['sy'] + n['r'] * 0.6, 10, (0.92, 0.95, 1.0), 300, 0.5, grav=1400, r=6)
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
