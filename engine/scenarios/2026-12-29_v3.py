"""2026-12-29 v3 — HEIGHT GAUGE – MUSHROOM m (STYLE TEST, bright scene; reskin of 2026-12-23 v3 carousel). Gloop is a passive
rigid ball (Ball) bouncing on the moss of a sunny fairy garden, between a stack of pastel flowerpots and a giant mint watering
can. A giant red toadstool cap (white spots, cream gills, frilly edge) is sinking down its stalk in seeded-random jolts.
Two little bouncy blue toadstools launch him much higher when he happens to land on one. A ruler on the side marks every
bounce peak and the cap height; header shows `CAP x.x m`. If his top touches the gills during the countdown -> SQUASHED
(fail, flattened then pops back dizzy). Timer ends -> the cap stops and springs back up."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant mushroom'
SEED = int(os.environ.get('SEED', 19))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT MUSHROOM?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 150
S.CARD = ['Little *MUSHROOMS|#3cc8c0* bounce Gloop up', 'Will the big *CAP|#ff5a6e* squash him?']; S.STREAK = int(os.environ.get('STREAK', 1)); S.CTA = True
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
    bx_ = bar(c, p, f'CAP {g:.1f} m', good_bad_col(p), 0.12 if jolt else 0, bw=640, x_off=36)
    c.save(); c.translate(bx_ - 52, 231)
    c.set_source_rgb(*rgb('#fff0dc')); rrect(c, -9, -6, 18, 30, 5); c.fill()   # toadstool icon
    c.set_source_rgb(*rgb('#e8405a')); c.save(); c.translate(0, -4); c.scale(32, 24); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(-12, -14, 5, 0, 2 * math.pi); c.fill(); c.arc(9, -18, 6, 0, 2 * math.pi); c.fill()
    c.restore()
S.draw_bar = draw_bar



CLOUDS = [(160, 560, 1.0), (760, 700, 0.8), (480, 820, 0.6)]
FLOWERS = [((k * 97) % 1080, 1330 + (k * 41) % 50, ('#ff8ac0', '#ffffff', '#b08ae0', '#7ab8f0', '#ffe070')[k % 5]) for k in range(26)]
def draw_room(c, t, f):
    # sunny fairy garden: blue sky, clouds, pastel hills, a little round-door fairy cottage, white picket fence + flowers; mossy lawn
    # between a stack of pastel flowerpots and a giant mint watering can
    c.set_source_rgb(*rgb('#7cc8f0')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#a4dcf6')); c.rectangle(0, 1000, W, 300); c.fill()
    for (x, y, s_) in CLOUDS:
        x = (x + t * 12 * s_) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in ((0, 0, 50), (55, -18, 60), (115, 0, 48), (55, 14, 52)): c.arc(x + dx * s_, y + dy * s_, r * s_, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#a8dca0')); c.move_to(0, 1200)   # far hills
    for x in range(0, W + 1, 60): c.line_to(x, 1130 - 60 * math.sin(x / 190 + 1.2))
    c.line_to(W, 1400); c.line_to(0, 1400); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8ad08a')); c.move_to(0, 1260)
    for x in range(0, W + 1, 60): c.line_to(x, 1210 - 40 * math.sin(x / 150 + 3.0))
    c.line_to(W, 1400); c.line_to(0, 1400); c.close_path(); c.fill()
    hx, hy = 560, 1240   # little fairy cottage on the hill
    c.set_source_rgb(*rgb('#f4ecdc')); c.rectangle(hx - 90, hy - 120, 180, 120); c.fill()
    c.set_source_rgb(*rgb('#8a6ae0')); c.move_to(hx - 115, hy - 115); c.line_to(hx, hy - 210); c.line_to(hx + 115, hy - 115); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3aa0a0')); c.arc(hx, hy - 36, 32, math.pi, 2 * math.pi); c.rectangle(hx - 32, hy - 36, 64, 36); c.fill()   # round door
    c.set_source_rgb(*rgb('#7ab8f0')); c.arc(hx - 56, hy - 76, 16, 0, 2 * math.pi); c.fill(); c.arc(hx + 56, hy - 76, 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.set_line_width(3)
    for wx in (hx - 56, hx + 56): c.move_to(wx - 16, hy - 76); c.line_to(wx + 16, hy - 76); c.stroke(); c.move_to(wx, hy - 92); c.line_to(wx, hy - 60); c.stroke()
    c.set_source_rgb(*rgb('#ffffff'))   # white picket fence
    c.rectangle(0, 1300, W, 10); c.fill(); c.rectangle(0, 1340, W, 10); c.fill()
    for xx in range(10, W, 46): c.move_to(xx, 1380); c.line_to(xx, 1290); c.line_to(xx + 12, 1276); c.line_to(xx + 24, 1290); c.line_to(xx + 24, 1380); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#6cc070')); c.rectangle(0, 1370, W, GROUND - 1370); c.fill()   # lawn
    for (fx, fy, col) in FLOWERS:
        c.set_source_rgb(*rgb('#4a9a50')); c.rectangle(fx - 2, fy, 4, 50); c.fill()
        c.set_source_rgb(*rgb(col))
        for k in range(5): a_ = k * 1.257 + 0.3 * math.sin(t + fx); c.arc(fx + 9 * math.cos(a_), fy + 9 * math.sin(a_), 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#ffe070' if col != '#ffe070' else '#ffffff')); c.arc(fx, fy, 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#5ab060'))
    for k in range(16): c.save(); c.translate((k * 137) % W, 1440 + (k * 53) % 160); c.scale(30, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    x0, x1 = XMIN - R, XMAX + R
    # left wall: stack of pastel flowerpots with little plants
    for k, yy in enumerate(range(GROUND - 120, 700, -120)):
        col = ('#7ab8f0', '#ff9ab8', '#9ae0c8', '#c8a8f0')[k % 4]
        c.set_source_rgb(*rgb(col)); c.move_to(-20, yy + 10); c.line_to(x0, yy + 10); c.line_to(x0 - 12, yy + 120); c.line_to(-20, yy + 120); c.close_path(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5); c.rectangle(-20, yy + 10, x0 + 6, 22); c.fill()
    # right wall: giant mint watering can (body + spout over the lawn)
    c.set_source_rgb(*rgb('#8ad8c4')); rrect(c, x1, 760, W - x1 + 40, GROUND - 760, 24); c.fill()
    c.set_source_rgb(*rgb('#6cc0aa')); c.rectangle(x1, 830, W - x1, 26); c.fill(); c.rectangle(x1, GROUND - 120, W - x1, 26); c.fill()
    c.set_source_rgb(*rgb('#6cc0aa')); c.set_line_width(26); c.arc(x1 + 110, 760, 70, math.pi, 2 * math.pi); c.stroke()   # handle
    c.set_source_rgb(*rgb('#ffffff')); c.arc(x1 + 70, 1100, 22, 0, 2 * math.pi); c.fill()   # painted daisy
    c.set_source_rgb(*rgb('#ff8ac0'))
    for k in range(6): a_ = k * 1.047; c.arc(x1 + 70 + 30 * math.cos(a_), 1100 + 30 * math.sin(a_), 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffe070')); c.arc(x1 + 70, 1100, 14, 0, 2 * math.pi); c.fill()
    # mossy floor he bounces on
    c.set_source_rgb(*rgb('#b4dcaa')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#9cca94'))
    for r_ in range(6):
        for k in range(0, W + 90, 120): c.save(); c.translate(k + (60 if r_ % 2 else 0), GROUND + 30 + r_ * 50); c.scale(34, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(0, GROUND - 2, W, 6); c.fill()
    rx = XMIN - R - 66   # ruler post on the left
    c.set_source_rgb(*rgb('#fff4dc')); c.rectangle(rx, TIP0 - 40, 40, GROUND - 90 - TIP0 + 40); c.fill()
    c.set_source_rgb(0.15, 0.12, 0.1)
    for k in range(1, 9):
        y = GROUND - k * PPM
        if y < TIP0 - 40: break
        c.rectangle(rx, y - 2, 22, 4); c.fill()
        font(c, 22); c.move_to(rx + 24, y + 8); c.show_text(str(k))
        if y - PPM / 2 > TIP0 - 40: c.rectangle(rx, y - PPM / 2 - 1, 12, 2); c.fill()

SPOTS = [(-0.38, 0.35, 46), (-0.05, 0.6, 38), (0.3, 0.3, 52), (-0.7, 0.62, 30), (0.66, 0.6, 34), (0.08, 0.15, 30)]
def draw_ceiling(c, t, f):   # the giant toadstool cap sinking down its stalk; frilly gill edge bottom = TIP
    tip = TIP[f]; x0, x1 = XMIN - R - 30, XMAX + R + 30; top = HEAD - 40; gill = 90; band = tip - gill
    c.set_source_rgb(*rgb('#e8405a')); c.rectangle(x0 - 60, top, x1 - x0 + 120, band - top + 4); c.fill()   # red cap
    c.set_source_rgb(*rgb('#d03650')); c.rectangle(x0 - 60, band - 26, x1 - x0 + 120, 30); c.fill()   # cap rim shade
    cw = x1 - x0
    for (u, v, rr) in SPOTS:   # white spots (stay on the cap above the rim)
        sy = band - 40 - v * 380
        if sy - rr < top: continue
        c.set_source_rgb(*rgb('#ffffff')); c.save(); c.translate(W / 2 + u * cw / 2, sy); c.scale(rr, rr * 0.8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#fff0dc')); c.rectangle(x0, band, cw, gill - 14); c.fill()   # cream gills underneath
    c.set_source_rgb(*rgb('#e8d4b8')); c.set_line_width(3)
    for k in range(40):
        xx = x0 + 10 + k * (cw - 20) / 39; c.move_to(W / 2 + (xx - W / 2) * 0.6, band + 2); c.line_to(xx, tip - 14); c.stroke()
    c.set_source_rgb(*rgb('#fff0dc')); n = 14; tw = cw / n   # frilly edge
    c.move_to(x0, tip - 16)
    for k in range(n): xa = x0 + k * tw; c.curve_to(xa + tw * 0.2, tip + 2, xa + tw * 0.8, tip + 2, xa + tw, tip - 16)
    c.line_to(x1, band); c.line_to(x0, band); c.close_path(); c.fill()
    rx = XMIN - R - 66   # height marker on the ruler
    c.set_source_rgb(*rgb('#ff3a5a')); c.rectangle(rx - 8, tip - 3, 56, 6); c.fill()

def draw_springs(c, t):   # two little bouncy blue toadstools on the moss (they squish when he lands)
    for i, sp in enumerate(SPRINGS):
        x = sp['x']; k = 0.0
        for (ts, xs) in SPR_T:
            if xs == x and 0 <= t - ts < 0.25: k = 1 - (t - ts) / 0.25
        col = ('#3cc8c0', '#5ab0f0')[i % 2]
        c.set_source_rgb(*rgb('#fff4e4')); rrect(c, x - 18, GROUND - 40 + 8 * k, 36, 40 - 8 * k, 10); c.fill()   # stem
        c.set_source_rgb(*rgb(col)); c.save(); c.translate(x, GROUND - 38 + 10 * k); c.scale(80, 30 - 8 * k); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1)
        for (dx, dy) in ((-40, -12), (0, -22), (38, -10)): c.arc(x + dx, GROUND - 38 + 10 * k + dy * (1 - 0.3 * k), 6, 0, 2 * math.pi); c.fill()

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
