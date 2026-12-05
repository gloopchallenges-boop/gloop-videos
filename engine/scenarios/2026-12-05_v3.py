"""2026-12-05 v3 — HEIGHT GAUGE – CABLE CAR m (STYLE TEST, bright scene; based on 2026-11-29 v3 balloon). Gloop is a passive
rigid ball (Ball) bouncing on the packed snow of a sunny ski-village slope between two stacks of pastel gift boxes. A giant
red cable-car cabin is sagging down off its cable right on top of him, dropping in seeded-random jolts. Two inflatable snow
tubes launch him much higher when he happens to land on one. A ruler on the side marks every bounce peak and the cabin
height; header shows `CABLE CAR x.x m`. If his top ever touches the cabin during the countdown -> SQUASHED (fail, flattened
then pops back dizzy). Timer ends -> the cable tightens and the cabin is hauled back up."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the cable car'
SEED = int(os.environ.get('SEED', 16))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE CABLE CAR?'; S.HOOK2_SIZE = 96; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 150
S.CARD = ['*SNOW TUBES* bounce Gloop up high', 'Will the *CABLE CAR|#ff5a6a* squash him?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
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
    bx_ = bar(c, p, f'CABLE CAR {g:.1f} m', good_bad_col(p), 0.12 if jolt else 0, bw=640, x_off=36)
    c.save(); c.translate(bx_ - 52, 231); c.set_source_rgb(0.85, 0.85, 0.9); c.set_line_width(3); c.move_to(-26, -24); c.line_to(26, -14); c.stroke(); c.move_to(0, -19); c.line_to(0, -8); c.stroke()
    c.set_source_rgb(*rgb('#e04a5a')); rrect(c, -18, -8, 36, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#bfe6ff')); c.rectangle(-13, -3, 11, 10); c.fill(); c.rectangle(2, -3, 11, 10); c.fill()
    c.restore()
S.draw_bar = draw_bar



CLOUDS = [(160, 700, 1.0), (760, 860, 0.8), (480, 1010, 0.6)]
def pine(c, x, y, s, col, snow=True):
    for k in range(3):
        w_ = (70 - k * 16) * s; yy = y - k * 55 * s
        c.set_source_rgb(*rgb(col)); c.move_to(x - w_, yy); c.line_to(x, yy - 90 * s); c.line_to(x + w_, yy); c.close_path(); c.fill()
        if snow: c.set_source_rgb(1, 1, 1); c.move_to(x - w_ * 0.35, yy - 58 * s); c.line_to(x, yy - 90 * s); c.line_to(x + w_ * 0.35, yy - 58 * s); c.close_path(); c.fill()
def draw_room(c, t, f):
    # sunny ski village: blue sky, clouds, pastel snowy peaks, chalets, pines, snow floor, gift-box stacks as walls
    c.set_source_rgb(*rgb('#7cc4ee')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#a0d6f4')); c.rectangle(0, 880, W, 420); c.fill()
    c.set_source_rgb(*rgb('#fff6d8')); c.arc(860, 600, 54, 0, 2 * math.pi); c.fill()
    for (x, y, s_) in CLOUDS:
        x = (x + t * 12 * s_) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in ((0, 0, 50), (55, -18, 60), (115, 0, 48), (55, 14, 52)): c.arc(x + dx * s_, y + dy * s_, r * s_, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#b8c8f0')); c.move_to(0, 1200); c.line_to(220, 900); c.line_to(420, 1120); c.line_to(640, 860); c.line_to(900, 1140); c.line_to(W, 1010); c.line_to(W, 1300); c.line_to(0, 1300); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1)
    for (px, py) in ((220, 900), (640, 860)): c.move_to(px - 80, py + 110); c.line_to(px, py); c.line_to(px + 80, py + 110); c.line_to(px + 30, py + 90); c.line_to(px, py + 116); c.line_to(px - 30, py + 92); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e6f0fa')); c.move_to(0, 1320); c.curve_to(300, 1220, 600, 1260, W, 1230); c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    for (x, col) in ((300, '#e86a8a'), (470, '#6ab0e0'), (660, '#a07ad8')):   # little chalets
        c.set_source_rgb(*rgb(col)); c.rectangle(x - 46, 1262, 92, 66); c.fill()
        c.set_source_rgb(1, 1, 1); c.move_to(x - 62, 1266); c.line_to(x, 1214); c.line_to(x + 62, 1266); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#fff4c0')); c.rectangle(x - 14, 1284, 28, 24); c.fill()
    for (x, s_) in ((140, 0.9), (220, 0.7), (820, 0.85), (900, 0.65)): pine(c, x, 1330, s_, '#3a9a6a')
    for (x0, x1) in ((0, XMIN - R), (XMAX + R, W)):   # stacked pastel gift boxes (walls)
        for k, yy in enumerate(range(GROUND - 120, 900, -120)):
            col = (('#4aa0d8', '#9a7ad8') if x0 == 0 else ('#3cb8a0', '#e86a8a'))[k % 2]
            c.set_source_rgb(*rgb(col)); c.rectangle(x0, yy + 2, x1 - x0, 114); c.fill()
            c.set_source_rgba(1, 1, 1, 0.75); xm = (x0 + x1) / 2
            c.rectangle(xm - 7, yy + 2, 14, 114); c.fill()   # ribbon
        c.set_source_rgba(1, 1, 1, 0.9); xm = (x0 + x1) / 2; ty = GROUND - 120 * len(range(GROUND - 120, 900, -120))
        for sg in (-1, 1): c.save(); c.translate(xm + sg * 24, ty + 106); c.rotate(sg * 0.4); c.scale(26, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # bow on top
    c.set_source_rgb(*rgb('#dde9f5')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()   # snow floor
    c.set_source_rgb(*rgb('#cddcec'))
    for k in range(1, 6): c.rectangle(0, GROUND + k * 48, W, 4); c.fill()
    c.set_source_rgb(*rgb('#c8dcee')); c.rectangle(0, GROUND - 2, W, 6); c.fill()
    rx = XMIN - R - 66   # ruler post on the left
    c.set_source_rgb(*rgb('#fff4dc')); c.rectangle(rx, TIP0 - 40, 40, GROUND - 90 - TIP0 + 40); c.fill()
    c.set_source_rgb(0.15, 0.12, 0.1)
    for k in range(1, 9):
        y = GROUND - k * PPM
        if y < TIP0 - 40: break
        c.rectangle(rx, y - 2, 22, 4); c.fill()
        font(c, 22); c.move_to(rx + 24, y + 8); c.show_text(str(k))
        if y - PPM / 2 > TIP0 - 40: c.rectangle(rx, y - PPM / 2 - 1, 12, 2); c.fill()

CABH = 330
def draw_ceiling(c, t, f):   # giant cable-car cabin hanging off a sagging cable; bottom of the cabin = TIP
    tip = TIP[f]; cx = W / 2 + 10 * math.sin(t * 0.9); x0, x1 = XMIN - R - 30, XMAX + R + 30
    bw = (x1 - x0) * 0.40; top = tip - CABH; gy_ = top - 150   # grip on the cable
    c.set_source_rgb(*rgb('#4a4a58')); c.set_line_width(9)
    c.move_to(-20, HEAD + 60); c.line_to(cx, gy_); c.line_to(W + 20, HEAD + 20); c.stroke()   # sagging cable
    c.set_source_rgb(*rgb('#5a5a6a')); rrect(c, cx - 50, gy_ - 22, 100, 36, 12); c.fill()   # grip carriage
    c.set_source_rgb(*rgb('#3a3a48')); c.arc(cx - 26, gy_ - 6, 14, 0, 2 * math.pi); c.fill(); c.arc(cx + 26, gy_ - 6, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#6a6a7a')); c.set_line_width(16); c.move_to(cx, gy_ + 10); c.line_to(cx, top - 26); c.stroke()   # hanger arm
    c.move_to(cx - 120, top - 6); c.line_to(cx, top - 30); c.line_to(cx + 120, top - 6); c.stroke()
    c.set_source_rgb(*rgb('#c83a4a')); rrect(c, cx - bw - 10, top - 20, 2 * bw + 20, 36, 14); c.fill()   # roof
    c.set_source_rgb(*rgb('#e04a5a')); rrect(c, cx - bw, top, 2 * bw, CABH, 26); c.fill()   # cabin body
    c.set_source_rgb(*rgb('#bfe6ff'))
    nw = 4; ww = (2 * bw - 60) / nw
    for k in range(nw): rrect(c, cx - bw + 30 + k * ww + 6, top + 40, ww - 12, 140, 12); c.fill()   # windows
    c.set_source_rgba(1, 1, 1, 0.5)
    for k in range(nw): c.move_to(cx - bw + 50 + k * ww, top + 170); c.line_to(cx - bw + 80 + k * ww, top + 50); c.line_to(cx - bw + 100 + k * ww, top + 50); c.line_to(cx - bw + 70 + k * ww, top + 170); c.close_path(); c.fill()   # glints
    c.set_source_rgb(1, 1, 1); c.rectangle(cx - bw, top + 210, 2 * bw, 22); c.fill()   # white stripe
    c.set_source_rgb(*rgb('#a82a3a')); rrect(c, cx - bw, tip - 40, 2 * bw, 40, 14); c.fill()   # floor skirt
    c.set_source_rgb(*rgb('#ffffff')); font(c, 34); s_ = 'No. 7'; e = c.text_extents(s_); c.move_to(cx + bw - e.width - 40, top + 272); c.show_text(s_)
    rx = XMIN - R - 66
    c.set_source_rgb(*rgb('#ff3a5a')); c.rectangle(rx - 8, tip - 3, 56, 6); c.fill()

def draw_springs(c, t):   # two inflatable snow tubes (side view)
    for i, sp in enumerate(SPRINGS):
        x = sp['x']; k = 0.0
        for (ts, xs) in SPR_T:
            if xs == x and 0 <= t - ts < 0.25: k = 1 - (t - ts) / 0.25
        w_ = 84; hh = 26 - 10 * k; cy = GROUND - hh
        col = ('#3cb8e0', '#e86aa8')[i % 2]
        c.set_source_rgb(*rgb(col)); c.save(); c.translate(x, cy); c.scale(w_ + 6 * k, hh); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.save(); c.translate(x, cy - hh * 0.35); c.scale(w_ * 0.42, hh * 0.3); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # hole
        c.set_source_rgba(1, 1, 1, 0.5); c.save(); c.translate(x - w_ * 0.5, cy - hh * 0.4); c.scale(18, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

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
