"""2026-12-14 v3 — ITEMS LEFT – ICE BLOCKS LEFT: the GIANT NARWHAL (STYLE-TEST video: sunny arctic bay with pastel
fishing houses and icebergs, rule+question card, streak badge, subscribe outro; based on 2026-12-12 v1 platypus, watermelons ->
floating ice blocks, platypus -> narwhal). Gloop is a passive rigid ball (Ball) bouncing on a row of 10 floating ice blocks
between two snowy stacks of painted crates. Every landing pushes the block under him lower (3 landings = it sinks); a giant
narwhal leaps out of the bay at seeded-random blocks (some aimed near him) and knocks the block away as it lands — a narwhal
that touches Gloop mid-leap (body or tusk) bounces off him (real momentum transfer) and misses. If his bounce comes down over
a gap wider than him he drops into the bay (= fail). Timer ends with him still on the ice = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant narwhal'
SEED = int(os.environ.get('SEED', 7))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT NARWHAL?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'SPLASH!'
S.CARD = ['Leaps and bounces *SINK* the ice', 'Will *1 BLOCK* be left?']; S.STREAK = int(os.environ.get('STREAK', 1)); S.CTA = True; S.FAIL_SIZE = 150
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
            for (u, pr) in ((-120, 16), (-90, 22), (-60, 30), (-30, 36), (0, 38), (30, 38), (60, 34), (110, 7), (150, 6), (185, 5)):   # flukes, body, head, tusk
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
    bx = bar(c, n / NB, f'ICE BLOCKS: {n}', rgb('#7dff8a') if n > 6 else (rgb('#ffd84a') if n > 2 else rgb('#ff4d4d')), 0.15 if recent else 0, bw=660, x_off=36)
    c.save(); c.translate(bx - 52, 240); draw_icon(c, 0, -8, 0.9); c.restore()
S.draw_bar = draw_bar




def draw_duck(c, x, y, s, wet, i=0):   # a floating ice block, half under water; wet -> bluer/darker
    c.save(); c.translate(x, y); c.scale(s, s); dk = 1 - 0.18 * wet
    c.set_source_rgb(*[v * dk for v in rgb('#bfe6f6')]); rrect(c, -38, -22, 76, 64, 10); c.fill()
    c.set_source_rgb(*[v * dk for v in rgb('#eaf8ff')]); rrect(c, -38, -22, 76, 18, 8); c.fill()   # snowy top
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4); c.move_to(-26, 6); c.line_to(-14, 22); c.stroke(); c.move_to(18, 2); c.line_to(26, 12); c.stroke()   # shine
    c.set_source_rgba(0.35, 0.6, 0.8, 0.35); c.rectangle(-38, 20, 76, 22); c.fill()
    c.restore()

def draw_icon(c, x, y, s):   # ice cube icon for the header
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*rgb('#bfe6f6')); rrect(c, -26, -22, 52, 48, 8); c.fill()
    c.set_source_rgb(*rgb('#eaf8ff')); rrect(c, -26, -22, 52, 14, 6); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(4); c.move_to(-14, 0); c.line_to(-6, 12); c.stroke()
    c.restore()

clouds = [(rng.uniform(0, W), rng.uniform(520, 700), rng.uniform(0.7, 1.1), rng.uniform(8, 16)) for _ in range(3)]
BIRDS = [(rng.uniform(0, W), rng.uniform(450, 700), rng.uniform(25, 45), rng.random() * 6) for _ in range(3)]
def draw_bg(c, t):   # sunny arctic bay: soft sky, pastel snowy mountains, colorful fishing houses, icebergs, deep blue water
    c.set_source_rgb(*rgb('#8cd0f4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#cfeefc')); c.rectangle(0, 880, W, 340); c.fill()
    c.set_source_rgb(*rgb('#fffbe8')); c.arc(860, 580, 50, 0, 2 * math.pi); c.fill()
    for (x0, x1, top, col) in ((-80, 520, 860, '#b8a8dc'), (380, 1160, 900, '#a0b8e4')):   # pastel mountains with snow caps
        mx = (x0 + x1) / 2
        c.set_source_rgb(*rgb(col)); c.move_to(x0, 1120); c.line_to(mx, top); c.line_to(x1, 1120); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#ffffff')); c.move_to(mx, top); c.line_to(mx + (x1 - mx) * 0.3, top + (1120 - top) * 0.3); c.line_to(mx + 20, top + 60); c.line_to(mx - 30, top + 80)
        c.line_to(mx - (mx - x0) * 0.3, top + (1120 - top) * 0.3); c.close_path(); c.fill()
    for (x, y, sc, v) in clouds:
        xx = (x + v * t) % (W + 300) - 150; c.set_source_rgba(1, 1, 1, 0.92)
        for (dx, dy, rr) in ((0, 0, 40), (40, -16, 48), (86, 0, 38)): c.arc(xx + dx * sc, y + 60 + dy * sc, rr * sc, 0, 2 * math.pi); c.fill()
    for (x, y, sp, ph) in BIRDS:
        xx = (x + t * sp) % (W + 100) - 50; yy = y + 120 + 8 * math.sin(t + ph); fl = 10 * math.sin(t * 6 + ph)
        c.set_source_rgb(0.25, 0.3, 0.38); c.set_line_width(4); c.move_to(xx - 22, yy - fl); c.curve_to(xx - 10, yy - 12, xx - 4, yy - 6, xx, yy); c.curve_to(xx + 4, yy - 6, xx + 10, yy - 12, xx + 22, yy - fl); c.stroke()
    c.set_source_rgb(*rgb('#f2f8fc')); c.rectangle(0, 1110, W, 100); c.fill()   # snowy far shore
    for k, (hx, col) in enumerate(((140, '#e0504a'), (250, '#f07ab0'), (360, '#4a8ad8'), (640, '#58b070'), (760, '#e0504a'), (880, '#9a6ad0'))):   # colorful fishing houses
        c.set_source_rgb(*rgb(col)); c.rectangle(hx - 42, 1110, 84, 70); c.fill()
        c.set_source_rgb(*rgb('#ffffff')); c.move_to(hx - 54, 1114); c.line_to(hx, 1066); c.line_to(hx + 54, 1114); c.close_path(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.85); c.rectangle(hx - 24, 1130, 18, 18); c.fill(); c.rectangle(hx + 8, 1130, 18, 18); c.fill()
    c.set_source_rgb(*rgb('#2a86c8')); c.rectangle(0, 1200, W, H - 1200); c.fill()   # deep blue bay water
    for (ix, iw, ih) in ((90, 150, 60), (520, 110, 44), (980, 170, 70)):   # small icebergs far back
        c.set_source_rgb(*rgb('#eaf8ff')); c.move_to(ix - iw / 2, 1218); c.line_to(ix - iw / 4, 1218 - ih); c.line_to(ix + iw / 6, 1218 - ih * 0.8); c.line_to(ix + iw / 2, 1218); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#bfe0f4')); c.move_to(ix + iw / 6, 1218 - ih * 0.8); c.line_to(ix + iw / 2, 1218); c.line_to(ix, 1218); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3294d4')); c.rectangle(0, 1258, W, H - 1258); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3)
    for yy in range(1300, H, 90):
        for x in range(0, W + 1, 30): (c.move_to if x == 0 else c.line_to)(x, yy + 6 * math.sin(x * 0.02 + t * 1.5 + yy))
        c.stroke()

def draw_rocks(c):
    for side, (xa, xb) in enumerate(((0, BERG_L), (BERG_R, W))):   # stacks of painted wooden crates with snow on top = walls
        top = 1270
        for k in range(6):
            yy = top + k * 110
            c.set_source_rgb(*rgb(('#e86a6a', '#4a8ad8', '#f0c040', '#58b070')[(k + 2 * side) % 4])); rrect(c, xa - 20 * (1 - side), yy, xb - xa + 20, 106, 10); c.fill()
            c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(5); c.rectangle(xa + 8, yy + 8, xb - xa - 16, 90); c.stroke()
            c.move_to(xa + 8, yy + 8); c.line_to(xb - 8, yy + 98); c.stroke()
        c.set_source_rgb(*rgb('#ffffff')); rrect(c, xa - 10, top - 22, xb - xa + 20, 30, 14); c.fill()
        for k in range(4): c.arc(xa + 14 + k * 28, top - 18, 16, 0, 2 * math.pi); c.fill()

def draw_pike_at(c, x, y, ang, t, chomp):   # the giant narwhal (side view: speckled grey-blue body, pale belly, flukes, long spiral tusk)
    c.save(); c.translate(x, y); c.rotate(ang)
    if math.cos(ang) < 0: c.scale(1, -1)   # keep the belly down
    body, dark, belly = rgb('#7f98b4'), rgb('#4e6680'), rgb('#e4ecf4')
    wag = math.sin(t * 12) * 0.14
    c.save(); c.translate(-80, 0); c.rotate(wag); c.set_source_rgb(*dark)   # tail flukes
    c.move_to(10, -8); c.curve_to(-20, -10, -40, -40, -62, -44); c.curve_to(-52, -18, -50, -6, -46, 0); c.curve_to(-50, 6, -52, 18, -62, 44); c.curve_to(-40, 40, -20, 10, 10, 8); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*body); c.save(); c.translate(-6, 0); c.scale(92, 38); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # long body
    c.set_source_rgb(*body); c.save(); c.translate(58, -2); c.scale(40, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # round head
    c.set_source_rgb(*belly); c.save(); c.translate(10, 16); c.scale(70, 16); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgb(*dark)
    for (sx, sy, rr) in ((-60, -18, 6), (-36, -26, 5), (-14, -20, 7), (10, -28, 5), (-48, -2, 5), (28, -16, 6), (-22, 0, 4)): c.arc(sx, sy, rr, 0, 2 * math.pi); c.fill()   # speckles
    c.save(); c.translate(10, 22); c.rotate(0.5 + 0.2 * math.sin(t * 10)); c.scale(24, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # flipper
    c.set_source_rgb(*rgb('#f4ecd4'))   # long spiral tusk
    c.move_to(92, -10); c.line_to(190, -16); c.line_to(92, -2); c.close_path(); c.fill()
    c.set_source_rgba(0.6, 0.55, 0.4, 0.8); c.set_line_width(2)
    for k in range(6): xx = 100 + k * 15; c.move_to(xx, -10 - k * 0.6); c.line_to(xx + 8, -4 - k * 0.6); c.stroke()
    c.set_source_rgb(0.08, 0.06, 0.1); c.arc(70, -10, 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(72, -12, 2.2, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(3); c.arc(80, 6, 10 + 4 * chomp, 0.2, 1.3); c.stroke()   # smile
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
