"""2026-12-22 v1 — DAMAGE BAR – ICE %: the GIANT STURGEON (based on 2026-12-16 v1 sawfish dock, but a frozen lake).
Gloop is a passive rigid ball (Ball) bouncing on the thin ice of a frozen lake at night between a snowy log pile and an
ice-fishing hut. Every landing cracks the ice in proportion to the real impact speed; a giant sturgeon cruising in the
cutaway water below rams its bony snout up into the ice at seeded-random moments (some aimed under where he is) — each ram
jolts him if he's touching the ice. ICE 0% = it breaks into slabs and Gloop plunges into the icy water, frosty & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant sturgeon'
SEED = int(os.environ.get('SEED', 8))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT STURGEON?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SPLASH!'; S.FAIL_SIZE = 150
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
DECK = 1300; R = 58; XMIN, XMAX = 200, 880; TANK_L, TANK_R = XMIN - R, XMAX + R; BFL = DECK + 420; TH = 46   # seabed, plank thickness
WS = DECK + 30   # water surface just under the ice top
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
    bx = bar(c, p, f'ICE {int(math.ceil(GL[f]))}%', good_bad_col(p), 0.12 if recent else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231)   # little ice-block icon
    c.set_source_rgb(*rgb('#bfe0f0')); rrect(c, -30, -22, 60, 44, 6); c.fill()
    c.set_source_rgb(*rgb('#8cc0dc')); c.move_to(-30, 6); c.line_to(30, -4); c.line_to(30, 22); c.line_to(-30, 22); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(3); c.move_to(-8, -22); c.line_to(0, -6); c.line_to(-6, 8); c.stroke()
    c.restore()
S.draw_bar = draw_bar

TIP = 230   # snout tip distance from the body centre
RA = 0.9    # ram angle
def cruise(t): return 540 + 220 * math.sin(t * 0.7), (1 if math.cos(t * 0.7) >= 0 else -1)
def fish_pos(t):
    if T_FAIL is not None and t >= T_FAIL:   # ice broke: it glides away to the side and hovers
        x, y, d, ang, k0 = fish_at(T_FAIL - 0.01); side = 1 if GX[int((T_FAIL + 0.5) * FPS)] < 540 else -1
        k = ease((t - T_FAIL) / 0.5); return lerp(x, 540 + side * 320, k), lerp(y, BFL - 110, k), (d if k < 0.5 else -side), ang * (1 - k), 0.0
    return fish_at(t)
def fish_at(t):
    x, d = cruise(t); y0 = BFL - 120; y = y0 + 8 * math.sin(t * 2.0); ang = 0.0; ram = 0.0
    for r in RAMS:
        if r['t'] - 0.5 <= t < r['t'] + 0.6 and r['t'] < S.T_RES + 0.1:
            d = 1 if r['x'] > 540 else -1; tx = r['x'] - d * TIP * math.cos(RA); ty = DECK + TH + TIP * math.sin(RA) + 4
            if t < r['t']: k = ((t - (r['t'] - 0.5)) / 0.5) ** 2
            else: k = 1 - ease((t - r['t']) / 0.6)
            x, y = lerp(x, tx, k), lerp(y, ty, k); ang = -RA * k; ram = k
    return x, y, d, ang, ram

def draw_fish(c, x, y, d, ang, ram, t):   # the giant sturgeon: long grey-brown body, bony scute rows, shovel snout, barbels, shark-like tail
    c.save(); c.translate(x, y); c.rotate(ang * d); c.scale(d, 1)
    body, dark, belly, scute = rgb('#6b6455'), rgb('#4a453b'), rgb('#bdb6a0'), rgb('#cfc7ae')
    wag = math.sin(t * 5) * (1 - 0.6 * ram)
    c.save(); c.translate(-250, 0); c.rotate(0.22 * wag)   # heterocercal tail (upper lobe longer)
    c.set_source_rgb(*dark); c.move_to(0, -6); c.curve_to(-40, -30, -80, -80, -120, -104); c.curve_to(-90, -50, -80, -10, -84, 10)
    c.curve_to(-70, 30, -50, 50, -40, 60); c.curve_to(-30, 30, -14, 12, 0, 8); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(*dark); c.move_to(-150, -30); c.curve_to(-160, -62, -176, -78, -196, -84); c.curve_to(-186, -50, -186, -32, -180, -24); c.close_path(); c.fill()   # dorsal fin (far back)
    c.set_source_rgb(*body); c.move_to(-260, -4); c.curve_to(-200, -40, -80, -54, 40, -46); c.curve_to(110, -40, 160, -26, TIP, -4)
    c.curve_to(TIP - 6, 4, 190, 12, 150, 24); c.curve_to(80, 38, -100, 40, -260, 8); c.close_path(); c.fill()
    c.set_source_rgb(*belly); c.move_to(-220, 16); c.curve_to(-100, 34, 40, 36, 150, 20); c.curve_to(60, 30, -80, 36, -220, 16); c.fill()
    c.set_source_rgb(*scute)   # rows of bony scutes
    for k in range(9):
        sx = 110 - k * 36; sy = -44 + abs(k - 2) * 0.6
        c.move_to(sx - 10, sy + 6); c.line_to(sx, sy - 6); c.line_to(sx + 10, sy + 6); c.close_path(); c.fill()
    for k in range(8):
        sx = 90 - k * 38; c.move_to(sx - 8, -2); c.line_to(sx, -10); c.line_to(sx + 8, -2); c.line_to(sx, 6); c.close_path(); c.fill()
    c.set_source_rgb(*dark); c.save(); c.translate(70, 26); c.rotate(0.6 + 0.12 * wag); c.move_to(0, 0); c.curve_to(30, 14, 46, 40, 34, 60); c.curve_to(10, 40, -10, 20, 0, 0); c.fill(); c.restore()   # pectoral fin
    c.set_source_rgb(*rgb('#d8d0b8')); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)   # barbels under the snout
    for k in range(4): bx_ = 168 + k * 9; c.move_to(bx_, 12); c.line_to(bx_ - 3 + 2 * math.sin(t * 4 + k), 34); c.stroke()
    c.set_source_rgb(1, 1, 1); c.arc(126, -22, 9, 0, 2 * math.pi); c.fill(); c.set_source_rgb(0.05, 0.05, 0.05); c.arc(128, -22, 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.move_to(96, -26); c.curve_to(86, -6, 88, 10, 98, 22); c.stroke()   # gill cover
    c.restore()

def draw_bg(c, t):   # frozen lake at night: sky + moon, far snowy pine shore, then cutaway icy water under the ice
    c.set_source_rgb(*rgb('#18203a')); c.rectangle(0, HEAD, W, DECK - HEAD); c.fill()
    c.set_source_rgb(*rgb('#e4e2d4')); c.arc(250, 540, 50, 0, 2 * math.pi); c.fill()
    for (sx, sy) in ((150, 430), (430, 420), (620, 520), (940, 430), (760, 400), (360, 640), (980, 620), (850, 560)):
        c.set_source_rgba(1, 1, 1, 0.5 + 0.3 * math.sin(t * 2 + sx)); c.arc(sx, sy, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3450')); c.move_to(0, 960); c.curve_to(250, 900, 500, 940, 700, 910); c.curve_to(850, 890, 980, 920, W, 900); c.line_to(W, 1010); c.line_to(0, 1010); c.close_path(); c.fill()   # far snowy hills
    c.set_source_rgb(*rgb('#101828'))
    for k in range(16):   # far pine silhouettes
        px = 20 + k * 70 + (k * 23) % 30; ph = 90 + (k * 41) % 70; base = 1000
        c.move_to(px, base - ph); c.line_to(px - 26, base); c.line_to(px + 26, base); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#9fb0c2')); c.rectangle(0, 1000, W, 40); c.fill()   # far snowy shore line
    c.set_source_rgb(*rgb('#4c6078')); c.rectangle(0, 1040, W, DECK - 1040); c.fill()   # snowy lake surface going back
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3)
    for k in range(6): yy = 1070 + k * 38; c.move_to(80 + (k * 170) % 700, yy); c.line_to(220 + (k * 170) % 700, yy); c.stroke()
    # under the ice: cold water and the lake bed
    c.set_source_rgb(*rgb('#16364a')); c.rectangle(0, DECK + TH, W, BFL - DECK - TH); c.fill()
    c.set_source_rgb(*rgb('#122d3e')); c.rectangle(0, DECK + 240, W, BFL - DECK - 240); c.fill()
    c.set_source_rgba(1, 1, 1, 0.06)
    for k in range(5): c.move_to(160 + k * 190, DECK + TH); c.line_to(120 + k * 190, BFL); c.line_to(150 + k * 190, BFL); c.line_to(200 + k * 190, DECK + TH); c.close_path(); c.fill()   # faint light shafts
    c.set_source_rgb(*rgb('#3b3a32')); c.rectangle(0, BFL - 6, W, H - BFL + 6); c.fill()   # muddy lake bed
    c.set_source_rgb(*rgb('#4d4b40'))
    for k in range(9): c.save(); c.translate(60 + k * 120, BFL + 40 + (k * 37) % 80); c.scale(30, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2c4a38')); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (sx, hh) in ((90, 150), (120, 100), (960, 170), (1000, 110), (420, 80), (700, 90)):
        sway = 12 * math.sin(t * 1.3 + sx)
        c.move_to(sx, BFL); c.curve_to(sx + sway, BFL - hh * 0.4, sx - sway, BFL - hh * 0.7, sx + sway, BFL - hh); c.stroke()
    c.set_source_rgb(*rgb('#3a352c'))   # shore banks sloping down under the ice at both sides
    c.move_to(0, DECK + TH); c.line_to(TANK_L - 30, DECK + TH); c.curve_to(TANK_L - 60, DECK + 200, 40, BFL - 100, 0, BFL); c.close_path(); c.fill()
    c.move_to(W, DECK + TH); c.line_to(TANK_R + 30, DECK + TH); c.curve_to(TANK_R + 60, DECK + 200, W - 40, BFL - 100, W, BFL); c.close_path(); c.fill()

def draw_walls(c):   # left: snowy log pile on the shore, right: little ice-fishing hut
    for k in range(5):   # log ends stacked as a wall
        y = DECK - 110 * (k + 1)
        for q in range(2):
            cx = TANK_L - 58 - q * 108 + (30 if k % 2 else 0)
            c.set_source_rgb(*rgb('#5a4430')); c.arc(cx, y + 55, 54, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#a88a62')); c.arc(cx, y + 55, 44, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#8a6e4a')); c.set_line_width(3)
            for rr in (14, 28): c.arc(cx, y + 55, rr, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*rgb('#e6eef4')); c.move_to(-10, DECK - 560); c.curve_to(40, DECK - 590, 100, DECK - 585, TANK_L + 4, DECK - 560); c.line_to(TANK_L + 4, DECK - 546); c.line_to(-10, DECK - 546); c.close_path(); c.fill()   # snow cap
    x0 = TANK_R; top = DECK - 520   # ice-fishing hut
    c.set_source_rgb(*rgb('#6a3a30')); c.rectangle(x0, top, W - x0 + 10, DECK - top); c.fill()
    c.set_source_rgb(*rgb('#5a3028'))
    for k in range(8): c.rectangle(x0, top + 20 + k * 64, W - x0 + 10, 6); c.fill()
    c.set_source_rgb(*rgb('#d9c27a')); c.rectangle(x0 + 40, top + 120, 70, 60); c.fill()   # warm window
    c.set_source_rgb(*rgb('#5a3028')); c.rectangle(x0 + 72, top + 120, 6, 60); c.fill(); c.rectangle(x0 + 40, top + 147, 70, 6); c.fill()
    c.set_source_rgb(*rgb('#3a2620')); c.rectangle(x0 + 20, top + 300, 90, DECK - top - 300); c.fill()   # door
    c.set_source_rgb(*rgb('#e6eef4')); c.move_to(x0 - 30, top + 10); c.curve_to(x0 + 40, top - 40, W - 20, top - 30, W + 10, top); c.line_to(W + 10, top + 14); c.line_to(x0 - 30, top + 14); c.close_path(); c.fill()   # snowy roof
    c.set_source_rgb(*rgb('#3a3a42')); c.rectangle(x0 + 100, top - 70, 18, 70); c.fill()   # stove pipe

NB_ = 8; PW = (TANK_R - TANK_L) / NB_
SLAB_ROT = [0.42, -0.35, 0.5, -0.45, 0.38, -0.5, 0.33, -0.4]
def draw_raft(c, t, f):   # the ice sheet seen edge-on; it breaks into 8 slabs that tip into the water when it fails
    broke = T_FAIL is not None and t >= T_FAIL
    for (xa, xb) in ((-10, TANK_L), (TANK_R, W + 10)):   # solid snowy shore ice at both ends
        c.set_source_rgb(*rgb('#9cc4da')); c.rectangle(xa, DECK, xb - xa, TH); c.fill(); c.set_source_rgb(*rgb('#e8f0f6')); c.rectangle(xa, DECK - 6, xb - xa, 16); c.fill()
    if not broke:
        c.set_source_rgb(*rgb('#a8d0e4')); c.rectangle(TANK_L, DECK, TANK_R - TANK_L, TH); c.fill()
        c.set_source_rgb(*rgb('#cfe6f2')); c.rectangle(TANK_L, DECK, TANK_R - TANK_L, 10); c.fill()
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(3)
        for k in range(7): xx = TANK_L + 40 + k * 110; c.move_to(xx, DECK + 18); c.line_to(xx + 40, DECK + 30); c.stroke()
        dmg = 100 - GL[min(f, len(GL) - 1)]
        c.set_source_rgba(0.12, 0.25, 0.35, 0.9); c.set_line_width(3)
        for (td, xd, d, kind) in DMG:   # cracks: big star cracks from rams, small ones from landings
            if td > t: break
            q = 1.0 if kind == 'ram' and d > 10 else (0.7 if kind == 'ram' else 0.35)
            rr = random.Random(int(td * 1000))
            for k in range(5 if kind == 'ram' else 2):
                a = rr.uniform(-1, 1); L = q * rr.uniform(40, 90)
                c.move_to(xd, DECK + TH * (0.9 if kind == 'ram' else 0.1)); mx = xd + L * 0.5 * math.cos(a) * (1 if k % 2 else -1)
                c.line_to(mx + rr.uniform(-8, 8), DECK + TH * 0.5); c.line_to(xd + L * math.cos(a) * (1 if k % 2 else -1), DECK + TH * rr.uniform(0.05, 0.95)); c.stroke()
        return
    u = t - T_FAIL
    for i in range(NB_):
        x0 = TANK_L + i * PW; dly = 0.03 * abs(i - 3.5); uu = max(0.0, u - dly); k = ease(uu / 0.45)
        c.save(); c.translate(x0 + PW / 2 + (i - 3.5) * 6 * k, DECK + TH / 2 + 26 * k + (3 * math.sin(t * 2.5 + i) if k >= 1 else 0)); c.rotate(SLAB_ROT[i] * k)
        c.set_source_rgb(*rgb('#a8d0e4')); c.rectangle(-PW / 2 + 3, -TH / 2, PW - 6, TH); c.fill()
        c.set_source_rgb(*rgb('#cfe6f2')); c.rectangle(-PW / 2 + 3, -TH / 2, PW - 6, 10); c.fill()
        c.restore()

PS = Particles(9)
CHIP = (0.85, 0.93, 0.98); WATER = (0.55, 0.75, 0.85)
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
        if abs(t - td) < 0.5 / FPS: PS.spawn(xd, DECK + 6, 6 if kind == 'land' else 18, CHIP, 300 if kind == 'land' else 550, 0.55, grav=1400, r=5 if kind == 'land' else 8)
    if fell:   # he's bobbing in the water: tint his lower half
        c.set_source_rgba(0.10, 0.22, 0.30, 0.55); c.rectangle(TANK_L, WS + 4 * math.sin(t * 2.5), TANK_R - TANK_L, BFL - WS); c.fill()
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
