"""2026-12-10 v2 — ITEMS LEFT – DONUTS LEFT: the GIANT AXOLOTL (STYLE-TEST video: sunny flower-boat canal with a snowy
volcano, rule+question card, streak badge, subscribe outro; based on 2026-12-08 v3 swordfish). Gloop is a passive rigid ball
(Ball) bouncing on a row of 10 floating giant frosted donuts between two painted flower-crate stacks. Every landing pushes the
donut under him lower (3 landings = it sinks); a giant pink axolotl leaps out of the canal at seeded-random donuts (some aimed
near him) and knocks the donut away as it lands — an axolotl that touches Gloop mid-leap bounces off him (real momentum
transfer) and misses. If his bounce comes down over a gap wider than him he drops into the canal (= fail). Timer ends with him
still on the donuts = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant axolotl'
SEED = int(os.environ.get('SEED', 47))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT AXOLOTL?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'SPLASH!'
S.CARD = ['Leaps and bounces *SINK* donuts', 'Will *1 DONUT* be left?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True; S.FAIL_SIZE = 150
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
            for (u, pr) in ((-120, 16), (-90, 20), (-60, 26), (-30, 32), (0, 34), (30, 38), (62, 54)):   # tail, body, frilly head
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
    bx = bar(c, n / NB, f'DONUTS: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_duck(c, 0, -8, 0.8, 0, 0); c.restore()
S.draw_bar = draw_bar




FROST = ('#f27ab0', '#7ad8c4', '#a88af0', '#f6f0ff')
def draw_duck(c, x, y, s, wet, i=0):   # a giant floating frosted donut seen at an angle; wet -> darker
    c.save(); c.translate(x, y); c.scale(s, s); dk = 1 - 0.2 * wet
    def el(cx, cy, rx, ry): c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*[v * dk for v in rgb('#b8834e')]); el(0, 18, 38, 24); c.fill(); c.rectangle(-39, 0, 78, 18); c.fill()
    c.set_source_rgb(*[v * dk for v in rgb('#d8a56c')]); el(0, 0, 39, 22); c.fill()
    c.set_source_rgb(*[v * dk for v in rgb(FROST[i % 4])]); el(0, -4, 35, 18); c.fill()
    for (dx, dy) in ((-26, 6), (-9, 12), (10, 12), (25, 7)): c.arc(dx, dy, 6, 0, 2 * math.pi); c.fill()   # frosting drips
    c.set_source_rgb(*[v * dk for v in rgb('#8a5f38')]); el(0, -5, 11, 5); c.fill()   # hole
    for k in range(11):   # sprinkles
        a = k * 2 * math.pi / 11 + i; q = 0.62 + 0.2 * (k % 2)
        c.save(); c.translate(math.cos(a) * 35 * q, -4 + math.sin(a) * 18 * q); c.rotate(k * 1.9)
        c.set_source_rgb(*[v * dk for v in rgb(('#ffffff', '#3a8ae0', '#e84a6a', '#5ac85a')[(k + i) % 4] if i % 4 != 3 else ('#f27ab0', '#3a8ae0', '#5ac85a')[k % 3])]); rrect(c, -4, -1.6, 8, 3.2, 1.6); c.fill(); c.restore()
    if wet > 0: c.set_source_rgba(0.1, 0.55, 0.55, 0.7); el(0, 36, 30 * wet + 6, 6 * wet + 2); c.fill()
    c.restore()

GULLS = [(rng.uniform(0, W), rng.uniform(450, 700), rng.uniform(25, 45), rng.random() * 6) for _ in range(3)]
clouds = [(rng.uniform(0, W), rng.uniform(520, 700), rng.uniform(0.7, 1.1), rng.uniform(8, 16)) for _ in range(3)]
BOATS = ((70, '#f05a96', '#4a78d8', 14), (430, '#4ab8e0', '#e84a6a', 10), (770, '#9a6ae0', '#3ab08a', 12))
def draw_bg(c, t):   # sunny flower-boat canal: volcano, slim poplars, colorful arched boats, jade water
    c.set_source_rgb(*rgb('#86d0f6')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#bfe8fa')); c.rectangle(0, 880, W, 340); c.fill()
    c.set_source_rgb(*rgb('#fffbe8')); c.arc(170, 600, 52, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#8a94cc')); c.move_to(330, 1110); c.line_to(600, 780); c.curve_to(630, 768, 690, 768, 720, 780); c.line_to(1030, 1110); c.close_path(); c.fill()   # volcano
    c.set_source_rgb(1, 1, 1); c.move_to(527, 870); c.line_to(600, 780); c.curve_to(630, 768, 690, 768, 720, 780); c.line_to(804, 870)
    for (px, py) in ((770, 850), (735, 900), (700, 856), (660, 910), (620, 860), (575, 896)): c.line_to(px, py)
    c.close_path(); c.fill()
    for (x, y, sc, v) in clouds:
        xx = (x + v * t) % (W + 300) - 150; c.set_source_rgba(1, 1, 1, 0.92)
        for (dx, dy, rr) in ((0, 0, 40), (40, -16, 48), (86, 0, 38)): c.arc(xx + dx * sc, y + 60 + dy * sc, rr * sc, 0, 2 * math.pi); c.fill()
    for (x, y, sp, ph) in GULLS:
        xx = (x + t * sp) % (W + 100) - 50; yy = y + 120 + 8 * math.sin(t + ph); fl = 10 * math.sin(t * 6 + ph)
        c.set_source_rgb(0.25, 0.3, 0.38); c.set_line_width(4); c.move_to(xx - 22, yy - fl); c.curve_to(xx - 10, yy - 12, xx - 4, yy - 6, xx, yy); c.curve_to(xx + 4, yy - 6, xx + 10, yy - 12, xx + 22, yy - fl); c.stroke()
    for k in range(12):   # slim poplar-like canal trees
        x = 30 + k * 94; hh = 190 + (k * 47) % 80
        c.set_source_rgb(*rgb('#7a6248')); c.rectangle(x - 5, 1090, 10, 80); c.fill()
        c.set_source_rgb(*rgb(('#4fae68', '#5fbe74', '#45a062')[k % 3])); c.save(); c.translate(x + 3 * math.sin(t + k), 1130 - hh / 2); c.scale(32, hh / 2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#6cc47a')); c.rectangle(0, 1130, W, 70); c.fill()
    for k in range(27): c.set_source_rgb(*rgb(('#f27ab0', '#ffffff', '#b07af0')[k % 3])); c.arc(20 + k * 41, 1146 + (k * 31) % 24, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2aa8a0')); c.rectangle(0, 1190, W, H - 1190); c.fill()   # jade canal
    for (bx, col, trim, sp) in BOATS:   # flat boats with arched flower fronts, drifting slowly
        x = bx + 14 * math.sin(t * 0.5 + bx); y = 1236 + 4 * math.sin(t * 1.6 + bx)
        c.set_source_rgb(*rgb(trim)); c.move_to(x - 24, y - 26); c.line_to(x + 264, y - 26); c.line_to(x + 236, y + 20); c.line_to(x + 4, y + 20); c.close_path(); c.fill()
        c.set_source_rgb(1, 1, 1); c.rectangle(x - 10, y - 18, 260, 6); c.fill()
        c.set_source_rgb(*rgb('#fff6ec'))
        for k in range(4): c.rectangle(x + 10 + k * 70, y - 112, 8, 88); c.fill()
        c.set_source_rgb(*rgb(col)); c.move_to(x - 6, y - 108); c.curve_to(x + 50, y - 176, x + 190, y - 176, x + 244, y - 108); c.close_path(); c.fill()
        for k in range(8): c.set_source_rgb(*rgb(('#ffffff', trim)[k % 2])); q = k / 7; c.arc(x + 4 + 230 * q, y - 112 - 46 * 4 * q * (1 - q) , 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#38bcb0')); c.rectangle(0, 1258, W, H - 1258); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # painted flower-crate stacks = walls
        top = 1270
        for k in range(6):
            yy = top + k * 110
            c.set_source_rgb(*rgb(('#e86aa0', '#5a8ae0', '#4ab890', '#9a70dc')[(k + 2 * side) % 4])); rrect(c, xa - 20 * (1 - side), yy, xb - xa + 20, 106, 8); c.fill()
            c.set_source_rgba(1, 1, 1, 0.28); c.rectangle(xa, yy + 32, xb - xa, 6); c.fill(); c.rectangle(xa, yy + 68, xb - xa, 6); c.fill()
        c.set_source_rgb(*rgb('#3f9a58'))
        for k in range(5): c.arc(xa + 12 + k * 22, top - 8, 20, 0, 2 * math.pi); c.fill()
        for k in range(5):   # flowers
            fx, fy = xa + 12 + k * 22, top - 26 - (k % 2) * 18; c.set_source_rgb(*rgb(('#ffffff', '#f27ab0', '#b07af0')[k % 3]))
            for a in range(5): c.arc(fx + 9 * math.cos(a * 1.257), fy + 9 * math.sin(a * 1.257), 7, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#ffe27a')); c.arc(fx, fy, 5, 0, 2 * math.pi); c.fill()

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant pink axolotl (side view: wide smiling head, frilly gills, paddle tail, stubby legs)
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    pink, deep, pale, frill = rgb('#ffb3cf'), rgb('#f08ab4'), rgb('#ffe0ec'), rgb('#d8407e')
    wag = math.sin(t * 14) * 0.16
    c.save(); c.translate(-50, 0); c.rotate(wag); c.set_source_rgb(*deep)   # paddle tail fin
    c.move_to(20, -22); c.curve_to(-30, -46, -70, -30, -92, 4); c.curve_to(-70, 30, -30, 34, 20, 18); c.close_path(); c.fill()
    c.set_source_rgb(*pink); c.move_to(20, -18); c.curve_to(-20, -14, -50, -6, -82, 4); c.curve_to(-50, 12, -20, 16, 20, 18); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*deep); c.set_line_width(15); c.set_line_cap(cairo.LINE_CAP_ROUND); kick = 7 * math.sin(t * 16)   # legs
    c.move_to(-34, 20); c.line_to(-46 - kick, 42); c.stroke(); c.move_to(22, 22); c.line_to(16 + kick, 46); c.stroke()
    c.set_source_rgb(*pink); c.save(); c.translate(-4, 0); c.scale(66, 31); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*pale); c.save(); c.translate(0, 12); c.scale(52, 17); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    for (gx_, gy_, a) in ((38, -32, -2.0), (28, -22, -2.45), (22, -8, -2.9)):   # three feathery gill stalks, swept back
        a += 0.12 * math.sin(t * 9 + a); ex, ey = gx_ + 44 * math.cos(a), gy_ + 36 * math.sin(a)
        c.set_source_rgb(*frill); c.set_line_width(9); c.move_to(gx_ + 14, gy_ + 6); c.line_to(ex, ey); c.stroke()
        c.set_line_width(5)
        for q in (0.35, 0.6, 0.85):
            mx, my = lerp(gx_, ex, q), lerp(gy_, ey, q)
            for sd in (-1, 1): c.move_to(mx, my); c.line_to(mx + 13 * math.cos(a + sd * 1.0), my + 13 * math.sin(a + sd * 1.0)); c.stroke()
    c.set_source_rgb(*pink); c.save(); c.translate(62, -2); c.scale(50, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # wide head
    c.set_source_rgba(0.94, 0.45, 0.6, 0.5); c.arc(58, 12, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.1, 0.06, 0.12); c.arc(74, -14, 7.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(76, -17, 2.6, 0, 2 * math.pi); c.fill()
    if chomp > 0.25: c.set_source_rgb(*rgb('#a82a5c')); c.move_to(108, 2); c.curve_to(96, 4, 86, 8, 76, 10); c.curve_to(82, 10 + 22 * chomp, 98, 8 + 22 * chomp, 106, 12); c.close_path(); c.fill()
    else: c.set_source_rgb(*rgb('#a82a5c')); c.set_line_width(4); c.move_to(108, 4); c.curve_to(98, 14, 84, 16, 72, 10); c.stroke()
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

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'left', LEFT[e], 'breaks', [(round(b[0] - S.T_START, 1), b[2][0]) for b in BREAKS if b[0] <= S.T_RES], 'safe_after', max(GYS[e:gi + 2]) < TOP - 20, 'defl', len(DEFL), 'dur', S.DUR); sys.exit()
    run(S, render)
