"""2026-12-28 v3 — DODGE – HEARTS: the FALLING PANS (reskin of 2026-12-25 v1 ornaments). Old farmhouse kitchen at night: giant
copper pots and cast-iron frying pans hang from a ceiling pot rack, wobble off their hooks and drop. Gloop is a passive rigid ball
(Ball) bouncing on the plank floor between a cast-iron stove (left) and a tall pantry cupboard (right). Seeded-random pans drop
with gravity (some are chosen near where he is at that moment, none follow him). Every swept touch is a real momentum-transfer
collision; during the countdown each touch costs a heart. Pans clang into the floor (small dent). 0 hearts = fail (bonked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the falling pans'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING PANS?'; S.HOOK2_SIZE = 90; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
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
S.AMB = {'drone': 50, 'wind': 0.0, 'rumble': 0.0}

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


def stove(c, x0, x1, y1):   # left wall: a tall black cast-iron stove with a chimney pipe and a little kettle
    top = y1 - 520; w = x1 - x0 + 20
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, x0 - 20, top, w + 20, y1 - top, 14); c.fill()
    c.set_source_rgb(*rgb('#3a3a42')); c.rectangle(x0 - 20, top, w + 30, 26); c.fill()
    c.set_source_rgb(*rgb('#1a1a1e')); rrect(c, x0 + 10, top + 90, w - 50, 150, 10); c.fill()   # oven door
    c.set_source_rgb(*rgb('#d8783a')); rrect(c, x0 + 30, top + 130, w - 90, 60, 8); c.fill()   # warm fire glow window (flat)
    c.set_source_rgb(*rgb('#8a8a94')); c.rectangle(x0 + 10, top + 280, w - 50, 12); c.fill()   # towel bar
    c.set_source_rgb(*rgb('#c8d4e0')); c.rectangle(x0 + 30, top + 286, 60, 90); c.fill(); c.set_source_rgb(*rgb('#d85a5a')); c.rectangle(x0 + 30, top + 320, 60, 10); c.fill()
    c.set_source_rgb(*rgb('#24242a')); c.rectangle(x0 + 20, HEAD, 50, top - HEAD); c.fill()   # stove pipe up to the ceiling
    c.set_source_rgb(*rgb('#34343c')); c.rectangle(x0 + 14, top - 200, 62, 14); c.fill()

def pantry(c, x0, x1, y1):   # right wall: a tall painted pantry cupboard with jars on an open shelf
    top = y1 - 860
    c.set_source_rgb(*rgb('#3e5a5a')); c.rectangle(x0, top, x1 - x0 + 20, y1 - top); c.fill()
    c.set_source_rgb(*rgb('#344c4c')); c.rectangle(x0 - 10, top - 20, x1 - x0 + 40, 24); c.fill()
    c.set_source_rgb(*rgb('#2e4444')); rrect(c, x0 + 16, top + 40, x1 - x0 - 10, 300, 8); c.fill(); rrect(c, x0 + 16, top + 520, x1 - x0 - 10, 300, 8); c.fill()
    c.set_source_rgb(*rgb('#c8a050')); c.arc(x0 + 34, top + 190, 8, 0, 2 * math.pi); c.fill(); c.arc(x0 + 34, top + 670, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3a3a')); c.rectangle(x0 + 10, top + 360, x1 - x0, 140); c.fill()   # open shelf
    for k, col in enumerate(('#c87a4a', '#d8c070', '#8aa86a')):
        jx = x0 + 30 + k * 40; c.set_source_rgb(*rgb(col)); rrect(c, jx, top + 410, 30, 86, 6); c.fill()
        c.set_source_rgb(*rgb('#e8e0d0')); c.rectangle(jx - 2, top + 404, 34, 12); c.fill()

def draw_bg(c, t, f):   # old farmhouse kitchen at night: tiled wall, moonlit window, plate shelf, plank floor
    c.set_source_rgb(*rgb('#2a2834')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#302e3c'))
    for row, y in enumerate(range(1100, GROUND, 60)):
        for x in range(-30 + (row % 2) * 30, W, 60): c.rectangle(x + 3, y + 3, 54, 54); c.fill()   # tiled splashback
    c.set_source_rgb(*rgb('#3e3a48')); c.rectangle(0, 1080, W, 20); c.fill()
    wx, wy, ww, wh = 400, 720, 300, 300   # window with the moon
    c.set_source_rgb(*rgb('#4a4454')); rrect(c, wx - 20, wy - 20, ww + 40, wh + 40, 10); c.fill()
    c.set_source_rgb(*rgb('#16203a')); c.rectangle(wx, wy, ww, wh); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(wx + 210, wy + 80, 36, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.9, 0.9, 1, 0.5)
    for (sx, sy) in ((40, 60), (110, 190), (240, 230), (70, 250)): c.arc(wx + sx, wy + sy, 2.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#4a4454')); c.set_line_width(12); c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke(); c.move_to(wx, wy + wh / 2); c.line_to(wx + ww, wy + wh / 2); c.stroke()
    c.set_source_rgb(*rgb('#7a5a8a')); c.rectangle(wx - 30, wy + wh + 20, ww + 60, 16); c.fill()   # sill
    for k, col in enumerate(('#6a9a5a', '#5a8a4a')):   # herb pots on the sill
        px = wx + 40 + k * 180; c.set_source_rgb(*rgb('#a8603a')); c.rectangle(px, wy + wh - 20, 46, 40); c.fill()
        c.set_source_rgb(*rgb(col)); c.arc(px + 23, wy + wh - 30, 30, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#4a3a30')); c.rectangle(740, 860, 200, 14); c.fill()   # plate shelf
    for k in range(4):
        c.set_source_rgb(*rgb('#cfd6e0')); c.arc(770 + k * 46, 830, 30, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#6a8ab8')); c.arc(770 + k * 46, 830, 18, 0, 2 * math.pi); c.set_line_width(4); c.stroke()
    c.set_source_rgb(*rgb('#3a2c24')); c.rectangle(0, 1420, W, GROUND - 1400); c.fill()
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#7a5a40', '#4a3426', '#94704e')   # plank floor (dented by the pans)
    c.set_source_rgba(0.2, 0.14, 0.1, 0.6); c.set_line_width(3)
    for y in range(GROUND + 60, H, 70): c.move_to(0, y); c.line_to(W, y); c.stroke()
    for k, y in enumerate(range(GROUND + 60, H, 70)):
        for x in range(80 + (k % 3) * 90, W, 300): c.move_to(x, y); c.line_to(x, y + 70); c.stroke()
    stove(c, -20, WALL_L, GROUND + 60)
    pantry(c, WALL_R, W, GROUND + 60)

def draw_fronds(c, t):   # ceiling beam + a long iron pot rack with hooks across the top
    c.set_source_rgb(*rgb('#3a2c24')); c.rectangle(-10, HEAD, W + 20, 120); c.fill()
    c.set_source_rgb(*rgb('#2e221c')); c.rectangle(-10, HEAD + 110, W + 20, 16); c.fill()
    c.set_source_rgb(*rgb('#1e1c22')); c.set_line_width(6)
    for x in (140, W - 140): c.move_to(x, HEAD + 120); c.line_to(x, HANG - 150); c.stroke()   # rack chains
    c.set_source_rgb(*rgb('#4a4856')); rrect(c, 40, HANG - 160, W - 80, 22, 10); c.fill()   # rack bar
    c.set_source_rgb(*rgb('#7a7888')); c.rectangle(40, HANG - 158, W - 80, 4); c.fill()
    c.set_source_rgb(*rgb('#1e1c22')); c.set_line_width(5)
    for x in range(110, W - 60, 110): c.move_to(x, HANG - 140); c.line_to(x, HANG - 116); c.arc_negative(x - 8, HANG - 116, 8, 0, math.pi); c.stroke()   # S-hooks
    for k, x in enumerate((165, 385, 715, 935)):   # a few utensils that stay on the rack (ladle, whisk)
        c.set_source_rgb(*rgb('#8a8a96')); c.set_line_width(6); c.move_to(x, HANG - 136); c.line_to(x, HANG - 40); c.stroke()
        if k % 2: c.arc(x, HANG - 30, 16, 0, math.pi); c.fill()
        else:
            c.set_line_width(3)
            for d in (-12, -4, 4, 12): c.move_to(x, HANG - 50); c.curve_to(x + d, HANG - 30, x + d, HANG - 10, x, HANG); c.stroke()

def coconut(c, x, y, r, rot, ci=0):   # a giant copper pot (even ci) or a cast-iron frying pan face-on (odd ci); collision radius r
    c.save(); c.translate(x, y); c.rotate(rot * 0.3)
    if ci % 2 == 0:
        c.set_source_rgb(*rgb('#8a4a2a'))
        for s_ in (-1, 1): c.save(); c.translate(s_ * r * 0.95, -r * 0.25); c.scale(14, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_line_width(6); c.stroke()   # side handles
        c.set_source_rgb(*rgb('#c8743e')); rrect(c, -r * 0.92, -r * 0.62, r * 1.84, r * 1.55, r * 0.35); c.fill()   # pot body
        c.set_source_rgb(*rgb('#a85a2e')); c.rectangle(-r * 0.92, r * 0.3, r * 1.84, r * 0.16); c.fill()
        c.set_source_rgb(*rgb('#d88a52')); rrect(c, -r, -r * 0.8, r * 2, r * 0.26, 8); c.fill()   # lid rim
        c.set_source_rgb(*rgb('#8a4a2a')); rrect(c, -r * 0.18, -r * 1.0, r * 0.36, r * 0.22, 5); c.fill()   # lid knob
        c.set_source_rgba(1, 1, 1, 0.3); c.rectangle(-r * 0.6, -r * 0.4, r * 0.14, r * 0.8); c.fill()
    else:
        c.set_source_rgb(*rgb('#5a4030')); rrect(c, -10, -r - 70, 20, 80, 8); c.fill()   # wooden handle pointing up (hung by it)
        c.set_source_rgb(*rgb('#9a9cac')); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#5e6070')); c.arc(0, 0, r * 0.78, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.3); c.set_line_width(5); c.arc(0, 0, r * 0.6, 3.6, 4.6); c.stroke()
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
                coconut(c, x, y, n['r'], n['rot'] + k * 5, n['ci']); continue
            if k > 1.6: continue
            q = 1 - k / 1.6; gy = TER.y(n['x'])   # clanged down: lies on the floor, fading
            c.save(); c.push_group(); coconut(c, n['x'], gy - n['r'] * 0.8 + 6 * abs(math.sin(k * 18)) * max(0, 1 - k * 3), n['r'], n['rot'], n['ci']); c.pop_group_to_source(); c.paint_with_alpha(min(1, q * 2)); c.restore()
            continue
        x, y, _ = nut_pos(n, t)
        wob = 0.25 * math.sin(t * 40) if t < n['t'] + WOB else 0
        fall = max(0, t - n['t'] - WOB)
        coconut(c, x + wob * 20, y, n['r'], wob + fall * (0.8 if int(n['rot'] * 10) % 2 else -0.8), n['ci'])
        if t < n['t'] + WOB: c.set_source_rgb(*rgb('#1e1c22')); c.set_line_width(4); c.move_to(x + wob * 20, y - n['r'] - (70 if n['ci'] % 2 else 22)); c.line_to(x, HANG - 116); c.stroke()   # hook link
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
            PS.spawn(n['x'], n['sy'] + n['r'] * 0.6, 14, (0.6, 0.45, 0.32), 360, 0.5, grav=1400, r=6)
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
