"""2026-12-12 v1 — ITEMS LEFT – MELONS LEFT: the GIANT PLATYPUS (STYLE-TEST video: sunny bush billabong with gum trees and a
lilac mesa, rule+question card, streak badge, subscribe outro; based on 2026-12-10 v2 axolotl, donuts -> floating watermelons,
axolotl -> platypus). Gloop is a passive rigid ball
(Ball) bouncing on a row of 10 floating giant frosted donuts between two painted flower-crate stacks. Every landing pushes the
donut under him lower (3 landings = it sinks); a giant pink axolotl leaps out of the canal at seeded-random donuts (some aimed
near him) and knocks the donut away as it lands — an axolotl that touches Gloop mid-leap bounces off him (real momentum
transfer) and misses. If his bounce comes down over a gap wider than him he drops into the canal (= fail). Timer ends with him
still on the donuts = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant platypus'
SEED = int(os.environ.get('SEED', 7))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PLATYPUS?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'SPLASH!'
S.CARD = ['Leaps and bounces *SINK* melons', 'Will *1 MELON* be left?']; S.STREAK = int(os.environ.get('STREAK', 2)); S.CTA = True; S.FAIL_SIZE = 150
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
    bx = bar(c, n / NB, f'MELONS: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_icon(c, 0, -8, 0.9); c.restore()
S.draw_bar = draw_bar




def draw_duck(c, x, y, s, wet, i=0):   # a giant floating watermelon, half under water; wet -> darker
    c.save(); c.translate(x, y); c.scale(s, s); dk = 1 - 0.2 * wet
    def el(cx, cy, rx, ry): c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*[v * dk for v in rgb('#3ea84e')]); el(0, 14, 40, 40); c.fill()
    c.set_source_rgb(*[v * dk for v in rgb('#1f6a2e')]); c.set_line_width(7)
    c.save(); el(0, 14, 40, 40); c.clip()
    for k in (-30, -12, 6, 24):   # dark wavy stripes
        c.move_to(k, -30); c.curve_to(k + 8, -10, k - 6, 10, k + 4, 40); c.stroke()
    c.restore()
    c.set_source_rgb(*[v * dk for v in rgb('#7ad07a')]); el(-16, -10, 9, 6); c.fill()   # shine
    c.restore()

def draw_icon(c, x, y, s):   # watermelon slice icon for the header
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*rgb('#2f8a3e')); c.arc(0, -6, 34, 0, math.pi); c.fill()
    c.set_source_rgb(*rgb('#f4f0d8')); c.arc(0, -6, 29, 0, math.pi); c.fill()
    c.set_source_rgb(*rgb('#ff4d6a')); c.arc(0, -6, 25, 0, math.pi); c.fill()
    c.set_source_rgb(0.1, 0.08, 0.1)
    for (dx, dy) in ((-12, 2), (0, 8), (12, 2), (-5, 14), (6, 14)): c.arc(dx, dy, 2.6, 0, 2 * math.pi); c.fill()
    c.restore()

clouds = [(rng.uniform(0, W), rng.uniform(520, 700), rng.uniform(0.7, 1.1), rng.uniform(8, 16)) for _ in range(3)]
BIRDS = [(rng.uniform(0, W), rng.uniform(450, 700), rng.uniform(25, 45), rng.random() * 6) for _ in range(3)]
def draw_bg(c, t):   # sunny bush billabong: soft sky, lilac mesa, white-trunk gum trees, reeds, clear blue water
    c.set_source_rgb(*rgb('#7ec8f4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#c4e8fa')); c.rectangle(0, 900, W, 320); c.fill()
    c.set_source_rgb(*rgb('#fffbe8')); c.arc(170, 600, 52, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c49ac0')); c.move_to(120, 1110); c.line_to(200, 930); c.line_to(560, 920); c.line_to(640, 1110); c.close_path(); c.fill()   # flat-topped mesa
    c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(195, 940, 372, 10); c.fill()
    for (x, y, sc, v) in clouds:
        xx = (x + v * t) % (W + 300) - 150; c.set_source_rgba(1, 1, 1, 0.92)
        for (dx, dy, rr) in ((0, 0, 40), (40, -16, 48), (86, 0, 38)): c.arc(xx + dx * sc, y + 60 + dy * sc, rr * sc, 0, 2 * math.pi); c.fill()
    for (x, y, sp, ph) in BIRDS:
        xx = (x + t * sp) % (W + 100) - 50; yy = y + 120 + 8 * math.sin(t + ph); fl = 10 * math.sin(t * 6 + ph)
        c.set_source_rgb(0.25, 0.3, 0.38); c.set_line_width(4); c.move_to(xx - 22, yy - fl); c.curve_to(xx - 10, yy - 12, xx - 4, yy - 6, xx, yy); c.curve_to(xx + 4, yy - 6, xx + 10, yy - 12, xx + 22, yy - fl); c.stroke()
    c.set_source_rgb(*rgb('#9ad07a')); c.rectangle(0, 1100, W, 110); c.fill()   # grassy far bank
    for k, gx_ in enumerate((70, 300, 700, 960)):   # white-trunk gum trees with soft sage crowns
        sway = 4 * math.sin(t * 0.8 + k)
        c.set_source_rgb(*rgb('#f2eee6')); c.move_to(gx_ - 10, 1170); c.curve_to(gx_ - 6, 1050, gx_ + 14, 980, gx_ + 6, 880); c.line_to(gx_ + 18, 880); c.curve_to(gx_ + 26, 980, gx_ + 8, 1060, gx_ + 12, 1170); c.close_path(); c.fill()
        c.set_source_rgb(*rgb(('#7fb08a', '#8ec29a')[k % 2]))
        for (dx, dy, rr) in ((-50, 880, 60), (20, 840, 72), (80, 890, 56), (0, 910, 50)): c.arc(gx_ + dx + sway, dy, rr, 0, 2 * math.pi); c.fill()
    for k in range(30):   # reeds along the water edge
        x = 15 + k * 36; h = 60 + (k * 37) % 50
        c.set_source_rgb(*rgb('#5aa060')); c.set_line_width(5); c.move_to(x, 1210); c.line_to(x + 4 * math.sin(t + k), 1210 - h); c.stroke()
        if k % 3 == 0: c.set_source_rgb(*rgb('#8a6a4a')); rrect(c, x - 5 + 4 * math.sin(t + k), 1210 - h - 6, 10, 26, 5); c.fill()
    c.set_source_rgb(*rgb('#3aa0dc')); c.rectangle(0, 1200, W, H - 1200); c.fill()   # clear billabong water
    for k, (lx, ly) in enumerate(((250, 1232), (640, 1246), (880, 1228))):   # a few pink water lilies far back
        c.set_source_rgb(*rgb('#5ab870')); c.save(); c.translate(lx, ly); c.scale(30, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#ff9ac8')); c.move_to(lx - 10, ly - 2); c.line_to(lx, ly - 22); c.line_to(lx + 10, ly - 2); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4ab0e6')); c.rectangle(0, 1258, W, H - 1258); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # stacks of pastel painted pontoon drums = walls
        top = 1270
        for k in range(6):
            yy = top + k * 110
            c.set_source_rgb(*rgb(('#e86aa0', '#5a8ae0', '#4ab890', '#9a70dc')[(k + 2 * side) % 4])); rrect(c, xa - 20 * (1 - side), yy, xb - xa + 20, 106, 26); c.fill()
            c.set_source_rgba(1, 1, 1, 0.28); c.rectangle(xa, yy + 30, xb - xa, 7); c.fill(); c.rectangle(xa, yy + 70, xb - xa, 7); c.fill()
        c.set_source_rgb(*rgb('#3f9a58'))
        for k in range(5): c.arc(xa + 12 + k * 22, top - 8, 20, 0, 2 * math.pi); c.fill()
        for k in range(5):   # little flowers growing on top
            fx, fy = xa + 12 + k * 22, top - 26 - (k % 2) * 18; c.set_source_rgb(*rgb(('#ffffff', '#f27ab0', '#b07af0')[k % 3]))
            for a in range(5): c.arc(fx + 9 * math.cos(a * 1.257), fy + 9 * math.sin(a * 1.257), 7, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#ffe27a')); c.arc(fx, fy, 5, 0, 2 * math.pi); c.fill()

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant platypus (side view: furry brown body, flat duck bill, beaver tail, webbed feet)
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    fur, dark, belly, bill = rgb('#8a5a3a'), rgb('#5e3a24'), rgb('#c8a07a'), rgb('#3e4a5e')
    wag = math.sin(t * 12) * 0.14
    c.save(); c.translate(-58, 0); c.rotate(wag); c.set_source_rgb(*dark)   # flat beaver tail
    c.move_to(10, -16); c.curve_to(-30, -24, -78, -18, -86, 0); c.curve_to(-78, 18, -30, 22, 10, 16); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.15); c.set_line_width(3)
    for k in (-30, -50, -68): c.move_to(k, -12); c.line_to(k, 12); c.stroke()
    c.restore()
    kick = 8 * math.sin(t * 16); c.set_source_rgb(*bill)   # webbed feet
    for (fx, fy) in ((-36, 24), (26, 26)):
        c.move_to(fx - 10, fy - 4); c.line_to(fx - 16 - kick, fy + 24); c.line_to(fx + 10 - kick, fy + 26); c.line_to(fx + 8, fy - 4); c.close_path(); c.fill()
    c.set_source_rgb(*fur); c.save(); c.translate(-4, 0); c.scale(70, 33); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*belly); c.save(); c.translate(0, 13); c.scale(54, 16); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgb(*fur); c.save(); c.translate(56, -4); c.scale(36, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    c.set_source_rgb(*bill)   # wide flat duck bill
    op = 10 * chomp
    c.move_to(80, -16); c.curve_to(110, -20, 134, -14, 138, -4); c.curve_to(136, 4, 118, 4, 82, 2 - op * 0.2); c.close_path(); c.fill()
    c.move_to(82, 4 + op * 0.2); c.curve_to(110, 6 + op, 130, 6 + op, 134, 10 + op); c.curve_to(120, 16 + op, 100, 16 + op, 80, 12); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25); c.arc(126, -12, 3, 0, 2 * math.pi); c.fill(); c.arc(118, -13, 3, 0, 2 * math.pi); c.fill()   # nostrils shine
    c.set_source_rgb(0.08, 0.05, 0.04); c.arc(66, -16, 6.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(68, -18, 2.2, 0, 2 * math.pi); c.fill()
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
