"""2026-12-10 v3 — DAMAGE BAR – FLOOR %: the GIANT BADGER (based on 2026-12-05 v2 grouper, but on land with a cutaway burrow).
Gloop is a passive rigid ball (Ball) bouncing on the old plank floor of a garden shed at night between a crate stack and a pile
of soil sacks. Every landing loosens the boards in proportion to the real impact speed; a giant badger pacing in its burrow
below rams its head up into the boards at seeded-random moments (some aimed under where he is) — each ram jolts him if he's
touching the floor. FLOOR 0% = it caves in and Gloop drops into the burrow, dusty & dizzy."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant badger'
SEED = int(os.environ.get('SEED', 8))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT BADGER?'; S.HOOK2_SIZE = 90; S.FAIL_WORD = 'CRASH!'; S.FAIL_SIZE = 150; 
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
DECK = 1300; R = 58; XMIN, XMAX = 200, 880; TANK_L, TANK_R = XMIN - R, XMAX + R; BFL = DECK + 400; TH = 46   # burrow floor, board thickness
LAND_K = float(os.environ.get('LAND_K', 0.0009)); RAM_D = (float(os.environ.get('BITE_S', 8)), float(os.environ.get('BITE_B', 20)))

# --- seeded beaver gnaws
RAMS = []; t = 0.5
while t < S.T_END + 2:
    big = rng.random() < 0.4
    RAMS.append({'t': t, 'x': rng.uniform(TANK_L + 80, TANK_R - 80), 'big': big, 'aim': rng.random() < 0.3})
    t += rng.uniform(1.3, 2.8)

TER = Terrain(DECK, seed=SEED, bumps=0, amp=0, soft=False)
POOL = Terrain(BFL, seed=SEED, bumps=0, amp=0, soft=False)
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
            if abs(ball.x - r['x']) < 150 and ball.height() < 20:   # the jolt throws him only if he's on the logs
                ball.push((ball.x - r['x']) * 2.2, -650)
            if live:
                d = RAM_D[1] if r['big'] else RAM_D[0]; logp -= d; DMG.append((t, r['x'], d, 'ram'))
                if logp <= 0: logp = 0; T_FAIL = t
    ball.step(t)
    while nl < len(ball.landings):
        tl, xl, imp = ball.landings[nl]; nl += 1
        if T_FAIL is None and S.T_START <= tl < S.T_END:
            d = LAND_K * imp
            if any(k == 'ram' and abs(xd - xl) < 70 for (_, xd, _, k) in DMG): d *= 1.8   # landing on a notch cracks it more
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
    if r['t'] < S.T_RES + 0.2: S.events.append([r['t'], 'thump', 1.0 if r['big'] else 0.7]); S.events.append([r['t'] - 0.35, 'rumble', 0.4]); S.events.append([r['t'] + 0.02, 'crackle'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.5 and (T_FAIL is None or tl <= T_FAIL): S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.3])
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.1, 'thump', 1.0], [T_FAIL + 0.05, 'crash'], [T_FAIL + 0.45, 'thump', 0.8]]
S.AMB = {'drone': 40, 'wind': 0.02}

def draw_bar(c, t, f):
    p = GL[f] / 100; recent = [d for d in DMG if d[0] <= t and t - d[0] < 0.3]
    bx = bar(c, p, f'FLOOR {int(math.ceil(GL[f]))}%', good_bad_col(p), 0.12 if recent else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231)   # little floorboards icon
    for k in range(3): c.set_source_rgb(*rgb(('#b08a5c', '#96724a')[k % 2])); rrect(c, -30, -22 + k * 16, 60, 13, 3); c.fill()
    c.restore()
S.draw_bar = draw_bar

TIP = 196   # nose distance from the body centre
def cruise(t): return 540 + 250 * math.sin(t * 0.9), (1 if math.cos(t * 0.9) >= 0 else -1)
def beaver_pos(t):
    """Badger pacing on the burrow floor; for a ram it rears up and slams its head into the boards at r['x']."""
    x, d = cruise(t); y0 = BFL - 92; y = y0; ang = 0.0; bite = 0.0
    if T_FAIL is not None and t >= T_FAIL:   # boards caved in: it scoots aside to the burrow wall and watches
        x, y, d, ang, bite = beaver_at(T_FAIL - 0.01); side = 1 if GX[int((T_FAIL + 0.5) * FPS)] < 540 else -1
        k = ease((t - T_FAIL) / 0.35); return lerp(x, 540 + side * 260, k), lerp(y, y0, k), (d if k < 0.5 else -side), ang * (1 - k), 0.0
    return beaver_at(t)
def beaver_at(t):
    x, d = cruise(t); y0 = BFL - 92; y = y0; ang = 0.0; bite = 0.0
    for r in RAMS:
        if r['t'] - 0.5 <= t < r['t'] + 0.6 and r['t'] < S.T_RES + 0.1:
            d = 1 if r['x'] > 540 else -1; tx = r['x'] - d * TIP * math.cos(1.2); ty = DECK + TH + TIP * math.sin(1.2) + 6
            if t < r['t']: k = ((t - (r['t'] - 0.5)) / 0.5) ** 2
            else: k = 1 - ease((t - r['t']) / 0.6)
            x, y = lerp(x, tx, k), lerp(y0, ty, k); ang = -1.2 * k; bite = k
    return x, y, d, ang, bite

def draw_beaver(c, x, y, d, ang, bite, t):   # the giant badger: low grey body, white head with black eye stripes, big claws
    c.save(); c.translate(x, y); c.rotate(ang * d); c.scale(d, 1)
    grey, dark, white = rgb('#6c6a72'), rgb('#232228'), rgb('#d9d6cc')
    st = math.sin(t * 9) * (1 - bite)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (lx, ph) in ((-96, 1), (-62, -1), (52, -1), (84, 1)):   # legs + claws
        sw = 16 * st * ph - (26 * bite if lx > 0 else 0); fy = 84 - max(0, 8 * st * ph) - (34 * bite if lx > 0 else 0); fx = lx + sw + (50 * bite if lx > 0 else 0)
        c.set_source_rgb(*dark); c.set_line_width(34); c.move_to(lx, 34); c.line_to(fx, fy - 10); c.stroke()
        c.set_source_rgb(*white); c.set_line_width(5)
        for q in (-8, 2, 12): c.move_to(fx + q + 6, fy - 2); c.line_to(fx + q + 15, fy + 7); c.stroke()
    c.set_source_rgb(*white); c.save(); c.translate(-150, -6); c.rotate(-0.3 + 0.2 * math.sin(t * 6)); c.scale(44, 15); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # tail
    c.set_source_rgb(*grey); c.save(); c.translate(-24, 0); c.scale(128, 64); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*dark); c.save(); c.translate(-20, 30); c.scale(106, 34); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.10); c.set_line_width(4)
    for k in range(9): hx = -112 + k * 20; c.move_to(hx, -22 - 12 * math.sin(k * 0.4)); c.line_to(hx - 14, -14 - 12 * math.sin(k * 0.4)); c.stroke()   # fur ticks
    c.set_source_rgb(*dark); c.arc(84, -48, 17, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*white); c.arc(86, -52, 8, 0, 2 * math.pi); c.fill()   # ear
    def head(): c.move_to(62, -40); c.curve_to(100, -62, 136, -44, 186, -8); c.curve_to(200, 2, 196, 18, 180, 22); c.curve_to(140, 44, 96, 48, 66, 36); c.close_path()
    c.set_source_rgb(*white); head(); c.fill()
    c.save(); head(); c.clip(); c.set_source_rgb(*dark)   # black stripe through the eye
    c.move_to(50, -34); c.curve_to(100, -40, 140, -24, 172, -2); c.line_to(166, 8); c.curve_to(130, -2, 100, -4, 50, 6); c.close_path(); c.fill(); c.restore()
    c.set_source_rgb(0.08, 0.07, 0.09); c.arc(186, 4, 12, 0, 2 * math.pi); c.fill()   # nose
    c.set_source_rgb(1, 1, 1); c.arc(128, -16, 8, 0, 2 * math.pi); c.fill(); c.set_source_rgb(0.05, 0.05, 0.05); c.arc(130, -16, 4.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(4); c.move_to(176, 22); c.curve_to(160, 28, 146, 28, 134, 22); c.stroke()   # mouth
    c.restore()

def draw_bg(c, t):   # garden shed at night (plank wall, window, hanging tools, shelf with pots) over a cutaway burrow
    c.set_source_rgb(*rgb('#241f26')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k in range(10): c.set_source_rgb(*rgb(('#2a242b', '#272128')[k % 2])); c.rectangle(k * 110, HEAD, 106, DECK - HEAD); c.fill()
    c.set_source_rgb(*rgb('#1a161c')); c.rectangle(0, HEAD + 70, W, 26); c.fill()   # beam
    c.set_source_rgb(*rgb('#4a3d36')); rrect(c, 400, 520, 280, 260, 8); c.fill()   # window
    c.set_source_rgb(*rgb('#18233c')); c.rectangle(418, 538, 244, 224); c.fill()
    c.set_source_rgb(*rgb('#dedac8')); c.arc(600, 600, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#111a2c')); c.move_to(418, 762); c.line_to(418, 720); c.curve_to(480, 690, 540, 740, 662, 700); c.line_to(662, 762); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a3d36')); c.rectangle(535, 538, 10, 224); c.fill(); c.rectangle(418, 645, 244, 10); c.fill()
    sw = 0.03 * math.sin(t * 1.4)
    for (tx, kind) in ((200, 'rake'), (300, 'spade')):   # hanging tools
        c.save(); c.translate(tx, 500); c.rotate(sw); c.set_source_rgb(*rgb('#5a4636')); c.rectangle(-6, 0, 12, 300); c.fill(); c.set_source_rgb(*rgb('#555a66'))
        if kind == 'rake':
            c.rectangle(-46, 296, 92, 12); c.fill()
            for q in range(6): c.rectangle(-46 + q * 17, 300, 7, 40); c.fill()
        else: c.move_to(-34, 296); c.line_to(34, 296); c.line_to(32, 360); c.curve_to(20, 396, -20, 396, -32, 360); c.close_path(); c.fill()
        c.restore()
    c.set_source_rgb(*rgb('#4a3a30')); c.rectangle(740, 730, 260, 16); c.fill()   # shelf with pots + watering can
    for (px, ph) in ((770, 60), (840, 76)): c.set_source_rgb(*rgb('#6e4236')); c.move_to(px - 26, 730 - ph); c.line_to(px + 26, 730 - ph); c.line_to(px + 18, 730); c.line_to(px - 18, 730); c.close_path(); c.fill(); c.set_source_rgb(*rgb('#3a5a42')); c.arc(px, 726 - ph, 20, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#4a6270')); rrect(c, 900, 662, 72, 68, 8); c.fill(); c.set_line_width(9); c.move_to(902, 706); c.line_to(872, 668); c.stroke(); c.arc(936, 664, 26, math.pi, 2 * math.pi); c.stroke()
    # earth below the floor, with the burrow cut into it
    c.set_source_rgb(*rgb('#2e2420')); c.rectangle(0, DECK + 6, W, H - DECK); c.fill()
    c.set_source_rgb(*rgb('#3b2f29'))
    for k in range(26): c.save(); c.translate((k * 173) % W, DECK + 70 + (k * 97) % 540); c.scale(16 + k % 3 * 6, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#15100f')); rrect(c, 60, DECK + 10, W - 120, BFL - DECK - 10, 70); c.fill()   # burrow
    c.set_source_rgb(*rgb('#3f322a')); c.rectangle(90, BFL - 4, W - 180, 12); c.fill()
    c.set_source_rgb(*rgb('#4a3b30')); c.set_line_width(5)   # roots
    for k, rx in enumerate((110, 190, 900, 975)): c.move_to(rx, DECK + 40); c.curve_to(rx + 14, DECK + 80, rx - 16, DECK + 100, rx + 6, DECK + 150 + 12 * k); c.stroke()

def draw_walls(c):   # left: wooden crate stack, right: soil-sack pile (sit on the solid floor edges)
    for k in range(4):
        y = DECK - 132 * (k + 1); xw = TANK_L - (6 if k % 2 else 0)
        c.set_source_rgb(*rgb('#5c4632')); c.rectangle(-10, y, xw + 10, 128); c.fill()
        c.set_source_rgb(*rgb('#6e553d'))
        for q in range(3): c.rectangle(-10, y + 6 + q * 42, xw + 4, 32); c.fill()
        c.set_source_rgb(*rgb('#4a3828')); c.rectangle(xw - 18, y, 18, 128); c.fill()
    for k in range(6):
        y = DECK - 88 * (k + 1); xs_ = TANK_R + (7 if k % 2 else 0)
        c.set_source_rgb(*rgb(('#57604e', '#4c5546')[k % 2])); rrect(c, xs_, y, 220, 90, 32); c.fill()
        c.set_source_rgba(0, 0, 0, 0.18); c.rectangle(xs_ + 24, y + 78, 190, 5); c.fill()
        c.set_source_rgb(*rgb('#7c8470')); rrect(c, xs_ + 56, y + 26, 60, 34, 6); c.fill()

NB_ = 8; PW = (TANK_R - TANK_L) / NB_
def draw_raft(c, t, f):   # plank floor seen edge-on: 8 boards; they tumble into the burrow when it caves in
    broke = T_FAIL is not None and t >= T_FAIL
    for (xa, xb) in ((-10, TANK_L), (TANK_R, W + 10)): c.set_source_rgb(*rgb('#5a4534')); c.rectangle(xa, DECK, xb - xa, TH); c.fill(); c.set_source_rgb(*rgb('#75593f')); c.rectangle(xa, DECK, xb - xa, 10); c.fill()
    for i in range(NB_):
        x0 = TANK_L + i * PW; hits = [(td, d) for (td, xd, d, kind) in DMG if kind == 'ram' and td <= t and x0 <= xd < x0 + PW]
        lift = sum(9 if d > 10 else 5 for (_, d) in hits); lift = min(lift, 12); kick = 0.0
        for (td, d) in hits:
            if t - td < 0.2: kick = (16 if d > 10 else 9) * math.sin(math.pi * (t - td) / 0.2)
        c.save(); c.translate(x0 + PW / 2, DECK + TH / 2)
        if broke:
            u = t - T_FAIL; dly = 0.04 * abs(i - 3.5); u = max(0, u - dly); rest = BFL - 16 - (i % 3) * 22 - (DECK + TH / 2)
            yy = min(rest, 0.5 * 2600 * u * u); fr = yy / rest; c.translate(((i * 37) % 60 - 30) * fr, yy); c.rotate((0.22 if i % 2 else -0.26) * fr)
        else: c.translate(0, kick * -0.25); c.rotate((0.03 if i % 2 else -0.03) * lift / 12)
        c.set_source_rgb(*rgb(('#6a5038', '#614932')[i % 2])); c.rectangle(-PW / 2 + 1, -TH / 2, PW - 2, TH); c.fill()
        c.set_source_rgb(*rgb('#866748')); c.rectangle(-PW / 2 + 1, -TH / 2, PW - 2, 10); c.fill()
        c.set_source_rgba(0.15, 0.1, 0.06, 0.45); c.set_line_width(3); c.move_to(-PW / 2 + 10, 8); c.line_to(PW / 2 - 14, 10); c.stroke()
        c.set_source_rgb(*rgb('#3a3a42')); c.arc(-PW / 2 + 12, -6, 3.5, 0, 2 * math.pi); c.arc(PW / 2 - 12, -6, 3.5, 0, 2 * math.pi); c.fill()
        c.restore()
    if not broke:
        for (td, xd, d, kind) in DMG:   # head-butt dents + cracks from below
            if td > t: break
            if kind == 'ram':
                q = 1.0 if d > 10 else 0.65
                c.set_source_rgb(*rgb('#15100f')); c.move_to(xd - 34 * q, DECK + TH + 1); c.line_to(xd - 14 * q, DECK + TH - 20 * q); c.line_to(xd - 2, DECK + TH - 12 * q); c.line_to(xd + 12 * q, DECK + TH - 26 * q); c.line_to(xd + 34 * q, DECK + TH + 1); c.close_path(); c.fill()
                c.set_line_width(4); c.move_to(xd + 10 * q, DECK + TH - 22 * q); c.line_to(xd + 2, DECK + 14); c.line_to(xd + 12, DECK + 2); c.stroke()

PS = Particles(9)
CHIP = (0.55, 0.42, 0.26)
def render(f, c):
    t = f / FPS; shake = (0, 0)
    for r in RAMS:
        if r['t'] <= t < r['t'] + 0.18 and r['t'] < S.T_RES + 0.1: a = 4 if r['big'] else 2; shake = (rng.uniform(-a, a), rng.uniform(-a, a))
    if T_FAIL and T_FAIL <= t < T_FAIL + 0.3: shake = (rng.uniform(-6, 6), rng.uniform(-6, 6))
    c.save(); c.translate(*shake)
    fi = min(f, len(GX) - 1)
    draw_bg(c, t)
    bxp, byp, bd, bang, bbite = beaver_pos(t)
    draw_beaver(c, bxp, byp, bd, bang, bbite, t)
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
    if T_FAIL and abs(t - T_FAIL - 0.45) < 0.5 / FPS: PS.spawn(GX[fi], BFL, 26, (0.42, 0.34, 0.27), 500, 0.8, grav=900, r=11)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'final', round(GL[int(S.T_RES * FPS) - 1]), 'gnaws', len([d for d in DMG if d[3] == 'ram']), 'lands', len([d for d in DMG if d[3] == 'land']), 'dur', S.DUR); sys.exit()
    run(S, render)
