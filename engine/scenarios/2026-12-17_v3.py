"""2026-12-17 v3 — HEIGHT GAUGE – UMBRELLA m (STYLE TEST, bright scene; based on 2026-12-11 v3 bouncy castle). Gloop is a passive
rigid ball (Ball) bouncing on the pastel tiled deck of a sunny hotel pool, between a stack of folded sun loungers and a striped
cabana. A giant striped pool umbrella's pole is slipping down into its stand: its scalloped canopy sinks in seeded-random jolts.
Two inflatable pool rings launch him much higher when he happens to land on one. A ruler on the side marks every bounce peak and
the canopy height; header shows `UMBRELLA x.x m`. If his top ever touches the canopy during the countdown -> SQUASHED (fail,
flattened then pops back dizzy). Timer ends -> the pole locks and the umbrella cranks back up."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant umbrella'
SEED = int(os.environ.get('SEED', 27))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT UMBRELLA?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 150
S.CARD = ['*POOL RINGS|#3cc8c0* bounce Gloop up high', 'Will the *UMBRELLA|#ff5a6e* squash him?']; S.STREAK = int(os.environ.get('STREAK', 1)); S.CTA = True
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
GROUND = 1640; R = 58; XMIN, XMAX = 190, 890; PPM = 150.0; TIP0 = 640.0; SPK = 40
DROP = (float(os.environ.get('D0', 23)), float(os.environ.get('D1', 52)))

JOLTS = []; t = 0.15
while t < 40:
    pre = t < S.T_START
    JOLTS.append({'t': t, 'd': rng.uniform(6, 12) if pre else rng.uniform(*DROP)})
    t += rng.uniform(0.45, 0.7) if pre else rng.uniform(0.7, 1.5)
JOLTS = [j for j in JOLTS if j['t'] < S.T_END]
SPRINGS = []
for k in range(2):
    while True:
        x = rng.uniform(XMIN + 70, XMAX - 70)
        if all(abs(x - s['x']) > 260 for s in SPRINGS): break
    SPRINGS.append({'x': x, 'h': rng.uniform(380, 560)})

def tip_sim(t):   # spike tip y from the jolts (each drop eases in over 0.25 s)
    y = TIP0
    for j in JOLTS:
        if t >= j['t']: y += j['d'] * ease((t - j['t']) / 0.25)
    return y

TER = Terrain(GROUND, seed=SEED, bumps=3, amp=6, soft=False)
N0 = int(30 * FPS); GX, GYS, TIP, PEAKS, SPR = [], [], [], [], []
ball = Ball(rng.uniform(320, 760), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(230, 280))
T_FAIL = None; nl = 0; prev_vy = 0.0; SPR_T = []
for f in range(N0):
    t = f / FPS
    tip = tip_sim(min(t, S.T_END)) if T_FAIL is None else TIP[-1]
    if T_FAIL is None:
        ball.step(t)
        while nl < len(ball.landings):
            tl, xl, imp = ball.landings[nl]; nl += 1
            for sp in SPRINGS:
                if abs(xl - sp['x']) < 62:
                    ball.vy = -math.sqrt(2 * ball.G * sp['h']); SPR_T.append((tl, sp['x']))
        if prev_vy < 0 <= ball.vy: PEAKS.append((t, ball.x, (GROUND - (ball.y - R)) / PPM))   # apex: top-of-Gloop height
        prev_vy = ball.vy
        if ball.y - R <= tip:
            if S.T_START <= t < S.T_END: T_FAIL = t; FX = ball.x; ball.y = tip + R
            else: ball.y = tip + R; ball.vy = abs(ball.vy) * 0.5   # (never happens before the start: ceiling is high)
    GX.append(ball.x); GYS.append(ball.y); TIP.append(tip)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
# after the result the trap resets: ceiling slides back up (so the claw can come in)
fr = int(S.T_RES * FPS)
TIPF = TIP[fr]; SLAM = 0.15
for i in range(fr, N0):
    ti = i / FPS
    if T_FAIL:   # the plate slams all the way down, holds, then lifts back up
        if ti < T_FAIL + SLAM: TIP[i] = lerp(TIPF, GROUND - 26, ((ti - T_FAIL) / SLAM) ** 2)
        elif ti < T_FAIL + 0.55: TIP[i] = GROUND - 26
        else: TIP[i] = lerp(GROUND - 26, TIP0 - 60, ease((ti - T_FAIL - 0.55) / 1.0))
    else:
        k = ease((ti - (S.T_RES + 0.5)) / 1.2); TIP[i] = lerp(TIP[fr], TIP0 - 60, k)
if T_FAIL:
    FY0 = GYS[fr]; T_DROP = T_FAIL + 0.55
    S.GRAB = (FX, GROUND - R)
else:
    gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = []
for j in JOLTS:
    if j['t'] < S.T_RES: S.events += [[j['t'], 'clang' if j['d'] > 20 else 'creak'], [j['t'], 'rumble', 0.4]]
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.3: S.events.append([tl, 'hop'])
for (ts, xs) in SPR_T:
    if ts < S.T_RES + 1.3: S.events.append([ts, 'pop'])
for tw in ball.walls:
    if tw < S.T_RES + 1.3: S.events.append([tw, 'thump', 0.4])
S.events.append([S.T_RES + 0.5, 'rumble', 1.2])
if T_FAIL: S.events += [[T_FAIL, 'clang'], [T_FAIL + 0.55, 'thump', 1.0]]
else: S.events.append([S.T_END, 'slam'])
S.AMB = {'drone': 60, 'wind': 0.0}

def gap_m(f): return (GROUND - TIP[f]) / PPM
def draw_bar(c, t, f):
    g = gap_m(f); p = clamp((g - 2.0) / ((GROUND - TIP0) / PPM - 2.0), 0, 1)
    jolt = any(0 <= t - j['t'] < 0.3 for j in JOLTS) and t < S.T_RES
    bx_ = bar(c, p, f'UMBRELLA {g:.1f} m', good_bad_col(p), 0.12 if jolt else 0, bw=640, x_off=36)
    c.save(); c.translate(bx_ - 52, 231)
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(-3, -8, 6, 34); c.fill()   # umbrella icon
    for k, col in enumerate(('#ff5a6e', '#ffffff', '#ff5a6e')):
        c.set_source_rgb(*rgb(col)); c.move_to(0, -30); c.line_to(-30 + k * 20, -4); c.line_to(-10 + k * 20, -4); c.close_path(); c.fill()
    c.restore()
S.draw_bar = draw_bar



CLOUDS = [(160, 560, 1.0), (760, 700, 0.8), (480, 820, 0.6)]
PANELS = ('#ff5a6e', '#ffffff', '#3cc8c0', '#ffffff')
def draw_room(c, t, f):
    # sunny hotel pool: blue sky, clouds, pastel hotel, palms, turquoise pool; deck between a lounger stack and a cabana
    c.set_source_rgb(*rgb('#7cc8f0')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#a4dcf6')); c.rectangle(0, 1000, W, 300); c.fill()
    for (x, y, s_) in CLOUDS:
        x = (x + t * 12 * s_) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in ((0, 0, 50), (55, -18, 60), (115, 0, 48), (55, 14, 52)): c.arc(x + dx * s_, y + dy * s_, r * s_, 0, 2 * math.pi); c.fill()
    # pastel hotel block with balconies
    c.set_source_rgb(*rgb('#f4c4d4')); c.rectangle(260, 900, 560, 360); c.fill()
    c.set_source_rgb(*rgb('#ffe4ec')); c.rectangle(250, 890, 580, 20); c.fill()
    for r_ in range(3):
        for k in range(5):
            x = 300 + k * 104; y = 940 + r_ * 104
            c.set_source_rgb(*rgb('#6ab0d8')); c.rectangle(x, y, 60, 56); c.fill()
            c.set_source_rgb(1, 1, 1); c.rectangle(x - 6, y + 56, 72, 8); c.fill()
    for (x, h_) in ((150, 380), (930, 420)):   # palms
        c.set_source_rgb(*rgb('#a07850')); c.move_to(x - 12, 1280); c.curve_to(x - 10, 1150, x + 20, 1000, x + 30, 1280 - h_); c.line_to(x + 44, 1280 - h_); c.curve_to(x + 34, 1000, x + 6, 1150, x + 12, 1280); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#3aaa6a'))
        for ang in (-2.6, -2.0, -1.2, -0.5, 0.1):
            tx, ty = x + 37, 1280 - h_
            c.move_to(tx, ty); c.curve_to(tx + 70 * math.cos(ang), ty + 70 * math.sin(ang) - 30, tx + 150 * math.cos(ang), ty + 150 * math.sin(ang), tx + 160 * math.cos(ang), ty + 160 * math.sin(ang) + 40)
            c.curve_to(tx + 100 * math.cos(ang), ty + 100 * math.sin(ang) + 10, tx + 40 * math.cos(ang), ty + 30, tx, ty + 8); c.close_path(); c.fill()
    # turquoise pool behind the deck
    c.set_source_rgb(*rgb('#e8f4f8')); c.rectangle(0, 1270, W, 30); c.fill()
    c.set_source_rgb(*rgb('#40c4dc')); c.rectangle(0, 1300, W, GROUND - 1300); c.fill()
    c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(5)
    for i in range(5):
        for k in range(4):
            x = (k * 300 + i * 70 + t * 40) % (W + 200) - 100; y = 1340 + i * 56
            c.move_to(x, y); c.curve_to(x + 30, y - 12, x + 60, y + 12, x + 90, y); c.stroke()
    c.set_source_rgb(*rgb('#e8f4f8')); c.rectangle(0, GROUND - 40, W, 40); c.fill()   # pool edge coping
    x0, x1 = XMIN - R, XMAX + R
    # left wall: stack of folded mint sun loungers
    c.set_source_rgb(*rgb('#d8e8f0')); c.rectangle(-20, 760, x0 + 20, H); c.fill()
    for k, yy in enumerate(range(GROUND - 60, 760, -60)):
        c.set_source_rgb(*rgb(('#7adcc0', '#ffffff')[k % 2])); rrect(c, -20, yy + 6, x0 + 16, 50, 12); c.fill()
        c.set_source_rgb(*rgb('#b0c4d0')); c.rectangle(-20, yy + 26, x0 + 10, 6); c.fill()
    # right wall: blue-and-white striped cabana
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(x1, 720, W - x1 + 20, H); c.fill()
    c.set_source_rgb(*rgb('#4a90e0'))
    for xx in range(int(x1), W + 20, 44): c.rectangle(xx, 760, 22, GROUND - 760); c.fill()
    c.set_source_rgb(*rgb('#2a6ac0')); c.move_to(x1 - 20, 770); c.line_to((x1 + W) / 2 + 10, 650); c.line_to(W + 30, 770); c.close_path(); c.fill()
    # pastel tiled deck
    c.set_source_rgb(*rgb('#c8e0ea')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#a8c8d8'))
    for k in range(1, 6): c.rectangle(0, GROUND + k * 56, W, 4); c.fill()
    for k in range(0, W, 90): c.rectangle(k + (45 if (k // 90) % 2 else 0), GROUND, 4, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(0, GROUND - 2, W, 8); c.fill()
    rx = XMIN - R - 66   # ruler post on the left
    c.set_source_rgb(*rgb('#fff4dc')); c.rectangle(rx, TIP0 - 40, 40, GROUND - 90 - TIP0 + 40); c.fill()
    c.set_source_rgb(0.15, 0.12, 0.1)
    for k in range(1, 9):
        y = GROUND - k * PPM
        if y < TIP0 - 40: break
        c.rectangle(rx, y - 2, 22, 4); c.fill()
        font(c, 22); c.move_to(rx + 24, y + 8); c.show_text(str(k))
        if y - PPM / 2 > TIP0 - 40: c.rectangle(rx, y - PPM / 2 - 1, 12, 2); c.fill()

def draw_ceiling(c, t, f):   # the giant striped umbrella canopy sinking as its pole slips; scallop bottoms = TIP
    tip = TIP[f]; x0, x1 = XMIN - R - 30, XMAX + R + 30; top = HEAD - 40; n = 8; tw = (x1 - x0) / n; sd = 34
    for k in range(n):
        xa = x0 + k * tw; xb = xa + tw
        c.set_source_rgb(*rgb(PANELS[k % 4]))
        c.move_to(xa, top); c.line_to(xb, top); c.line_to(xb, tip - sd)
        c.curve_to(xb - tw * 0.2, tip + 2, xa + tw * 0.2, tip + 2, xa, tip - sd); c.close_path(); c.fill()
        c.set_source_rgba(0, 0, 0, 0.07); c.rectangle(xb - 12, top, 12, tip - sd - top); c.fill()
    c.set_source_rgb(*rgb('#d8d0c0')); c.set_line_width(4)   # rib tips
    for k in range(n + 1):
        xa = x0 + k * tw; c.arc(xa, tip - sd, 7, 0, 2 * math.pi); c.fill()
    for k in range(n):   # little fringe tassels under each scallop
        xm = x0 + (k + 0.5) * tw
        c.set_source_rgb(*rgb(('#3cc8c0', '#ff5a6e')[k % 2])); c.arc(xm, tip - 4, 6, 0, 2 * math.pi); c.fill()
    rx = XMIN - R - 66   # height marker on the ruler
    c.set_source_rgb(*rgb('#ff3a5a')); c.rectangle(rx - 8, tip - 3, 56, 6); c.fill()

def draw_springs(c, t):   # two inflatable pool rings lying on the deck (side view)
    for i, sp in enumerate(SPRINGS):
        x = sp['x']; k = 0.0
        for (ts, xs) in SPR_T:
            if xs == x and 0 <= t - ts < 0.25: k = 1 - (t - ts) / 0.25
        w_ = 84; hh = 30 - 12 * k; cy = GROUND - hh
        col, col2 = (('#3cc8c0', '#ffffff'), ('#b08ae0', '#ffffff'))[i % 2]
        c.set_source_rgb(*rgb(col)); rrect(c, x - w_ - 6 * k, cy - hh, 2 * (w_ + 6 * k), 2 * hh, hh); c.fill()
        c.set_source_rgb(*rgb(col2))
        for s_ in (-0.55, 0.0, 0.55): c.rectangle(x + s_ * w_ - 10, cy - hh + 2, 20, 2 * hh - 4); c.fill()
        c.set_source_rgba(1, 1, 1, 0.55); c.save(); c.translate(x - w_ * 0.65, cy - hh * 0.4); c.scale(12, 4); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def draw_peak_marker(c, t):
    pk = [p for p in PEAKS if p[0] <= t and p[0] < S.T_RES + 0.1]
    if not pk: return
    tp, xp, hm = pk[-1]; a = clamp(1 - (t - tp) / 1.4, 0, 1)
    if a <= 0: return
    y = GROUND - hm * PPM; rx = XMIN - R - 66
    c.set_source_rgba(1, 0.65, 0.25, 0.8 * a); c.set_line_width(4); c.set_dash([14, 10])
    c.move_to(rx + 40, y); c.line_to(xp - R - 10, y); c.stroke(); c.set_dash([])
    font(c, 30); s = f'{hm:.1f} m'; e = c.text_extents(s)
    c.move_to(rx + 50, y - 12); c.text_path(s); c.set_source_rgba(0, 0, 0, a); c.set_line_width(6); c.stroke_preserve(); c.set_source_rgba(1, 0.75, 0.35, a); c.fill()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1)
    a = 4 if any(0 <= t - j['t'] < 0.18 and j['d'] > 20 and j['t'] < S.T_RES for j in JOLTS) else 0
    shake = (rng.uniform(-a, a), rng.uniform(-a, a))
    c.save(); c.translate(*shake)
    draw_room(c, t, fi); draw_springs(c, t)
    for (ts, xs) in SPR_T:
        if abs(t - ts) < 0.5 / FPS and ts < S.T_RES: PS.spawn(xs, GROUND - 40, 10, (1, 1, 1), 300, 0.4, grav=1200, r=5)
    poked = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
        draw_blob(c, t, gx, gy, 'worried' if poked else 'happy', 0, R=R, dizzy=poked)
    elif poked:
        if t < T_FAIL + SLAM:   # pushed down under the plate
            gx = FX; gy = min(GROUND - R, TIP[fi] + R); draw_blob(c, t, gx, gy, 'scared', 0, R=R)
        elif t < T_DROP:   # plate slams down and pancakes him on the floor
            gx = FX; c.save(); c.translate(gx, GROUND - 14); c.scale(1.8, 0.22); draw_blob(c, t, 0, -R * 0.0, 'scared', 0, R=R, sweat=False); c.restore()
        else:
            pk = ease((t - T_DROP) / 0.3); gx, gy = FX, GROUND - R
            c.save(); c.translate(gx, gy + R * (1 - pk) * 0.75); c.scale(1.8 - 0.8 * pk, 0.22 + 0.78 * pk); draw_blob(c, t, 0, 0, 'worried', 0, R=R, dizzy=True); c.restore()
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, GROUND - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, GROUND + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        close = (gy - R) - TIP[fi] < 250
        mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if close else 'worried')
        draw_blob(c, t, gx, gy, mood, 0, R=R)
    draw_ceiling(c, t, fi); draw_peak_marker(c, t)
    if T_FAIL and abs(t - T_FAIL) < 0.5 / FPS: PS.spawn(FX, TIP[fi] + 10, 16, (1.0, 0.9, 0.9), 380, 0.5, grav=1500, r=6)
    for j in JOLTS:
        if abs(t - j['t']) < 0.5 / FPS and j['t'] < S.T_RES and j['d'] > 20:
            PS.spawn(W / 2 + rng.uniform(-200, 200), TIP[fi] - 30, 3, (1, 1, 1), 120, 0.6, grav=1200, r=4)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        margin = min((GYS[i] - R) - TIP[i] for i in range(int(S.T_START * FPS), e + 1))
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'ceil_end', round(gap_m(e), 2), 'closest_px', round(margin), 'springs', len([s for s in SPR_T if S.T_START <= s[0] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
