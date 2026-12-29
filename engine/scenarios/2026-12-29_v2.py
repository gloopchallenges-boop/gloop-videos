"""2026-12-29 v2 — DAMAGE BAR – PONTOON %: the GIANT ALLIGATOR GAR (reskin of 2026-12-16 v1 sawfish dock, normal style).
Gloop is a passive rigid ball (Ball) bouncing on a floating lake-marina pontoon at night between a canoe rack and a
boathouse wall. Every landing loosens the boards in proportion to the real impact speed; a giant alligator gar cruising
below rams its long toothy snout up into the boards at seeded-random moments (some aimed under him) — each ram jolts him if
he's touching the pontoon. PONTOON 0% = it caves in and Gloop splashes into the lake, soaked & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant alligator gar'
SEED = int(os.environ.get('SEED', 15))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT ALLIGATOR GAR?'; S.HOOK2_SIZE = 70; S.FAIL_WORD = 'SPLASH!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
DECK = 1300; R = 58; XMIN, XMAX = 200, 880; TANK_L, TANK_R = XMIN - R, XMAX + R; BFL = DECK + 420; TH = 46   # seabed, plank thickness
WS = DECK + 110   # water surface under the dock
LAND_K = float(os.environ.get('LAND_K', 0.0007)); RAM_D = (float(os.environ.get('BITE_S', 7)), float(os.environ.get('BITE_B', 16)))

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
    bx = bar(c, p, f'PONTOON {int(math.ceil(GL[f]))}%', good_bad_col(p), 0.12 if recent else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231)   # little planks icon
    for k in range(3): c.set_source_rgb(*rgb(('#8a857a', '#6e6a62')[k % 2])); rrect(c, -30, -22 + k * 16, 60, 13, 3); c.fill()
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

def draw_fish(c, x, y, d, ang, ram, t):   # the giant alligator gar: long olive torpedo body, diamond scales, dark spots, long toothy croc-like snout
    c.save(); c.translate(x, y); c.rotate(ang * d); c.scale(d, 1)
    body, dark, belly, sn = rgb('#6e7448'), rgb('#4a4e30'), rgb('#c4c094'), rgb('#7a7c50')
    wag = math.sin(t * 6) * (1 - 0.6 * ram)
    c.save(); c.translate(-250, 0); c.rotate(0.25 * wag)   # rounded tail
    c.set_source_rgb(*dark); c.move_to(0, -10); c.curve_to(-40, -50, -90, -50, -96, 0); c.curve_to(-90, 50, -40, 50, 0, 10); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*dark)
    c.move_to(-200, -22); c.curve_to(-196, -56, -176, -66, -160, -68); c.curve_to(-162, -44, -156, -28, -150, -24); c.close_path(); c.fill()   # dorsal (far back)
    c.move_to(-200, 22); c.curve_to(-196, 56, -176, 66, -160, 68); c.curve_to(-162, 44, -156, 28, -150, 24); c.close_path(); c.fill()   # anal fin
    c.set_source_rgb(*body); c.move_to(-262, 0); c.curve_to(-200, -36, -60, -44, 40, -38); c.curve_to(90, -34, 110, -22, 116, -10)
    c.line_to(116, 12); c.curve_to(70, 30, 0, 36, -100, 32); c.curve_to(-200, 26, -240, 14, -262, 0); c.fill()
    c.set_source_rgb(*belly); c.move_to(-210, 14); c.curve_to(-100, 32, 20, 34, 110, 12); c.curve_to(60, 30, -60, 36, -210, 14); c.fill()
    c.set_source_rgba(*dark, 0.5); c.set_line_width(2.5)   # diamond scale lattice
    for k in range(-9, 4):
        x0 = k * 26; c.move_to(x0, -32); c.line_to(x0 + 24, 20); c.stroke(); c.move_to(x0 + 24, -32); c.line_to(x0, 20); c.stroke()
    c.set_source_rgb(*rgb('#2e301c'))
    for (sx, sy, rr) in ((-220, -4, 7), (-180, 10, 6), (-130, -14, 6), (-70, 6, 5), (-30, -18, 5), (-240, 8, 5)): c.arc(sx, sy, rr, 0, 2 * math.pi); c.fill()   # spots
    c.set_source_rgb(*dark); c.save(); c.translate(30, 24); c.rotate(0.5 + 0.12 * wag); c.move_to(0, 0); c.curve_to(26, 16, 32, 40, 16, 56); c.curve_to(0, 32, -16, 16, 0, 0); c.fill(); c.restore()   # pectoral fin
    c.set_source_rgb(*sn); c.move_to(104, -16); c.curve_to(180, -16, 260, -12, TIP, -5); c.curve_to(TIP + 8, -2, TIP + 8, 4, TIP, 6)   # long snout (upper + lower jaw)
    c.curve_to(260, 12, 180, 16, 104, 16); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a3a24')); c.set_line_width(2.5); c.move_to(110, 2); c.line_to(TIP - 2, 1); c.stroke()   # jaw line
    c.set_source_rgb(*rgb('#ecead6'))
    for k in range(10):
        tx = 124 + k * 17
        c.move_to(tx - 4, 1); c.line_to(tx, 12); c.line_to(tx + 4, 1); c.close_path(); c.fill()
        c.move_to(tx + 4, 1); c.line_to(tx + 8, -10); c.line_to(tx + 12, 1); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e0c860')); c.arc(86, -18, 10, 0, 2 * math.pi); c.fill(); c.set_source_rgb(0.05, 0.05, 0.05); c.arc(88, -18, 5.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(4); c.move_to(72, -32); c.line_to(100, -26); c.stroke()   # grumpy brow
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3); c.move_to(60, -26); c.curve_to(70, -6, 70, 10, 60, 24); c.stroke()   # gill cover
    c.restore()

def draw_bg(c, t):   # lake marina at night: sky + moon, far pine shore, moored sailboats with masts, then cutaway water under the pontoon
    c.set_source_rgb(*rgb('#18203a')); c.rectangle(0, HEAD, W, DECK - HEAD); c.fill()
    c.set_source_rgb(*rgb('#dedac8')); c.arc(300, 520, 50, 0, 2 * math.pi); c.fill()
    for (sx, sy) in ((150, 460), (430, 420), (620, 520), (940, 430), (740, 400), (860, 600), (980, 640), (60, 640)): c.set_source_rgba(1, 1, 1, 0.5 + 0.3 * math.sin(t * 2 + sx)); c.arc(sx, sy, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#121a2a')); c.rectangle(0, 900, W, DECK - 900); c.fill()   # far lake water
    c.set_source_rgb(*rgb('#0f1620'))   # far shore with pines
    c.move_to(0, 905); c.line_to(0, 860); c.curve_to(300, 840, 700, 870, W, 850); c.line_to(W, 905); c.close_path(); c.fill()
    for k in range(18):
        px = 20 + k * 62 + (k * 23) % 30; ph = 60 + (k * 41) % 70
        c.move_to(px - 18, 870); c.line_to(px, 870 - ph); c.line_to(px + 18, 870); c.close_path(); c.fill()
    c.set_source_rgba(0.9, 0.88, 0.7, 0.14)   # moon glitter
    for k in range(6): c.rectangle(300 - 50 + 20 * math.sin(t + k) + k * 6, 930 + k * 30, 100 - k * 12, 3); c.fill()
    for (bx, s) in ((610, 1.0), (880, 0.8)):   # moored sailboats, masts up
        c.set_source_rgb(*rgb('#2a3040')); c.move_to(bx - 100 * s, 1010); c.line_to(bx + 100 * s, 1010); c.line_to(bx + 76 * s, 1040); c.line_to(bx - 80 * s, 1040); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#3a4254')); c.rectangle(bx - 30 * s, 985, 70 * s, 26); c.fill()
        c.set_source_rgb(*rgb('#c9b56a')); c.rectangle(bx - 18 * s, 992, 14 * s, 10); c.fill()
        c.set_source_rgb(*rgb('#2a3040')); c.set_line_width(5); c.move_to(bx, 1010); c.line_to(bx, 1010 - 260 * s); c.stroke()
        c.set_line_width(2); c.move_to(bx, 1010 - 260 * s); c.line_to(bx - 90 * s, 1010); c.stroke(); c.move_to(bx, 1010 - 260 * s); c.line_to(bx + 90 * s, 1010); c.stroke()
        c.set_source_rgb(*rgb('#d05040')); c.arc(bx, 1010 - 262 * s, 4, 0, 2 * math.pi); c.fill()   # masthead light
    c.set_source_rgb(*rgb('#2a2a34')); c.rectangle(150, 1080, 8, 220); c.fill()   # lamp post at the marina
    c.set_source_rgb(*rgb('#f0d890')); c.arc(154, 1070, 13, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(3)
    for k in range(5): yy = 1100 + k * 40; c.move_to(300 + (k * 130) % 500, yy); c.line_to(420 + (k * 130) % 500, yy); c.stroke()
    # under the pontoon: dark gap with float drums, then the water
    c.set_source_rgb(*rgb('#0c1018')); c.rectangle(0, DECK, W, WS - DECK); c.fill()
    c.set_source_rgb(*rgb('#1a3a40')); c.rectangle(0, WS, W, BFL - WS); c.fill()
    c.set_source_rgb(*rgb('#163238')); c.rectangle(0, WS + 160, W, BFL - WS - 160); c.fill()
    c.set_source_rgb(*rgb('#3a3e44'))
    for px in (TANK_L - 40, 540, TANK_R + 40): c.rectangle(px - 16, DECK + TH, 32, BFL - DECK - TH); c.fill()   # anchor piles
    c.set_source_rgb(*rgb('#2a4a3a'))
    for px in (TANK_L - 40, 540, TANK_R + 40): c.rectangle(px - 16, WS + 200, 32, 60); c.fill()   # algae band
    c.set_source_rgb(*rgb('#4a4636')); c.rectangle(0, BFL - 6, W, H - BFL + 6); c.fill()   # muddy lake bed
    c.set_source_rgb(*rgb('#3c3a2c'))
    for k in range(9): c.save(); c.translate(60 + k * 120, BFL + 40 + (k * 37) % 80); c.scale(26, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2e5a3c')); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (sx, hh) in ((90, 200), (120, 140), (960, 210), (1000, 150), (380, 110), (700, 90)):   # lake weeds
        sway = 14 * math.sin(t * 1.5 + sx)
        c.move_to(sx, BFL); c.curve_to(sx + sway, BFL - hh * 0.4, sx - sway, BFL - hh * 0.7, sx + sway, BFL - hh); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(4)   # surface line with gentle waves
    c.move_to(0, WS)
    for k in range(0, W + 20, 20): c.line_to(k, WS + 5 * math.sin(k * 0.03 + t * 2.5))
    c.stroke()

def draw_walls(c):   # left: stacked canoes on a rack, right: a wooden boathouse wall with a life ring (on the solid pontoon ends)
    for k in range(5):
        y = DECK - 100 * (k + 1)
        c.set_source_rgb(*rgb('#3a3026')); c.rectangle(TANK_L - 22, y, 14, 100); c.fill()
        c.set_source_rgb(*rgb(('#4e6a7a', '#7a5a4a', '#5a6a4a', '#6a4e66', '#4e6a7a')[k]))
        c.move_to(-20, y + 30); c.line_to(TANK_L - 4, y + 30); c.curve_to(TANK_L - 10, y + 80, TANK_L - 40, y + 92, TANK_L - 80, y + 92); c.line_to(-20, y + 92); c.close_path(); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(-20, y + 30, TANK_L + 16, 10); c.fill()
    xs_ = TANK_R
    c.set_source_rgb(*rgb('#4a3a2c')); c.rectangle(xs_, DECK - 560, W - xs_ + 10, 560); c.fill()
    c.set_source_rgb(*rgb('#3a2c22'))
    for k in range(9): c.rectangle(xs_ + k * 26, DECK - 560, 3, 560); c.fill()
    c.set_source_rgb(*rgb('#5a4636')); c.move_to(xs_ - 20, DECK - 556); c.line_to(W + 10, DECK - 640); c.line_to(W + 10, DECK - 556); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#c9b56a')); c.rectangle(xs_ + 70, DECK - 480, 60, 50); c.fill()   # lit window
    c.set_source_rgb(*rgb('#c04a3a')); c.set_line_width(16); c.arc(xs_ + 100, DECK - 260, 44, 0, 2 * math.pi); c.stroke()   # life ring
    c.set_source_rgb(*rgb('#e8e0d0')); c.set_line_width(16)
    for a0 in (0.3, 1.87, 3.44, 5.01): c.arc(xs_ + 100, DECK - 260, 44, a0, a0 + 0.5); c.stroke()

NB_ = 8; PW = (TANK_R - TANK_L) / NB_
def draw_raft(c, t, f):   # dock planks seen edge-on: 8 planks; they tumble into the water when it caves in
    broke = T_FAIL is not None and t >= T_FAIL
    for (xa, xb) in ((-10, TANK_L), (TANK_R, W + 10)): c.set_source_rgb(*rgb('#55524c')); c.rectangle(xa, DECK, xb - xa, TH); c.fill(); c.set_source_rgb(*rgb('#77736a')); c.rectangle(xa, DECK, xb - xa, 10); c.fill()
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
        c.set_source_rgb(*rgb(('#6e6a62', '#66625a')[i % 2])); c.rectangle(-PW / 2 + 1, -TH / 2, PW - 2, TH); c.fill()
        c.set_source_rgb(*rgb('#8a857a')); c.rectangle(-PW / 2 + 1, -TH / 2, PW - 2, 10); c.fill()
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
CHIP = (0.5, 0.48, 0.44); WATER = (0.55, 0.75, 0.85)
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
