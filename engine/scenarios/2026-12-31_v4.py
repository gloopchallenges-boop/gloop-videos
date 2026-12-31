"""2026-12-31 v4 — NOISE – WAKE %: SLEEPING GRANDPA (New Year's Eve special; reskin of 2026-12-24 v5 Santa). Grandpa dozed off
in his armchair before midnight (cardigan, slippers, party hat slipping). Floor: rug / boards / creaky boards / scattered party
horns. Gold glitter skin. Older notes: Gloop (snowman
skin) is a passive rigid ball (Ball) bouncing across a cosy living room on Christmas Eve night while a white-bearded man in a
red suit snoozes in a big armchair by the fireplace (cookies + milk on a side table). Every landing makes noise proportional
to the real impact speed times the floor under him (soft rug x0.35, wooden floor x1, creaky loose floorboards x2.2,
scattered jingle bells x3); bumps into the present stack / fireplace add a little. Noise settles slowly.
100% = WOKEN UP -> Santa jolts awake with a "HO!" and the startle kick launches Gloop across the room (dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import newyear as NY; draw_blob = NY.apply('gold')

SAY = 'sleeping Grandpa'
SEED = int(os.environ.get('SEED', 18))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP SNEAK PAST'; S.HOOK2 = 'SLEEPING GRANDPA?'; S.HOOK2_SIZE = 92; S.FAIL_WORD = 'WOKEN UP!'; S.FAIL_SIZE = 140
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1610; R = 58; XMIN, XMAX = 150, 930; WALL_L, WALL_R = XMIN - R, XMAX + R
K = 0.0058; DECAY = 9.0; WALL_N = 3.0
ZONES = []   # (x0, x1, mult, kind) — layout randomised per seed
xs = sorted(rng.sample(range(0, 5), 3))
cand = [(150, 330), (330, 480), (480, 640), (640, 790), (790, 940)]
for (a, b), (m, kind) in zip([cand[i] for i in xs], rng.sample([(0.35, 'rug'), (2.2, 'creak'), (3.0, 'pans')], 3)):
    ZONES.append((a, b, m, kind))
def zone(x):
    for (a, b, m, kind) in ZONES:
        if a <= x < b: return m, kind
    return 1.0, 'boards'

TER = Terrain(GROUND, seed=SEED, bumps=6, amp=10, soft=False)
N0 = int(40 * FPS); GX, GYS, WAKE = [], [], []
ball = Ball(rng.uniform(300, 780), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(170, 230))
wake = 0.0; T_FAIL = None; NOISES = []   # (t, x, amount, kind)
nl = nw = 0
for f in range(N0):
    t = f / FPS
    ball.step(t)
    live = T_FAIL is None and S.T_START <= t < S.T_END
    while nl < len(ball.landings):
        tl, xl, imp = ball.landings[nl]; nl += 1
        m, kind = zone(xl); d = round(K * imp * m, 1)
        if live: wake += d
        NOISES.append((tl, xl, d, kind, live))
    while nw < len(ball.walls):
        tw = ball.walls[nw]; nw += 1
        if live: wake += WALL_N
        NOISES.append((tw, ball.x, WALL_N, 'wall', live))
    if live:
        wake = max(0.0, wake - DECAY / FPS)
        if wake >= 100: wake = 100; T_FAIL = t; ball.vx = -1150 if ball.x > 540 else 1150; ball.vy = -1100; ball._pushed = True
    if T_FAIL is not None and t > T_FAIL + 0.05: ball.vmin = 0; ball.e = 0.3; ball.vx *= 0.985
    GX.append(ball.x); GYS.append(ball.y); WAKE.append(wake)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'rumble', 0.5], [0.1, 'snore'], [2.6, 'snore']]
tt = 5.1
while tt < S.T_RES - 0.5: S.events.append([tt, 'snore']); tt += 2.5
for (tn, xn, d, kind, live) in NOISES:
    if tn > S.T_RES + 1.5: continue
    if kind == 'pans': S.events.append([tn, 'blip']); S.events.append([tn, 'pop'])
    elif kind == 'creak': S.events.append([tn, 'crackle']); S.events.append([tn, 'hop'])
    elif kind == 'rug': S.events.append([tn, 'hop'])
    elif kind == 'wall': S.events.append([tn, 'thump', 0.4])
    else: S.events.append([tn, 'noise_hit', 0.6])
if T_FAIL: S.events += [[T_FAIL, 'sizzle'], [T_FAIL + 0.02, 'roar'], [T_FAIL + 0.05, 'whoosh'], [T_FAIL + 0.3, 'thump', 0.8]]
S.AMB = {'drone': 44}

def draw_bar(c, t, f):
    p = WAKE[f]; recent = any(n[0] <= t < n[0] + 0.3 and n[4] for n in NOISES)
    bx = bar(c, p / 100, f'WAKE {int(p)}%', bad_col(p / 100), 0.12 if recent else 0, bw=640, x_off=36)
    text_at(c, 'Z', bx - 52, 231, 54, rgb('#7fe0ff'), lw=8)
S.draw_bar = draw_bar


BEAR_X, BEAR_Y = 640, 1500   # armchair centre x, seat level
def draw_santa(c, t, awake_k):   # big armchair + Grandpa who dozed off before midnight (cardigan, slippers, party hat)
    br = (1 - awake_k) * 5 * math.sin(t * 1.4)
    x0 = BEAR_X
    c.set_source_rgba(0, 0, 0, 0.25); c.save(); c.translate(x0, BEAR_Y + 90); c.scale(260, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#6a3a4a')); rrect(c, x0 - 190, BEAR_Y - 420, 380, 460, 70); c.fill()   # plum armchair back
    c.set_source_rgb(*rgb('#58303e')); rrect(c, x0 - 200, BEAR_Y - 40, 400, 120, 30); c.fill()
    c.set_source_rgb(*rgb('#3a3020'))
    for dx in (-170, 150): c.rectangle(x0 + dx, BEAR_Y + 70, 20, 30); c.fill()
    c.set_source_rgb(*rgb('#c8963a')); c.save(); c.translate(x0, BEAR_Y - 150 + br * 0.5); c.scale(150, 140 + br); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # mustard cardigan
    c.set_source_rgb(*rgb('#e8e0d0')); c.move_to(x0 - 40, BEAR_Y - 285); c.line_to(x0 + 40, BEAR_Y - 285); c.line_to(x0 + 16, BEAR_Y - 40); c.line_to(x0 - 16, BEAR_Y - 40); c.close_path(); c.fill()   # shirt
    c.set_source_rgb(*rgb('#6a3020')); c.move_to(x0 - 10, BEAR_Y - 280); c.line_to(x0 + 10, BEAR_Y - 280); c.line_to(x0 + 14, BEAR_Y - 180); c.line_to(x0, BEAR_Y - 165); c.line_to(x0 - 14, BEAR_Y - 180); c.close_path(); c.fill()   # tie
    c.set_source_rgb(*rgb('#8a6420'))
    for yy in (-240, -190, -140, -90): c.arc(x0 - 46, BEAR_Y + yy, 7, 0, 2 * math.pi); c.fill()   # buttons
    c.set_source_rgb(*rgb('#5a4a3a'))   # brown trousers + slippers
    for dx in (-70, 70): rrect(c, x0 + dx - 45, BEAR_Y - 60, 90, 100, 30); c.fill()
    c.set_source_rgb(*rgb('#3a5a8a'))
    for dx in (-70, 70): rrect(c, x0 + dx - 54, BEAR_Y + 36, 112, 54, 24); c.fill()
    c.set_source_rgb(*rgb('#c8d0e0'))
    for dx in (-70, 70): rrect(c, x0 + dx - 54, BEAR_Y + 36, 112, 14, 7); c.fill()
    c.set_source_rgb(*rgb('#7a4656'))
    for dx in (-215, 215): rrect(c, x0 + dx - 45, BEAR_Y - 210, 90, 260, 40); c.fill()
    up = awake_k
    c.set_source_rgb(*rgb('#c8963a')); c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sd in (-1, 1):
        c.move_to(x0 + sd * 120, BEAR_Y - 240); c.line_to(x0 + sd * lerp(90, 200, up), BEAR_Y - lerp(110, 400, up)); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_source_rgb(*rgb('#e8b898'))
    for sd in (-1, 1): c.arc(x0 + sd * lerp(90, 200, up), BEAR_Y - lerp(110, 400, up), 26, 0, 2 * math.pi); c.fill()
    hx, hy = x0 - 20 * (1 - awake_k), BEAR_Y - 330 - 20 * awake_k
    c.save(); c.translate(hx, hy); c.rotate(-0.22 * (1 - awake_k))
    c.set_source_rgb(*rgb('#e8b898')); c.save(); c.scale(72, 78); c.arc(0, -0.1, 1, 0, 2 * math.pi); c.restore(); c.fill()   # bald head
    c.set_source_rgb(*rgb('#ecebe6'))
    for sd in (-1, 1): c.save(); c.translate(sd * 70, -4); c.scale(18, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # white side tufts
    for sd in (-1, 1): c.save(); c.translate(sd * 22, 30); c.scale(28, 13); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # moustache
    c.set_source_rgb(*rgb('#d89a80')); c.arc(0, 12, 14, 0, 2 * math.pi); c.fill()   # nose
    if awake_k < 0.5:
        c.set_source_rgb(*rgb('#3a2a20')); c.set_line_width(5)
        for sd in (-1, 1): c.arc(sd * 26, -12, 11, 0.3, math.pi - 0.3); c.stroke()
        c.set_source_rgb(*rgb('#6a2020')); c.save(); c.translate(6, 54); c.scale(12, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # open snoring mouth
    else:
        for sd in (-1, 1):
            c.set_source_rgb(1, 1, 1); c.arc(sd * 26, -14, 13, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(0.1, 0.08, 0.08); c.arc(sd * 26, -14, 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#6a2020')); c.save(); c.translate(0, 60); c.scale(20, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#3a3a40')); c.set_line_width(4)   # reading glasses pushed up on the forehead
    for sd in (-1, 1): c.arc(sd * 24, -44 - 6 * awake_k, 16, 0, 2 * math.pi); c.stroke()
    c.move_to(-8, -44); c.line_to(8, -44); c.stroke()
    c.set_source_rgb(*rgb('#ecebe6')); c.set_line_width(8)
    for sd in (-1, 1): c.move_to(sd * 42, -26); c.line_to(sd * 12, -30 - 8 * awake_k); c.stroke()   # bushy brows
    c.save(); c.translate(30, -66); c.rotate(0.5 - 0.5 * awake_k)   # party hat slipping sideways
    c.move_to(-30, 0); c.line_to(0, -96); c.line_to(30, 0); c.close_path(); c.set_source_rgb(*rgb('#4ac0ff')); c.fill()
    c.set_source_rgb(*rgb('#ffd84a')); c.set_line_width(7)
    for k in (-60, -30): c.move_to(-30 * (1 + k / 96), k); c.line_to(30 * (1 + k / 96), k); c.stroke()
    c.arc(0, -98, 11, 0, 2 * math.pi); c.fill()
    c.restore()
    c.restore()
    if awake_k < 0.5:
        for i in range(3):
            k = (t * 0.45 + i / 3) % 1
            text_at(c, 'Z', hx - 140 - 50 * k + 20 * math.sin(t * 2 + i), hy - 120 - k * 200, 40 + 40 * k, rgb('#7fe0ff'), lw=6)
    elif awake_k > 0.8:
        text_at(c, 'HUH?!', hx - 300, hy - 150, 120, rgb('#ffd36b'))

def draw_tree(c, x, ybot, t):   # a big bunch of party balloons tied to a weight
    c.set_source_rgb(*rgb('#c8a040')); rrect(c, x - 30, ybot - 50, 60, 50, 10); c.fill()
    r_ = random.Random(3)
    pos = [(x + r_.uniform(-150, 150), ybot - 420 - r_.uniform(0, 300)) for _ in range(9)]
    c.set_source_rgba(0.85, 0.85, 0.9, 0.6); c.set_line_width(2)
    for (bx, by) in pos: c.move_to(x, ybot - 50); c.curve_to(x, ybot - 200, bx, by + 200, bx, by + 70); c.stroke()
    for k, (bx, by) in enumerate(pos):
        by += 8 * math.sin(t * 1.3 + k)
        c.set_source_rgb(*(v * 0.85 for v in rgb(NY.CONF[k % 5]))); c.save(); c.translate(bx, by); c.scale(60, 72); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.3); c.arc(bx - 20, by - 26, 10, 0, 2 * math.pi); c.fill()

def draw_bg(c, t):   # cosy living room on New Year's Eve night: wallpaper, window with fireworks, 2027 foil balloons, streamers
    c.set_source_rgb(*rgb('#24203a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(1, 1, 1, 0.04)
    for xx in range(30, W, 90): c.rectangle(xx, HEAD, 34, 1300); c.fill()
    c.set_source_rgb(*rgb('#1a1628')); c.rectangle(0, 1240, W, 400); c.fill()
    c.set_source_rgb(*rgb('#3a3450')); c.rectangle(0, 1230, W, 16); c.fill()
    c.set_source_rgb(*rgb('#121a38')); c.rectangle(560, 470, 300, 330); c.fill()   # window with fireworks
    c.save(); c.rectangle(560, 470, 300, 330); c.clip()
    NY.firework(c, t, 650, 560, 0.4, 2.4, '#ff5a8a', 80); NY.firework(c, t, 780, 620, 1.5, 2.9, '#ffd84a', 70); NY.firework(c, t, 720, 520, 2.2, 3.4, '#7ae070', 55)
    c.set_source_rgb(*rgb('#0c1024'))
    for j in range(7): c.rectangle(560 + j * 44, 720 - (j * 37 % 70), 40, 120); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#4a3a3a')); c.set_line_width(14); c.rectangle(560, 470, 300, 330); c.stroke(); c.move_to(710, 470); c.line_to(710, 800); c.stroke(); c.move_to(560, 635); c.line_to(860, 635); c.stroke()
    # gold foil 2027 number balloons floating on the wall
    for k, ch in enumerate(NY.YEAR):
        bx = 250 + k * 80; by = 620 + 10 * math.sin(t * 1.2 + k)
        text_at(c, ch, bx, by, 150, rgb('#e8b830'), lw=10)
        c.set_source_rgba(1, 1, 1, 0.35); c.arc(bx - 18, by - 40, 8, 0, 2 * math.pi); c.fill()
    # streamers + bulbs along the top
    for k in range(6):
        x0 = k * 190 - 20; c.set_source_rgb(*rgb(NY.CONF[k % 5])); c.set_line_width(8); c.move_to(x0, 380); c.curve_to(x0 + 60, 430, x0 + 130, 430, x0 + 190, 380); c.stroke()
    for k in range(24):
        x0 = k * 47.5 - 10; yy = 388 + 26 * math.sin(math.pi * ((k % 4) + 0.5) / 4)
        on = math.sin(t * 3 + k) > -0.2
        c.set_source_rgba(*rgb(('#ff5a8a', '#ffd84a', '#6ab0ff', '#7dff8a')[k % 4]), 1 if on else 0.35); c.arc(x0, yy + 10, 9, 0, 2 * math.pi); c.fill()
    draw_tree(c, 300, 1520, t)
    # side table with a popcorn bowl + an old clock showing nearly midnight
    c.set_source_rgb(*rgb('#5a3a28')); c.rectangle(345, 1300, 110, 16); c.fill(); c.rectangle(392, 1316, 16, 200); c.fill()
    c.set_source_rgb(*rgb('#c83a3a')); c.move_to(345, 1260); c.line_to(415, 1260); c.line_to(405, 1298); c.line_to(355, 1298); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f4ecd0'))
    for dx in (-24, -8, 8, 24, -16, 0, 16): c.arc(380 + dx, 1254 - (abs(dx) < 10) * 10, 11, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#8a7040')); c.arc(436, 1270, 24, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*rgb('#ece2c8')); c.arc(436, 1270, 18, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a2018')); c.set_line_width(3); c.move_to(436, 1270); c.line_to(435, 1256); c.stroke(); c.move_to(436, 1270); c.line_to(433, 1253); c.stroke()

def draw_fireplace(c, t):   # right wall: brick fireplace with a fire + gold streamers on the mantel
    x0 = WALL_R
    c.set_source_rgb(*rgb('#6a3a3e')); c.rectangle(x0, 900, W - x0 + 10, GROUND + 60 - 900); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
    for j, yy in enumerate(range(920, GROUND + 40, 40)):
        c.move_to(x0, yy); c.line_to(W, yy); c.stroke()
        for xx in range(int(x0) + (20 if j % 2 else 50), W, 60): c.move_to(xx, yy - 40); c.line_to(xx, yy); c.stroke()
    c.set_source_rgb(*rgb('#4a2a20')); c.rectangle(x0 - 30, 880, W - x0 + 40, 34); c.fill()
    c.set_source_rgb(*rgb('#140a0a')); c.rectangle(x0 + 30, GROUND - 300, W - x0, 300); c.fill()
    fl = 1 + 0.12 * math.sin(t * 9) + 0.08 * math.sin(t * 13)
    c.set_source_rgb(*rgb('#e0602a')); c.move_to(x0 + 50, GROUND - 20); c.curve_to(x0 + 60, GROUND - 120 * fl, x0 + 90, GROUND - 160 * fl, x0 + 100, GROUND - 200 * fl); c.curve_to(x0 + 110, GROUND - 140 * fl, x0 + 130, GROUND - 90, W, GROUND - 20); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f0b040')); c.move_to(x0 + 70, GROUND - 20); c.curve_to(x0 + 80, GROUND - 80 * fl, x0 + 95, GROUND - 110 * fl, x0 + 100, GROUND - 120 * fl); c.curve_to(x0 + 110, GROUND - 80, x0 + 120, GROUND - 50, x0 + 130, GROUND - 20); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a2a18')); rrect(c, x0 + 40, GROUND - 34, W - x0, 26, 10); c.fill()
    c.set_line_width(6)
    for k, xx in enumerate((x0 + 10, x0 + 40, x0 + 75)):   # hanging streamers
        c.set_source_rgb(*rgb(('#e8b830', '#ff5a8a', '#4ac0ff')[k])); c.move_to(xx, 914)
        for j in range(1, 7): c.line_to(xx + 8 * math.sin(j * 1.3 + t * 2), 914 + j * 22)
        c.stroke()

def draw_presents(c):   # left wall: stack of board-game boxes
    x1 = WALL_L; cols = (('#2a6a8a', '#ffd84a'), ('#8a3a5a', '#f4f0ea'), ('#3a7a4a', '#ffd84a'), ('#5a4a9a', '#f4f0ea'), ('#b8602a', '#f4f0ea'))
    for k in range(6):
        yy = GROUND - 82 * (k + 1); ww = x1 + 30 - (k % 2) * 16
        bg, rb = cols[k % 5]
        c.set_source_rgb(*rgb(bg)); rrect(c, -30, yy, ww, 80, 6); c.fill()
        c.set_source_rgb(*rgb(rb)); c.rectangle(-30, yy + 10, ww, 10); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5); c.arc(ww * 0.4, yy + 50, 12, 0, 2 * math.pi); c.fill()

def draw_floor(c, t):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#7a4a32')); c.fill()   # wooden floor
    c.set_source_rgba(0, 0, 0, 0.15); c.set_line_width(3)
    for yy in (GROUND + 60, GROUND + 140, GROUND + 240): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    for x in range(-200, W + 200, 110): c.move_to(x, GROUND + 6); c.line_to(x + (x - 540) * 0.5, H); c.stroke()
    for (a, b, m, kind) in ZONES:
        if kind == 'rug':   # soft round rug
            c.set_source_rgb(*rgb('#2e6a8a')); c.move_to(a, TER.y(a) - 6)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 6)
            c.line_to(b + 14, TER.y(b) + 26); c.line_to(a - 14, TER.y(a) + 26); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#f4f0ea')); c.set_line_width(4)
            c.move_to(a + 6, TER.y(a) + 8); c.line_to(b - 6, TER.y(b) + 8); c.stroke()
            c.set_source_rgb(*rgb('#d8282e')); c.move_to(a + 6, TER.y(a) + 16); c.line_to(b - 6, TER.y(b) + 16); c.stroke()
        elif kind == 'creak':   # creaky loose floorboards
            c.set_source_rgb(*rgb('#5a3420')); c.move_to(a, TER.y(a) - 8)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 8)
            c.line_to(b, TER.y(b) + 26); c.line_to(a, TER.y(a) + 26); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#2e1a10')); c.set_line_width(3)
            for x in range(int(a) + 30, int(b), 40): c.move_to(x, TER.y(x) - 8); c.line_to(x, TER.y(x) + 24); c.stroke()
            c.set_source_rgb(*rgb('#c0c4c8'))
            for x in range(int(a) + 12, int(b), 40): c.arc(x, TER.y(x) - 2, 3, 0, 2 * math.pi); c.fill()
        else:   # scattered party horns + noisemakers on a gold streamer
            c.set_source_rgb(*rgb('#e8b830')); c.set_line_width(7)
            c.move_to(a + 4, TER.y(a) - 4)
            for x in range(int(a), int(b) + 1, 6): c.line_to(x, TER.y(x) - 4 - 3 * math.sin(x * 0.08))
            c.stroke()
            for j, x in enumerate(range(int(a) + 22, int(b) - 10, 38)):
                y = TER.y(x) - 14; c.save(); c.translate(x, y); c.rotate((-0.4, 0.3, -0.1, 0.5)[j % 4])
                c.set_source_rgb(*rgb(NY.CONF[j % 5])); c.move_to(-20, -4); c.line_to(18, -12); c.line_to(18, 10); c.line_to(-20, 4); c.close_path(); c.fill()
                c.set_source_rgb(*rgb('#f4f0ea')); c.rectangle(-26, -4, 8, 8); c.fill(); c.restore()
    draw_presents(c)
    draw_fireplace(c, t)

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); shake = (0, 0)
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.4: shake = (rng.uniform(-6, 6), rng.uniform(-6, 6))
    c.save(); c.translate(*shake)
    draw_bg(c, t)
    awake = 0 if not T_FAIL or t < T_FAIL else ease((t - T_FAIL) / 0.25)
    draw_santa(c, t, awake)
    draw_floor(c, t)
    hit = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, TER.y(gx) - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, TER.y(gx) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    p = WAKE[fi] / 100
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if hit or p > 0.6 else 'worried')
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=hit and t > T_FAIL + 0.9)
    for (tn, xn, d, kind, live) in NOISES:
        if tn > S.T_RES + 0.05: break
        if tn <= t < tn + 0.5 and kind != 'rug':   # sound rings from the landing spot
            k = (t - tn) / 0.5; rr = (40 + 160 * k) * (0.6 + 0.4 * min(2, d / 6))
            c.set_source_rgba(1, 0.95, 0.8, 0.45 * (1 - k)); c.set_line_width(5)
            c.save(); c.translate(xn, TER.y(xn) - 10); c.scale(1, 0.5); c.arc(0, 0, rr, math.pi, 2 * math.pi); c.restore(); c.stroke()
        if live and tn <= t < tn + 0.8 and d >= 9:
            k = (t - tn) / 0.8; text_at(c, f'+{d:.0f}%', xn, TER.y(xn) - 430 - 60 * k, 58, rgb('#ffb347'))
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.35:   # startle-kick swoosh lines
        k = (t - T_FAIL) / 0.35; px = GX[int(T_FAIL * FPS)]
        c.set_source_rgba(1, 1, 1, 0.6 * (1 - k)); c.set_line_width(6)
        for j in range(3): c.arc(px, GROUND - 60, 90 + 30 * j + 60 * k, math.pi * 1.1, math.pi * 1.6); c.stroke()
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)
    NY.header_confetti(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(max(WAKE[:e + 1])), 'final', round(WAKE[e]), [z[3] for z in ZONES], 'dur', S.DUR); sys.exit()
    run(S, render)
