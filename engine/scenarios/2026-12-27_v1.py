"""2026-12-27 v1 [STYLE] — RACE – GAP m: the GIANT YARN BALL (bright style-test scene; reskin of 2026-12-13 v2 cheese wheel).
Gloop is a passive rigid ball (Ball) bouncing down a sunny green sheep-farm hillside (the slope carries him forward — bounces
reflect off the real ground slope). A giant pink ball of yarn rolls after him at a seeded-random, surging speed, trailing a loose
strand. Mud puddles kill his speed when he lands in them; small rocks deflect his bounces.
Header: SURVIVE timer + GAP bar. GAP 0 = rolled over (cartoony: he pops back up flat, wrapped in yarn & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant yarn ball'
SEED = int(os.environ.get('SEED', 15))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP OUTRUN'; S.HOOK2 = 'THE GIANT YARN BALL?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 130
S.CARD = ['Mud puddles *SLOW* Gloop down', 'Will the yarn *CATCH* him?']; S.STREAK = int(os.environ.get('STREAK', 1)); S.CTA = True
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


def cheese_face(c, r, rot):   # giant pink yarn ball
    c.set_source_rgb(*rgb('#b04a7a')); c.arc(0, 0, r + 4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e86aa0')); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(0, 0, r, 0, 2 * math.pi); c.clip()
    c.set_line_width(max(2, r * 0.035))
    for g, (ang, n, col) in enumerate(((0.3, 9, '#c4558a'), (1.9, 8, '#f590bc'), (-1.1, 7, '#c4558a'))):
        c.save(); c.rotate(rot + ang); c.set_source_rgb(*rgb(col))
        for k in range(n):
            yy = -r + (k + 0.5) * 2 * r / n
            c.move_to(-r * 1.1, yy); c.curve_to(-r * 0.4, yy + r * 0.25, r * 0.4, yy + r * 0.25, r * 1.1, yy); c.stroke()
        c.restore()
    c.restore()
def ball_icon(c, x, y, r):
    c.save(); c.translate(x, y); cheese_face(c, r, 0); c.restore()
def draw_bar(c, t, f):
    g = GAP[f]; p = clamp(g / (GAP0 / PPM), 0, 1)
    bx_ = bar(c, p, f'GAP {g:.1f} m', good_bad_col(p), 0, bw=620, x_off=40)
    ball_icon(c, bx_ - 50, 231, 19)
S.draw_bar = draw_bar

# ---- bright sunny alpine meadow (style-test scene) ----
PINES = [x for x in range(300, L, 690)]
def pine(c, x, y, h):
    c.set_source_rgb(*rgb('#7a5a3a')); c.rectangle(x - h * 0.04, y - h * 0.45, h * 0.08, h * 0.45); c.fill()
    for (dx, dy, rr, col) in ((-0.13, -0.55, 0.2, '#3c8a4a'), (0.13, -0.58, 0.19, '#3c8a4a'), (0, -0.72, 0.22, '#48a058')):
        c.set_source_rgb(*rgb(col)); c.arc(x + dx * h, y + dy * h, rr * h, 0, 2 * math.pi); c.fill()
CHALETS = [x for x in range(1000, L, 1500)]
FENCE = [x for x in range(600, L, 1100)]
def draw_world(c, t, f):
    cx, cy = CAMX[f], CAMY[f]
    c.set_source_rgb(*rgb('#7ccaf4')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#fff6d6')); c.arc(860, 500, 54, 0, 2 * math.pi); c.fill()
    for (cx0, cy0, s) in ((180, 540, 1.0), (620, 650, 0.75)):
        x = (cx0 - cx * 0.03) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for (dx, dy, r) in ((0, 0, 48), (50, -18, 56), (105, 0, 44), (50, 14, 46)): c.arc(x + dx * s, cy0 + dy * s, r * s, 0, 2 * math.pi); c.fill()
    # soft lilac far hills (parallax 0.04)
    my = 1040 - cy * 0.08
    c.set_source_rgb(*rgb('#a8a0d8')); c.move_to(0, my + 200)
    for x in range(0, W + 41, 40): c.line_to(x, my - 120 - 70 * math.sin((x + cx * 0.04) * 0.004) - 40 * math.sin((x + cx * 0.04) * 0.011))
    c.line_to(W, my + 200); c.close_path(); c.fill()
    # rolling green hills (parallax 0.15 / 0.3)
    for (par, base, amp, fr, col) in ((0.15, 1080, 90, 0.0035, '#9ad48a'), (0.3, 1220, 80, 0.005, '#86c878')):
        c.set_source_rgb(*rgb(col)); c.move_to(0, H)
        for x in range(0, W + 41, 40):
            wx = x + cx * par; c.line_to(x, base - cy * (par + 0.05) - amp * (0.5 + 0.5 * math.sin(wx * fr)))
        c.line_to(W, H); c.close_path(); c.fill()
    for ux in CHALETS:   # little wooden chalets on the slope
        sx_ = ux - cx
        if -200 < sx_ < W + 200:
            gy = TER.y(ux) - cy + 10
            c.set_source_rgb(*rgb('#fbf6ee')); c.rectangle(sx_ - 110, gy - 150, 220, 150); c.fill()
            c.set_source_rgb(*rgb('#5a6a9a')); c.rectangle(sx_ - 18, gy - 80, 36, 80); c.fill()
            c.set_source_rgb(*rgb('#6a7280')); c.move_to(sx_ - 140, gy - 140); c.line_to(sx_, gy - 240); c.line_to(sx_ + 140, gy - 140); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#fff6e0')); c.rectangle(sx_ - 70, gy - 115, 44, 40); c.fill(); c.rectangle(sx_ + 26, gy - 115, 44, 40); c.fill()
            c.set_source_rgb(*rgb('#e86a9a'))
            for j in range(4): c.arc(sx_ - 64 + j * 12, gy - 70, 6, 0, 2 * math.pi); c.fill(); c.arc(sx_ + 32 + j * 12, gy - 70, 6, 0, 2 * math.pi); c.fill()
    for tx in PINES:
        sx_ = tx - cx
        if -200 < sx_ < W + 200: pine(c, sx_, TER.y(tx) - cy + 6, 420)
    for fx in FENCE:   # little wooden fence bits
        sx_ = fx - cx
        if -200 < sx_ < W + 200:
            gy = TER.y(fx) - cy
            for j in range(7):   # dry-stone wall
                for k in range(2):
                    c.set_source_rgb(*rgb(('#b8b0a4', '#a49c90')[(j + k) % 2]))
                    c.save(); c.translate(sx_ + j * 34 + k * 17, gy - 18 - k * 26 + (j * 34) * SLOPE); c.scale(19, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            sx2 = sx_ + 420; gy2 = TER.y(fx + 420) - cy + 4   # a fluffy sheep grazing
            c.set_source_rgb(*rgb('#3a3440'))
            for lx in (-26, -8, 12, 28): c.rectangle(sx2 + lx, gy2 - 30, 8, 30); c.fill()
            c.set_source_rgb(*rgb('#ffffff'))
            for (dx, dy, rr) in ((-30, -52, 24), (-6, -62, 28), (20, -54, 25), (-14, -42, 24), (12, -40, 24)): c.arc(sx2 + dx, gy2 + dy, rr, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#3a3440')); c.save(); c.translate(sx2 + 50, gy2 - 52); c.scale(17, 21); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # bright green grass slope
    x0 = int(max(0, cx - 20)); x1 = int(min(L - 1, cx + W + 20))
    c.move_to(x0 - cx, H + 10)
    for x in range(x0, x1 + 1, 6): c.line_to(x - cx, TER.h[x] - cy)
    c.line_to(x1 - cx, H + 10); c.close_path(); c.set_source_rgb(*rgb('#5ab05a')); c.fill()
    c.set_source_rgb(*rgb('#7ccc6a')); c.set_line_width(12)
    for x in range(x0, x1 + 1, 6): (c.move_to if x == x0 else c.line_to)(x - cx, TER.h[x] - cy + 4)
    c.stroke()
    for wx in range((x0 // 90) * 90, x1, 90):   # wildflowers
        sx_ = wx - cx + (wx * 7) % 40; yy = TER.y(wx) - cy + 50 + (wx * 13) % 240
        c.set_source_rgb(*rgb(('#ffffff', '#c8b0f0', '#f0a0c8', '#80b8f0')[(wx // 90) % 4]))
        for a in range(5): c.arc(sx_ + 7 * math.cos(a * 1.257), yy + 7 * math.sin(a * 1.257), 5, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#fff0a0')); c.arc(sx_, yy, 4, 0, 2 * math.pi); c.fill()
    # mud puddles (they kill his speed)
    for a, b in MUD:
        if b - cx > -50 and a - cx < W + 50:
            m = (a + b) / 2
            c.set_source_rgb(*rgb('#7a5a3a')); c.save(); c.translate(m - cx, TER.y(m) - cy + 6); c.rotate(math.atan(SLOPE)); c.scale((b - a) / 2, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#9a7a50')); c.save(); c.translate(m - cx - 20, TER.y(m) - cy + 2); c.rotate(math.atan(SLOPE)); c.scale((b - a) / 3, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for (rx, a, w) in TER.rocks:   # small grey rocks over the bumps
        if -80 < rx - cx < W + 80:
            c.save(); c.translate(rx - cx, TER.y(rx) - cy + a * 0.35); c.scale(w * 1.0, a * 0.7); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore()
            c.set_source_rgb(*rgb('#a0a4ac')); c.fill()
            c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4); c.move_to(rx - cx - w * 0.4, TER.y(rx) - cy - a * 0.1); c.line_to(rx - cx - w * 0.1, TER.y(rx) - cy - a * 0.25); c.stroke()

def draw_boulder(c, t, f):   # the giant cheese wheel rolling down after him
    cx, cy = CAMX[f], CAMY[f]; bx = BX[f]; br = brt(f / FPS)
    if bx + br - cx < -40: return
    gy = 1600 + SLOPE * bx; rot = bx / br
    c.save(); c.translate(bx - cx, gy - cy - br + 4); cheese_face(c, br, rot)
    c.set_source_rgba(1, 1, 1, 0.25); c.save(); c.translate(-br * 0.4, -br * 0.5); c.rotate(-0.6); c.scale(br * 0.3, br * 0.1); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    # loose strand trailing back up the hill
    c.set_source_rgb(*rgb('#e86aa0')); c.set_line_width(6); ux = bx - cx; uy = gy - cy - 6
    c.move_to(ux, uy)
    for j in range(1, 12):
        xx = ux - j * 70; c.line_to(xx, 1600 + SLOPE * (bx - j * 70) - cy - 4 + 5 * math.sin(j * 1.7 + t * 3))
    c.stroke()
    for j in range(6):   # grass + dirt kicked up behind it
        k = ((t * 2.5 + j / 6) % 1); c.set_source_rgba(0.45, 0.7, 0.4, 0.9 * (1 - k)) if j % 2 else c.set_source_rgba(0.55, 0.42, 0.28, 0.9 * (1 - k))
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
        if abs(t - ts) < 0.5 / FPS and t < S.T_RES + 1.3: PS.spawn(xs - cx, TER.y(xs) - cy - 8, 14, (0.48, 0.36, 0.22), 420, 0.6, grav=2200, r=6)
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
