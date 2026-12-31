"""2026-12-31 v1 — STEALTH – DETECTED %: the NIGHT WATCHMAN (New Year's Eve special; reskin of 2026-12-24 v2 nutcracker).
Fireworks warehouse on New Year's Eve night: a moustached watchman paces the catwalk sweeping a flashlight; a pallet of rocket
boxes + a hanging SHOW 2027 sign cast real shadows. Party-hat skin. Below: original notes. A grand
parlour on Christmas Eve night: tall arched snowy windows, a big decorated tree, a grandfather clock and velvet curtains. A giant
wooden nutcracker soldier marches along the garlanded mantel balcony sweeping a brass lantern beam across the parquet floor.
A gift table piled with presents and a hanging evergreen NOEL wreath sign cast real shadows (point light: Gloop is hidden when
the line light->Gloop crosses one). Gloop (elf skin) is a passive rigid ball (Ball). Beam moves are seeded-random; sometimes it
'searches' toward where Gloop is (with lag). In the beam & not shadowed: DETECTED +40%/s, else -12%/s. 100% = netted (fail)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import newyear as ny; draw_blob = ny.apply('party')

SAY = 'the night watchman'
SEED = int(os.environ.get('SEED', 9))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP STAY'; S.HOOK2 = 'UNSEEN BY THE WATCHMAN?'; S.HOOK2_SIZE = 64; S.FAIL_WORD = 'SPOTTED!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 12.5)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 150, 930
UP, DOWN = 40.0, 12.0; HALF = math.radians(float(os.environ.get('HALF', 12.0)))
LEDGES = [(200, 1170, 440, 1320), (620, 1000, 820, 1110)]   # x0, y0, x1, y1 gift table piled with presents, NOEL wreath sign hanging from the mantel
UFO_Y = 500

# --- seeded UFO drift (x) and beam angle keyframes; 'search' segments aim at Gloop's current position
UX = [(0, rng.uniform(380, 700))]; tt = 0
while tt < 40:
    tt += rng.uniform(1.6, 3.2); UX.append((tt, rng.uniform(260, 820)))
def ufo_x(t):
    for (t0, a0), (t1, a1) in zip(UX, UX[1:]):
        if t0 <= t <= t1: return lerp(a0, a1, ease((t - t0) / (t1 - t0)))
    return UX[-1][1]
SEARCH = float(os.environ.get('SEARCH', 0.55))
SEGS = []; tt = 0.0
while tt < 40:
    d = rng.uniform(0.6, 1.5); mode = 'search' if (tt > 1.0 and rng.random() < SEARCH) else 'sweep'
    if mode == 'search': d = rng.uniform(1.2, 2.2)
    SEGS.append((tt, tt + d, mode, rng.uniform(-38, 38)))
    if rng.random() < 0.25: tt += d; SEGS.append((tt, tt + rng.uniform(0.3, 0.8), 'hold', 0)); tt = SEGS[-1][1]
    else: tt += d

TER = Terrain(GROUND, seed=SEED, bumps=4, amp=10)
def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
def seg_hits_rect(p, q, r):
    x0, y0, x1, y1 = r
    # Liang-Barsky
    dx, dy = q[0] - p[0], q[1] - p[1]; t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0: return False
        else:
            u = qq / pp
            if pp < 0: t0 = max(t0, u)
            else: t1 = min(t1, u)
            if t0 > t1: return False
    return True

N0 = int(40 * FPS)
ball = Ball(rng.uniform(300, 780), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX)
GX, GYS, ANG, UXS, DET, SEEN, SH = [], [], [], [], [], [], []
ang = math.radians(rng.uniform(-30, 30)); d = 0.0; T_SPOT = None; si = 0
for f in range(N0):
    t = f / FPS
    ball.step(t)
    ux = ufo_x(t); L = (ux, UFO_Y + 40)
    while si < len(SEGS) - 1 and t >= SEGS[si][1]: si += 1
    s0, s1, mode, tgt = SEGS[si]
    if mode == 'search': goal = math.atan2(ball.x - L[0], ball.y - L[1]); rate = 2.2
    elif mode == 'hold': goal = ang; rate = 0
    else: goal = math.radians(tgt); rate = 3.2
    ang += (goal - ang) * min(1, rate / FPS * 1.0) if mode == 'search' else (goal - ang) * min(1, rate / FPS)
    ang = clamp(ang, math.radians(-50), math.radians(50))
    # angle measured from straight down (positive = to the right)
    a_g = math.atan2(ball.x - L[0], ball.y - L[1]); dist = math.hypot(ball.x - L[0], ball.y - L[1])
    inc = abs(a_g - ang) < HALF + math.atan2(R * 0.5, dist)
    shadow = any(seg_hits_rect(L, (ball.x, ball.y), r) for r in LEDGES)
    s = inc and not shadow and T_SPOT is None
    if T_SPOT is None and S.T_START <= t < S.T_END:
        d = clamp(d + (UP if s else -DOWN) / FPS, 0, 100)
        if d >= 100: T_SPOT = t; FX, FY = ball.x, ball.y
    if T_SPOT is not None: ball.frozen = True
    GX.append(ball.x); GYS.append(ball.y); ANG.append(ang); UXS.append(ux); DET.append(d)
    SEEN.append(s and S.T_START <= t < S.T_END); SH.append(TER.snapshot() if f % 1 == 0 else None)
S.OUTCOME = 'fail' if T_SPOT else 'win'
S.T_RES = T_SPOT if T_SPOT else S.T_END
S.PEAK = max(DET[:int(S.T_RES * FPS)])
HOVER_Y = 1180
if T_SPOT: S.GRAB = (clamp(FX, 260, 820), HOVER_Y)
else: S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
if not T_SPOT: gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
seen_starts = [i / FPS for i in range(1, N0) if SEEN[i] and not SEEN[i - 1] and i / FPS < S.T_RES]
S.events = [[s, 'blip'] for s in seen_starts]
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_SPOT: S.events += [[T_SPOT, 'siren'], [T_SPOT + 0.1, 'whoosh'], [T_SPOT + 0.35, 'clink']]
S.AMB = {'drone': 46, 'wind': 0.0}

def bubble_xy(t):
    k = ease((t - T_SPOT) / 0.7); bx = lerp(FX, S.GRAB[0], k); by = lerp(FY, HOVER_Y, k)
    return bx, by + 10 * math.sin((t - T_SPOT) * 4)

def eye_icon(c, x, y, open_):
    c.save(); c.translate(x, y); col = rgb('#ff4d4d') if open_ else (0.55, 0.55, 0.6)
    c.set_line_width(6); c.set_source_rgb(*col)
    c.move_to(-34, 0); c.curve_to(-14, -26 if open_ else -4, 14, -26 if open_ else -4, 34, 0)
    if open_:
        c.curve_to(14, 26, -14, 26, -34, 0); c.close_path(); c.stroke(); c.arc(0, 0, 11, 0, 2 * math.pi); c.fill()
    else:
        c.stroke()
        for dx in (-18, 0, 18): c.move_to(dx, 2); c.line_to(dx * 1.2, 14); c.stroke()
    c.restore()
def draw_bar(c, t, f):
    dd = DET[f]; s = SEEN[f]
    bx = bar(c, dd / 100, f'DETECTED {int(dd)}%', bad_col(dd / 100), 0.15 if s else 0, bw=620, x_off=40)
    eye_icon(c, bx - 60, 231, s)
S.draw_bar = draw_bar

SKY = '#141826'
WALL_TOP = 600
def crate(c, x, y, w, h, col, label=None):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.rectangle(x + w * 0.65, y, w * 0.35, h); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.rectangle(x + 4, y + 4, w - 8, h - 8); c.stroke()
    if label: text_at(c, label, x + w * 0.45, y + h * 0.5, min(30, h * 0.4), rgb('#f4e8c8'), lw=0)
def rocket_box(c, x, y, w, h, col, stripe):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgb(*rgb(stripe)); c.rectangle(x, y + h * 0.35, w, h * 0.18); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.rectangle(x + w * 0.66, y, w * 0.34, h); c.fill()
    star_path(c, x + w * 0.3, y + h * 0.72, min(w, h) * 0.13); c.set_source_rgb(*rgb('#ffe070')); c.fill()
def high_window(c, x, t, k):
    w, y0, y1 = 220, 650, 900
    c.set_source_rgb(*rgb('#2a2a34')); rrect(c, x - 12, y0 - 12, w + 24, y1 - y0 + 24, 6); c.fill()
    c.save(); c.rectangle(x, y0, w, y1 - y0); c.clip()
    c.set_source_rgb(*rgb('#141c3a')); c.paint()
    ny.firework(c, t, x + 70, y0 + 90, 0.3 + k, 2.4, ('#ff5a8a', '#4ac0ff')[k], 70)
    ny.firework(c, t, x + 160, y0 + 140, 1.4 + k * 0.7, 2.9, ('#ffd84a', '#7ae070')[k], 60)
    c.set_source_rgb(*rgb('#0e1222')); c.move_to(x, y1); c.line_to(x, y1 - 50); c.line_to(x + 40, y1 - 50); c.line_to(x + 40, y1 - 90); c.line_to(x + 90, y1 - 90)
    c.line_to(x + 90, y1 - 40); c.line_to(x + 150, y1 - 40); c.line_to(x + 150, y1 - 110); c.line_to(x + 190, y1 - 110); c.line_to(x + 190, y1 - 60); c.line_to(x + w, y1 - 60); c.line_to(x + w, y1); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#2a2a34')); c.set_line_width(8)
    for xx in (x + 73, x + 147): c.move_to(xx, y0); c.line_to(xx, y1); c.stroke()
    c.move_to(x, (y0 + y1) / 2); c.line_to(x + w, (y0 + y1) / 2); c.stroke()
def draw_bg(c, t, th):
    c.set_source_rgb(*rgb(SKY)); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    # roof trusses above the catwalk
    c.set_source_rgb(*rgb('#1c2030')); c.rectangle(0, HEAD, W, WALL_TOP - HEAD); c.fill()
    c.set_source_rgb(*rgb('#262a3c')); c.set_line_width(12)
    for x in range(-100, W + 100, 240):
        c.move_to(x, WALL_TOP - 20); c.line_to(x + 120, HEAD + 60); c.line_to(x + 240, WALL_TOP - 20); c.stroke()
    c.move_to(0, HEAD + 60); c.line_to(W, HEAD + 60); c.stroke()
    # bunting strung under the roof (New Year's Eve show warehouse)
    for j in range(2):
        y0 = HEAD + 120 + j * 120; c.set_source_rgb(*rgb('#8a8a9a')); c.set_line_width(3)
        c.move_to(0, y0); c.curve_to(300, y0 + 60, 780, y0 + 60, W, y0); c.stroke()
        for k in range(12):
            xx = 40 + k * 90; yy = y0 + 60 * 0.75 * (1 - ((xx - 540) / 540) ** 2) * 0.9
            c.move_to(xx - 20, yy); c.line_to(xx + 20, yy); c.line_to(xx, yy + 34); c.close_path()
            c.set_source_rgba(*rgb(ny.CONF[(k + j) % 5]), 0.7); c.fill()
    # catwalk (the watchman paces along it) with railing
    c.set_source_rgb(*rgb('#4a4e60')); c.rectangle(0, WALL_TOP, W, 30); c.fill()
    c.set_source_rgb(*rgb('#5e6276')); c.rectangle(0, WALL_TOP - 6, W, 8); c.fill()
    c.set_source_rgb(*rgb('#3a3e4e')); c.set_line_width(5)
    c.move_to(0, WALL_TOP - 70); c.line_to(W, WALL_TOP - 70); c.stroke()
    for x in range(20, W, 70): c.move_to(x, WALL_TOP - 70); c.line_to(x, WALL_TOP); c.stroke()
    # lower brick wall with two high windows showing New Year's fireworks over the city
    c.set_source_rgb(*rgb('#2a1e22')); c.rectangle(0, WALL_TOP + 30, W, GROUND - WALL_TOP); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3)
    for j, yy in enumerate(range(WALL_TOP + 50, GROUND, 44)):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for x in range((j % 2) * 60, W, 120): c.move_to(x, yy); c.line_to(x, yy + 44); c.stroke()
    high_window(c, 130, t, 0); high_window(c, 730, t, 1)
    # stenciled wall text
    text_at(c, 'NO SMOKING', 540, 960, 46, rgb('#c84a3a'), lw=0)
    # shelving with boxes of rockets along the back wall
    c.set_source_rgb(*rgb('#3a3e4e'))
    for yy in (1080, 1260): c.rectangle(80, yy, W - 160, 12); c.fill()
    for xx in (90, 540, W - 100): c.rectangle(xx, 1000, 12, GROUND - 1000); c.fill()
    r_ = random.Random(4)
    for yy in (1080, 1260):
        x = 110
        while x < W - 160:
            w = r_.uniform(60, 110); h = r_.uniform(50, 80)
            rocket_box(c, x, yy - h, w, h, r_.choice(('#6a2a3a', '#2a4a6a', '#4a3a6a', '#2a5a4a')), r_.choice(('#e8c050', '#e8e0d0', '#e86a8a')))
            x += w + r_.uniform(8, 30)
    # concrete floor
    TER.fill(c, th, '#5a5c66', '#30323c', '#6c6e78')
    c.set_source_rgba(0, 0, 0, 0.14); c.set_line_width(3)
    for x in range(-60, W + 60, 180): c.move_to(x, GROUND + 30); c.line_to(x - 60, H); c.stroke()
    c.set_source_rgba(*rgb('#e8c040'), 0.5); c.rectangle(0, GROUND + 150, W, 14); c.fill()   # yellow floor line
    ny.confetti_air(c, t, 14, GROUND + 40, H, 0.35)

def draw_walls(c):
    # left: tall stack of firework crates; right: big sliding warehouse door
    x1 = XMIN - R
    r_ = random.Random(2); y = GROUND
    for k, (w, h, col, lab) in enumerate(((150, 170, '#7a5a3a', None), (140, 150, '#6a4a2e', None), (150, 160, '#7a5a3a', None), (130, 130, '#6a4a2e', None))):
        crate(c, x1 - 150 + (150 - w) / 2, y - h, w, h, col, lab); y -= h
    xr = XMAX + R
    c.set_source_rgb(*rgb('#3e4a5a')); c.rectangle(xr, WALL_TOP + 30, W - xr, GROUND - WALL_TOP); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(5)
    for yy in range(WALL_TOP + 70, GROUND, 60): c.move_to(xr, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgb(*rgb('#2a3240')); c.rectangle(xr, WALL_TOP + 30, 16, GROUND - WALL_TOP); c.fill()
    c.set_source_rgb(*rgb('#c8a040')); c.set_line_width(10); c.move_to(xr + 10, GROUND - 40)
    for k in range(6): c.line_to(xr + 10 + (k + 1) * (W - xr) / 6, GROUND - 40 - (20 if k % 2 == 0 else 0))
    c.stroke()
    # pallet stacked with rocket boxes (shadow 1)
    x0, y0, x1_, y1 = LEDGES[0]
    c.set_source_rgb(*rgb('#8a6a40')); c.rectangle(x0 - 10, y1 - 10, x1_ - x0 + 20, 20); c.fill()
    c.set_source_rgb(*rgb('#6a5030'))
    for xx in (x0, (x0 + x1_) / 2 - 15, x1_ - 30): c.rectangle(xx, y1 + 10, 30, GROUND - y1 - 10); c.fill()
    c.set_source_rgb(*rgb('#8a6a40')); c.rectangle(x0 - 10, GROUND - 16, x1_ - x0 + 20, 16); c.fill()
    rocket_box(c, x0, y0 + 60, 120, 90, '#7a2a3a', '#e8c050'); rocket_box(c, x0 + 124, y0 + 40, 116, 110, '#2a4a7a', '#e8e0d0')
    rocket_box(c, x0 + 20, y0 + 4, 92, 56, '#4a3a7a', '#e86a8a'); rocket_box(c, x0 + 130, y0 - 2, 96, 42, '#2a6a4a', '#e8c050')
    for k in range(5):   # rocket sticks poking out
        xx = x0 + 150 + k * 16; c.set_source_rgb(*rgb('#c8a870')); c.set_line_width(4); c.move_to(xx, y0 - 2); c.line_to(xx + 4, y0 - 60); c.stroke()
        c.set_source_rgb(*rgb(ny.CONF[k % 5])); c.move_to(xx - 7, y0 - 60); c.line_to(xx + 15, y0 - 60); c.line_to(xx + 4, y0 - 84); c.close_path(); c.fill()
    # hanging NYE show sign (shadow 2)
    x0, y0, x1_, y1 = LEDGES[1]; cx = (x0 + x1_) / 2
    c.set_source_rgb(*rgb('#8a8a9a')); c.set_line_width(4); c.move_to(x0 + 20, WALL_TOP + 30); c.line_to(x0 + 20, y0); c.stroke(); c.move_to(x1_ - 20, WALL_TOP + 30); c.line_to(x1_ - 20, y0); c.stroke()
    c.set_source_rgb(*rgb('#1e1c30')); rrect(c, x0, y0, x1_ - x0, y1 - y0, 14); c.fill()
    c.set_source_rgb(*rgb('#e8c050')); c.set_line_width(6); rrect(c, x0 + 6, y0 + 6, x1_ - x0 - 12, y1 - y0 - 12, 10); c.stroke()
    for k in range(10):
        c.set_source_rgb(*rgb(ny.CONF[k % 5])); c.arc(x0 + 14 + k * (x1_ - x0 - 28) / 9, y0 + 2, 6, 0, 2 * math.pi); c.fill()
    text_at(c, 'SHOW 2027', cx, (y0 + y1) / 2 + 4, 40, rgb('#ffe070'), lw=0)

time_k = [0.0]
def draw_ufo(c, t, f, alarm):   # the night watchman pacing along the catwalk, holding out a flashlight
    time_k[0] = t
    ux = UXS[f]; a = ANG[f]; step = math.sin(t * 7) * 6
    c.save(); c.translate(ux, 0)
    c.set_source_rgb(*rgb('#1a1418')); c.set_line_width(16)   # boots
    c.move_to(-14, WALL_TOP - 40); c.line_to(-14 + step, WALL_TOP - 2); c.stroke(); c.move_to(14, WALL_TOP - 40); c.line_to(14 - step, WALL_TOP - 2); c.stroke()
    c.set_source_rgb(*rgb('#2a3450')); c.set_line_width(20)   # navy trousers
    c.move_to(-14, WALL_TOP - 96); c.line_to(-14 + step * 0.6, WALL_TOP - 40); c.stroke(); c.move_to(14, WALL_TOP - 96); c.line_to(14 - step * 0.6, WALL_TOP - 40); c.stroke()
    c.set_source_rgb(*rgb('#3a4a6a')); rrect(c, -40, WALL_TOP - 190, 80, 104, 16); c.fill()   # uniform jacket (round belly)
    c.save(); c.translate(0, WALL_TOP - 120); c.scale(44, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#1a1418')); c.rectangle(-42, WALL_TOP - 104, 84, 10); c.fill()   # belt
    c.set_source_rgb(*rgb('#e8c050')); star_path(c, -18, WALL_TOP - 162, 9); c.fill()   # badge
    c.set_source_rgb(*rgb('#e8b890')); c.arc(0, WALL_TOP - 214, 30, 0, 2 * math.pi); c.fill()   # head
    c.set_source_rgb(*rgb('#5a4a40')); c.move_to(-22, WALL_TOP - 200); c.curve_to(-10, WALL_TOP - 190, 10, WALL_TOP - 190, 22, WALL_TOP - 200)
    c.curve_to(10, WALL_TOP - 206, -10, WALL_TOP - 206, -22, WALL_TOP - 200); c.fill()   # bushy moustache
    c.set_source_rgb(*rgb('#1a1418')); c.arc(-10, WALL_TOP - 220, 4, 0, 2 * math.pi); c.fill(); c.arc(10, WALL_TOP - 220, 4, 0, 2 * math.pi); c.fill()
    c.set_line_width(4); c.move_to(-18, WALL_TOP - 232); c.line_to(-4, WALL_TOP - 228); c.stroke(); c.move_to(18, WALL_TOP - 232); c.line_to(4, WALL_TOP - 228); c.stroke()
    c.set_source_rgb(*rgb('#2a3450')); c.move_to(-34, WALL_TOP - 236); c.curve_to(-30, WALL_TOP - 272, 30, WALL_TOP - 272, 34, WALL_TOP - 236); c.close_path(); c.fill()   # peaked cap
    c.set_source_rgb(*rgb('#1a1418')); c.move_to(-36, WALL_TOP - 236); c.line_to(44, WALL_TOP - 236); c.line_to(30, WALL_TOP - 226); c.line_to(-30, WALL_TOP - 230); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e8c050')); c.arc(0, WALL_TOP - 250, 6, 0, 2 * math.pi); c.fill()
    # little party hat someone stuck on his cap
    c.save(); c.translate(20, WALL_TOP - 262); c.rotate(0.35); c.move_to(-12, 0); c.line_to(0, -40); c.line_to(12, 0); c.close_path(); c.set_source_rgb(*rgb('#ff5a8a')); c.fill(); c.restore()
    c.set_source_rgb(*rgb('#3a4a6a')); c.set_line_width(14); c.move_to(30, WALL_TOP - 176); c.line_to(0, UFO_Y + 6); c.stroke()   # arm to the flashlight
    c.set_source_rgb(*rgb('#e8b890')); c.arc(0, UFO_Y + 6, 9, 0, 2 * math.pi); c.fill()
    c.restore()
    c.save(); c.translate(ux, UFO_Y + 40); c.rotate(-a)   # flashlight
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, -10, -44, 20, 40, 5); c.fill()
    c.set_source_rgb(*rgb('#4a4a54')); c.move_to(-12, -6); c.line_to(12, -6); c.line_to(18, 12); c.line_to(-18, 12); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#fff4c8' if not alarm else '#ff8080')); c.save(); c.translate(0, 12); c.scale(17, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
def hull(pts):
    pts = sorted(set(pts))
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def draw_beam(c, t, f, alarm):
    ux = UXS[f]; a = ANG[f]; L = (ux, UFO_Y + 40); Lg = 1500
    if alarm and not END.carried(t):
        bx, by = bubble_xy(min(t, END.T_GRAB)); a = math.atan2(bx - L[0], by - L[1])
    col = (1, 0.5, 0.45) if alarm else (0.95, 0.97, 1.0)
    c.push_group()
    c.move_to(*L)
    c.line_to(L[0] + math.sin(a - HALF) * Lg, L[1] + math.cos(a - HALF) * Lg)
    c.line_to(L[0] + math.sin(a + HALF) * Lg, L[1] + math.cos(a + HALF) * Lg); c.close_path()
    c.set_source_rgba(*col, 0.26); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR)
    for (x0, y0, x1, y1) in LEDGES:
        pts = []
        for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            pts.append((px, py)); dx, dy = px - L[0], py - L[1]; pts.append((L[0] + dx * 8, L[1] + dy * 8))
        hp = hull(pts); c.move_to(*hp[0])
        for p in hp[1:]: c.line_to(*p)
        c.close_path(); c.fill()
    c.rectangle(0, GROUND + 30, W, H); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint()

def draw_net(c, x, y):   # a rope net on a cable from the drone
    c.set_source_rgb(*rgb('#c8b890')); c.set_line_width(4); c.move_to(x, y - R - 30); c.line_to(UXS[min(int(T_SPOT * FPS), len(UXS) - 1)] if T_SPOT else x, UFO_Y + 20); c.stroke()
    c.set_source_rgba(0.85, 0.78, 0.6, 0.85); c.set_line_width(4)
    for k in range(-3, 4):
        c.move_to(x, y - R - 30); c.curve_to(x + k * 30, y - R, x + k * 34, y + R * 0.7, x + k * 16, y + R + 14); c.stroke()
    for j in range(4):
        yy = y - R * 0.6 + j * 0.45 * R; ww = R + 10 - (j == 3) * 20
        c.save(); c.translate(x, yy); c.scale(ww, 12); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.stroke()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1)
    alarm = T_SPOT is not None and t >= T_SPOT
    shake = (rng.uniform(-6, 6), rng.uniform(-6, 6)) if (alarm and t < T_SPOT + 0.3) else (0, 0)
    c.save(); c.translate(*shake)
    draw_bg(c, t, SH[fi])
    if t < END.T_OUTRO or not alarm: draw_beam(c, t, fi, alarm)
    bubble = False
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB); bubble = alarm
    elif alarm:
        gx, gy = bubble_xy(t); bubble = True
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, TER.y(gx) - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, TER.y(gx) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    s = SEEN[fi]
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if s or alarm or DET[fi] > 60 else 'worried')
    draw_walls(c)   # toy stand drawn behind Gloop so he stays visible in its shadow
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=alarm and t > T_SPOT + 0.8)
    if bubble: draw_net(c, gx, gy)
    draw_ufo(c, t, fi, alarm)
    for st in seen_starts:
        if st <= t < st + 0.6:
            k = (t - st) / 0.6
            text_at(c, '!', gx, gy - 120 - 30 * k, 100 * (1 + 0.4 * max(0, 1 - k * 4)), rgb('#ff4d4d'))
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)
    ny.header_confetti(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(S.PEAK), 'final', round(DET[e]), 'dur', S.DUR); sys.exit()
    run(S, render)
