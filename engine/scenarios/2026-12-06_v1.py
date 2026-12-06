"""2026-12-06 v1 — ITEMS LEFT – BUOYS LEFT: the GIANT FLYING FISH (STYLE-TEST video: sunny Greek-island harbor, rule+question
card, streak badge, subscribe outro; based on 2026-12-04 v2). Gloop is a passive rigid ball (Ball) bouncing on a row of 10
floating harbor buoys between two white-washed harbor walls. Every landing pushes the buoy under him lower (3 landings = it
sinks); a giant flying fish leaps out of the harbor at seeded-random buoys (some aimed near him) and knocks the buoy away as it
lands — a fish that touches Gloop mid-leap bounces off him (real momentum transfer) and misses. If his bounce comes down over a
gap wider than him he drops into the harbor (= fail). Timer ends with him still on the buoys = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant flying fish'
SEED = int(os.environ.get('SEED', 7))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FLYING FISH?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'SPLASH!'
S.CARD = ['Leaps and bounces *SINK* buoys', 'Will *1 BUOY* be left?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True; S.FAIL_SIZE = 150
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
PR = 40   # koi body half-thickness; capsule along its axis (u = -70..70)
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
            for u in (-66, -33, 0, 33, 66):
                qx, qy = cx + ca * u, cy + sa * u
                if qy > POND + 10: continue   # that part is still under water
                d = math.hypot(bx - qx, by - qy)
                if best is None or d < best[0]: best = (d, qx, qy)
            if best is None: continue
            d, qx, qy = best
            if d < R + PR:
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
    if r['t'] - QF < S.T_RES: S.events.append([r['t'] - QF + 0.08, 'splash']); S.events.append([r['t'] - QF + 0.1, 'whoosh'])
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
    bx = bar(c, n / NB, f'BUOYS LEFT: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); c.rotate(-0.5); draw_duck(c, 0, 8, 0.62, 0, 1); c.restore()
S.draw_bar = draw_bar




BUOYC = ['#e84a5a', '#3a8ae0', '#2ab08a', '#9a6ae0', '#f06aa8']
def draw_duck(c, x, y, s, wet, i=0):   # a round floating harbor buoy (colored band + white stripes); wet -> lower & darker
    c.save(); c.translate(x, y); c.scale(s, s)
    dk = 1 - 0.22 * wet; col = rgb(BUOYC[i % 5])
    c.set_source_rgb(*[v * dk for v in col]); c.save(); c.translate(0, -8); c.scale(36, 28); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(0, -8); c.scale(36, 28); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.clip()
    c.set_source_rgb(*[v * dk for v in (0.97, 0.97, 0.95)])
    c.rectangle(-40, -16, 80, 10); c.fill(); c.rectangle(-40, 4, 80, 8); c.fill()
    c.reset_clip()
    c.set_source_rgb(*rgb('#2a3446')); rrect(c, -4, -50, 8, 16, 3); c.fill(); c.arc(0, -52, 6, 0, 2 * math.pi); c.fill()   # little mast + top
    c.set_source_rgba(1, 1, 1, 0.45); c.save(); c.translate(-14, -20); c.scale(7, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if wet > 0: c.set_source_rgba(0.15, 0.5, 0.7, 0.75); c.save(); c.translate(0, 16); c.scale(30 * wet + 6, 6 * wet + 2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()

GULLS = [(rng.uniform(0, W), rng.uniform(450, 700), rng.uniform(25, 45), rng.random() * 6) for _ in range(4)]
clouds = [(rng.uniform(0, W), rng.uniform(520, 700), rng.uniform(0.7, 1.1), rng.uniform(8, 16)) for _ in range(3)]
def draw_bg(c, t):
    c.set_source_rgb(*rgb('#7ec8f2')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()   # flat sunny sky
    c.set_source_rgb(*rgb('#b4e0f6')); c.rectangle(0, 860, W, 360); c.fill()
    c.set_source_rgb(*rgb('#fffbe8')); c.arc(900, 560, 52, 0, 2 * math.pi); c.fill()   # sun
    for (x, y, sc, v) in clouds:
        xx = (x + v * t) % (W + 300) - 150; c.set_source_rgba(1, 1, 1, 0.92)
        for (dx, dy, rr) in ((0, 0, 40), (40, -16, 48), (86, 0, 38)): c.arc(xx + dx * sc, y + dy * sc, rr * sc, 0, 2 * math.pi); c.fill()
    for (x, y, sp, ph) in GULLS:   # gulls
        xx = (x + t * sp) % (W + 100) - 50; yy = y + 8 * math.sin(t + ph); fl = 10 * math.sin(t * 6 + ph)
        c.set_source_rgb(0.25, 0.3, 0.38); c.set_line_width(4); c.move_to(xx - 22, yy - fl); c.curve_to(xx - 10, yy - 12, xx - 4, yy - 6, xx, yy); c.curve_to(xx + 4, yy - 6, xx + 10, yy - 12, xx + 22, yy - fl); c.stroke()
    # green hillside with white houses and blue domes
    c.set_source_rgb(*rgb('#8acb8a')); c.move_to(0, 1110); c.curve_to(200, 820, 520, 780, 760, 900); c.curve_to(900, 960, 1000, 1000, W, 1010); c.line_to(W, 1120); c.line_to(0, 1120); c.close_path(); c.fill()
    HOUSES = ((70, 1000, 90, 80), (180, 930, 80, 90), (280, 900, 100, 70), (400, 870, 80, 90), (500, 900, 90, 80), (620, 930, 80, 70), (720, 960, 90, 80), (840, 990, 80, 70), (950, 1010, 90, 70), (130, 1040, 100, 70), (330, 990, 90, 80), (560, 1000, 100, 70), (780, 1040, 90, 60))
    for k, (hx, hy, hw, hh) in enumerate(HOUSES):
        c.set_source_rgb(*rgb('#f8f6f0')); c.rectangle(hx, hy, hw, hh + 60); c.fill()
        c.set_source_rgb(*rgb('#3a6ac8' if k % 2 else '#4a8ae0'))
        if k % 3 == 0: c.arc(hx + hw / 2, hy, hw * 0.34, math.pi, 2 * math.pi); c.fill()
        else: c.rectangle(hx + hw * 0.3, hy + 20, hw * 0.22, 26); c.fill(); c.rectangle(hx + hw * 0.62, hy + 20, hw * 0.16, 26); c.fill()
    # little white sailboat
    sx = 700 + 30 * math.sin(t * 0.3)
    c.set_source_rgb(*rgb('#2a3a5a')); c.move_to(sx - 50, 1160); c.line_to(sx + 50, 1160); c.line_to(sx + 36, 1182); c.line_to(sx - 36, 1182); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.move_to(sx, 1060); c.line_to(sx, 1156); c.line_to(sx + 52, 1156); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#2a8ad0')); c.rectangle(0, 1180, W, H - 1180); c.fill()   # deep blue harbor
    c.set_source_rgb(*rgb('#3aa0e0')); c.rectangle(0, 1219, W, H - 1219); c.fill()
    c.set_source_rgba(1, 1, 1, 0.16); c.set_line_width(3)
    for yy in range(1280, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for (xa, xb, top) in ((0, BERG_L, 1300), (BERG_R, W, 1300)):   # white-washed stone harbor walls = walls
        for k in range(7):
            yy = top + k * 90
            c.set_source_rgb(*rgb('#d8d4cc' if k % 2 else '#e8e4dc')); rrect(c, xa - 30 + (k % 2) * 8, yy, xb - xa + 60, 86, 14); c.fill()
            c.set_source_rgba(0.3, 0.4, 0.5, 0.25); c.set_line_width(3); c.move_to(xa + (xb - xa) / 2 + (k % 2) * 20, yy + 4); c.line_to(xa + (xb - xa) / 2 + (k % 2) * 20, yy + 82); c.stroke()
        c.set_source_rgb(*rgb('#3a6ac8')); rrect(c, xa - 20, top - 14, xb - xa + 40, 26, 8); c.fill()   # blue painted edge
        c.set_source_rgb(*rgb('#2a3446')); c.rectangle((xa + xb) / 2 - 9, top - 50, 18, 40); c.fill(); c.arc((xa + xb) / 2, top - 52, 12, math.pi, 2 * math.pi); c.fill()   # bollard

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant flying fish (side view: blue back, silver belly, big wing fins)
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    wag = math.sin(t * 16) * 0.25; flap = 0.5 + 0.5 * math.sin(t * 18)
    c.set_source_rgb(*rgb('#2a4a9a'))
    c.save(); c.translate(-66, 0); c.rotate(wag)   # forked tail
    c.move_to(0, 0); c.line_to(-60, -40); c.line_to(-38, 0); c.line_to(-70, 34); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*rgb('#dfe8f2')); c.save(); c.scale(80, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # silver body
    c.set_source_rgb(*rgb('#2f5cb8')); c.save(); c.scale(80, 30); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # blue back
    c.set_source_rgba(0.55, 0.85, 0.95, 0.85)   # big translucent wing fins
    c.move_to(20, -4); c.curve_to(0, -60 - 40 * flap, -60, -90 - 30 * flap, -80, -70 - 30 * flap); c.curve_to(-50, -40, -20, -14, 20, -4); c.fill()
    c.set_source_rgba(0.45, 0.75, 0.9, 0.8); c.move_to(14, 10); c.curve_to(-10, 40 + 20 * flap, -50, 50 + 20 * flap, -60, 34); c.curve_to(-30, 24, -10, 14, 14, 10); c.fill()
    c.set_source_rgb(0.08, 0.06, 0.1); c.arc(58, -6, 7, 0, 2 * math.pi); c.fill()   # eye
    c.set_source_rgb(1, 1, 1); c.arc(60, -8, 2.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2a4a')); c.save(); c.translate(78, 6); c.scale(4 + 5 * chomp, 3 + 5 * chomp); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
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
    c.set_source_rgba(0.12, 0.5, 0.82, 0.62); c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, POND + 5 * math.sin(x * 0.03 + t * 2))
    c.line_to(W, H); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.10); c.set_line_width(3)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, POND + 5 * math.sin(x * 0.03 + t * 2))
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
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'left', LEFT[e], 'breaks', [(round(b[0] - S.T_START, 1), b[2][0]) for b in BREAKS if b[0] <= S.T_RES], 'defl', len(DEFL), 'dur', S.DUR); sys.exit()
    run(S, render)
