"""2026-12-31 v2 — DODGE – HEARTS: the FALLING DISCO BALLS (New Year's Eve special; reskin of 2026-12-25 v1). Giant mirror
disco balls hang under a balloon-net ballroom ceiling, wobble loose and drop onto the dance floor. Glasses skin.
Older notes: Giant glass baubles hang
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
import newyear as NY; draw_blob = NY.apply('glasses')

SAY = 'the falling disco balls'
SEED = int(os.environ.get('SEED', 10))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING DISCO BALLS?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 170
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


BCOLS = [('#c8ccd8', '#8a90a4'), ('#e8c860', '#a88a2a'), ('#d8a8e8', '#9a6ab0'), ('#a8d8e8', '#5a9ab0'), ('#e8b0c0', '#b06a80'), ('#c8ccd8', '#8a90a4')]

def presents(c, x0, x1, y1):   # left wall: a tall stack of gold champagne crates
    y = y1
    for k, hh in enumerate((230, 220, 230, 210, 220)):
        top = y - hh; inset = 10 * (k % 2)
        c.set_source_rgb(*rgb(('#6a4a2a', '#5a3e22')[k % 2])); c.rectangle(x0 - 20 + inset, top, x1 - x0 + 20 - inset, hh); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5); c.rectangle(x0 - 14 + inset, top + 6, x1 - x0 + 8 - inset, hh - 12); c.stroke()
        c.set_source_rgb(*rgb('#d8b040')); c.rectangle(x0 - 20 + inset, top + hh * 0.42, x1 - x0 + 20 - inset, 24); c.fill()
        for j in range(3):   # bottle necks peeking over the crate
            bx = x0 + 6 + j * 30
            c.set_source_rgb(*rgb('#1e4a30')); rrect(c, bx, top - 46, 18, 60, 6); c.fill()
            c.set_source_rgb(*rgb('#e8c860')); c.rectangle(bx - 1, top - 50, 20, 18); c.fill()
        y = top
    return y

def postbox(c, x0, x1, y1):   # right wall: a tall DJ speaker stack
    top = y1 - 1000; w = x1 - x0 + 20
    for k in range(4):
        yy = top + k * 250
        c.set_source_rgb(*rgb('#1c1a24')); rrect(c, x0, yy, w, 240, 10); c.fill()
        c.set_source_rgb(*rgb('#2c2a36')); c.arc(x0 + w / 2, yy + 150, 58, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#14121a')); c.arc(x0 + w / 2, yy + 150, 30, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#2c2a36')); c.arc(x0 + w / 2, yy + 52, 24, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ff5a8a')); c.arc(x0 + 22, top + 20, 6, 0, 2 * math.pi); c.fill()

def draw_bg(c, t, f):   # grand ballroom on New Year's Eve: tall windows with fireworks, big clock at 11:59, glitter in the air
    c.set_source_rgb(*rgb('#1a1428')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#201a32'))
    for x in range(0, W, 90): c.rectangle(x, HEAD, 40, GROUND - HEAD); c.fill()
    for k, wx in enumerate((70, 790)):   # tall arched windows with fireworks
        w, y0, y1 = 220, 760, 1380
        c.set_source_rgb(*rgb('#3a2e4a')); rrect(c, wx - 14, y0 - 14, w + 28, y1 - y0 + 28, 18); c.fill()
        c.save(); c.new_path(); c.move_to(wx, y1); c.line_to(wx, y0 + w / 2); c.arc(wx + w / 2, y0 + w / 2, w / 2, math.pi, 0); c.line_to(wx + w, y1); c.close_path(); c.clip()
        c.set_source_rgb(*rgb('#121a38')); c.paint()
        NY.firework(c, t, wx + 80, y0 + 170, 0.2 + k * 1.1, 2.5, ('#ff5a8a', '#4ac0ff')[k], 80)
        NY.firework(c, t, wx + 150, y0 + 300, 1.3 + k * 0.5, 3.1, ('#ffd84a', '#7ae070')[k], 70)
        c.set_source_rgb(*rgb('#0c1024')); c.rectangle(wx, y1 - 140, w, 140); c.fill()
        for j in range(5): c.rectangle(wx + j * 46, y1 - 140 - (j * 37 % 90), 34, 140); c.fill()
        c.restore()
        c.set_source_rgb(*rgb('#3a2e4a')); c.set_line_width(8); c.move_to(wx + w / 2, y0); c.line_to(wx + w / 2, y1); c.stroke()
        for yy in range(y0 + 200, y1, 160): c.move_to(wx, yy); c.line_to(wx + w, yy); c.stroke()
    # big wall clock at 11:59 with a 2027 banner
    cx, cy = 540, 960
    c.set_source_rgb(*rgb('#8a7040')); c.arc(cx, cy, 130, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ece2c8')); c.arc(cx, cy, 112, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a2018')); c.set_line_width(6)
    for k in range(12): a = k / 12 * 2 * math.pi; c.move_to(cx + math.cos(a) * 92, cy + math.sin(a) * 92); c.line_to(cx + math.cos(a) * 104, cy + math.sin(a) * 104); c.stroke()
    c.set_line_width(9); c.move_to(cx, cy); c.line_to(cx - 4, cy - 62); c.stroke()
    c.set_line_width(6); c.move_to(cx, cy); c.line_to(cx - 9, cy - 90); c.stroke()
    a = -math.pi / 2 + t * 2 * math.pi / 60 * 6; c.set_source_rgb(*rgb('#c83a3a')); c.set_line_width(3); c.move_to(cx, cy); c.line_to(cx + math.cos(a) * 96, cy + math.sin(a) * 96); c.stroke()
    c.set_source_rgb(*rgb('#2a2018')); c.arc(cx, cy, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a1e40')); rrect(c, cx - 150, cy + 150, 300, 80, 14); c.fill()
    c.set_source_rgb(*rgb('#e8c050')); c.set_line_width(5); rrect(c, cx - 144, cy + 156, 288, 68, 10); c.stroke()
    text_at(c, 'HAPPY 2027', cx, cy + 192, 44, rgb('#ffe070'), lw=0)
    # wainscot
    c.set_source_rgb(*rgb('#2a2036')); c.rectangle(0, 1400, W, GROUND - 1380); c.fill()
    c.set_source_rgb(*rgb('#3a2e4a')); c.rectangle(0, 1400, W, 10); c.fill()
    NY.confetti_air(c, t, 22, HANG, GROUND, 0.45)
    TER.fill(c, SNAP[min(f, len(SNAP) - 1)], '#3a2e52', '#1e1830', '#5a4a7a')   # dance floor (dented by the disco balls)
    c.set_source_rgba(1, 1, 1, 0.06)
    for j in range(8):
        for i in range(9):
            if (i + j) % 2: c.rectangle(i * 130 - 40, GROUND + 30 + j * 46, 130, 46); c.fill()
    presents(c, -20, WALL_L, GROUND + 60)
    postbox(c, WALL_R, W, GROUND + 60)

def draw_fronds(c, t):   # the ballroom ceiling: a net full of party balloons, gold garland swags and a bulb string
    c.set_source_rgb(*rgb('#16122a')); c.rectangle(-10, HEAD, W + 20, HANG - 150 - HEAD); c.fill()
    r_ = random.Random(11)
    for k in range(46):   # balloons packed in the net
        bx = r_.uniform(-20, W + 20); by = r_.uniform(HEAD + 40, HANG - 190); br = r_.uniform(38, 54)
        col = NY.CONF[k % 5] if k % 5 != 5 else '#ffffff'
        c.set_source_rgb(*(v * 0.8 for v in rgb(col))); c.save(); c.translate(bx, by + 3 * math.sin(t * 2 + k)); c.scale(br, br * 1.15); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.3); c.arc(bx - br * 0.35, by - br * 0.4, br * 0.15, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.85, 0.85, 0.9, 0.35); c.set_line_width(2)   # the net
    for x in range(-200, W + 200, 60): c.move_to(x, HEAD); c.line_to(x + 160, HANG - 150); c.stroke(); c.move_to(x + 160, HEAD); c.line_to(x, HANG - 150); c.stroke()
    c.set_source_rgb(*rgb('#2a2240')); c.rectangle(-10, HANG - 170, W + 20, 24); c.fill()   # ceiling beam
    c.set_source_rgb(*rgb('#d8b040')); c.set_line_width(12)   # gold garland swags
    for k in range(-1, 6):
        x0 = k * 220; c.move_to(x0, HANG - 150); c.curve_to(x0 + 70, HANG - 90, x0 + 150, HANG - 90, x0 + 220, HANG - 150); c.stroke()
    c.set_source_rgb(*rgb('#2a2a2a')); c.set_line_width(3); c.move_to(-10, HANG - 160)
    for x in range(0, W + 61, 60): c.line_to(x, HANG - 160 + 18 * abs(math.sin(x / 120 * math.pi)))
    c.stroke()
    for i, x in enumerate(range(30, W, 60)):
        on = 0.75 + 0.25 * math.sin(t * 3 + i * 1.3)
        cc = rgb(('#e8b84a', '#e86a9a', '#6ab0e8', '#7ad07a')[i % 4]); c.set_source_rgb(*(v * on for v in cc))
        c.save(); c.translate(x, HANG - 160 + 18 * abs(math.sin(x / 120 * math.pi)) + 10); c.scale(7, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def coconut(c, x, y, r, rot, ci=0):   # a giant mirror disco ball (collision radius r): flat tiles, a few sparkles
    col, dk = BCOLS[ci % len(BCOLS)]
    c.save(); c.translate(x, y)
    c.set_source_rgb(*rgb(col)); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(0, 0, r, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*rgb(dk)); c.arc(0, 0, r, 0.2, math.pi - 0.2); c.arc_negative(0, -r * 0.4, r * 1.05, math.pi - 0.55, 0.55); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(2)
    for j in range(-3, 4): c.move_to(-r, j * r / 3.5); c.line_to(r, j * r / 3.5); c.stroke()
    off = (rot * 8) % (r / 3)
    for j in range(-4, 5):
        xx = j * r / 3 + off; c.save(); c.scale(1, 1); c.move_to(xx, -r); c.curve_to(xx * 1.4, -r * 0.3, xx * 1.4, r * 0.3, xx, r); c.restore(); c.stroke()
    c.restore()
    c.set_source_rgb(*rgb('#8a8a9a')); c.rectangle(-8, -r - 10, 16, 12); c.fill()
    c.restore()
    for j in range(2):   # sparkles (stay upright)
        tw = 0.5 + 0.5 * math.sin(rot * 3 + j * 2 + x * 0.01)
        c.set_source_rgba(1, 1, 1, 0.5 + 0.5 * tw); star_path(c, x - r * 0.4 + j * r * 0.7, y - r * 0.35 + j * r * 0.5, 6 + 5 * tw); c.fill()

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
            c.set_source_rgb(*rgb('#8a7aa8')); c.save(); c.translate(n['x'], gy); c.scale(n['r'] * (1.5 - 0.3 * q), n['r'] * 0.75 * q + 2); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#e8d070')); c.save(); c.translate(n['x'] - 4, gy - 2); c.scale(n['r'] * (1.3 - 0.3 * q), n['r'] * 0.6 * q + 1); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            continue
        x, y, _ = nut_pos(n, t)
        wob = 0.25 * math.sin(t * 40) if t < n['t'] + WOB else 0
        fall = max(0, t - n['t'] - WOB)
        coconut(c, x + wob * 20, y, n['r'], wob + fall * (0.8 if int(n['rot'] * 10) % 2 else -0.8), n['ci'])
        if t < n['t'] + WOB: c.set_source_rgb(*rgb('#9a9aaa')); c.set_line_width(2); c.move_to(x + wob * 20, y - n['r'] - 10); c.line_to(x, HANG - 150); c.stroke()   # hanging thread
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
            PS.spawn(n['x'], n['sy'] + n['r'] * 0.6, 16, (1.0, 0.88, 0.45), 360, 0.55, grav=1400, r=7)
    for (tc, cx, cy) in CONTACTS:
        if abs(t - tc) < 0.5 / FPS: PS.spawn(cx, cy, 12, (0.95, 0.95, 1.0), 340, 0.45, grav=900, r=6)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, min(f, len(HEARTS) - 1))
    NY.header_confetti(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'hits', [round(h - S.T_START, 1) for h in HITS], 'nuts', len([n for n in NUTS if n['t'] < VIS_END]), 'contacts', len(CONTACTS), 'dur', S.DUR); sys.exit()
    run(S, render)
