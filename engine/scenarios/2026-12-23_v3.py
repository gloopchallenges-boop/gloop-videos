"""2026-12-23 v3 — HEIGHT GAUGE – ROOF m (STYLE TEST, bright scene; based on 2026-12-17 v3 umbrella). Gloop is a passive rigid
ball (Ball) bouncing on the lawn of a sunny fairground, between a stack of pastel prize boxes and a striped ticket booth.
A giant carousel roof (striped, bulb rim, scalloped valance) is slipping down its center pole in seeded-random jolts.
Two small trampolines launch him much higher when he happens to land on one. A ruler on the side marks every bounce peak
and the roof height; header shows `ROOF x.x m`. If his top touches the valance during the countdown -> SQUASHED (fail,
flattened then pops back dizzy). Timer ends -> the roof locks and cranks back up."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the falling carousel'
SEED = int(os.environ.get('SEED', 27))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE FALLING CAROUSEL?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 150
S.CARD = ['*TRAMPOLINES|#3cc8c0* bounce Gloop up high', 'Will the *ROOF|#ff5a6e* squash him?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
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
    bx_ = bar(c, p, f'ROOF {g:.1f} m', good_bad_col(p), 0.12 if jolt else 0, bw=640, x_off=36)
    c.save(); c.translate(bx_ - 52, 231)
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(-3, -4, 6, 30); c.fill()   # carousel icon
    for k, col in enumerate(('#ff5a6e', '#ffffff', '#8a6ae0')):
        c.set_source_rgb(*rgb(col)); c.move_to(0, -30); c.line_to(-30 + k * 20, -4); c.line_to(-10 + k * 20, -4); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#ffd8e8')); c.rectangle(-30, -6, 60, 8); c.fill()
    c.restore()
S.draw_bar = draw_bar



CLOUDS = [(160, 560, 1.0), (760, 700, 0.8), (480, 820, 0.6)]
PANELS = ('#ff5a6e', '#ffffff', '#8a6ae0', '#ffffff')
def draw_room(c, t, f):
    # sunny fairground: blue sky, clouds, green hills, a big Ferris wheel, bunting; grass between a stack of prize boxes and a ticket booth
    c.set_source_rgb(*rgb('#7cc8f0')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#a4dcf6')); c.rectangle(0, 1000, W, 300); c.fill()
    for (x, y, s_) in CLOUDS:
        x = (x + t * 12 * s_) % (W + 300) - 150
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in ((0, 0, 50), (55, -18, 60), (115, 0, 48), (55, 14, 52)): c.arc(x + dx * s_, y + dy * s_, r * s_, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#8ad08a')); c.move_to(0, 1260)   # far hills
    for x in range(0, W + 1, 60): c.line_to(x, 1200 - 50 * math.sin(x / 210 + 0.5))
    c.line_to(W, 1400); c.line_to(0, 1400); c.close_path(); c.fill()
    # big Ferris wheel (slowly turning)
    cx, cy, rr = 560, 1020, 230
    c.set_source_rgb(*rgb('#ffffff')); c.set_line_width(10); c.arc(cx, cy, rr, 0, 2 * math.pi); c.stroke()
    c.set_line_width(4)
    for k in range(12):
        a_ = t * 0.25 + k * math.pi / 6; c.move_to(cx, cy); c.line_to(cx + rr * math.cos(a_), cy + rr * math.sin(a_)); c.stroke()
    c.set_line_width(12); c.move_to(cx - 120, 1330); c.line_to(cx, cy); c.line_to(cx + 120, 1330); c.stroke()
    for k in range(12):
        a_ = t * 0.25 + k * math.pi / 6; gx_, gy_ = cx + rr * math.cos(a_), cy + rr * math.sin(a_)
        c.set_source_rgb(*rgb(('#ff7aa0', '#5ab0f0', '#7adcc0', '#b08ae0')[k % 4])); rrect(c, gx_ - 22, gy_ + 4, 44, 34, 10); c.fill()
        c.set_source_rgb(1, 1, 1)
    c.arc(cx, cy, 18, 0, 2 * math.pi); c.fill()
    # bunting across the sky
    c.set_source_rgb(*rgb('#ffffff')); c.set_line_width(3); c.move_to(0, 1120); c.curve_to(300, 1180, 700, 1180, W, 1120); c.stroke()
    for k in range(13):
        x = 40 + k * 80; y = 1120 + 60 * math.sin(math.pi * x / W) * 0.95
        c.set_source_rgb(*rgb(('#ff5a6e', '#5ab0f0', '#7adcc0', '#b08ae0')[k % 4])); c.move_to(x - 18, y); c.line_to(x + 18, y); c.line_to(x, y + 36); c.close_path(); c.fill()
    # fair grass
    c.set_source_rgb(*rgb('#6cc070')); c.rectangle(0, 1380, W, GROUND - 1380); c.fill()
    c.set_source_rgb(*rgb('#5ab060'))
    for k in range(16): c.save(); c.translate((k * 137) % W, 1420 + (k * 53) % 180); c.scale(30, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    x0, x1 = XMIN - R, XMAX + R
    # left wall: stack of pastel prize boxes with ribbons
    c.set_source_rgb(*rgb('#e8f0f8')); c.rectangle(-20, 760, x0 + 20, H); c.fill()
    for k, yy in enumerate(range(GROUND - 110, 740, -110)):
        col = ('#ff9ab8', '#7ab8f0', '#9ae0c8', '#c8a8f0')[k % 4]
        c.set_source_rgb(*rgb(col)); c.rectangle(-20, yy + 4, x0 + 16, 104); c.fill()
        c.set_source_rgb(1, 1, 1); c.rectangle(x0 * 0.45, yy + 4, 16, 104); c.fill(); c.rectangle(-20, yy + 48, x0 + 16, 14); c.fill()
    # right wall: striped ticket booth with a little window
    c.set_source_rgb(*rgb('#ffffff')); c.rectangle(x1, 720, W - x1 + 20, H); c.fill()
    c.set_source_rgb(*rgb('#ff5a6e'))
    for xx in range(int(x1), W + 20, 44): c.rectangle(xx, 760, 22, GROUND - 760); c.fill()
    c.set_source_rgb(*rgb('#2a8ae0')); c.move_to(x1 - 20, 770); c.line_to((x1 + W) / 2 + 10, 650); c.line_to(W + 30, 770); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a6aa0')); rrect(c, x1 + 30, 900, W - x1 - 40, 120, 12); c.fill()
    c.set_source_rgb(*rgb('#ffffff')); rrect(c, x1 + 26, 1020, W - x1 - 32, 20, 6); c.fill()
    # grass floor he bounces on (sunlit lawn with a path)
    c.set_source_rgb(*rgb('#d6cfe6')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()   # lavender paving
    c.set_source_rgb(*rgb('#bdb4d4'))
    for k in range(1, 6): c.rectangle(0, GROUND + k * 56, W, 4); c.fill()
    for r_ in range(6):
        for k in range(0, W + 90, 110): c.rectangle(k + (55 if r_ % 2 else 0), GROUND + r_ * 56, 4, 56); c.fill()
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

def draw_ceiling(c, t, f):   # the giant carousel roof sinking down its center pole; scallop bottoms = TIP
    tip = TIP[f]; x0, x1 = XMIN - R - 30, XMAX + R + 30; top = HEAD - 40; n = 8; tw = (x1 - x0) / n; sd = 34
    band = tip - sd - 70
    for k in range(n):   # striped roof panels down to the rim band
        xa = x0 + k * tw; xb = xa + tw
        c.set_source_rgb(*rgb(PANELS[k % 4])); c.rectangle(xa, top, tw, band - top + 2); c.fill()
    c.set_source_rgb(*rgb('#ffd8e8')); c.rectangle(x0, band, x1 - x0, 70); c.fill()   # rim band with light bulbs
    c.set_source_rgb(*rgb('#b04a7a')); c.rectangle(x0, band, x1 - x0, 8); c.fill()
    for k in range(17):
        bx = x0 + 30 + k * (x1 - x0 - 60) / 16; on = (k + int(t * 4)) % 2
        c.set_source_rgb(*rgb('#ffffff' if on else '#f0c8dc')); c.arc(bx, band + 36, 10, 0, 2 * math.pi); c.fill()
    for k in range(n):   # scalloped valance
        xa = x0 + k * tw; xb = xa + tw
        c.set_source_rgb(*rgb(('#8a6ae0', '#ff5a6e')[k % 2]))
        c.move_to(xa, band + 68); c.line_to(xb, band + 68); c.line_to(xb, tip - sd)
        c.curve_to(xb - tw * 0.2, tip + 2, xa + tw * 0.2, tip + 2, xa, tip - sd); c.close_path(); c.fill()
    for k in range(n):   # little tassels under each scallop
        xm = x0 + (k + 0.5) * tw
        c.set_source_rgb(*rgb('#ffffff')); c.arc(xm, tip - 4, 6, 0, 2 * math.pi); c.fill()
    rx = XMIN - R - 66   # height marker on the ruler
    c.set_source_rgb(*rgb('#ff3a5a')); c.rectangle(rx - 8, tip - 3, 56, 6); c.fill()

def draw_springs(c, t):   # two small round trampolines on the grass (side view)
    for i, sp in enumerate(SPRINGS):
        x = sp['x']; k = 0.0
        for (ts, xs) in SPR_T:
            if xs == x and 0 <= t - ts < 0.25: k = 1 - (t - ts) / 0.25
        w_ = 84; col = ('#3cc8c0', '#5ab0f0')[i % 2]
        c.set_source_rgb(*rgb('#4a4a5a')); c.set_line_width(7)
        for s_ in (-0.8, 0.8): c.move_to(x + s_ * w_, GROUND - 34); c.line_to(x + s_ * w_ * 1.05, GROUND); c.stroke()
        c.set_source_rgb(*rgb('#2a2a34')); c.save(); c.translate(x, GROUND - 34 + 10 * k); c.scale(w_, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb(col)); c.set_line_width(12); c.save(); c.translate(x, GROUND - 38); c.scale(w_ + 6, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.stroke()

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
