"""2026-12-29 v1 — ITEMS LEFT – PLUMS LEFT: the GIANT CARP (reskin of 2026-12-27 v2 barracuda, normal style:
no card/streak/CTA). Old town canal at night under an arched stone bridge; a giant carp leaps out of the water to knock
floating giant plums away (some aimed near him). Walls: stone quay walls. Gloop is a passive rigid ball; 3 landings
sink a plum; falling through a gap = fail (soaked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant carp'
SEED = int(os.environ.get('SEED', 2))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT CARP?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SPLASH!'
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
    bx = bar(c, n / NB, f'PLUMS LEFT: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_icon(c, 0, -8, 0.9); c.restore()
S.draw_bar = draw_bar




def draw_duck(c, x, y, s, wet, i=0):   # a floating giant plum (dusty purple skin, seam, little stem + leaf), lower part under water; wet -> darker
    c.save(); c.translate(x, y); c.scale(s * 0.9, s * 0.9); dk = 1 - 0.3 * wet
    def col(h): return [v * dk for v in rgb(h)]
    c.translate(0, -14)
    c.set_source_rgb(*col('#5c3a78')); c.save(); c.scale(48, 52); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*col('#7a5296')); c.save(); c.translate(-12, -12); c.scale(30, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*col('#432a5a')); c.set_line_width(4); c.move_to(6, -50); c.curve_to(22, -20, 22, 20, 8, 48); c.stroke()   # seam
    c.set_source_rgba(1, 1, 1, 0.12); c.save(); c.translate(-20, -22); c.scale(10, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*col('#5a3a1c')); c.rectangle(-3, -56, 6, 10); c.fill()   # stem
    c.set_source_rgb(*col('#4a8a3a')); c.move_to(2, -52); c.curve_to(14, -70, 34, -66, 38, -56); c.curve_to(26, -50, 12, -48, 2, -52); c.fill()   # leaf
    if i >= 0: c.set_source_rgba(0.06, 0.12, 0.2, 0.5); c.rectangle(-58, 26, 116, 30); c.fill()
    c.restore()

def draw_icon(c, x, y, s):   # plum icon for the header
    c.save(); c.translate(x, y); c.scale(s * 0.7, s * 0.7); draw_duck(c, 0, 0, 1, 0, -1); c.restore()

STARS7 = [(rng.uniform(0, W), rng.uniform(HEAD + 40, 760), rng.uniform(1.4, 2.6)) for _ in range(30)]
HOUSES = [(-20, 230, 560, '#2a2a3a', '#3a3040'), (210, 190, 640, '#302838', '#40303a'), (400, 240, 520, '#28303c', '#383848'), (640, 200, 600, '#2e2a36', '#3e3442'), (840, 260, 540, '#2a2e38', '#3a3c46')]
WIN = [(hx + 30 + col * 60, top + 60 + row * 90, (hi * 7 + col * 3 + row * 5) % 4 == 0) for hi, (hx, hw, top, _, _) in enumerate(HOUSES) for col in range(int((hw - 40) // 60)) for row in range(4)]
def draw_bg(c, t):   # old town canal at night: tall gabled houses with a few lit windows, an arched stone bridge, moon, stars, street lamps
    c.set_source_rgb(*rgb('#121a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r) in STARS7: c.set_source_rgba(1, 1, 0.95, 0.3 + 0.25 * math.sin(t * 2 + x)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8e4d4')); c.arc(860, 500, 46, 0, 2 * math.pi); c.fill()
    for (hx, hw, top, col, roof) in HOUSES:
        c.set_source_rgb(*rgb(col)); c.rectangle(hx, top, hw, 1180 - top); c.fill()
        c.set_source_rgb(*rgb(roof)); c.move_to(hx - 6, top + 4); c.line_to(hx + hw / 2, top - 90); c.line_to(hx + hw + 6, top + 4); c.close_path(); c.fill()   # gable
    for (wx, wy, lit) in WIN:
        if wy > 1120: continue
        c.set_source_rgb(*(rgb('#e8c070') if lit else rgb('#1a1e2a'))); c.rectangle(wx, wy, 30, 46); c.fill()
    c.set_source_rgb(*rgb('#3a3a44')); c.rectangle(0, 1150, W, 40); c.fill()   # far quay
    c.set_source_rgb(*rgb('#2e2e38'))   # arched stone bridge across the canal
    c.move_to(0, 980); c.line_to(W, 980); c.line_to(W, 1210); c.line_to(860, 1210); c.curve_to(820, 1060, 260, 1060, 220, 1210); c.line_to(0, 1210); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a3a46')); c.rectangle(0, 966, W, 18); c.fill()
    c.set_source_rgb(*rgb('#26262e'))
    for k in range(0, W, 60): c.rectangle(k + 10, 938, 12, 30); c.fill()   # balustrade
    c.rectangle(0, 930, W, 10); c.fill()
    for lx in (140, 940):   # street lamps on the bridge
        c.set_source_rgb(*rgb('#1e1e24')); c.rectangle(lx - 4, 830, 8, 110); c.fill()
        c.set_source_rgb(*rgb('#f0d890')); c.arc(lx, 822, 13, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#10202e')); c.rectangle(0, 1210, W, H - 1210); c.fill()   # canal water
    c.set_source_rgba(0.95, 0.85, 0.55, 0.14)   # lamp + window reflections
    for (rx, k0) in ((140, 0), (940, 1), (520, 2)):
        for k in range(5): c.rectangle(rx - 30 + 14 * math.sin(t + k + k0) + k * 4, 1226 + k * 10, 60 - k * 9, 3); c.fill()
    c.set_source_rgb(*rgb('#122838')); c.rectangle(0, 1262, W, H - 1262); c.fill()
    c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # stone quay walls with mooring rings = walls
        top = 1270
        c.set_source_rgb(*rgb('#4a4650')); c.rectangle(xa - 20 * (1 - side), top, xb - xa + 20, H - top); c.fill()
        c.set_source_rgb(*rgb('#36333c')); c.set_line_width(4)
        for k, yy in enumerate(range(top + 60, H, 70)):
            c.move_to(xa, yy); c.line_to(xb, yy); c.stroke()
            xx = xa + (xb - xa) * (0.35 if k % 2 else 0.7); c.move_to(xx, yy - 70); c.line_to(xx, yy); c.stroke()
        c.set_source_rgb(*rgb('#5a5662')); rrect(c, xa - 24, top - 16, xb - xa + 40, 28, 8); c.fill()
        c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(5); c.arc((xa + xb) / 2, top + 40, 14, 0, 2 * math.pi); c.stroke()   # mooring ring

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant carp: chunky bronze body, big scales, barbels, round pouty mouth
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    body, dark, belly = rgb('#b08a3a'), rgb('#6a5020'), rgb('#e0c880')
    wag = math.sin(t * 12) * 0.25
    c.save(); c.translate(-118, 0); c.rotate(wag); c.set_source_rgb(*dark)   # forked tail
    c.move_to(6, -8); c.curve_to(-14, -20, -30, -44, -44, -52); c.curve_to(-34, -20, -30, -6, -22, 0); c.curve_to(-30, 6, -34, 20, -44, 52); c.curve_to(-30, 44, -14, 20, 6, 8); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*body); c.move_to(-122, 0); c.curve_to(-90, -52, 40, -62, 110, -34); c.curve_to(140, -22, 156, -8, 158, 4)
    c.curve_to(150, 26, 110, 42, 60, 44); c.curve_to(-20, 48, -100, 32, -122, 0); c.fill()
    c.set_source_rgb(*belly); c.move_to(-90, 20); c.curve_to(-20, 46, 70, 46, 140, 20); c.curve_to(80, 36, 0, 40, -60, 32); c.close_path(); c.fill()
    c.set_source_rgba(*dark, 0.55); c.set_line_width(3)
    for row in range(3):   # big scales
        for k in range(6):
            sx = -70 + k * 28 + (row % 2) * 14; sy = -30 + row * 20
            c.arc(sx, sy, 13, -1.2, 1.2); c.stroke()
    c.set_source_rgb(*dark)
    c.move_to(-50, -46); c.curve_to(-30, -72, 10, -74, 40, -52); c.line_to(20, -48); c.close_path(); c.fill()   # dorsal fin
    c.save(); c.translate(70, 24); c.rotate(0.6 + 0.2 * math.sin(t * 9)); c.move_to(0, 0); c.curve_to(-10, 12, -28, 18, -38, 16); c.curve_to(-26, 4, -12, -2, 0, -4); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*rgb('#3a2a14')); c.arc(154, 6, 9 + 5 * chomp, 0, 2 * math.pi); c.fill()   # round pouty mouth
    c.set_source_rgb(*rgb('#c8a050')); c.set_line_width(4); c.arc(154, 6, 10 + 5 * chomp, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*dark); c.set_line_width(3.5)   # barbels
    c.move_to(146, 18); c.curve_to(150, 34, 140, 44, 132, 48); c.stroke()
    c.move_to(140, 14); c.curve_to(136, 30, 124, 36, 116, 38); c.stroke()
    c.set_source_rgb(*rgb('#f0e080')); c.arc(118, -14, 10, 0, 2 * math.pi); c.fill()   # eye
    c.set_source_rgb(0.06, 0.05, 0.06); c.arc(120, -14, 5.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(4); c.move_to(104, -28); c.line_to(130, -22); c.stroke()   # grumpy brow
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

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'left', LEFT[e], 'breaks', [(round(b[0] - S.T_START, 1), b[2][0]) for b in BREAKS if b[0] <= S.T_RES], 'safe_after', max(GYS[e:gi + 2]) < TOP - 20, 'defl', len(DEFL), 'dur', S.DUR); sys.exit()
    run(S, render)
