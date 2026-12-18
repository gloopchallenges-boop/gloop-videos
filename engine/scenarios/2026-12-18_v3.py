"""2026-12-18 v3 — RACE – GAP m: the GIANT ORNAMENT (normal night style; based on 2026-12-13 v2 cheese wheel). Gloop is a
passive rigid ball (Ball) bouncing down a snowy sledding hill at night above a little town (the slope carries him forward —
bounces reflect off the real ground slope). A giant red glass Christmas bauble rolls after him at a seeded-random, surging
speed. Slush puddles kill his speed when he lands in them; icy snow lumps deflect his bounces.
Header: SURVIVE timer + GAP bar. GAP 0 = rolled over (cartoony: he pops back up flat & dizzy)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant ornament'
SEED = int(os.environ.get('SEED', 15))
rng = random.Random(SEED)

class S: pass
S.HOOK1 = 'WILL GLOOP OUTRUN'; S.HOOK2 = 'THE GIANT ORNAMENT?'; S.HOOK2_SIZE = 76; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 130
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


def bauble_face(c, r, rot):   # a giant red glass Christmas bauble: gold cap + loop, gold band with dots; the shine stays put
    c.set_source_rgb(*rgb('#8a1a2a')); c.arc(0, 0, r + 4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#c42a3c')); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.save(); c.rotate(rot)
    c.set_source_rgb(*rgb('#e8c050')); c.rectangle(-r * 0.18, -r - r * 0.16, r * 0.36, r * 0.2); c.fill()   # cap
    c.set_line_width(max(3, r * 0.04)); c.arc(0, -r - r * 0.22, r * 0.08, 0, 2 * math.pi); c.stroke()   # loop
    c.save(); c.arc(0, 0, r, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*rgb('#e8c050')); c.rectangle(-r, -r * 0.1, 2 * r, r * 0.2); c.fill()   # band
    c.set_source_rgb(*rgb('#f4f0e8'))
    for k in range(-3, 4): c.arc(k * r * 0.28, -r * 0.42, r * 0.05, 0, 2 * math.pi); c.fill(); c.arc(k * r * 0.28 + r * 0.14, r * 0.42, r * 0.05, 0, 2 * math.pi); c.fill()
    c.restore(); c.restore()
    c.set_source_rgb(*rgb('#c42a3c'))
    c.set_source_rgba(1, 1, 1, 0.35); c.save(); c.translate(-r * 0.42, -r * 0.42); c.rotate(-0.7); c.scale(r * 0.28, r * 0.12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
def ball_icon(c, x, y, r):
    c.save(); c.translate(x, y); bauble_face(c, r, 0); c.restore()
def draw_bar(c, t, f):
    g = GAP[f]; p = clamp(g / (GAP0 / PPM), 0, 1)
    bx_ = bar(c, p, f'GAP {g:.1f} m', good_bad_col(p), 0, bw=620, x_off=40)
    ball_icon(c, bx_ - 50, 233, 17)
S.draw_bar = draw_bar

# ---- snowy sledding hill at night above a little town ----
PINES = [x for x in range(300, L, 690)]
def pine(c, x, y, h, lights, t):
    c.set_source_rgb(*rgb('#3a2a22')); c.rectangle(x - h * 0.04, y - h * 0.2, h * 0.08, h * 0.2); c.fill()
    for k, col in enumerate(('#1c3a32', '#20423a', '#244a40')):
        yy = y - h * 0.15 - k * h * 0.27; ww = h * (0.32 - k * 0.07)
        c.set_source_rgb(*rgb(col)); c.move_to(x - ww, yy); c.line_to(x, yy - h * 0.42); c.line_to(x + ww, yy); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8d4e4')); c.move_to(x - ww * 0.55, yy - h * 0.14); c.line_to(x, yy - h * 0.42); c.line_to(x + ww * 0.55, yy - h * 0.14); c.line_to(x, yy - h * 0.2); c.close_path(); c.fill()   # snow cap
    if lights:
        for j in range(7):
            on = (j + int(t * 2)) % 3 != 0; col = (('#e85a5a', '#f0d070', '#6ab0f0')[j % 3])
            c.set_source_rgba(*rgb(col), 0.95 if on else 0.35); c.arc(x + ((j * 37) % 70 - 35) * h / 420, y - h * (0.2 + 0.09 * j), 5, 0, 2 * math.pi); c.fill()
TOWN = [(i * 95 + 20, 60 + (i * 37) % 70) for i in range(14)]
STARS = [((i * 197) % W, 380 + (i * 113) % 560, 1.5 + (i % 3)) for i in range(40)]
FENCE = [x for x in range(600, L, 1100)]
def draw_world(c, t, f):
    cx, cy = CAMX[f], CAMY[f]
    c.set_source_rgb(*rgb('#141a30')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (sx, sy, sr) in STARS:
        x = (sx - cx * 0.02) % W; c.set_source_rgba(1, 1, 1, 0.35 + 0.25 * math.sin(t * 2 + sx)); c.arc(x, sy, sr, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8e4d0')); c.arc(840, 520, 50, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#141a30')); c.arc(822, 508, 46, 0, 2 * math.pi); c.fill()   # crescent moon
    # far town in the valley (parallax 0.05): dark houses with warm windows + a church spire
    ty = 1080 - cy * 0.08
    c.set_source_rgb(*rgb('#2a3450')); c.rectangle(0, ty, W, 400); c.fill()
    for (hx0, hh) in TOWN:
        hx = (hx0 - cx * 0.05) % (W + 200) - 100
        c.set_source_rgb(*rgb('#1e2640')); c.rectangle(hx, ty - hh, 76, hh + 4); c.fill()
        c.move_to(hx - 6, ty - hh); c.line_to(hx + 38, ty - hh - 34); c.line_to(hx + 82, ty - hh); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#d8dce8')); c.move_to(hx - 6, ty - hh); c.line_to(hx + 38, ty - hh - 34); c.line_to(hx + 82, ty - hh); c.line_to(hx + 38, ty - hh - 26); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#e8b860')); c.rectangle(hx + 14, ty - hh + 18, 14, 16); c.fill(); c.rectangle(hx + 48, ty - hh + 18, 14, 16); c.fill()
    # snowy hills (parallax 0.15 / 0.3)
    for (par, base, amp, fr, col) in ((0.15, 1120, 80, 0.0035, '#3a4668'), (0.3, 1250, 70, 0.005, '#4a5878')):
        c.set_source_rgb(*rgb(col)); c.move_to(0, H)
        for x in range(0, W + 41, 40):
            wx = x + cx * par; c.line_to(x, base - cy * (par + 0.05) - amp * (0.5 + 0.5 * math.sin(wx * fr)))
        c.line_to(W, H); c.close_path(); c.fill()
    for k, tx in enumerate(PINES):
        sx_ = tx - cx
        if -200 < sx_ < W + 200: pine(c, sx_, TER.y(tx) - cy + 6, 420, k % 2 == 0, t)
    for fx in FENCE:   # little wooden fence bits with snow on top
        sx_ = fx - cx
        if -200 < sx_ < W + 200:
            gy = TER.y(fx) - cy; c.set_source_rgb(*rgb('#5a4434'))
            for j in range(4): c.rectangle(sx_ + j * 50 - 5, gy - 90 + j * 50 * SLOPE, 10, 92); c.fill()
            c.set_line_width(9)
            for yy in (-70, -35): c.move_to(sx_ - 10, gy + yy); c.line_to(sx_ + 160, gy + yy + 170 * SLOPE); c.stroke()
            c.set_source_rgb(*rgb('#d8e0ec')); c.set_line_width(5); c.move_to(sx_ - 10, gy - 76); c.line_to(sx_ + 160, gy - 76 + 170 * SLOPE); c.stroke()
    # snowy slope
    x0 = int(max(0, cx - 20)); x1 = int(min(L - 1, cx + W + 20))
    c.move_to(x0 - cx, H + 10)
    for x in range(x0, x1 + 1, 6): c.line_to(x - cx, TER.h[x] - cy)
    c.line_to(x1 - cx, H + 10); c.close_path(); c.set_source_rgb(*rgb('#b8c4d8')); c.fill()
    c.set_source_rgb(*rgb('#dce4f0')); c.set_line_width(12)
    for x in range(x0, x1 + 1, 6): (c.move_to if x == x0 else c.line_to)(x - cx, TER.h[x] - cy + 4)
    c.stroke()
    c.set_source_rgba(0.55, 0.62, 0.78, 0.5); c.set_line_width(4)   # old sled tracks
    for off in (90, 130):
        for x in range(x0, x1 + 1, 12): (c.move_to if x == x0 else c.line_to)(x - cx, TER.h[x] - cy + off)
        c.stroke()
    # slush puddles (they kill his speed)
    for a, b in MUD:
        if b - cx > -50 and a - cx < W + 50:
            m = (a + b) / 2
            c.set_source_rgb(*rgb('#6a7896')); c.save(); c.translate(m - cx, TER.y(m) - cy + 6); c.rotate(math.atan(SLOPE)); c.scale((b - a) / 2, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#8a98b4')); c.save(); c.translate(m - cx - 20, TER.y(m) - cy + 2); c.rotate(math.atan(SLOPE)); c.scale((b - a) / 3, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for (rx, a, w) in TER.rocks:   # icy snow lumps over the bumps
        if -80 < rx - cx < W + 80:
            c.save(); c.translate(rx - cx, TER.y(rx) - cy + a * 0.35); c.scale(w * 1.0, a * 0.7); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore()
            c.set_source_rgb(*rgb('#9aaccc')); c.fill()
            c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(4); c.move_to(rx - cx - w * 0.4, TER.y(rx) - cy - a * 0.1); c.line_to(rx - cx - w * 0.1, TER.y(rx) - cy - a * 0.25); c.stroke()

def draw_boulder(c, t, f):   # the giant bauble rolling down after him
    cx, cy = CAMX[f], CAMY[f]; bx = BX[f]; br = brt(f / FPS)
    if bx + br - cx < -40: return
    gy = 1600 + SLOPE * bx; rot = bx / br
    c.save(); c.translate(bx - cx, gy - cy - br + 4); bauble_face(c, br, rot); c.restore()
    for j in range(6):   # snow kicked up behind it
        k = ((t * 2.5 + j / 6) % 1); c.set_source_rgba(0.9, 0.93, 1.0, 0.9 * (1 - k))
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
        if abs(t - ts) < 0.5 / FPS and t < S.T_RES + 1.3: PS.spawn(xs - cx, TER.y(xs) - cy - 8, 14, (0.85, 0.9, 1.0), 420, 0.6, grav=2200, r=6)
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
