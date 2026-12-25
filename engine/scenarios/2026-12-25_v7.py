"""2026-12-25 v7 — ITEMS LEFT – PUDDINGS LEFT: the GIANT SEAL (Christmas special; night reskin of 2026-12-24 v1 walrus, normal
style: no card/streak/CTA). Snowy fishing harbour on Christmas night; a giant harbour seal leaps out of the water to knock
floating giant Christmas puddings away (some aimed near him). Walls: snowy pier pilings. Skin elf. Base notes follow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('elf')

SAY = 'the giant seal'
SEED = int(os.environ.get('SEED', 3))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT SEAL?'; S.HOOK2_SIZE = 92; S.FAIL_WORD = 'SPLASH!'
S.FAIL_SIZE = 150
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
    bx = bar(c, n / NB, f'PUDDINGS LEFT: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_icon(c, 0, -8, 0.9); c.restore()
S.draw_bar = draw_bar




def draw_duck(c, x, y, s, wet, i=0):   # a floating giant Christmas pudding (dark dome, white icing drizzle, holly sprig), lower part under water; wet -> darker
    c.save(); c.translate(x, y); c.scale(s * 0.86, s * 0.9); dk = 1 - 0.25 * wet
    def col(h): return [v * dk for v in rgb(h)]
    c.translate(0, -20)
    c.set_source_rgb(*col('#4a2a1c')); c.move_to(-50, 40); c.curve_to(-54, -10, -30, -40, 0, -40); c.curve_to(30, -40, 54, -10, 50, 40); c.close_path(); c.fill()
    c.set_source_rgb(*col('#5e3624')); c.move_to(-36, 30); c.curve_to(-40, -4, -24, -30, 0, -32); c.curve_to(-10, -20, -18, 0, -16, 30); c.close_path(); c.fill()
    c.set_source_rgb(*col('#2a160e'))
    for (dx, dy) in ((-26, 10), (18, 0), (-6, 22), (30, 24), (-34, 30), (6, -12)): c.arc(dx, dy, 4, 0, 2 * math.pi); c.fill()   # fruit bits
    c.set_source_rgb(*col('#f4f0e6')); c.move_to(-34, -26); c.curve_to(-20, -46, 20, -46, 34, -26)   # icing drizzle
    for k, dx in enumerate((30, 18, 6, -8, -20, -32)):
        L = (10, 18, 8, 16, 9, 14)[k]; c.line_to(dx + 4, -24); c.curve_to(dx + 4, -24 + L, dx - 4, -24 + L, dx - 4, -24)
    c.close_path(); c.fill()
    for sd in (-1, 1):   # holly sprig
        c.save(); c.translate(sd * 12, -44); c.rotate(sd * 0.5); c.scale(14, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*col('#2e7a40')); c.fill()
    c.set_source_rgb(*col('#c8282e')); c.arc(-4, -46, 5, 0, 2 * math.pi); c.fill(); c.arc(4, -48, 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.08, 0.2, 0.3, 0.45); c.rectangle(-56, 40, 112, 26); c.fill()
    c.restore()

def draw_icon(c, x, y, s):   # pudding icon for the header
    c.save(); c.translate(x, y); c.scale(s * 0.7, s * 0.7); draw_duck(c, 0, 0, 1, 0, 0); c.restore()

STARS7 = [(rng.uniform(0, W), rng.uniform(HEAD + 40, 860), rng.uniform(1.4, 2.6)) for _ in range(34)]
VILLAS = [(x_, 1010 + rng.uniform(-30, 20), rng.uniform(90, 120), k) for k, x_ in enumerate((60, 175, 290, 790, 905, 1020))]
def draw_bg(c, t):   # snowy fishing harbour on Christmas night: moon, stars, dark gabled houses with lit windows + wreaths, lit tree on the quay
    c.set_source_rgb(*rgb('#121a30')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r) in STARS7: c.set_source_rgba(1, 1, 0.95, 0.35 + 0.25 * math.sin(t * 2 + x)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8e4d4')); c.arc(880, 560, 48, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3450')); c.move_to(0, 960); c.curve_to(160, 820, 300, 800, 460, 900); c.curve_to(600, 790, 820, 780, W, 900); c.line_to(W, 1000); c.line_to(0, 1000); c.close_path(); c.fill()   # far snowy hills
    c.set_source_rgb(*rgb('#8a9ab4')); c.move_to(0, 1010); c.curve_to(300, 930, 700, 950, W, 960); c.line_to(W, 1200); c.line_to(0, 1200); c.close_path(); c.fill()
    for (hx, hy, hw, k) in VILLAS:
        col = ('#3a2e44', '#2a3a44', '#38304a', '#2e3448', '#40323a', '#2a3a40')[k % 6]
        c.set_source_rgb(*rgb(col)); c.rectangle(hx - hw / 2, hy, hw, 1200 - hy); c.fill()
        c.move_to(hx - hw / 2 - 8, hy + 4); c.line_to(hx, hy - hw * 0.55); c.line_to(hx + hw / 2 + 8, hy + 4); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8d2e0')); c.move_to(hx - hw / 2 - 8, hy + 4); c.line_to(hx, hy - hw * 0.55); c.line_to(hx + hw / 2 + 8, hy + 4); c.line_to(hx + hw / 2 - 4, hy - 6); c.line_to(hx, hy - hw * 0.4); c.line_to(hx - hw / 2 + 4, hy - 6); c.close_path(); c.fill()
        for j, wy in enumerate((hy + 26, hy + 90)):
            if wy + 40 < 1196: c.set_source_rgb(*rgb('#e0b860' if (j + k) % 3 else '#1c1c2c')); c.rectangle(hx - 16, wy, 32, 38); c.fill()
        c.set_source_rgb(*rgb('#2e6a44')); c.arc(hx, hy + 168, 14, 0, 2 * math.pi); c.set_line_width(7); c.stroke()
        c.set_source_rgb(*rgb('#b8282e')); c.arc(hx, hy + 180, 4, 0, 2 * math.pi); c.fill()
    tx, tb = 540, 1196   # lit tree on the quay
    c.set_source_rgb(*rgb('#3a2a1e')); c.rectangle(tx - 14, tb - 40, 28, 40); c.fill()
    for k, (w_, y0, y1) in enumerate(((230, tb - 40, tb - 210), (180, tb - 160, tb - 320), (130, tb - 270, tb - 420))):
        c.set_source_rgb(*rgb('#1c4a32')); c.move_to(tx - w_ / 2, y0); c.line_to(tx, y1); c.line_to(tx + w_ / 2, y0); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8d2e0')); c.move_to(tx - w_ / 2, y0); c.line_to(tx - w_ / 2 + 20, y0 - 14); c.line_to(tx + w_ / 2 - 20, y0 - 14); c.line_to(tx + w_ / 2, y0); c.close_path(); c.fill()
    r_ = random.Random(5)
    for k in range(18):
        yy = r_.uniform(tb - 400, tb - 60); hw = (yy - (tb - 430)) / 370 * 105
        on = 0.55 + 0.45 * (math.sin(t * 3 + k * 1.7) > -0.3); cr, cg, cb = rgb(('#e8b84a', '#d85a4a', '#6a9ad8', '#5ab070')[k % 4])
        c.set_source_rgb(cr * on, cg * on, cb * on); c.arc(tx + r_.uniform(-hw, hw) * 0.8, yy, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8c040')); star_path(c, tx, tb - 430, 28); c.fill()
    c.set_source_rgb(*rgb('#c8d2e0')); c.rectangle(0, 1196, W, 14); c.fill()   # snowy quay
    c.set_source_rgb(*rgb('#16324a')); c.rectangle(0, 1210, W, H - 1210); c.fill()   # harbour water at night
    c.set_source_rgba(0.9, 0.88, 0.7, 0.18)   # moon glitter
    for k in range(6): c.rectangle(840 + 20 * math.sin(t + k) - 40 + k * 6, 1230 + k * 12, 80 - k * 10, 3); c.fill()
    for (ix, iw) in ((180, 120), (820, 90)):
        c.set_source_rgb(*rgb('#b8c8da')); c.move_to(ix - iw / 2, 1236); c.line_to(ix + iw / 2, 1236); c.line_to(ix + iw / 2 - 12, 1248); c.line_to(ix - iw / 2 + 10, 1248); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#1a3a54')); c.rectangle(0, 1262, W, H - 1262); c.fill()
    c.set_source_rgba(1, 1, 1, 0.10); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # snowy wooden pier pilings with rope = walls
        top = 1270
        c.set_source_rgb(*rgb('#4a3424')); c.rectangle(xa - 20 * (1 - side), top, xb - xa + 20, H - top); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)
        for xx in range(int(xa) + 20, int(xb), 36): c.move_to(xx, top); c.line_to(xx, H); c.stroke()
        c.set_source_rgb(*rgb('#a88a5a')); c.set_line_width(10)
        for yy in (top + 140, top + 380): c.move_to(xa - 10, yy); c.line_to(xb + 10, yy + 10); c.stroke()
        c.set_source_rgb(*rgb('#d8e0ea')); rrect(c, xa - 24, top - 14, xb - xa + 40, 24, 10); c.fill()
        c.save(); c.translate((xa + xb) / 2, top - 30); c.scale(0.45, 0.45); draw_duck(c, 0, 0, 1, 0, 0); c.restore()

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant harbour seal: plump grey spotted body, flippers, big dark eyes, whiskers
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    body, dark, belly = rgb('#8a909a'), rgb('#5e646e'), rgb('#b8bcc4')
    wag = math.sin(t * 10) * 0.25
    c.save(); c.translate(-118, 0); c.rotate(wag); c.set_source_rgb(*dark)   # rear flippers
    c.move_to(4, -4); c.curve_to(-20, -12, -40, -34, -48, -44); c.curve_to(-34, -20, -30, -6, -26, 0); c.curve_to(-30, 6, -34, 20, -48, 44); c.curve_to(-40, 34, -20, 12, 4, 4); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*body); c.move_to(-122, 0); c.curve_to(-100, -40, -10, -54, 60, -46); c.curve_to(110, -42, 146, -24, 150, 0)
    c.curve_to(146, 24, 110, 42, 60, 46); c.curve_to(-10, 54, -100, 40, -122, 0); c.fill()
    c.set_source_rgb(*belly); c.move_to(-90, 18); c.curve_to(-20, 46, 60, 46, 130, 16); c.curve_to(80, 38, 0, 48, -60, 34); c.close_path(); c.fill()
    c.set_source_rgb(*dark)
    for (sx, sy, rr) in ((-60, -20, 7), (-30, -32, 5), (0, -18, 8), (30, -34, 6), (56, -14, 5), (-80, -4, 5), (14, 6, 4)): c.arc(sx, sy, rr, 0, 2 * math.pi); c.fill()   # spots
    c.save(); c.translate(40, 30); c.rotate(0.5 + 0.25 * math.sin(t * 9)); c.move_to(0, 0); c.curve_to(-14, 14, -40, 26, -58, 24); c.curve_to(-40, 10, -20, 0, 0, -4); c.close_path(); c.fill(); c.restore()   # front flipper
    c.set_source_rgb(*rgb('#2a2a30')); c.arc(150, 2, 7, 0, 2 * math.pi); c.fill()   # nose
    c.set_source_rgb(*rgb('#d8dce0')); c.set_line_width(2)
    for k in range(3): c.move_to(140, 6 + k * 5); c.line_to(166, 2 + k * 9); c.stroke()
    c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(3); c.move_to(136, 14); c.curve_to(140, 22 + 6 * chomp, 146, 22, 150, 14); c.stroke()
    c.set_source_rgb(0.06, 0.05, 0.06); c.arc(112, -14, 11, 0, 2 * math.pi); c.fill()   # big dark eye
    c.set_source_rgb(1, 1, 1); c.arc(115, -18, 3.5, 0, 2 * math.pi); c.fill()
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
    c.set_source_rgba(0.08, 0.22, 0.32, 0.7); c.move_to(0, H)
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
