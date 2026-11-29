"""2026-11-29 v3 — HEIGHT GAUGE – BALLOON m (STYLE TEST, bright scene; based on 2026-11-24 v3 stamp). Gloop is a passive
rigid ball (Ball) bouncing on the grass of a sunny meadow between two stacks of painted wooden crates. A giant hot-air
balloon is coming down to land right on top of him, sinking in seeded-random jolts (gas puffs). Two green trampolines
launch him much higher when he happens to land on one. A ruler on the side marks every bounce peak and the basket height;
header shows `BALLOON x.x m`. If his top ever touches the basket during the countdown -> SQUASHED (fail, flattened then
pops back dizzy). Timer ends -> the pilot fires the burner and the balloon lifts away."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the hot-air balloon'
SEED = int(os.environ.get('SEED', 16))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE HOT-AIR BALLOON?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 150
S.CARD = ['*TRAMPOLINES* bounce Gloop up high', 'Will the *BALLOON|#6be0ff* squash him?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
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
S.AMB = {'drone': 60, 'wind': 0.02}

def gap_m(f): return (GROUND - TIP[f]) / PPM
def draw_bar(c, t, f):
    g = gap_m(f); p = clamp((g - 2.0) / ((GROUND - TIP0) / PPM - 2.0), 0, 1)
    jolt = any(0 <= t - j['t'] < 0.3 for j in JOLTS) and t < S.T_RES
    bx_ = bar(c, p, f'BALLOON {g:.1f} m', good_bad_col(p), 0.12 if jolt else 0, bw=640, x_off=36)
    c.save(); c.translate(bx_ - 52, 231); c.set_source_rgb(*rgb('#e070a0')); c.arc(0, -8, 18, 0, 2 * math.pi); c.fill()
    c.move_to(-16, 0); c.line_to(16, 0); c.line_to(6, 14); c.line_to(-6, 14); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#a0703f')); c.rectangle(-7, 16, 14, 10); c.fill()
    c.restore()
S.draw_bar = draw_bar



CLOUDS = [(160, 720, 1.0), (760, 880, 0.8), (480, 1030, 0.6)]
def draw_room(c, t, f):
    # sunny meadow: blue sky, soft clouds, pastel hills, flowers, grass, crate stacks as walls
    c.set_source_rgb(*rgb('#7cc4ee')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#9ad4f2')); c.rectangle(0, 900, W, 400); c.fill()
    c.set_source_rgb(*rgb('#fff6d8')); c.arc(860, 640, 54, 0, 2 * math.pi); c.fill()   # flat sun (pale)
    for (x, y, s) in CLOUDS:
        x = (x + t * 12 * s) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in ((0, 0, 50), (55, -18, 60), (115, 0, 48), (55, 14, 52)): c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#9fd890')); c.move_to(0, 1260); c.curve_to(250, 1120, 450, 1150, 620, 1230); c.curve_to(800, 1130, 960, 1150, W, 1210); c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#7cc874')); c.move_to(0, 1380); c.curve_to(300, 1300, 600, 1330, W, 1360); c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    # little far balloons (pastel)
    for (x, y, s, col) in ((330, 820, 0.35, '#b07ad8'), (640, 760, 0.25, '#5ac8b0')):
        y += 10 * math.sin(t * 0.8 + x)
        c.set_source_rgb(*rgb(col)); c.arc(x, y, 80 * s, 0, 2 * math.pi); c.fill()
        c.move_to(x - 60 * s, y + 40 * s); c.line_to(x + 60 * s, y + 40 * s); c.line_to(x + 20 * s, y + 110 * s); c.line_to(x - 20 * s, y + 110 * s); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#8a6040')); c.rectangle(x - 14 * s, y + 130 * s, 28 * s, 22 * s); c.fill()
    # flowers on the near hill
    for k in range(14):
        x = 60 + k * 72; y = 1430 + (k * 37) % 120
        c.set_source_rgb(*rgb(('#ff7ab0', '#ffffff', '#b48cff', '#6be0ff')[k % 4]))
        for j in range(5): a_ = j * 2 * math.pi / 5; c.arc(x + 9 * math.cos(a_), y + 9 * math.sin(a_), 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#ffe08a')); c.arc(x, y, 5, 0, 2 * math.pi); c.fill()
    # stacked painted crates (walls)
    for (x0, x1) in ((0, XMIN - R), (XMAX + R, W)):
        for k, yy in enumerate(range(GROUND - 120, 900, -120)):
            col = ('#4aa0d8', '#9a7ad8', '#3cb8a0')[(k + (x0 > 0)) % 3]
            c.set_source_rgb(*rgb(col)); c.rectangle(x0, yy, x1 - x0, 116); c.fill()
            c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(6); c.rectangle(x0 + 10, yy + 10, x1 - x0 - 20, 96); c.stroke()
            c.move_to(x0 + 10, yy + 10); c.line_to(x1 - 10, yy + 106); c.stroke()
    # grass floor
    c.set_source_rgb(*rgb('#5ab05a')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#4a9a4c'))
    for k in range(1, 6): c.rectangle(0, GROUND + k * 48, W, 4); c.fill()
    c.set_source_rgb(*rgb('#6ac46a')); c.rectangle(0, GROUND - 2, W, 6); c.fill()
    # ruler post on the left
    rx = XMIN - R - 66
    c.set_source_rgb(*rgb('#fff4dc')); c.rectangle(rx, TIP0 - 40, 40, GROUND - 90 - TIP0 + 40); c.fill()
    c.set_source_rgb(0.15, 0.12, 0.1)
    for k in range(1, 9):
        y = GROUND - k * PPM
        if y < TIP0 - 40: break
        c.rectangle(rx, y - 2, 22, 4); c.fill()
        font(c, 22); c.move_to(rx + 24, y + 8); c.show_text(str(k))
        if y - PPM / 2 > TIP0 - 40: c.rectangle(rx, y - PPM / 2 - 1, 12, 2); c.fill()

def draw_ceiling(c, t, f):   # giant hot-air balloon; bottom of the basket = TIP
    tip = TIP[f]; cx = W / 2 + 8 * math.sin(t * 0.9); x0, x1 = XMIN - R - 30, XMAX + R + 30
    bw = (x1 - x0) * 0.42; by = tip - 120   # basket top
    ey = by - 610   # envelope center
    cols = ['#e05a7a', '#ffffff', '#4aa0d8', '#ffffff', '#e05a7a', '#ffffff', '#4aa0d8', '#ffffff']
    ER = 400
    c.save(); c.move_to(cx - ER, ey); c.arc(cx, ey, ER, math.pi, 2 * math.pi); c.curve_to(cx + ER, ey + 260, cx + 150, ey + 380, cx + 110, ey + 450); c.line_to(cx - 110, ey + 450); c.curve_to(cx - 150, ey + 380, cx - ER, ey + 260, cx - ER, ey); c.close_path(); c.clip()
    n = len(cols)
    for i in range(n):
        xa = cx - ER + i * 2 * ER / n
        c.set_source_rgb(*rgb(cols[i])); c.move_to(cx + (xa - cx) * 0.25, ey + 470); c.curve_to(xa - 40, ey + 200, xa - 40, ey - 300, cx + (xa - cx) * 0.3, ey - ER - 10)
        xb = xa + 2 * ER / n
        c.line_to(cx + (xb - cx) * 0.3, ey - ER - 10); c.curve_to(xb - 40, ey - 300, xb - 40, ey + 200, cx + (xb - cx) * 0.25, ey + 470); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.08); c.rectangle(cx + ER * 0.35, ey - ER, ER, 2 * ER); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#c84a6a')); rrect(c, cx - 115, ey + 440, 230, 30, 10); c.fill()   # skirt band
    c.set_source_rgb(*rgb('#5a4a3a')); c.set_line_width(5)   # ropes
    for (ax, bx) in ((cx - 110, cx - bw + 10), (cx - 40, cx - bw / 3), (cx + 40, cx + bw / 3), (cx + 110, cx + bw - 10)): c.move_to(ax, ey + 470); c.line_to(bx, by); c.stroke()
    c.set_source_rgb(*rgb('#3a3a44')); c.rectangle(cx - 40, by - 70, 80, 30); c.fill()   # burner frame
    c.set_source_rgb(*rgb('#a07040')); c.rectangle(cx - bw, by, 2 * bw, 120); c.fill()   # wicker basket
    c.set_source_rgb(*rgb('#8a5e34'))
    for yy in range(int(by) + 18, int(tip) - 6, 26): c.rectangle(cx - bw, yy, 2 * bw, 6); c.fill()
    for xx in range(int(cx - bw) + 30, int(cx + bw), 60): c.rectangle(xx, by, 6, 120); c.fill()
    c.set_source_rgb(*rgb('#6a4424')); rrect(c, cx - bw - 10, by - 14, 2 * bw + 20, 26, 10); c.fill()   # rim
    c.set_source_rgb(*rgb('#6a4424')); c.rectangle(cx - bw, tip - 10, 2 * bw, 10); c.fill()
    for s in (-1, 1):   # sandbags
        sx = cx + s * (bw - 40)
        c.set_source_rgb(*rgb('#c8b890')); c.save(); c.translate(sx, by + 60); c.scale(24, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#8a7a5a')); c.rectangle(sx - 10, by + 30, 20, 8); c.fill()
    rx = XMIN - R - 66
    c.set_source_rgb(*rgb('#ff3a5a')); c.rectangle(rx - 8, tip - 3, 56, 6); c.fill()

def draw_springs(c, t):   # two green trampolines
    for sp in SPRINGS:
        x = sp['x']; k = 0.0
        for (ts, xs) in SPR_T:
            if xs == x and 0 <= t - ts < 0.25: k = 1 - (t - ts) / 0.25
        w_ = 82; top = GROUND - 46
        c.set_source_rgb(*rgb('#3a3a44')); c.set_line_width(8)
        for dx in (-w_ + 12, w_ - 12): c.move_to(x + dx, top); c.line_to(x + dx * 1.05, GROUND); c.stroke()
        c.set_source_rgb(*rgb('#2a2a30')); c.save(); c.translate(x, top + 14 * k); c.scale(w_ - 8, 12 + 6 * k); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # mat
        c.set_source_rgb(*rgb('#3cc860')); c.set_line_width(10); c.save(); c.translate(x, top); c.scale(w_, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.stroke()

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
    if T_FAIL and abs(t - T_FAIL) < 0.5 / FPS: PS.spawn(FX, TIP[fi] + 10, 16, (0.6, 0.45, 0.3), 380, 0.5, grav=1500, r=6)
    for j in JOLTS:
        if abs(t - j['t']) < 0.5 / FPS and j['t'] < S.T_RES and j['d'] > 20:
            PS.spawn(W / 2 + rng.uniform(-200, 200), TIP[fi] - 30, 3, (0.9, 0.85, 0.7), 120, 0.6, grav=1200, r=4)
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
