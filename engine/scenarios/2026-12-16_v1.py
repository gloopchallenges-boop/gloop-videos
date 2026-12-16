"""2026-12-16 v1 — DAMAGE BAR – DOCK %: the GIANT SAWFISH (based on 2026-12-10 v3 badger, but a harbor dock over cutaway water).
Gloop is a passive rigid ball (Ball) bouncing on the old plank dock of a fishing harbor at night between a crate stack and a
pile of rope barrels. Every landing loosens the planks in proportion to the real impact speed; a giant sawfish cruising in the
water below rams its saw up into the planks at seeded-random moments (some aimed under where he is) — each ram jolts him if
he's touching the dock. DOCK 0% = it caves in and Gloop splashes into the harbor, soaked & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant sawfish'
SEED = int(os.environ.get('SEED', 8))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT SAWFISH?'; S.HOOK2_SIZE = 90; S.FAIL_WORD = 'SPLASH!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
DECK = 1300; R = 58; XMIN, XMAX = 200, 880; TANK_L, TANK_R = XMIN - R, XMAX + R; BFL = DECK + 420; TH = 46   # seabed, plank thickness
WS = DECK + 110   # water surface under the dock
LAND_K = float(os.environ.get('LAND_K', 0.0009)); RAM_D = (float(os.environ.get('BITE_S', 8)), float(os.environ.get('BITE_B', 20)))

# --- seeded saw rams
RAMS = []; t = 0.5
while t < S.T_END + 2:
    big = rng.random() < 0.4
    RAMS.append({'t': t, 'x': rng.uniform(TANK_L + 80, TANK_R - 80), 'big': big, 'aim': rng.random() < 0.3})
    t += rng.uniform(1.3, 2.8)

TER = Terrain(DECK, seed=SEED, bumps=0, amp=0, soft=False)
POOL = Terrain(WS + R * 0.95, seed=SEED, bumps=0, amp=0, soft=False)   # floats at the surface after the fall
N0 = int(40 * FPS); GX, GYS, GL = [], [], []
ball = Ball(rng.uniform(330, 750), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX, hop=rng.uniform(250, 310))
logp = 100.0; T_FAIL = None; DMG = []   # (t, x, amount, kind)
nl = 0
for f in range(N0):
    t = f / FPS
    live = T_FAIL is None and S.T_START <= t < S.T_END
    for r in RAMS:
        if abs(t - (r['t'] - 0.45)) < 0.5 / FPS and r['aim']: r['x'] = clamp(ball.x + rng.uniform(-50, 50), TANK_L + 60, TANK_R - 60)
        if abs(t - r['t']) < 0.5 / FPS and T_FAIL is None:
            if abs(ball.x - r['x']) < 150 and ball.height() < 20:   # the jolt throws him only if he's on the planks
                ball.push((ball.x - r['x']) * 2.2, -650)
            if live:
                d = RAM_D[1] if r['big'] else RAM_D[0]; logp -= d; DMG.append((t, r['x'], d, 'ram'))
                if logp <= 0: logp = 0; T_FAIL = t
    ball.step(t)
    while nl < len(ball.landings):
        tl, xl, imp = ball.landings[nl]; nl += 1
        if T_FAIL is None and S.T_START <= tl < S.T_END:
            d = LAND_K * imp
            if any(k == 'ram' and abs(xd - xl) < 70 for (_, xd, _, k) in DMG): d *= 1.8   # landing on a cracked spot breaks it more
            d = round(d, 1); logp -= d; DMG.append((tl, xl, d, 'land'))
            if logp <= 0: logp = 0; T_FAIL = tl
    if T_FAIL is not None and ball.T is TER:
        ball.T = POOL; ball.vmin = 0; ball.e = 0.15; ball.vy = max(ball.vy, 120)
    if ball.T is POOL: ball.vx *= 0.9
    GX.append(ball.x); GYS.append(ball.y); GL.append(logp)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, DECK - R)
END = S.END = Ending(S)
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'rumble', 1.0]]
for r in RAMS:
    if r['t'] < S.T_RES + 0.2: S.events.append([r['t'], 'thump', 1.0 if r['big'] else 0.7]); S.events.append([r['t'] - 0.35, 'whoosh']); S.events.append([r['t'] + 0.02, 'crackle'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.5 and (T_FAIL is None or tl <= T_FAIL): S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.3])
if T_FAIL: S.events += [[T_FAIL, 'crash'], [T_FAIL + 0.1, 'thump', 1.0], [T_FAIL + 0.3, 'splash']]
S.AMB = {'drone': 40, 'wind': 0.03}

def draw_bar(c, t, f):
    p = GL[f] / 100; recent = [d for d in DMG if d[0] <= t and t - d[0] < 0.3]
    bx = bar(c, p, f'DOCK {int(math.ceil(GL[f]))}%', good_bad_col(p), 0.12 if recent else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231)   # little planks icon
    for k in range(3): c.set_source_rgb(*rgb(('#b08a5c', '#96724a')[k % 2])); rrect(c, -30, -22 + k * 16, 60, 13, 3); c.fill()
    c.restore()
S.draw_bar = draw_bar

TIP = 300   # saw tip distance from the body centre
RA = 1.0    # ram angle
def cruise(t): return 540 + 230 * math.sin(t * 0.8), (1 if math.cos(t * 0.8) >= 0 else -1)
def fish_pos(t):
    if T_FAIL is not None and t >= T_FAIL:   # dock caved in: it glides away to the side and hovers
        x, y, d, ang, k0 = fish_at(T_FAIL - 0.01); side = 1 if GX[int((T_FAIL + 0.5) * FPS)] < 540 else -1
        k = ease((t - T_FAIL) / 0.5); return lerp(x, 540 + side * 330, k), lerp(y, BFL - 110, k), (d if k < 0.5 else -side), ang * (1 - k), 0.0
    return fish_at(t)
def fish_at(t):
    x, d = cruise(t); y0 = BFL - 110; y = y0 + 8 * math.sin(t * 2.2); ang = 0.0; ram = 0.0
    for r in RAMS:
        if r['t'] - 0.5 <= t < r['t'] + 0.6 and r['t'] < S.T_RES + 0.1:
            d = 1 if r['x'] > 540 else -1; tx = r['x'] - d * TIP * math.cos(RA); ty = DECK + TH + TIP * math.sin(RA) + 6
            if t < r['t']: k = ((t - (r['t'] - 0.5)) / 0.5) ** 2
            else: k = 1 - ease((t - r['t']) / 0.6)
            x, y = lerp(x, tx, k), lerp(y, ty, k); ang = -RA * k; ram = k
    return x, y, d, ang, ram

def draw_fish(c, x, y, d, ang, ram, t):   # the giant sawfish: long olive body, flat toothed saw, tall fins
    c.save(); c.translate(x, y); c.rotate(ang * d); c.scale(d, 1)
    body, dark, belly, saw = rgb('#6d7a6e'), rgb('#4d5a50'), rgb('#b9c2b2'), rgb('#8c8a74')
    wag = math.sin(t * 6) * (1 - 0.6 * ram)
    c.save(); c.translate(-250, 0); c.rotate(0.25 * wag)   # tail
    c.set_source_rgb(*dark); c.move_to(0, 0); c.curve_to(-30, -20, -60, -70, -80, -96); c.curve_to(-56, -40, -50, 20, -70, 56); c.curve_to(-40, 30, -20, 10, 0, 0); c.fill(); c.restore()
    c.set_source_rgb(*dark); c.move_to(-40, -34); c.curve_to(-30, -80, -10, -100, 10, -104); c.curve_to(0, -70, 10, -44, 30, -34); c.close_path(); c.fill()   # dorsal fins
    c.move_to(-180, -18); c.curve_to(-176, -50, -164, -64, -150, -68); c.curve_to(-152, -44, -146, -26, -136, -20); c.close_path(); c.fill()
    c.set_source_rgb(*body); c.move_to(-260, 0); c.curve_to(-200, -30, -100, -46, 20, -40); c.curve_to(80, -36, 110, -18, 116, -4)
    c.curve_to(112, 18, 70, 30, 0, 32); c.curve_to(-100, 34, -200, 20, -260, 0); c.fill()
    c.set_source_rgb(*belly); c.move_to(-200, 14); c.curve_to(-100, 30, 20, 34, 100, 12); c.curve_to(60, 30, -60, 36, -200, 14); c.fill()
    c.set_source_rgb(*dark); c.save(); c.translate(10, 22); c.rotate(0.5 + 0.12 * wag); c.move_to(0, 0); c.curve_to(30, 20, 40, 50, 20, 70); c.curve_to(0, 40, -20, 20, 0, 0); c.fill(); c.restore()   # pectoral fin
    c.set_source_rgb(*saw); c.move_to(104, -14); c.line_to(TIP, -9); c.curve_to(TIP + 8, -6, TIP + 8, 6, TIP, 9); c.line_to(104, 14); c.close_path(); c.fill()   # saw blade
    c.set_source_rgb(*rgb('#e8e4d2'))
    for k in range(9):
        tx = 124 + k * 20
        for s in (-1, 1): c.move_to(tx - 5, s * 10); c.line_to(tx, s * 22); c.line_to(tx + 5, s * 10); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(76, -20, 9, 0, 2 * math.pi); c.fill(); c.set_source_rgb(0.05, 0.05, 0.05); c.arc(78, -20, 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k in range(4): c.move_to(40 - k * 10, -6); c.line_to(36 - k * 10, 14); c.stroke()   # gill slits
    c.restore()

def draw_bg(c, t):   # fishing harbor at night: sky + moon, far boats + lighthouse silhouette, then cutaway water under the dock
    c.set_source_rgb(*rgb('#1a2236')); c.rectangle(0, HEAD, W, DECK - HEAD); c.fill()
    c.set_source_rgb(*rgb('#dedac8')); c.arc(780, 520, 46, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2236')); c.arc(800, 508, 40, 0, 2 * math.pi); c.fill()   # crescent
    for (sx, sy) in ((150, 460), (330, 420), (520, 520), (940, 430), (640, 400), (260, 600), (980, 640)): c.set_source_rgba(1, 1, 1, 0.5 + 0.3 * math.sin(t * 2 + sx)); c.arc(sx, sy, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#141b2b')); c.rectangle(0, 900, W, DECK - 900); c.fill()   # far water
    c.set_source_rgb(*rgb('#0f1522'))
    c.move_to(0, 900); c.line_to(0, 830); c.curve_to(120, 800, 220, 850, 330, 840); c.line_to(330, 900); c.close_path(); c.fill()   # headland
    c.rectangle(80, 690, 40, 150); c.fill(); c.move_to(70, 690); c.line_to(130, 690); c.line_to(100, 660); c.close_path(); c.fill()   # lighthouse
    c.set_source_rgb(*rgb('#c9b56a')); c.rectangle(86, 698, 28, 18); c.fill()
    for (bx, s) in ((560, 1.0), (850, 0.75)):   # far fishing boats
        c.set_source_rgb(*rgb('#0f1522')); c.move_to(bx - 90 * s, 900); c.line_to(bx + 90 * s, 900); c.line_to(bx + 70 * s, 930 - 10); c.line_to(bx - 70 * s, 920); c.close_path(); c.fill()
        c.rectangle(bx - 20 * s, 860 - 20 * s, 50 * s, 42 * s); c.fill(); c.set_line_width(5); c.move_to(bx - 40 * s, 900); c.line_to(bx - 40 * s, 760); c.stroke()
        c.set_source_rgb(*rgb('#c9b56a')); c.rectangle(bx - 6 * s, 852 - 10 * s, 14 * s, 10 * s); c.fill()
    c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(3)
    for k in range(6): yy = 940 + k * 55; c.move_to(100 + (k * 130) % 500, yy); c.line_to(220 + (k * 130) % 500, yy); c.stroke()
    # under the dock: dark gap with posts, then the water
    c.set_source_rgb(*rgb('#0c1018')); c.rectangle(0, DECK, W, WS - DECK); c.fill()
    c.set_source_rgb(*rgb('#173a48')); c.rectangle(0, WS, W, BFL - WS); c.fill()
    c.set_source_rgb(*rgb('#14323f')); c.rectangle(0, WS + 160, W, BFL - WS - 160); c.fill()
    c.set_source_rgb(*rgb('#3a3326'))
    for px in (TANK_L - 40, 540, TANK_R + 40): c.rectangle(px - 22, DECK + TH, 44, BFL - DECK - TH); c.fill()   # dock posts
    c.set_source_rgb(*rgb('#2a4e4a'))
    for px in (TANK_L - 40, 540, TANK_R + 40): c.rectangle(px - 22, WS + 200, 44, 60); c.fill()   # algae band
    c.set_source_rgb(*rgb('#6a6046')); c.rectangle(0, BFL - 6, W, H - BFL + 6); c.fill()   # sandy seabed
    c.set_source_rgb(*rgb('#544c38'))
    for k in range(9): c.save(); c.translate(60 + k * 120, BFL + 40 + (k * 37) % 80); c.scale(26, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2e5a3c')); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (sx, hh) in ((90, 160), (120, 110), (960, 180), (1000, 120), (380, 90)):
        sway = 14 * math.sin(t * 1.5 + sx)
        c.move_to(sx, BFL); c.curve_to(sx + sway, BFL - hh * 0.4, sx - sway, BFL - hh * 0.7, sx + sway, BFL - hh); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(4)   # surface line with gentle waves
    c.move_to(0, WS)
    for k in range(0, W + 20, 20): c.line_to(k, WS + 5 * math.sin(k * 0.03 + t * 2.5))
    c.stroke()

def draw_walls(c):   # left: fish-crate stack, right: rope barrels (sit on the solid dock edges)
    for k in range(4):
        y = DECK - 132 * (k + 1); xw = TANK_L - (6 if k % 2 else 0)
        c.set_source_rgb(*rgb('#4c5e6a')); c.rectangle(-10, y, xw + 10, 128); c.fill()
        c.set_source_rgb(*rgb('#5c7080'))
        for q in range(3): c.rectangle(-10, y + 6 + q * 42, xw + 4, 32); c.fill()
        c.set_source_rgb(*rgb('#3c4a54')); c.rectangle(xw - 18, y, 18, 128); c.fill()
    for k in range(4):
        y = DECK - 132 * (k + 1); xs_ = TANK_R + (8 if k % 2 else 0)
        c.set_source_rgb(*rgb(('#5e4a36', '#54422f')[k % 2])); rrect(c, xs_, y + 2, 220, 128, 18); c.fill()
        c.set_source_rgb(*rgb('#3a3a42')); c.rectangle(xs_, y + 24, 220, 10); c.fill(); c.rectangle(xs_, y + 98, 220, 10); c.fill()
        c.set_source_rgb(*rgb('#a08a62')); c.set_line_width(7)
        for q in range(3): c.arc(xs_ + 110, y + 66, 18 + q * 11, 0, 2 * math.pi); c.stroke()   # rope coil on top

NB_ = 8; PW = (TANK_R - TANK_L) / NB_
def draw_raft(c, t, f):   # dock planks seen edge-on: 8 planks; they tumble into the water when it caves in
    broke = T_FAIL is not None and t >= T_FAIL
    for (xa, xb) in ((-10, TANK_L), (TANK_R, W + 10)): c.set_source_rgb(*rgb('#5a4534')); c.rectangle(xa, DECK, xb - xa, TH); c.fill(); c.set_source_rgb(*rgb('#75593f')); c.rectangle(xa, DECK, xb - xa, 10); c.fill()
    for i in range(NB_):
        x0 = TANK_L + i * PW; hits = [(td, d) for (td, xd, d, kind) in DMG if kind == 'ram' and td <= t and x0 <= xd < x0 + PW]
        lift = sum(9 if d > 10 else 5 for (_, d) in hits); lift = min(lift, 12); kick = 0.0
        for (td, d) in hits:
            if t - td < 0.2: kick = (16 if d > 10 else 9) * math.sin(math.pi * (t - td) / 0.2)
        c.save(); c.translate(x0 + PW / 2, DECK + TH / 2)
        if broke:
            u = t - T_FAIL; dly = 0.04 * abs(i - 3.5); u = max(0, u - dly); rest = WS - 6 - (DECK + TH / 2)
            yy = min(rest, 0.5 * 2600 * u * u); fr = yy / rest
            bob = 4 * math.sin(t * 3 + i) if fr >= 1 else 0
            c.translate(((i * 37) % 60 - 30) * fr, yy + bob); c.rotate((0.12 if i % 2 else -0.14) * fr)
        else: c.translate(0, kick * -0.25); c.rotate((0.03 if i % 2 else -0.03) * lift / 12)
        c.set_source_rgb(*rgb(('#6a5038', '#614932')[i % 2])); c.rectangle(-PW / 2 + 1, -TH / 2, PW - 2, TH); c.fill()
        c.set_source_rgb(*rgb('#866748')); c.rectangle(-PW / 2 + 1, -TH / 2, PW - 2, 10); c.fill()
        c.set_source_rgba(0.15, 0.1, 0.06, 0.45); c.set_line_width(3); c.move_to(-PW / 2 + 10, 8); c.line_to(PW / 2 - 14, 10); c.stroke()
        c.set_source_rgb(*rgb('#3a3a42')); c.arc(-PW / 2 + 12, -6, 3.5, 0, 2 * math.pi); c.arc(PW / 2 - 12, -6, 3.5, 0, 2 * math.pi); c.fill()
        c.restore()
    if not broke:
        for (td, xd, d, kind) in DMG:   # saw gashes from below
            if td > t: break
            if kind == 'ram':
                q = 1.0 if d > 10 else 0.65
                c.set_source_rgb(*rgb('#0c1018'))
                for k in range(4): zx = xd - 30 * q + k * 20 * q; c.move_to(zx, DECK + TH + 1); c.line_to(zx + 10 * q, DECK + TH - 22 * q); c.line_to(zx + 20 * q, DECK + TH + 1); c.close_path(); c.fill()
                c.set_line_width(4); c.move_to(xd + 6, DECK + TH - 22 * q); c.line_to(xd - 4, DECK + 14); c.line_to(xd + 8, DECK + 2); c.stroke()

PS = Particles(9)
CHIP = (0.55, 0.42, 0.26); WATER = (0.55, 0.75, 0.85)
def render(f, c):
    t = f / FPS; shake = (0, 0)
    for r in RAMS:
        if r['t'] <= t < r['t'] + 0.18 and r['t'] < S.T_RES + 0.1: a = 4 if r['big'] else 2; shake = (rng.uniform(-a, a), rng.uniform(-a, a))
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.3: shake = (rng.uniform(-6, 6), rng.uniform(-6, 6))
    c.save(); c.translate(*shake)
    fi = min(f, len(GX) - 1)
    draw_bg(c, t)
    bxp, byp, bd, bang, bbite = fish_pos(t)
    draw_fish(c, bxp, byp, bd, bang, bbite, t)
    fell = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
    danger = any(r['t'] - 0.6 <= t < r['t'] + 0.2 and abs(r['x'] - GX[fi]) < 220 for r in RAMS)
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if danger or fell or GL[fi] < 30 else 'worried')
    draw_walls(c); draw_raft(c, t, f)
    if not fell and not END.carried(t):
        h = max(0, DECK - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, DECK + 4); c.scale(R * (0.5 + 0.4 * kk), 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=fell and t > T_FAIL + 0.6)
    for (td, xd, d, kind) in DMG:
        if td <= t < td + 0.8 and (kind == 'ram' or d >= 2.5):
            k = (t - td) / 0.8; text_at(c, f'-{d:g}%', xd + (70 if xd < 540 else -70), DECK - 120 - 70 * k, 56 if kind == 'ram' else 44, rgb('#ff6b5a'))
        if abs(t - td) < 0.5 / FPS: PS.spawn(xd, DECK + 30, 6 if kind == 'land' else 18, CHIP, 300 if kind == 'land' else 550, 0.55, grav=1400, r=5 if kind == 'land' else 8)
    if fell:   # he's bobbing in the water: tint his lower half
        c.set_source_rgba(0.09, 0.23, 0.28, 0.55); c.rectangle(0, WS + 4 * math.sin(t * 2.5), W, BFL - WS); c.fill()
    for r in RAMS:   # splash where the saw breaks the surface
        if abs(t - (r['t'] - 0.2)) < 0.5 / FPS and r['t'] < S.T_RES + 0.1: PS.spawn(r['x'] - (1 if r['x'] > 540 else -1) * 100, WS, 10, WATER, 380, 0.5, grav=1500, r=6)
    if T_FAIL and abs(t - T_FAIL - 0.3) < 0.5 / FPS: PS.spawn(GX[fi], WS, 30, WATER, 650, 0.8, grav=1500, r=10)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'final', round(GL[int(S.T_RES * FPS) - 1]), 'gnaws', len([d for d in DMG if d[3] == 'ram']), 'lands', len([d for d in DMG if d[3] == 'land']), 'dur', S.DUR); sys.exit()
    run(S, render)
