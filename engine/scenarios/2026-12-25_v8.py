"""2026-12-25 v8 — HEIGHT GAUGE – ROOF m: the GINGERBREAD ROOF (Christmas special; night reskin of 2026-12-23 v3 carousel, normal
style: no card/streak/CTA). Candy village on Christmas night; a giant gingerbread roof (shingles, icing band with gumdrops, icing
scallops) slips down in seeded jolts; two giant springy marshmallows launch Gloop high. Walls: iced gingerbread blocks / giant
candy-cane pillar. Skin antlers. Base notes follow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('antlers')

SAY = 'the gingerbread roof'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GINGERBREAD ROOF?'; S.HOOK2_SIZE = 80; S.FAIL_WORD = 'SQUASHED!'; S.FAIL_SIZE = 150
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
    c.set_source_rgb(*rgb('#8a5a30')); c.move_to(-32, 4); c.line_to(0, -28); c.line_to(32, 4); c.close_path(); c.fill()   # gingerbread roof icon
    c.set_source_rgb(*rgb('#f2f0ea')); c.set_line_width(6); c.move_to(-32, 4); c.line_to(0, -28); c.line_to(32, 4); c.stroke()
    c.set_source_rgb(*rgb('#8a5a30')); c.rectangle(-20, 4, 40, 22); c.fill()
    c.restore()
S.draw_bar = draw_bar



PANELS = ('#7a4a26', '#6e4222', '#7a4a26', '#6e4222')
STARS8 = [(rng.uniform(0, W), rng.uniform(HEAD + 380, 1000), rng.uniform(1.4, 2.4)) for _ in range(24)]
def iced_blocks(c, x0, y0, x1, y1, seed):   # stacked gingerbread blocks with white icing zigzags (walls)
    c.set_source_rgb(*rgb('#4a2a16')); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    for j, yy in enumerate(range(int(y0), int(y1), 92)):
        off = (j % 2) * 60
        for xx in range(int(x0) - 120 + off, int(x1), 120):
            c.set_source_rgb(*rgb(('#8a5a30', '#7e522c', '#946236')[(j + xx // 120 + seed) % 3])); rrect(c, xx + 4, yy + 4, 112, 84, 10); c.fill()
            c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(4)
            for q in range(4): c.move_to(xx + 18 + q * 24, yy + 70); c.line_to(xx + 28 + q * 24, yy + 60); c.stroke()
    c.restore()
    c.set_source_rgb(*rgb('#f2f0ea')); rrect(c, x0 - 14, y0 - 40, x1 - x0 + 28, 44, 20); c.fill()
    for k, gx in enumerate(range(int(x0) + 20, int(x1), 56)):
        c.set_source_rgb(*rgb(('#c04848', '#3a9a5a', '#d0a030')[k % 3])); c.move_to(gx - 20, y0 - 34); c.curve_to(gx - 20, y0 - 74, gx + 20, y0 - 74, gx + 20, y0 - 34); c.close_path(); c.fill()
def draw_room(c, t, f):
    # candy village on Christmas night: stars, far gingerbread cottages with warm windows, candy-cane lamp posts, falling snow
    c.set_source_rgb(*rgb('#141a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r) in STARS8: c.set_source_rgba(1, 1, 0.95, 0.4 + 0.25 * math.sin(t * 2 + x)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for (hx, hw, hh, col) in ((60, 240, 260, '#3a2618'), (330, 200, 330, '#40291a'), (560, 260, 280, '#382416'), (840, 240, 310, '#3e281a')):
        top = 1400 - hh
        c.set_source_rgb(*rgb(col)); c.rectangle(hx, top, hw, hh); c.fill()
        c.move_to(hx - 20, top); c.line_to(hx + hw / 2, top - 100); c.line_to(hx + hw + 20, top); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c8c4bc')); c.set_line_width(7)
        c.move_to(hx - 20, top); c.line_to(hx + hw / 2, top - 100); c.line_to(hx + hw + 20, top); c.stroke()
        c.set_line_width(4)
        for q in range(int(hw / 26)): c.arc(hx + 13 + q * 26, top + 4, 13, 0, math.pi); c.stroke()
        for k in range(2):
            wx = hx + hw * (0.25 + 0.5 * k) - 26
            c.set_source_rgb(*rgb('#c8a060')); c.rectangle(wx, top + 70, 52, 60); c.fill()
            c.set_source_rgb(*rgb(col)); c.rectangle(wx + 24, top + 70, 4, 60); c.fill(); c.rectangle(wx, top + 98, 52, 4); c.fill()
    for lx in (300, 780):   # candy-cane lamp posts
        c.set_source_rgb(*rgb('#e8e4dc')); c.rectangle(lx - 8, 1160, 16, 240); c.fill()
        c.set_source_rgb(*rgb('#b8343a'))
        for k in range(8): c.move_to(lx - 8, 1170 + k * 30); c.line_to(lx + 8, 1158 + k * 30); c.line_to(lx + 8, 1172 + k * 30); c.line_to(lx - 8, 1184 + k * 30); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#e8e4dc')); c.set_line_width(16); c.arc(lx + 26, 1160, 26, math.pi, 2 * math.pi); c.stroke()
        c.set_source_rgb(*rgb('#f0d890')); c.arc(lx + 52, 1180, 12, 0, 2 * math.pi); c.fill()
    for i in range(26):
        sx = (i * 397 + t * 18 * (1 + i % 3)) % W; sy = (i * 131 + t * 60 * (1 + i % 2)) % (GROUND - 700) + 640
        c.set_source_rgba(1, 1, 1, 0.22 + 0.2 * ((i * 7) % 3) / 2); c.arc(sx, sy, 2.4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a465e')); c.rectangle(0, 1400, W, GROUND - 1400); c.fill()
    x0, x1 = XMIN - R, XMAX + R
    iced_blocks(c, -20, 820, x0, H, 0)   # left wall
    c.set_source_rgb(*rgb('#e8e4dc')); c.rectangle(x1, 780, W - x1 + 20, H); c.fill()   # right wall: giant candy-cane pillar
    c.save(); c.rectangle(x1, 780, W - x1 + 20, H); c.clip(); c.set_source_rgb(*rgb('#b8343a'))
    for k in range(-4, 24): yy = 780 + k * 70; c.move_to(x1, yy + 60); c.line_to(W + 20, yy); c.line_to(W + 20, yy + 34); c.line_to(x1, yy + 94); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#f2f0ea')); rrect(c, x1 - 10, 760, W - x1 + 30, 36, 16); c.fill()
    # snowy cobbles he bounces on
    c.set_source_rgb(*rgb('#c4d0de')); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    c.set_source_rgb(*rgb('#a8b6c8'))
    for r_ in range(6):
        for k in range(0, W + 90, 110): rrect(c, k + (55 if r_ % 2 else 0) + 4, GROUND + r_ * 56 + 6, 100, 46, 14); c.fill()
    c.set_source_rgb(*rgb('#eef3f8')); c.rectangle(0, GROUND - 2, W, 10); c.fill()
    rx = XMIN - R - 66   # ruler post on the left (a white icing stick)
    c.set_source_rgb(*rgb('#fff4dc')); c.rectangle(rx, TIP0 - 40, 40, GROUND - 90 - TIP0 + 40); c.fill()
    c.set_source_rgb(0.15, 0.12, 0.1)
    for k in range(1, 9):
        y = GROUND - k * PPM
        if y < TIP0 - 40: break
        c.rectangle(rx, y - 2, 22, 4); c.fill()
        font(c, 22); c.move_to(rx + 24, y + 8); c.show_text(str(k))
        if y - PPM / 2 > TIP0 - 40: c.rectangle(rx, y - PPM / 2 - 1, 12, 2); c.fill()

def draw_ceiling(c, t, f):   # the giant gingerbread roof sinking down; icing scallop bottoms = TIP
    tip = TIP[f]; x0, x1 = XMIN - R - 30, XMAX + R + 30; top = HEAD - 40; n = 8; tw = (x1 - x0) / n; sd = 34
    band = tip - sd - 70
    c.set_source_rgb(*rgb('#5a3418')); c.rectangle(x0, top, x1 - x0, band - top + 2); c.fill()
    c.save(); c.rectangle(x0, top, x1 - x0, band - top + 2); c.clip(); c.set_source_rgb(*rgb('#6e4020'))
    for j, yy in enumerate(range(int(band) - 70, top - 70, -70)):   # gingerbread shingles
        for k in range(-1, int((x1 - x0) / 90) + 2): rrect(c, x0 + k * 90 + (45 if j % 2 else 0) + 4, yy, 82, 62, 26); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#f2f0ea')); c.rectangle(x0, band, x1 - x0, 70); c.fill()   # thick icing band with gumdrops
    for k in range(17):
        bx = x0 + 30 + k * (x1 - x0 - 60) / 16
        c.set_source_rgb(*rgb(('#c04848', '#3a9a5a', '#d0a030', '#8a5ac0')[k % 4])); c.move_to(bx - 14, band + 52); c.curve_to(bx - 14, band + 18, bx + 14, band + 18, bx + 14, band + 52); c.close_path(); c.fill()
    for k in range(n):   # icing scallops with drips
        xa = x0 + k * tw; xb = xa + tw
        c.set_source_rgb(*rgb('#e8e4dc'))
        c.move_to(xa, band + 68); c.line_to(xb, band + 68); c.line_to(xb, tip - sd)
        c.curve_to(xb - tw * 0.2, tip + 2, xa + tw * 0.2, tip + 2, xa, tip - sd); c.close_path(); c.fill()
    for k in range(n):   # peppermint under each scallop
        xm = x0 + (k + 0.5) * tw
        c.set_source_rgb(*rgb('#f6f2f0')); c.arc(xm, tip - 10, 9, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#d83a3a')); c.arc(xm, tip - 10, 9, 0, 1.0); c.line_to(xm, tip - 10); c.fill(); c.arc(xm, tip - 10, 9, 2.1, 3.1); c.line_to(xm, tip - 10); c.fill(); c.arc(xm, tip - 10, 9, 4.2, 5.2); c.line_to(xm, tip - 10); c.fill()
    rx = XMIN - R - 66   # height marker on the ruler
    c.set_source_rgb(*rgb('#ff3a5a')); c.rectangle(rx - 8, tip - 3, 56, 6); c.fill()

def draw_springs(c, t):   # two giant springy marshmallows on the cobbles (side view)
    for i, sp in enumerate(SPRINGS):
        x = sp['x']; k = 0.0
        for (ts, xs) in SPR_T:
            if xs == x and 0 <= t - ts < 0.25: k = 1 - (t - ts) / 0.25
        w_ = 80; h_ = 44 * (1 - 0.35 * k); col = ('#f6f2f0', '#f6d0dc')[i % 2]
        c.set_source_rgb(*rgb(col)); rrect(c, x - w_, GROUND - h_ + 2, 2 * w_, h_, 18); c.fill()
        c.set_source_rgba(0, 0, 0, 0.12); rrect(c, x - w_, GROUND - h_ * 0.4, 2 * w_, h_ * 0.4, 12); c.fill()
        c.set_source_rgb(*rgb('#ffffff')); c.save(); c.translate(x, GROUND - h_ + 8); c.scale(w_ - 10, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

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
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        margin = min((GYS[i] - R) - TIP[i] for i in range(int(S.T_START * FPS), e + 1))
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'ceil_end', round(gap_m(e), 2), 'closest_px', round(margin), 'springs', len([s for s in SPR_T if S.T_START <= s[0] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
