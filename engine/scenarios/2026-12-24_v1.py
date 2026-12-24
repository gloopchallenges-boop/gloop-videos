"""2026-12-24 v1 — ITEMS LEFT – PRESENTS LEFT: the GIANT WALRUS (Christmas Eve special, STYLE-TEST video: sunny snowy
harbor village with pastel gabled houses, a big decorated Christmas tree on the quay, bunting + snowy hills; rule+question
card, streak badge, subscribe outro; based on 2026-12-22 v2 tuna/macarons). Gloop (Santa-hat skin) is a passive rigid ball
bouncing on a row of 10 floating giant wrapped presents between two stacks of painted crates. Every landing pushes the one
under him lower (3 landings = it sinks); a giant walrus leaps out of the harbor at seeded-random presents (some aimed near
him) and knocks it away as it lands — a walrus that touches Gloop mid-leap bounces off him (real momentum transfer) and
misses. If his bounce comes down over a gap wider than him he drops into the sea (= fail). Timer ends on the presents = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('santa')

SAY = 'the giant walrus'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT WALRUS?'; S.HOOK2_SIZE = 90; S.FAIL_WORD = 'SPLASH!'
S.CARD = ['Every landing *SINKS* a present', 'Will *1* be left?']; S.STREAK = int(os.environ.get('STREAK', 1)); S.CTA = True; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
TOP = 1440; POND = TOP + 26; R = 58; BERG_L, BERG_R = 110, 970; XMIN, XMAX = BERG_L + R, BERG_R - R
NB = 10; BW = (BERG_R - BERG_L) / NB; HP = int(os.environ.get('HP', 3))

class PadRow:
    soft = False
    def __init__(self): self.alive = [True] * NB; self.hp = [HP] * NB
    def idx(self, x): return int(clamp((x - BERG_L) // BW, 0, NB - 1))
    def y(self, x):
        if x < BERG_L + 4 or x > BERG_R - 4: return TOP
        i = self.idx(x)
        if self.alive[i]: return TOP
        a = i
        while a > 0 and not self.alive[a - 1]: a -= 1
        b = i
        while b < NB - 1 and not self.alive[b + 1]: b += 1
        gap = (b - a + 1) * BW
        return TOP + 12 if gap < 2 * R * 0.95 else TOP + 600   # a one-pad gap is narrower than Gloop
    def slope(self, x, d=30): return 0.0
    def dig(self, *a): pass
PADS = PadRow()
SINK = Terrain(POND + R * 0.35, seed=SEED, bumps=0, amp=0, soft=False)   # in the pond: floats half under

QF = 0.75   # leap flight time
RAMS = []; t = 0.35
while t < S.T_END + 1:
    RAMS.append({'t': t, 'aim': rng.random() < float(os.environ.get('AIM', 0.3)), 'i': rng.randrange(NB), 'dir': rng.choice((-1, 1))})
    t += rng.uniform(*map(float, os.environ.get('GAP', '1.5,2.6').split(',')))
def bx_(i): return BERG_L + (i + 0.5) * BW
def pike_pos(r, t):
    """Leaps out of the water 230 px to the side of the target pad, arcs up and chomps down on it."""
    k = (t - (r['t'] - QF)) / QF; tx, ty = bx_(r['i']), TOP + 14; sx = tx - r['dir'] * 230
    return lerp(sx, tx, k), lerp(POND + 70, ty, k) - 330 * 4 * k * (1 - k)
def pike_vel(r, t):
    a = pike_pos(r, t - 0.01); b = pike_pos(r, t + 0.01); return (b[0] - a[0]) / 0.02, (b[1] - a[1]) / 0.02
PR = 40   # body half-thickness; capsule along its axis (u = -70..70)
DEFL = []
N0 = int(40 * FPS); GX, GYS, LEFT, ALIVE, HPS = [], [], [], [], []
ball = Ball(rng.uniform(350, 730), PADS, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 280))
T_FAIL = None; BREAKS = []; DUNKS = []; nl = 0
for f in range(N0):
    t = f / FPS
    live = T_FAIL is None and S.T_START <= t < S.T_END
    for r in RAMS:
        if abs(t - (r['t'] - QF)) < 0.5 / FPS and r['aim']: r['i'] = PADS.idx(ball.x + rng.uniform(-BW, BW))
        if abs(t - r['t']) < 0.5 / FPS and not r.get('defl'):
            i = r['i']
            if PADS.alive[i] and live: PADS.alive[i] = False; BREAKS.append((t, i, 'pike')); r['did'] = True
    px, py = ball.x, ball.y
    ball.step(t)
    for r in RAMS:   # swept: a leaping pike that touches Gloop bounces off him (real momentum transfer)
        if r.get('defl') or not (r['t'] - QF <= t < r['t'] + 1 / FPS): continue
        for k in range(1, 9):
            ts = t - 1 / FPS + k / (8 * FPS)
            if ts < r['t'] - QF or ts > r['t']: continue
            cx, cy = pike_pos(r, ts); bx, by = lerp(px, ball.x, k / 8), lerp(py, ball.y, k / 8)
            vqx, vqy = pike_vel(r, ts); a_ = math.atan2(vqy, vqx); ca, sa = math.cos(a_), math.sin(a_)
            best = None   # the whole visible body (capsule along the fish axis), not just its centre
            for (u, pr) in ((-150, 30), (-120, 20), (-96, 24), (-60, 32), (-30, 38), (0, 40), (30, 40), (60, 36), (90, 30), (118, 22), (138, 10)):   # flukes, body, head, tusk
                qx, qy = cx + ca * u, cy + sa * u
                if qy > POND + 10: continue   # that part is still under water
                d = math.hypot(bx - qx, by - qy)
                if best is None or d - pr < best[0] - best[3]: best = (d, qx, qy, pr)
            if best is None: continue
            d, qx, qy, pr = best
            if d < R + pr:
                nx, ny = (bx - qx) / (d or 1), (by - qy) / (d or 1)
                rel = (vqx - ball.vx) * nx + (vqy - ball.vy) * ny
                if rel > 0: j = min(0.6 * rel, 520); ball.vx += j * nx; ball.vy += j * ny; ball._pushed = True
                r['defl'] = ts; r['dpos'] = (qx, qy); r['dvel'] = (-nx * 300, 500); DEFL.append((ts, qx, qy)); break
    while nl < len(ball.landings):
        tl, xl, imp = ball.landings[nl]; nl += 1
        if T_FAIL is None and S.T_START <= tl < S.T_END and BERG_L < xl < BERG_R:
            i = PADS.idx(xl)
            if PADS.alive[i]:
                PADS.hp[i] -= 1; DUNKS.append((tl, i, PADS.hp[i]))
                if PADS.hp[i] <= 0: PADS.alive[i] = False; BREAKS.append((tl, i, 'sink'))
    if T_FAIL is None and ball.y > TOP + 10 and live: T_FAIL = t
    if T_FAIL is not None and ball.T is PADS:
        ball.T = SINK; ball.vmin = 0; ball.e = 0.1; ball.base_h = 0
    if ball.T is SINK: ball.vx *= 0.85; ball.vy *= 0.8
    GX.append(ball.x); GYS.append(ball.y); LEFT.append(sum(PADS.alive)); ALIVE.append(list(PADS.alive)); HPS.append(list(PADS.hp))
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, TOP - R)
END = S.END = Ending(S)
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], min(GYS[gi], POND - R * 0.3))
S.events = [[0.05, 'rumble', 1.0]]
for r in RAMS:
    if r['t'] - QF < S.T_RES: S.events.append([max(0.02, r['t'] - QF + 0.08), 'splash']); S.events.append([max(0.02, r['t'] - QF + 0.1), 'whoosh'])
for (tb, i, why) in BREAKS:
    if tb <= S.T_RES + 0.01: S.events.append([tb, 'thump' if why == 'pike' else 'splash', 0.7]); S.events.append([tb, 'blip'])
for (td, qx, qy) in DEFL:
    if td < S.T_RES + 0.5: S.events.append([td, 'thump', 0.8])
for (tc, i, hp) in DUNKS:
    if hp > 0: S.events.append([tc, 'creak'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.5 and (T_FAIL is None or tl <= T_FAIL): S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.3])
if T_FAIL: S.events += [[T_FAIL + 0.05, 'splash'], [T_FAIL + 0.1, 'thump', 0.8]]
S.AMB = {'drone': 52, 'wind': 0.012}

def draw_bar(c, t, f):
    n = LEFT[f]; recent = any(tb <= t < tb + 0.35 for (tb, _, _) in BREAKS)
    bx = bar(c, n / NB, f'PRESENTS LEFT: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_icon(c, 0, -8, 0.9); c.restore()
S.draw_bar = draw_bar




def draw_duck(c, x, y, s, wet, i=0):   # a floating giant wrapped present (box + ribbon + bow), lower part under water; wet -> darker
    c.save(); c.translate(x, y); c.scale(s * 0.86, s * 0.9); dk = 1 - 0.2 * wet
    def col(h): return [v * dk for v in rgb(h)]
    c.translate(0, -24)
    paper, shade, rib = (('#e84a5a', '#c43444', '#f4f0e4'), ('#3aa86a', '#2a8a54', '#e84a5a'), ('#4a8ae0', '#3470c0', '#ffffff'), ('#b07ae0', '#9060c0', '#7de0c8'))[i % 4]
    c.set_source_rgb(*col(shade)); rrect(c, -46, -30, 92, 72, 6); c.fill()
    c.set_source_rgb(*col(paper)); rrect(c, -46, -30, 80, 72, 6); c.fill()
    c.set_source_rgb(*col(shade)); rrect(c, -50, -40, 100, 16, 5); c.fill()   # lid
    c.set_source_rgb(*col(paper)); rrect(c, -50, -40, 88, 12, 5); c.fill()
    c.set_source_rgba(1, 1, 1, 0.22 * dk)
    for k in range(4): c.arc(-30 + k * 20, -2 + (k % 2) * 18, 4, 0, 2 * math.pi); c.fill()   # dotted wrapping
    c.set_source_rgb(*col(rib)); c.rectangle(-8, -40, 16, 82); c.fill()   # ribbon
    for sd in (-1, 1):   # bow
        c.save(); c.translate(sd * 16, -48); c.rotate(sd * 0.4); c.scale(18, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.arc(0, -46, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.2, 0.55, 0.75, 0.32); c.rectangle(-52, 46, 104, 22); c.fill()
    c.restore()

def draw_icon(c, x, y, s):   # present icon for the header
    c.save(); c.translate(x, y); c.scale(s * 0.7, s * 0.7); draw_duck(c, 0, 0, 1, 0, 0); c.restore()

clouds = [(rng.uniform(0, W), rng.uniform(520, 640), rng.uniform(0.7, 1.1), rng.uniform(8, 16)) for _ in range(3)]
BIRDS = [(rng.uniform(0, W), rng.uniform(450, 640), rng.uniform(25, 45), rng.random() * 6) for _ in range(3)]
VILLAS = [(x_, 1010 + rng.uniform(-30, 20), rng.uniform(90, 120), k) for k, x_ in enumerate((60, 175, 290, 790, 905, 1020))]
def draw_bg(c, t):   # sunny snowy harbor village on Christmas Eve: blue sky, snowy hills, pastel gabled houses with snowy roofs, big decorated tree on the quay, bunting
    c.set_source_rgb(*rgb('#86c8f4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#bfe4fa')); c.rectangle(0, 820, W, 400); c.fill()
    c.set_source_rgb(*rgb('#fffbe8')); c.arc(900, 560, 46, 0, 2 * math.pi); c.fill()
    for (x, y, sc, v) in clouds:
        xx = (x + v * t) % (W + 300) - 150; c.set_source_rgba(1, 1, 1, 0.95)
        for (dx, dy, rr) in ((0, 0, 40), (40, -16, 48), (86, 0, 38)): c.arc(xx + dx * sc, y + 60 + dy * sc, rr * sc, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c8d8ec')); c.move_to(0, 960); c.curve_to(160, 820, 300, 800, 460, 900); c.curve_to(600, 790, 820, 780, W, 900); c.line_to(W, 1000); c.line_to(0, 1000); c.close_path(); c.fill()   # far snowy hills
    c.set_source_rgb(*rgb('#ffffff')); c.move_to(0, 1010); c.curve_to(300, 930, 700, 950, W, 960); c.line_to(W, 1200); c.line_to(0, 1200); c.close_path(); c.fill()
    for (hx, hy, hw, k) in VILLAS:   # pastel gabled houses with snowy roofs
        col = ('#f4a7c4', '#a8e0c4', '#a8ccf4', '#c8b4f0', '#f4e4a8', '#9ad0d8')[k % 6]
        c.set_source_rgb(*rgb(col)); c.rectangle(hx - hw / 2, hy, hw, 1200 - hy); c.fill()
        c.set_source_rgb(*rgb('#8a4a5a')); c.move_to(hx - hw / 2 - 8, hy + 4); c.line_to(hx, hy - hw * 0.55); c.line_to(hx + hw / 2 + 8, hy + 4); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#ffffff')); c.move_to(hx - hw / 2 - 8, hy + 4); c.line_to(hx, hy - hw * 0.55); c.line_to(hx + hw / 2 + 8, hy + 4); c.line_to(hx + hw / 2 - 4, hy - 6); c.line_to(hx, hy - hw * 0.4); c.line_to(hx - hw / 2 + 4, hy - 6); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#ffffff'))
        for wy in (hy + 26, hy + 90):
            if wy + 40 < 1196: rrect(c, hx - 18, wy, 36, 40, 4); c.fill()
        c.set_source_rgb(*rgb('#4a6a9a'))
        for wy in (hy + 26, hy + 90):
            if wy + 40 < 1196: c.rectangle(hx - 14, wy + 4, 28, 32); c.fill()
        c.set_source_rgb(*rgb('#2e7a4a')); c.arc(hx, hy + 168, 14, 0, 2 * math.pi); c.set_line_width(7); c.stroke()   # wreath
        c.set_source_rgb(*rgb('#d8282e')); c.arc(hx, hy + 180, 4, 0, 2 * math.pi); c.fill()
    # bunting between houses
    for k in range(3):
        x0 = k * 360; c.set_source_rgb(*rgb('#6a7a8a')); c.set_line_width(2); c.move_to(x0, 940); c.curve_to(x0 + 120, 990, x0 + 240, 990, x0 + 360, 940); c.stroke()
        for j in range(9):
            u = (j + 0.5) / 9; bx_ = x0 + 360 * u; by_ = 940 + 50 * 4 * u * (1 - u) * 0.75
            c.set_source_rgb(*rgb(('#e84a5a', '#3aa86a', '#ffffff', '#4a8ae0')[j % 4])); c.move_to(bx_ - 12, by_); c.line_to(bx_ + 12, by_); c.line_to(bx_, by_ + 26); c.close_path(); c.fill()
    # big decorated Christmas tree on the quay
    tx, tb = 540, 1196
    c.set_source_rgb(*rgb('#6a4a2a')); c.rectangle(tx - 14, tb - 40, 28, 40); c.fill()
    for k, (w_, y0, y1) in enumerate(((230, tb - 40, tb - 210), (180, tb - 160, tb - 320), (130, tb - 270, tb - 420))):
        c.set_source_rgb(*rgb('#2a7a4a')); c.move_to(tx - w_ / 2, y0); c.line_to(tx, y1); c.line_to(tx + w_ / 2, y0); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#ffffff')); c.move_to(tx - w_ / 2, y0); c.line_to(tx - w_ / 2 + 20, y0 - 14); c.line_to(tx + w_ / 2 - 20, y0 - 14); c.line_to(tx + w_ / 2, y0); c.close_path(); c.fill()
    r_ = random.Random(5)
    for k in range(18):
        yy = r_.uniform(tb - 400, tb - 60); hw = (yy - (tb - 430)) / 370 * 105
        c.set_source_rgb(*rgb(('#e84a5a', '#4a8ae0', '#f4d040', '#b07ae0')[k % 4])); c.arc(tx + r_.uniform(-hw, hw) * 0.8, yy, 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#f4d040')); star_path(c, tx, tb - 430, 30); c.fill()
    c.set_source_rgb(*rgb('#eef2f6')); c.rectangle(0, 1196, W, 14); c.fill()   # snowy quay
    for (x, y, sp, ph) in BIRDS:
        xx = (x + t * sp) % (W + 100) - 50; yy = y + 80 + 8 * math.sin(t + ph); fl = 10 * math.sin(t * 6 + ph)
        c.set_source_rgb(0.25, 0.3, 0.38); c.set_line_width(4); c.move_to(xx - 22, yy - fl); c.curve_to(xx - 10, yy - 12, xx - 4, yy - 6, xx, yy); c.curve_to(xx + 4, yy - 6, xx + 10, yy - 12, xx + 22, yy - fl); c.stroke()
    c.set_source_rgb(*rgb('#2a7ac4')); c.rectangle(0, 1210, W, H - 1210); c.fill()   # harbor water
    for (ix, iw) in ((180, 120), (820, 90)):   # little ice floes
        c.set_source_rgb(*rgb('#ffffff')); c.move_to(ix - iw / 2, 1236); c.line_to(ix + iw / 2, 1236); c.line_to(ix + iw / 2 - 12, 1248); c.line_to(ix - iw / 2 + 10, 1248); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3290d4')); c.rectangle(0, 1262, W, H - 1262); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # stacks of painted white/blue/pink crates = walls
        top = 1270
        for k in range(6):
            yy = top + k * 110
            c.set_source_rgb(*rgb(('#ffffff', '#3aa86a', '#e84a5a', '#4a8ae0')[(k + 2 * side) % 4])); rrect(c, xa - 20 * (1 - side), yy, xb - xa + 20, 106, 10); c.fill()
            c.set_source_rgba(0, 0, 0, 0.16); c.set_line_width(5); c.rectangle(xa + 8, yy + 8, xb - xa - 16, 90); c.stroke()
            c.move_to(xa + 8, yy + 8); c.line_to(xb - 8, yy + 98); c.stroke()
        for k in range(2): c.save(); c.translate(xa + 30 + k * 40, top - 16); c.scale(0.4, 0.4); draw_duck(c, 0, 0, 1, 0, k + 1); c.restore()

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant walrus: chunky brown body, flippers, whisker pad, two long ivory tusks pointing forward
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    body, dark, belly = rgb('#a8745a'), rgb('#8a5a44'), rgb('#c8967a')
    wag = math.sin(t * 10) * 0.25
    c.save(); c.translate(-118, 0); c.rotate(wag); c.set_source_rgb(*dark)   # rear flippers
    c.move_to(4, -4); c.curve_to(-20, -12, -40, -34, -48, -44); c.curve_to(-34, -20, -30, -6, -26, 0); c.curve_to(-30, 6, -34, 20, -48, 44); c.curve_to(-40, 34, -20, 12, 4, 4); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*body); c.move_to(-122, 0); c.curve_to(-100, -40, -10, -58, 60, -50); c.curve_to(110, -46, 140, -26, 142, 0)
    c.curve_to(140, 26, 110, 46, 60, 50); c.curve_to(-10, 58, -100, 40, -122, 0); c.fill()
    c.set_source_rgb(*belly); c.move_to(-90, 18); c.curve_to(-20, 50, 60, 50, 124, 18); c.curve_to(80, 40, 0, 52, -60, 36); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(4)
    for k in range(4): c.move_to(-40 + k * 24, -40); c.curve_to(-36 + k * 24, -20, -36 + k * 24, 0, -40 + k * 24, 14); c.stroke()   # skin folds
    c.set_source_rgb(*dark); c.save(); c.translate(40, 30); c.rotate(0.5 + 0.25 * math.sin(t * 9)); c.move_to(0, 0); c.curve_to(-14, 14, -40, 26, -58, 24); c.curve_to(-40, 10, -20, 0, 0, -4); c.close_path(); c.fill(); c.restore()   # front flipper
    c.set_source_rgb(*rgb('#d8aa8a')); c.arc(126, 8, 22, 0, 2 * math.pi); c.fill()   # whisker pad
    c.set_source_rgb(*rgb('#5a3a2a')); c.set_line_width(2)
    for k in range(4): c.move_to(136, 2 + k * 5); c.line_to(156, -2 + k * 8); c.stroke()
    c.set_source_rgb(*rgb('#f4eedc')); c.move_to(118, 22); c.curve_to(124, 40 + 6 * chomp, 140, 60, 168, 72); c.curve_to(144, 52, 132, 36, 130, 22); c.close_path(); c.fill()   # tusks
    c.move_to(132, 24); c.curve_to(138, 44, 152, 60, 178, 66); c.curve_to(154, 50, 144, 36, 142, 22); c.close_path(); c.fill()
    c.set_source_rgb(0.08, 0.05, 0.05); c.arc(106, -18, 6, 0, 2 * math.pi); c.fill()   # eye
    c.set_source_rgb(1, 1, 1); c.arc(108, -20, 2, 0, 2 * math.pi); c.fill()
    c.restore()

def pike_draw_state(r, t):
    """Position/angle while visible: leap arc, then (after a chomp or a bounce-off) a dive back down."""
    if r.get('defl') and t >= r['defl']:
        k = t - r['defl']; qx, qy = r['dpos']; vx, vy = r['dvel']
        x, y = qx + vx * k, qy + vy * k + 1600 * k * k; return x, y, math.atan2(vy + 3200 * k, vx), 0.0
    if t < r['t']:
        qx, qy = pike_pos(r, t); vx, vy = pike_vel(r, t); return qx, qy, math.atan2(vy, vx), 1 - abs(2 * ((t - (r['t'] - QF)) / QF) - 1)
    k = t - r['t']; tx = bx_(r['i']); vx, vy = pike_vel(r, r['t'] - 0.02)
    return tx + vx * 0.3 * k, TOP + 14 + 900 * k, math.atan2(vy, vx), 0.0

def draw_pikes(c, t, front):
    for r in RAMS:
        if not (r['t'] - QF <= t < r['t'] + 0.6) or r['t'] - QF > S.T_RES: continue
        x, y, ang, ch = pike_draw_state(r, t)
        under = y > POND + 20
        if under == front: continue
        draw_pike_at(c, x, y, ang, t, ch)

def draw_water_front(c, t):
    c.set_source_rgba(0.1, 0.62, 0.74, 0.62); c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, POND + 16 + 5 * math.sin(x * 0.03 + t * 2))
    c.line_to(W, H); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.10); c.set_line_width(3)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, POND + 16 + 5 * math.sin(x * 0.03 + t * 2))
    c.stroke()

def draw_pads(c, t, f):
    al = ALIVE[f]; hp = HPS[f]
    for i in range(NB):
        x = BERG_L + (i + 0.5) * BW; bob = 2 * math.sin(t * 2 + i * 1.3)
        dunk = 0.0
        for (td, j, h) in DUNKS:
            if j == i and td <= t < td + 0.35: dunk = 10 * math.sin(math.pi * (t - td) / 0.35)
        y = TOP + 25 + bob + dunk + 3 * (HP - hp[i])
        if al[i]:
            wet = (HP - hp[i]) / HP
            c.save(); c.translate(x, y + 6 * wet); draw_duck(c, 0, 0, 1.08, wet, i); c.restore()
        else:
            br = [b for b in BREAKS if b[1] == i]
            if br and t - br[0][0] < 0.6:
                k = (t - br[0][0]) / 0.6; c.set_source_rgba(0.8, 0.85, 0.85, 0.5 * (1 - k)); c.set_line_width(4)
                c.save(); c.translate(x, POND); c.scale(1, 0.3); c.arc(0, 0, 20 + 90 * k, 0, 2 * math.pi); c.restore(); c.stroke()
                if br[0][2] == 'pike':   # knocked by the fish: flies off spinning
                    kk = t - br[0][0]; dr = 1 if i < NB / 2 else -1
                    c.save(); c.translate(x - dr * 700 * kk, y - 900 * kk + 1800 * kk * kk); c.rotate(-dr * 6 * kk); draw_duck(c, 0, 0, 1.15, 0, i); c.restore()
                else:
                    c.save(); c.translate(x, y + 30 * k); c.scale(1, max(0.1, 1 - k)); draw_duck(c, 0, 0, 1.15, 1, i); c.restore()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); shake = (0, 0)
    for (tb, i, why) in BREAKS:
        if tb <= t < tb + 0.15 and why == 'pike' and tb <= S.T_RES + 0.01: shake = (rng.uniform(-3, 3), rng.uniform(-3, 3))
    c.save(); c.translate(*shake)
    draw_bg(c, t); draw_pikes(c, t, False); draw_rocks(c)
    fell = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        if fell: gy = min(gy, POND - R * 0.3 + 5 * math.sin(t * 4)) if t > T_FAIL + 0.4 else gy
    p = LEFT[fi] / NB
    danger = any(r['t'] - QF <= t < r['t'] and abs(bx_(r['i']) - GX[fi]) < 220 for r in RAMS)
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if fell or danger or p < 0.4 else 'worried')
    draw_pads(c, t, fi)
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=fell and t > T_FAIL + 0.6)
    draw_water_front(c, t)
    draw_pikes(c, t, True)
    for r in RAMS:
        if r['t'] - QF > S.T_RES: continue
        sx, sy = pike_pos(r, r['t'] - QF + 0.12)
        if abs(t - (r['t'] - QF + 0.12)) < 0.5 / FPS: PS.spawn(sx, POND, 14, (0.85, 0.95, 1.0), 450, 0.5, grav=1500, r=7)
    for (tb, i, why) in BREAKS:
        if abs(t - tb) < 0.5 / FPS and tb <= S.T_RES + 0.01: PS.spawn(bx_(i), TOP + 20, 12, (0.9, 0.95, 1.0) if why == 'pike' else (0.85, 0.95, 1.0), 380, 0.5, grav=1300, r=6)
    for (td, qx, qy) in DEFL:
        if abs(t - td) < 0.5 / FPS: PS.spawn(qx, qy, 10, (0.85, 0.85, 0.75), 300, 0.4, grav=600, r=6)
    if T_FAIL and abs(t - T_FAIL - 0.05) < 0.5 / FPS: PS.spawn(GX[fi], POND, 26, (0.85, 0.95, 1.0), 650, 0.8, grav=2000, r=9)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'left', LEFT[e], 'breaks', [(round(b[0] - S.T_START, 1), b[2][0]) for b in BREAKS if b[0] <= S.T_RES], 'safe_after', max(GYS[e:gi + 2]) < TOP - 20, 'defl', len(DEFL), 'dur', S.DUR); sys.exit()
    run(S, render)
