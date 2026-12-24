"""2026-12-24 v2 — STEALTH – DETECTED %: the NUTCRACKER (Christmas Eve special; reskin of 2026-12-21 v3 candy lady). A grand
parlour on Christmas Eve night: tall arched snowy windows, a big decorated tree, a grandfather clock and velvet curtains. A giant
wooden nutcracker soldier marches along the garlanded mantel balcony sweeping a brass lantern beam across the parquet floor.
A gift table piled with presents and a hanging evergreen NOEL wreath sign cast real shadows (point light: Gloop is hidden when
the line light->Gloop crosses one). Gloop (elf skin) is a passive rigid ball (Ball). Beam moves are seeded-random; sometimes it
'searches' toward where Gloop is (with lag). In the beam & not shadowed: DETECTED +40%/s, else -12%/s. 100% = netted (fail)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('elf')

SAY = 'the nutcracker'
SEED = int(os.environ.get('SEED', 8))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP STAY'; S.HOOK2 = 'UNSEEN BY THE NUTCRACKER?'; S.HOOK2_SIZE = 64; S.FAIL_WORD = 'SPOTTED!'; S.FAIL_SIZE = 150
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

SKY = '#14241e'
WALL_TOP = 600
def gift(c, x, y, w, h, col, rib):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18); c.rectangle(x + w * 0.62, y, w * 0.38, h); c.fill()
    c.set_source_rgb(*rgb(rib)); c.rectangle(x + w / 2 - 5, y, 10, h); c.fill(); c.rectangle(x, y + h * 0.4 - 4, w, 8); c.fill()
    for sd in (-1, 1):
        c.save(); c.translate(x + w / 2 + sd * 11, y - 6); c.rotate(sd * 0.4); c.scale(13, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
def tall_window(c, x, t):
    w, y0, y1 = 200, 650, 1300
    c.set_source_rgb(*rgb('#3a2a1e')); rrect(c, x - 14, y0 - 14, w + 28, y1 - y0 + 28, 18); c.fill()
    c.save(); c.new_path(); c.move_to(x, y1); c.line_to(x, y0 + w / 2); c.arc(x + w / 2, y0 + w / 2, w / 2, math.pi, 0); c.line_to(x + w, y1); c.close_path(); c.clip()
    c.set_source_rgb(*rgb('#1a2440')); c.paint()
    c.set_source_rgb(*rgb('#2a3656')); c.move_to(x, y1 - 160); c.curve_to(x + 60, y1 - 230, x + 140, y1 - 190, x + w, y1 - 250); c.line_to(x + w, y1); c.line_to(x, y1); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#dfe6ee')); c.rectangle(x, y1 - 90, w, 90); c.fill()
    c.set_source_rgba(1, 1, 1, 0.85)
    for k in range(22): sx = x + (k * 53) % w; sy = y0 + ((k * 89 + t * 45 * (1 + k % 3)) % (y1 - y0)); c.arc(sx, sy, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#3a2a1e')); c.set_line_width(9)
    c.move_to(x + w / 2, y0); c.line_to(x + w / 2, y1); c.stroke()
    for yy in range(y0 + 200, y1, 150): c.move_to(x, yy); c.line_to(x + w, yy); c.stroke()
    # snow on sill
    c.set_source_rgb(*rgb('#e8eef4')); rrect(c, x - 20, y1 + 6, w + 40, 18, 9); c.fill()
def big_tree(c, t, cx, base, h):
    c.set_source_rgb(*rgb('#4a2e1e')); c.rectangle(cx - 22, base - 50, 44, 50); c.fill()
    c.set_source_rgb(*rgb('#8a2a2a')); c.move_to(cx - 60, base); c.line_to(cx + 60, base); c.line_to(cx + 44, base - 46); c.line_to(cx - 44, base - 46); c.close_path(); c.fill()
    for k in range(4):
        yb = base - 50 - k * h * 0.22; ww = (1 - k * 0.2) * h * 0.42
        c.set_source_rgb(*rgb(('#183e2a', '#1c4630', '#183e2a', '#1c4630')[k]))
        c.move_to(cx - ww, yb); c.line_to(cx + ww, yb); c.line_to(cx, yb - h * 0.36); c.close_path(); c.fill()
    r_ = random.Random(5)
    for k in range(34):
        yy = base - 70 - r_.uniform(0, h * 0.85); spread = (yy - (base - 50 - h)) / h * h * 0.4
        xx = cx + r_.uniform(-1, 1) * max(10, spread * 0.85)
        on = (t * 1.5 + k * 0.37) % 1 < 0.75
        col = ('#e85a5a', '#f0c050', '#6ab0e0', '#e8e0d0')[k % 4]
        c.set_source_rgba(*rgb(col), 0.75 if on else 0.35); c.arc(xx, yy, 6 if k % 3 else 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#f0c84a')); star_path(c, cx, base - 50 - h * 0.98, 26); c.fill()
def draw_bg(c, t, th):
    c.set_source_rgb(*rgb(SKY)); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    # upper wall above the mantel balcony: deep green damask stripes + crown moulding
    c.set_source_rgb(*rgb('#183028'))
    for x in range(0, W, 60): c.rectangle(x, HEAD, 26, WALL_TOP - HEAD); c.fill()
    c.set_source_rgb(*rgb('#3a2a1e')); c.rectangle(0, HEAD, W, 22); c.fill()
    # gilt portrait frames
    for fx in (110, 780):
        c.set_source_rgb(*rgb('#8a7040')); rrect(c, fx, HEAD + 70, 190, 150, 6); c.fill()
        c.set_source_rgb(*rgb('#22302a')); c.rectangle(fx + 14, HEAD + 84, 162, 122); c.fill()
        c.set_source_rgb(*rgb('#3a4a3e')); c.arc(fx + 95, HEAD + 160, 40, math.pi, 0); c.fill()
    # mantel balcony (the nutcracker marches along it) with garland + stockings
    c.set_source_rgb(*rgb('#5a3a26')); c.rectangle(0, WALL_TOP, W, 34); c.fill()
    c.set_source_rgb(*rgb('#6e4a30')); c.rectangle(0, WALL_TOP - 8, W, 12); c.fill()
    c.set_source_rgb(*rgb('#24503a'))
    for k in range(10):
        x0 = k * 115 - 20
        c.set_line_width(16); c.move_to(x0, WALL_TOP + 30); c.curve_to(x0 + 40, WALL_TOP + 70, x0 + 80, WALL_TOP + 70, x0 + 115, WALL_TOP + 30); c.stroke()
    for k in range(10):
        c.set_source_rgb(*rgb(('#d84a4a', '#f0c050')[k % 2])); c.arc(k * 115 + 37, WALL_TOP + 58, 8, 0, 2 * math.pi); c.fill()
    for k, sx in enumerate((300, 470, 640)):
        c.set_source_rgb(*rgb(('#c83a3a', '#2e8a4a', '#c83a3a')[k])); c.move_to(sx, WALL_TOP + 34); c.line_to(sx + 40, WALL_TOP + 34); c.line_to(sx + 40, WALL_TOP + 110)
        c.curve_to(sx + 40, WALL_TOP + 130, sx + 10, WALL_TOP + 136, sx - 14, WALL_TOP + 126); c.curve_to(sx - 30, WALL_TOP + 118, sx - 10, WALL_TOP + 100, sx, WALL_TOP + 96); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#f4f0ea')); c.rectangle(sx - 4, WALL_TOP + 34, 48, 18); c.fill()
    # lower wall: wainscot panels, two tall arched windows and the big tree between them
    c.set_source_rgb(*rgb('#1c2a24')); c.rectangle(0, WALL_TOP + 34, W, GROUND - WALL_TOP); c.fill()
    c.set_source_rgb(*rgb('#2a2018')); c.rectangle(0, GROUND - 160, W, 200); c.fill()
    c.set_source_rgb(*rgb('#3a2c20')); c.set_line_width(4)
    for x in range(20, W, 180): c.rectangle(x, GROUND - 140, 150, 110); c.stroke()
    tall_window(c, 90, t); tall_window(c, 790, t)
    big_tree(c, t, 545, GROUND - 40, 520)
    # warm wall sconces (quiet light)
    for sx in (380, 710):
        c.set_source_rgb(*rgb('#8a7040')); c.rectangle(sx - 4, 840, 8, 40); c.fill()
        c.set_source_rgb(*rgb('#e8d8a8')); c.move_to(sx - 6, 840); c.line_to(sx + 6, 840); c.line_to(sx, 812); c.close_path(); c.fill()
    # herringbone parquet
    TER.fill(c, th, '#6a4630', '#3a2618', '#7e563a')
    c.set_source_rgba(0, 0, 0, 0.14); c.set_line_width(2)
    for j, yy in enumerate(range(GROUND + 40, H, 70)):
        for x in range(-40, W + 40, 60):
            o = 30 if j % 2 else 0
            c.move_to(x + o, yy); c.line_to(x + o + 30, yy + 35); c.line_to(x + o + 60, yy); c.stroke()
    # a long red runner rug
    c.set_source_rgba(*rgb('#7a2028'), 0.85); c.rectangle(0, GROUND + 120, W, 140); c.fill()
    c.set_source_rgb(*rgb('#c8a050')); c.set_line_width(4); c.move_to(0, GROUND + 132); c.line_to(W, GROUND + 132); c.stroke(); c.move_to(0, GROUND + 248); c.line_to(W, GROUND + 248); c.stroke()

def draw_walls(c):
    # left: tall grandfather clock; right: heavy velvet curtain against a marble column
    x1 = XMIN - R
    c.set_source_rgb(*rgb('#4a2c1c')); rrect(c, x1 - 150, 820, 150, GROUND - 820 + 10, 10); c.fill()
    c.set_source_rgb(*rgb('#5e3a24')); c.arc(x1 - 75, 820, 75, math.pi, 0); c.fill()
    c.set_source_rgb(*rgb('#e8dcc0')); c.arc(x1 - 75, 900, 54, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a2018')); c.set_line_width(5)
    for k in range(12): a = k / 12 * 2 * math.pi; c.move_to(x1 - 75 + math.cos(a) * 44, 900 + math.sin(a) * 44); c.line_to(x1 - 75 + math.cos(a) * 50, 900 + math.sin(a) * 50); c.stroke()
    c.move_to(x1 - 75, 900); c.line_to(x1 - 75, 866); c.stroke(); c.move_to(x1 - 75, 900); c.line_to(x1 - 52, 912); c.stroke()
    c.set_source_rgb(*rgb('#3a2214')); rrect(c, x1 - 118, 990, 86, 380, 30); c.fill()
    sw = math.sin(time_k[0] * 3) * 20
    c.set_source_rgb(*rgb('#c8a050')); c.set_line_width(4); c.move_to(x1 - 75, 1000); c.line_to(x1 - 75 + sw, 1300); c.stroke(); c.arc(x1 - 75 + sw, 1310, 22, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#24503a')); c.set_line_width(14); c.move_to(x1 - 150, 830); c.curve_to(x1 - 100, 860, x1 - 50, 860, x1, 830); c.stroke()
    c.set_source_rgb(*rgb('#d84a4a')); c.arc(x1 - 75, 852, 10, 0, 2 * math.pi); c.fill()
    xr = XMAX + R
    c.set_source_rgb(*rgb('#cfc6b8')); c.rectangle(xr + 40, WALL_TOP + 34, W - xr, H); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12)
    for x in range(int(xr) + 52, W, 22): c.rectangle(x, WALL_TOP + 34, 8, H); c.fill()
    c.set_source_rgb(*rgb('#6a1e2a')); c.move_to(xr, WALL_TOP + 34); c.line_to(xr + 80, WALL_TOP + 34); c.curve_to(xr + 60, 1100, xr + 90, 1400, xr + 70, GROUND + 20); c.line_to(xr, GROUND + 20); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(6)
    for k in (18, 44): c.move_to(xr + k, WALL_TOP + 40); c.curve_to(xr + k - 8, 1100, xr + k + 8, 1400, xr + k, GROUND + 10); c.stroke()
    c.set_source_rgb(*rgb('#c8a050')); c.set_line_width(8); c.move_to(xr - 4, 1080); c.curve_to(xr + 30, 1100, xr + 60, 1090, xr + 82, 1070); c.stroke()
    # gift table piled with presents (shadow 1)
    x0, y0, x1_, y1 = LEDGES[0]
    c.set_source_rgb(*rgb('#4a2e1e')); c.set_line_width(14)
    for xx in (x0 + 16, x1_ - 16): c.move_to(xx, y1); c.line_to(xx, GROUND - 4); c.stroke()
    c.set_source_rgb(*rgb('#8a5a3a')); c.rectangle(x0 - 12, y1 - 20, x1_ - x0 + 24, 22); c.fill()
    c.set_source_rgb(*rgb('#f0ece4')); c.move_to(x0 - 12, y1 - 20); c.line_to(x1_ + 12, y1 - 20); c.line_to(x1_ + 12, y1 + 20)
    for k in range(8): c.line_to(x1_ + 12 - (k + 0.5) * (x1_ - x0 + 24) / 8, y1 + (10 if k % 2 else 26))
    c.line_to(x0 - 12, y1 + 20); c.close_path(); c.fill()   # lace tablecloth
    gift(c, x0 + 4, y0 + 60, 110, 90, '#b83040', '#f0c050'); gift(c, x0 + 120, y0 + 40, 116, 110, '#2e7a4a', '#f0ece4')
    gift(c, x0 + 30, y0 + 4, 80, 56, '#3a6ab0', '#e85a5a'); gift(c, x0 + 128, y0 - 2, 86, 42, '#c8a040', '#b83040')
    # hanging evergreen wreath sign (shadow 2)
    x0, y0, x1_, y1 = LEDGES[1]; cx = (x0 + x1_) / 2
    c.set_source_rgb(*rgb('#c8a050')); c.set_line_width(4); c.move_to(x0 + 20, WALL_TOP + 34); c.line_to(x0 + 20, y0); c.stroke(); c.move_to(x1_ - 20, WALL_TOP + 34); c.line_to(x1_ - 20, y0); c.stroke()
    c.set_source_rgb(*rgb('#1e4a30')); rrect(c, x0, y0, x1_ - x0, y1 - y0, 20); c.fill()
    c.set_source_rgb(*rgb('#2e6a44'))
    for k in range(16):
        a = k / 16 * 2 * math.pi; c.arc(cx + math.cos(a) * (x1_ - x0) * 0.48, (y0 + y1) / 2 + math.sin(a) * (y1 - y0) * 0.48, 16, 0, 2 * math.pi); c.fill()
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2; c.set_source_rgb(*rgb('#d83a3a')); c.arc(cx + math.cos(a) * (x1_ - x0) * 0.47, (y0 + y1) / 2 + math.sin(a) * (y1 - y0) * 0.45, 7, 0, 2 * math.pi); c.fill()
    text_at(c, 'NOEL', cx, (y0 + y1) / 2 + 4, 50, rgb('#f0d070'), lw=0)

time_k = [0.0]
def draw_ufo(c, t, f, alarm):   # the giant nutcracker marching along the mantel balcony, holding out a lantern
    time_k[0] = t
    ux = UXS[f]; a = ANG[f]; step = math.sin(t * 7) * 6
    c.save(); c.translate(ux, 0)
    c.set_source_rgb(*rgb('#1a1418')); c.set_line_width(16)   # black boots
    c.move_to(-14, WALL_TOP - 40); c.line_to(-14 + step, WALL_TOP - 2); c.stroke(); c.move_to(14, WALL_TOP - 40); c.line_to(14 - step, WALL_TOP - 2); c.stroke()
    c.set_source_rgb(*rgb('#f0ece4')); c.set_line_width(18)   # white trousers
    c.move_to(-14, WALL_TOP - 90); c.line_to(-14 + step * 0.6, WALL_TOP - 40); c.stroke(); c.move_to(14, WALL_TOP - 90); c.line_to(14 - step * 0.6, WALL_TOP - 40); c.stroke()
    c.set_source_rgb(*rgb('#b82a30')); rrect(c, -36, WALL_TOP - 180, 72, 96, 8); c.fill()   # red coat
    c.set_source_rgb(*rgb('#1a1418')); c.rectangle(-36, WALL_TOP - 104, 72, 12); c.fill()   # belt
    c.set_source_rgb(*rgb('#e8c050')); c.rectangle(-8, WALL_TOP - 106, 16, 16); c.fill()
    for yy in (-166, -146, -126): c.arc(0, WALL_TOP + yy, 4, 0, 2 * math.pi); c.fill()
    for sd in (-1, 1): c.rectangle(sd * 36 - (10 if sd > 0 else 0) + (0 if sd > 0 else 0), WALL_TOP - 182, 10 * sd if False else 10, 8); c.fill()   # gold epaulettes
    c.set_source_rgb(*rgb('#e8c8a0')); c.rectangle(-26, WALL_TOP - 238, 52, 58); c.fill()   # square wooden head
    c.set_source_rgb(*rgb('#f4f0ea')); c.move_to(-28, WALL_TOP - 206); c.line_to(28, WALL_TOP - 206); c.line_to(22, WALL_TOP - 170); c.line_to(0, WALL_TOP - 162); c.line_to(-22, WALL_TOP - 170); c.close_path(); c.fill()   # beard
    jaw = 4 + 4 * max(0, math.sin(t * 9))
    c.set_source_rgb(*rgb('#d8b890')); c.rectangle(-16, WALL_TOP - 200 + jaw, 32, 18); c.fill()   # big square jaw
    c.set_source_rgb(*rgb('#1a1418')); c.rectangle(-16, WALL_TOP - 202, 32, jaw); c.fill()
    c.set_source_rgb(*rgb('#f4f0ea')); c.move_to(-20, WALL_TOP - 210); c.curve_to(-8, WALL_TOP - 202, 8, WALL_TOP - 202, 20, WALL_TOP - 210); c.set_line_width(7); c.stroke()   # moustache
    c.set_source_rgb(*rgb('#1a1418')); c.arc(-11, WALL_TOP - 222, 4, 0, 2 * math.pi); c.fill(); c.arc(11, WALL_TOP - 222, 4, 0, 2 * math.pi); c.fill()
    c.set_line_width(3); c.move_to(-18, WALL_TOP - 232); c.line_to(-5, WALL_TOP - 228); c.stroke(); c.move_to(18, WALL_TOP - 232); c.line_to(5, WALL_TOP - 228); c.stroke()
    c.set_source_rgb(*rgb('#d86a6a')); c.arc(-18, WALL_TOP - 212, 5, 0, 2 * math.pi); c.fill(); c.arc(18, WALL_TOP - 212, 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a1418')); rrect(c, -30, WALL_TOP - 318, 60, 84, 8); c.fill()   # tall black hat
    c.set_source_rgb(*rgb('#e8c050')); c.rectangle(-30, WALL_TOP - 248, 60, 8); c.fill(); c.arc(0, WALL_TOP - 280, 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2e8a4a')); c.save(); c.translate(18, WALL_TOP - 330); c.rotate(0.3); c.scale(8, 20); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # plume
    c.set_source_rgb(*rgb('#b82a30')); c.set_line_width(14); c.move_to(30, WALL_TOP - 170); c.line_to(0, UFO_Y + 6); c.stroke()   # arm to the lantern
    c.set_source_rgb(*rgb('#f4f0ea')); c.arc(0, UFO_Y + 6, 9, 0, 2 * math.pi); c.fill()
    c.restore()
    c.save(); c.translate(ux, UFO_Y + 40); c.rotate(-a)   # brass lantern
    c.set_source_rgb(*rgb('#8a6a30')); rrect(c, -14, -40, 28, 44, 5); c.fill()
    c.set_source_rgb(*rgb('#fff0b0' if not alarm else '#ff8080')); rrect(c, -9, -32, 18, 30, 3); c.fill()
    c.set_source_rgb(*rgb('#6a5020')); rrect(c, -18, 0, 36, 14, 4); c.fill()
    c.set_source_rgb(*rgb('#fff4c8' if not alarm else '#ff8080')); c.save(); c.translate(0, 14); c.scale(16, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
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
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'peak', round(S.PEAK), 'final', round(DET[e]), 'dur', S.DUR); sys.exit()
    run(S, render)
