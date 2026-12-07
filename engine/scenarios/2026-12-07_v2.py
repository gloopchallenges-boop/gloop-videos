"""2026-12-07 v2 [STYLE] — RACE – GAP m: the GIANT BEACH BALL (bright style-test scene; based on 2026-12-01 v2 watermelon).
Gloop is a passive rigid ball (Ball) bouncing down a sunny pale-sand beach dune toward the sea (the slope carries him
forward — bounces reflect off the real ground slope). A giant striped beach ball rolls after him at a seeded-random,
surging speed. Tide pools kill his speed when he lands in them; small rocks deflect his bounces.
Header: SURVIVE timer + GAP bar. GAP 0 = rolled over (cartoony: he pops back up flat & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant beach ball'
SEED = int(os.environ.get('SEED', 4))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP OUTRUN'; S.HOOK2 = 'THE GIANT BEACH BALL?'; S.HOOK2_SIZE = 76; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 130
S.CARD = ['Tide pools *SLOW* Gloop down', 'Will the ball *CATCH* him?']; S.STREAK = int(os.environ.get('STREAK', 2)); S.CTA = True
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 12.5)); S.T_END = S.T_START + S.TL
R = 58; BR = 165; SLOPE = 0.07; L = 12000; PPM = 100.0; SX = 650   # Gloop's screen x (camera follows)
X0 = 900.0; GAP0 = 760.0
VB = (float(os.environ.get('VB0', 405)), float(os.environ.get('VB1', 530)))

class WTerrain:
    """World-length ground (rock floor, not soft)."""
    def __init__(self):
        self.xs = np.arange(L + 1, dtype=float); self.h = 1600 + SLOPE * self.xs; self.soft = False
        self.rocks = []
        x = X0 + 500
        while x < L - 400:
            x += rng.uniform(450, 1100); a = rng.uniform(12, 20); w = rng.uniform(45, 70)
            self.rocks.append((x, a, w)); self.h -= a * np.exp(-((self.xs - x) / w) ** 2)
        self.base = 1600
    def y(self, x):
        x = clamp(x, 0, L - 1); i = int(x); f = x - i
        return self.h[i] * (1 - f) + self.h[i + 1] * f
    def slope(self, x, d=30): return (self.y(x + d) - self.y(x - d)) / (2 * d)
    def dig(self, *a): pass
TER = WTerrain()
MUD = []; x = X0 + 700
while x < L - 400:
    x += rng.uniform(700, 1400); w = rng.uniform(150, 230)
    if all(abs(x - rx) > w / 2 + 80 for rx, _, _ in TER.rocks): MUD.append((x - w / 2, x + w / 2))
def brt(t): return BR
def in_mud(x): return any(a <= x <= b for a, b in MUD)

SEGS = []; t = 0.0
while t < 40: d = rng.uniform(0.7, 1.8); SEGS.append((t, rng.uniform(*VB))); t += d
def vb_target(t):
    v = SEGS[0][1]
    for (t0, vv) in SEGS:
        if t0 <= t: v = vv
    return v

N0 = int(30 * FPS); GX, GYS, BX, GAP, CAMX, CAMY = [], [], [], [], [], []
ball = Ball(X0, TER, R=R, seed=SEED, vx=380, hop=rng.uniform(210, 250), xmin=-1e9, xmax=1e9)
bx = X0 - GAP0; bv = 420.0; T_FAIL = None; SPL = []; nl = 0; MUDHITS = 0
camx = X0 - SX; camy = 0.0; FREEZE = None
for f in range(N0):
    t = f / FPS
    bv += (vb_target(t) - bv) * 2.0 / FPS
    bx += bv / FPS
    if T_FAIL is None:
        ball.step(t)
        while nl < len(ball.landings):
            tl, xl, imp = ball.landings[nl]; nl += 1
            if in_mud(xl):
                ball.vx *= 0.5; SPL.append((tl, xl))
                if S.T_START <= tl < S.T_END: MUDHITS += 1
        gap = (ball.x - R * 0.85) - (bx + brt(t) * 0.92)
        if S.T_START <= t < S.T_END and gap <= 0: T_FAIL = t; FX = ball.x
        if t < S.T_START and gap < 120: bx = ball.x - R * 0.85 - brt(t) * 0.92 - 120   # boulder can't matter before the start
    gap = (ball.x - R * 0.85) - (bx + brt(t) * 0.92)
    GX.append(ball.x); GYS.append(ball.y); BX.append(bx); GAP.append(max(0.0, gap) / PPM if T_FAIL is None or t < T_FAIL else 0.0)
    if T_FAIL is None and (FREEZE is None):
        camx += ((ball.x - SX) - camx) * 0.18; camy += ((TER.y(ball.x) - 1600) - camy) * 0.12
    CAMX.append(camx); CAMY.append(camy)
    if f == int((S.T_END + 1.3) * FPS) or (T_FAIL is not None and FREEZE is None): FREEZE = t
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, 1400)
END = S.END = Ending(S)
# camera follows Gloop until the claw grabs him (win) / until the boulder flattens him (fail)
fz = int(END.T_GRAB * FPS) if not T_FAIL else int(T_FAIL * FPS)
for i in range(fz, len(CAMX)): CAMX[i] = CAMX[fz]; CAMY[i] = CAMY[fz]
gi = min(int(END.T_GRAB * FPS), N0 - 1)
if T_FAIL:
    fi0 = int(T_FAIL * FPS); FY = TER.y(FX) - R
    S.GRAB = (FX - CAMX[fi0], FY - CAMY[fi0])
    POP = next((i / FPS - T_FAIL for i in range(fi0, N0) if BX[i] - brt(i / FPS) > FX + R * 1.3), 1.2) + 0.15
else:
    S.GRAB = (GX[gi] - CAMX[gi], GYS[gi] - CAMY[gi])
S.events = [[0.0, 'rumble', 1.5]]
for (t0, v) in SEGS:
    if 0 < t0 < S.T_RES + 1: S.events.append([t0, 'rumble', 1.0]); S.events.append([t0 + 0.1, 'creak'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.3: S.events.append([tl, 'hop'])
for (ts, xs) in SPL:
    if ts < S.T_RES + 1.3: S.events.append([ts, 'thump', 0.5])
if T_FAIL: S.events += [[T_FAIL, 'crash'], [T_FAIL + 0.05, 'thump', 1.0], [T_FAIL + POP, 'pop']]
S.AMB = {'drone': 42, 'rumble': 0.06}

COLS = ['#e8424a', '#ffffff', '#3a7ae0', '#ffd23a', '#ffffff', '#3ab07a']
def ball_icon(c, x, y, r):
    c.set_source_rgb(0, 0, 0); c.arc(x, y, r + 5, 0, 2 * math.pi); c.fill()
    for k in range(6):
        c.set_source_rgb(*rgb(COLS[k])); c.move_to(x, y); c.arc(x, y, r, k * math.pi / 3, (k + 1) * math.pi / 3); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(x, y, r * 0.25, 0, 2 * math.pi); c.fill()
def draw_bar(c, t, f):
    g = GAP[f]; p = clamp(g / (GAP0 / PPM), 0, 1)
    bx_ = bar(c, p, f'GAP {g:.1f} m', good_bad_col(p), 0, bw=620, x_off=40)
    ball_icon(c, bx_ - 50, 231, 19)
S.draw_bar = draw_bar

# ---- bright sunny beach dune running down to the sea (style-test scene) ----
PALMS = [x for x in range(300, L, 760)]
def palm(c, x, y, h):
    c.set_source_rgb(*rgb('#a07850')); c.set_line_width(h * 0.07); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y); c.curve_to(x + h * 0.05, y - h * 0.4, x + h * 0.15, y - h * 0.7, x + h * 0.1, y - h); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    tx, ty = x + h * 0.1, y - h
    c.set_source_rgb(*rgb('#2f9a5a'))
    for a in (-2.8, -2.2, -1.6, -1.0, -0.35):
        c.save(); c.translate(tx, ty); c.rotate(a); c.move_to(0, -8); c.curve_to(h * 0.2, -h * 0.12, h * 0.36, -h * 0.02, h * 0.42, h * 0.1); c.curve_to(h * 0.3, h * 0.02, h * 0.16, 0, 0, 8); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*rgb('#6a4a30')); c.arc(tx - 6, ty + 10, h * 0.03, 0, 2 * math.pi); c.fill(); c.arc(tx + 12, ty + 12, h * 0.03, 0, 2 * math.pi); c.fill()
UMBR = [x for x in range(700, L, 540)]
UCOL = ['#e86a9a', '#3a9ae0', '#9a7ae0', '#3ab07a']
def draw_world(c, t, f):
    cx, cy = CAMX[f], CAMY[f]
    c.set_source_rgb(*rgb('#7ccaf4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#fff6d6')); c.arc(860, 500, 54, 0, 2 * math.pi); c.fill()
    for (cx0, cy0, s) in ((180, 540, 1.0), (620, 650, 0.75)):
        x = (cx0 - cx * 0.03) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for (dx, dy, r) in ((0, 0, 48), (50, -18, 56), (105, 0, 44), (50, 14, 46)): c.arc(x + dx * s, cy0 + dy * s, r * s, 0, 2 * math.pi); c.fill()
    # the sea far below (parallax 0.05) with a little sailboat and an island
    sy = 900 - cy * 0.1
    c.set_source_rgb(*rgb('#2a8ac8')); c.rectangle(0, sy, W, H); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4)
    for k in range(6):
        xx = (k * 210 - cx * 0.06 + 40 * math.sin(t + k)) % (W + 200) - 100; c.move_to(xx, sy + 30 + k * 22); c.line_to(xx + 70, sy + 30 + k * 22); c.stroke()
    ix = (700 - cx * 0.05) % (W + 500) - 250
    c.set_source_rgb(*rgb('#4aa86a')); c.save(); c.translate(ix, sy + 4); c.scale(130, 50); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
    bx = (250 - cx * 0.08) % (W + 300) - 150
    c.set_source_rgb(1, 1, 1); c.move_to(bx, sy - 10); c.line_to(bx, sy - 90); c.line_to(bx + 50, sy - 10); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#c8464a')); c.move_to(bx - 30, sy - 8); c.line_to(bx + 60, sy - 8); c.line_to(bx + 48, sy + 6); c.line_to(bx - 20, sy + 6); c.close_path(); c.fill()
    # far pale dunes (parallax 0.15 / 0.3)
    for (par, base, amp, fr, col) in ((0.15, 1080, 90, 0.0035, '#ecdcb4'), (0.3, 1220, 80, 0.005, '#e4d0a2')):
        c.set_source_rgb(*rgb(col)); c.move_to(0, H)
        for x in range(0, W + 41, 40):
            wx = x + cx * par; c.line_to(x, base - cy * (par + 0.05) - amp * (0.5 + 0.5 * math.sin(wx * fr)))
        c.line_to(W, H); c.close_path(); c.fill()
    for (par, step, base) in ((0.45, 170, 1380),):   # beach-grass tufts
        for i in range(int((cx * par) // step) - 1, int((cx * par + W) // step) + 2):
            sx_ = i * step - cx * par + (i * 37) % 60; yy = base - cy * (par + 0.1)
            c.set_source_rgb(*rgb('#6aa86a')); c.set_line_width(6)
            for k in (-2, -1, 0, 1, 2): c.move_to(sx_, yy); c.line_to(sx_ + k * 12, yy - 50 + abs(k) * 10); c.stroke()
    for tx in PALMS:
        sx_ = tx - cx
        if -300 < sx_ < W + 300: palm(c, sx_, TER.y(tx) - cy + 6, 470)
    # striped beach umbrellas along the slope
    for k, ux in enumerate(UMBR):
        sx_ = ux - cx
        if -120 < sx_ < W + 120:
            gy = TER.y(ux) - cy; c.set_source_rgb(*rgb('#e8e8ee')); c.rectangle(sx_ - 4, gy - 170, 8, 174); c.fill()
            col = UCOL[k % 4]
            for j in range(4):
                c.set_source_rgb(*rgb(col if j % 2 == 0 else '#ffffff'))
                c.move_to(sx_, gy - 205); c.arc(sx_, gy - 150, 75, math.pi + j * math.pi / 4, math.pi + (j + 1) * math.pi / 4); c.close_path(); c.fill()
    # pale sand slope
    x0 = int(max(0, cx - 20)); x1 = int(min(L - 1, cx + W + 20))
    c.move_to(x0 - cx, H + 10)
    for x in range(x0, x1 + 1, 6): c.line_to(x - cx, TER.h[x] - cy)
    c.line_to(x1 - cx, H + 10); c.close_path(); c.set_source_rgb(*rgb('#f2e4c2')); c.fill()
    c.set_source_rgb(*rgb('#fbf2dc')); c.set_line_width(12)
    for x in range(x0, x1 + 1, 6): (c.move_to if x == x0 else c.line_to)(x - cx, TER.h[x] - cy + 4)
    c.stroke()
    c.set_source_rgba(0.75, 0.62, 0.42, 0.22); c.set_line_width(5)   # wind ripples
    for dy in (70, 150, 240):
        for wx in range((x0 // 160) * 160, x1, 160):
            yy = 1600 + SLOPE * wx - cy + dy; c.move_to(wx - cx, yy); c.curve_to(wx - cx + 30, yy - 8, wx - cx + 60, yy + 8, wx - cx + 90, yy); c.stroke()
    for wx in range((x0 // 110) * 110, x1, 110):   # little pink/white shells
        sx_ = wx - cx + (wx * 7) % 40; yy = TER.y(wx) - cy + 50 + (wx * 13) % 220
        c.set_source_rgb(*rgb(('#f0a0b8', '#ffffff', '#c8b0e8')[(wx // 110) % 3])); c.arc(sx_, yy, 8, math.pi, 2 * math.pi); c.fill()
    # tide pools (they kill his speed)
    for a, b in MUD:
        if b - cx > -50 and a - cx < W + 50:
            m = (a + b) / 2
            c.set_source_rgb(*rgb('#3a9ad0')); c.save(); c.translate(m - cx, TER.y(m) - cy + 6); c.rotate(math.atan(SLOPE)); c.scale((b - a) / 2, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#8ad0f0')); c.save(); c.translate(m - cx - 20, TER.y(m) - cy + 2); c.rotate(math.atan(SLOPE)); c.scale((b - a) / 3, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # small grey rocks over the bumps
    for (rx, a, w) in TER.rocks:
        if -80 < rx - cx < W + 80:
            c.save(); c.translate(rx - cx, TER.y(rx) - cy + a * 0.35); c.scale(w * 1.0, a * 0.7); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore()
            c.set_source_rgb(*rgb('#a0a4ac')); c.fill()
            c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4); c.move_to(rx - cx - w * 0.4, TER.y(rx) - cy - a * 0.1); c.line_to(rx - cx - w * 0.1, TER.y(rx) - cy - a * 0.25); c.stroke()

def draw_boulder(c, t, f):   # the giant striped beach ball rolling down after him
    cx, cy = CAMX[f], CAMY[f]; bx = BX[f]; br = brt(f / FPS)
    if bx + br - cx < -40: return
    gy = 1600 + SLOPE * bx; rot = bx / br
    c.save(); c.translate(bx - cx, gy - cy - br + 4)
    c.set_source_rgb(*rgb('#2a2a3a')); c.arc(0, 0, br + 5, 0, 2 * math.pi); c.fill()
    c.save(); c.rotate(rot)
    for k in range(6):
        c.set_source_rgb(*rgb(COLS[k])); c.move_to(0, 0); c.arc(0, 0, br, k * math.pi / 3, (k + 1) * math.pi / 3); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, br * 0.18, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8d8e0')); c.arc(0, 0, br * 0.08, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.3); c.save(); c.translate(-br * 0.4, -br * 0.45); c.rotate(-0.6); c.scale(br * 0.32, br * 0.12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    for j in range(6):   # sand kicked up behind it
        k = ((t * 2.5 + j / 6) % 1); c.set_source_rgba(0.9, 0.82, 0.62, 0.9 * (1 - k))
        c.arc(bx - cx - br * 0.6 - 120 * k, gy - cy - 20 - 70 * k, 7 + 8 * k, 0, 2 * math.pi); c.fill()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); cx, cy = CAMX[fi], CAMY[fi]
    near = clamp(1 - (BX[fi] + brt(t) - cx) / 400, 0, 1) if (BX[fi] + brt(t) - cx) > 0 else 1
    a = 3 * clamp(1 - GAP[fi] / 3, 0, 1) + (5 if T_FAIL and 0 <= t - T_FAIL < 0.3 else 0)
    shake = (rng.uniform(-a, a), rng.uniform(-a, a))
    c.save(); c.translate(*shake)
    draw_world(c, t, fi)
    flat = T_FAIL is not None and t >= T_FAIL
    for (ts, xs) in SPL:
        if abs(t - ts) < 0.5 / FPS and t < S.T_RES + 1.3: PS.spawn(xs - cx, TER.y(xs) - cy - 8, 14, (0.55, 0.82, 0.95), 420, 0.6, grav=2200, r=6)
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB); sq = 0; dz = flat
        draw_blob(c, t, gx, gy, 'happy' if not flat else 'worried', 0, R=R, dizzy=dz)
    elif flat:
        gx, gy = S.GRAB; k = t - T_FAIL
        if k < POP:
            c.save(); c.translate(gx, TER.y(FX) - cy - 12); c.scale(1.7, 0.22); draw_blob(c, t, 0, 0, 'scared', 0, R=R, sweat=False); c.restore()
        else:
            pk = ease((k - POP) / 0.25); c.save(); c.translate(gx, gy + R * (1 - pk) * 0.7); c.scale(1.7 - 0.7 * pk, 0.22 + 0.78 * pk); draw_blob(c, t, 0, 0, 'worried', 0, R=R, dizzy=True); c.restore()
    else:
        gx, gy = GX[fi] - cx, GYS[fi] - cy
        h = max(0, TER.y(GX[fi]) - R - GYS[fi]); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, TER.y(GX[fi]) - cy + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if GAP[fi] < 2.5 else 'worried')
        draw_blob(c, t, gx, gy, mood, 0, R=R)
    draw_boulder(c, t, fi)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1; g = GAP[int(S.T_START * FPS):e + 1]
        post = min(GAP[e:int(END.T_LIFT * FPS)]) if not T_FAIL else 0
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'mingap', round(min(g), 2), 'final', round(GAP[e], 2), 'mud', MUDHITS, 'postmin', round(post, 2), 'dur', S.DUR); sys.exit()
    run(S, render)
