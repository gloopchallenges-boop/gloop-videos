"""2026-12-27 v2 — ITEMS LEFT – COCONUTS LEFT: the GIANT BARRACUDA (night reskin of 2026-12-25 v7 seal, normal style:
no card/streak/CTA). Tropical mangrove lagoon at night; a giant barracuda leaps out of the water to knock floating giant
coconuts away (some aimed near him). Walls: mossy mangrove-root banks. Gloop is a passive rigid ball; 3 landings sink a
coconut; falling through a gap = fail (soaked & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant barracuda'
SEED = int(os.environ.get('SEED', 19))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT BARRACUDA?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SPLASH!'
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
    bx = bar(c, n / NB, f'COCONUTS LEFT: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_icon(c, 0, -8, 0.9); c.restore()
S.draw_bar = draw_bar




def draw_duck(c, x, y, s, wet, i=0):   # a floating giant coconut (brown hairy husk, three eyes), lower part under water; wet -> darker
    c.save(); c.translate(x, y); c.scale(s * 0.9, s * 0.9); dk = 1 - 0.3 * wet
    def col(h): return [v * dk for v in rgb(h)]
    c.translate(0, -14)
    c.set_source_rgb(*col('#6a4428')); c.save(); c.scale(52, 46); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*col('#80553a')); c.save(); c.translate(-12, -10); c.scale(32, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*col('#4a2e1a')); c.set_line_width(3)
    for k in range(9):   # husk fibres
        a_ = -2.6 + k * 0.33; c.move_to(40 * math.cos(a_), 36 * math.sin(a_)); c.line_to(50 * math.cos(a_ + 0.12), 44 * math.sin(a_ + 0.12)); c.stroke()
    c.set_source_rgb(*col('#2e1c10'))
    for (dx, dy) in ((-12, -30), (0, -38), (12, -30)): c.arc(dx, dy, 5, 0, 2 * math.pi); c.fill()
    if i >= 0: c.set_source_rgba(0.04, 0.16, 0.18, 0.5); c.rectangle(-58, 26, 116, 30); c.fill()
    c.restore()

def draw_icon(c, x, y, s):   # coconut icon for the header
    c.save(); c.translate(x, y); c.scale(s * 0.7, s * 0.7); draw_duck(c, 0, 0, 1, 0, -1); c.restore()

STARS7 = [(rng.uniform(0, W), rng.uniform(HEAD + 40, 860), rng.uniform(1.4, 2.6)) for _ in range(34)]
def mangrove(c, x, base, h, col):
    c.set_source_rgb(*rgb(col)); c.set_line_width(7)
    for k in range(-3, 4):   # stilt roots
        c.move_to(x, base - h * 0.35); c.curve_to(x + k * 14, base - h * 0.2, x + k * 30, base - h * 0.1, x + k * 36, base); c.stroke()
    c.rectangle(x - 9, base - h * 0.75, 18, h * 0.42); c.fill()
    for (dx, dy, rr) in ((-h * 0.22, -h * 0.78, h * 0.2), (h * 0.2, -h * 0.8, h * 0.19), (0, -h * 0.95, h * 0.24), (-h * 0.05, -h * 0.72, h * 0.18)):
        c.arc(x + dx, base + dy, rr, 0, 2 * math.pi); c.fill()
FIRE = [(rng.uniform(80, 1000), rng.uniform(1000, 1180), rng.uniform(0, 6)) for _ in range(14)]
def draw_bg(c, t):   # tropical mangrove lagoon at night: moon, stars, far palm island, mangroves, stilt hut with a lit window, fireflies
    c.set_source_rgb(*rgb('#0f1a2a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r) in STARS7: c.set_source_rgba(1, 1, 0.95, 0.35 + 0.25 * math.sin(t * 2 + x)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8e4d4')); c.arc(250, 560, 50, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#0f1a2a')); c.arc(272, 548, 44, 0, 2 * math.pi); c.fill()   # crescent
    c.set_source_rgb(*rgb('#1c2c3a')); c.move_to(560, 1010); c.curve_to(640, 940, 820, 930, 940, 1010); c.close_path(); c.fill()   # far island
    for (px, ph) in ((700, 130), (800, 110)):
        c.set_source_rgb(*rgb('#1c2c3a')); c.set_line_width(8); c.move_to(px, 980); c.curve_to(px + 10, 980 - ph * 0.5, px + 20, 980 - ph * 0.8, px + 14, 980 - ph); c.stroke()
        for a_ in (-2.6, -2.0, -1.2, -0.5, 0.2):
            c.move_to(px + 14, 980 - ph); c.curve_to(px + 14 + 40 * math.cos(a_), 980 - ph + 30 * math.sin(a_) - 10, px + 14 + 70 * math.cos(a_), 980 - ph + 50 * math.sin(a_) + 20, px + 14 + 80 * math.cos(a_), 980 - ph + 60 * math.sin(a_) + 40); c.stroke()
    for (mx, mh, col) in ((60, 300, '#1a2e2a'), (200, 260, '#1e3430'), (960, 320, '#1a2e2a'), (1060, 260, '#1e3430')): mangrove(c, mx, 1210, mh, col)
    hx = 420   # stilt hut over the water
    c.set_source_rgb(*rgb('#3a2c22'))
    for px in (hx - 80, hx - 20, hx + 40, hx + 100): c.rectangle(px - 5, 1080, 10, 130); c.fill()
    c.rectangle(hx - 110, 1070, 240, 14); c.fill()
    c.set_source_rgb(*rgb('#4a3628')); c.rectangle(hx - 80, 960, 180, 110); c.fill()
    c.set_source_rgb(*rgb('#5a4a30')); c.move_to(hx - 120, 970); c.line_to(hx + 10, 880); c.line_to(hx + 140, 970); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e0b860')); c.rectangle(hx - 50, 990, 44, 40); c.fill()
    c.set_source_rgb(*rgb('#2a2018')); c.rectangle(hx + 30, 1000, 40, 70); c.fill()
    for (fx, fy, ph) in FIRE:
        a_ = 0.5 + 0.5 * math.sin(t * 3 + ph)
        c.set_source_rgba(0.85, 0.95, 0.5, 0.25 + 0.6 * a_); c.arc(fx + 14 * math.sin(t * 0.8 + ph), fy + 10 * math.cos(t + ph), 3.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#102a34')); c.rectangle(0, 1210, W, H - 1210); c.fill()   # lagoon water at night
    c.set_source_rgba(0.9, 0.88, 0.7, 0.16)   # moon glitter
    for k in range(6): c.rectangle(250 + 20 * math.sin(t + k) - 40 + k * 6, 1230 + k * 12, 80 - k * 10, 3); c.fill()
    c.set_source_rgb(*rgb('#14323c')); c.rectangle(0, 1262, W, H - 1262); c.fill()
    c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # mossy mangrove-root banks = walls
        top = 1270
        c.set_source_rgb(*rgb('#3a3228')); c.rectangle(xa - 20 * (1 - side), top, xb - xa + 20, H - top); c.fill()
        c.set_source_rgb(*rgb('#2a241c')); c.set_line_width(9)
        for k in range(5):
            xx = xa + (k + 0.5) * (xb - xa) / 5; c.move_to(xx, top); c.curve_to(xx - 14, top + 200, xx + 14, top + 400, xx - 6, H); c.stroke()
        c.set_source_rgb(*rgb('#3e5a34')); rrect(c, xa - 24, top - 16, xb - xa + 40, 28, 12); c.fill()
        c.set_source_rgb(*rgb('#4a6a3c'))
        for k in range(4): c.arc(xa + 10 + k * (xb - xa) / 3.5, top - 14, 12, math.pi, 2 * math.pi); c.fill()

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant barracuda: long slim silver body, dark bars, forked tail, underbite with teeth
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    body, dark, belly = rgb('#9aa8b4'), rgb('#4a5a6a'), rgb('#d4dce2')
    wag = math.sin(t * 12) * 0.25
    c.save(); c.translate(-128, 0); c.rotate(wag); c.set_source_rgb(*dark)   # forked tail
    c.move_to(6, -6); c.curve_to(-14, -14, -30, -36, -40, -48); c.curve_to(-30, -20, -26, -6, -20, 0); c.curve_to(-26, 6, -30, 20, -40, 48); c.curve_to(-30, 36, -14, 14, 6, 6); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*body); c.move_to(-130, 0); c.curve_to(-100, -30, 0, -36, 80, -30); c.curve_to(120, -26, 150, -12, 158, -4)
    c.line_to(160, 10); c.curve_to(130, 26, 90, 32, 60, 32); c.curve_to(-10, 36, -100, 28, -130, 0); c.fill()
    c.set_source_rgb(*belly); c.move_to(-100, 12); c.curve_to(-20, 32, 60, 32, 140, 14); c.curve_to(80, 26, 0, 30, -60, 24); c.close_path(); c.fill()
    c.set_source_rgb(*dark)
    for k in range(6):   # dark bars
        bx0 = -80 + k * 28; c.move_to(bx0, -28 + abs(k - 2.5) * 0.8); c.line_to(bx0 + 10, -28); c.line_to(bx0 + 6, 0); c.line_to(bx0 - 4, 0); c.close_path(); c.fill()
    c.move_to(-30, -32); c.line_to(-14, -52); c.line_to(4, -34); c.close_path(); c.fill()   # dorsal fin
    c.move_to(-70, -26); c.line_to(-56, -40); c.line_to(-44, -28); c.close_path(); c.fill()
    c.save(); c.translate(70, 18); c.rotate(0.6 + 0.2 * math.sin(t * 9)); c.move_to(0, 0); c.curve_to(-10, 10, -26, 16, -36, 14); c.curve_to(-24, 4, -12, -2, 0, -4); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(3); c.move_to(108, 6 + 4 * chomp); c.line_to(160, 6 + 2 * chomp); c.stroke()   # mouth line
    c.set_source_rgb(1, 1, 1)
    for k in range(5): tx = 116 + k * 9; c.move_to(tx, 6 + 3 * chomp); c.line_to(tx + 4, -3 + 3 * chomp); c.line_to(tx + 8, 6 + 3 * chomp); c.close_path(); c.fill()   # teeth
    c.set_source_rgb(*rgb('#f0e080')); c.arc(118, -12, 10, 0, 2 * math.pi); c.fill()   # yellow eye
    c.set_source_rgb(0.06, 0.05, 0.06); c.arc(120, -12, 5.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(4); c.move_to(106, -24); c.line_to(130, -20); c.stroke()   # grumpy brow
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
