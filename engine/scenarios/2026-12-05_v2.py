"""2026-12-05 v2 — DAMAGE BAR – BOAT %: the GIANT GROUPER (based on 2026-11-30 v2 hammerhead). Gloop is a passive rigid
ball (Ball) bouncing inside an old wooden rowboat (its raised bow and stern are the walls) drifting over a coral reef at
night. Every landing loosens the old planks in proportion to the real impact speed; a seeded-random giant grouper cruises
below and rams up from underneath with its huge mouth to smash dents into the hull (some aimed under where he is) — each
ram jolts him up if he's in the boat. BOAT 0% = it falls apart and Gloop splashes into the sea."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant grouper'
SEED = int(os.environ.get('SEED', 8))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT GROUPER?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'CRASH!'; S.FAIL_SIZE = 150; 
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 13.0)); S.T_END = S.T_START + S.TL
DECK = 1300; R = 58; XMIN, XMAX = 200, 880; TANK_L, TANK_R = XMIN - R, XMAX + R; WATER = DECK + 40
LAND_K = float(os.environ.get('LAND_K', 0.0009)); RAM_D = (float(os.environ.get('BITE_S', 8)), float(os.environ.get('BITE_B', 20)))

# --- seeded beaver gnaws
RAMS = []; t = 0.5
while t < S.T_END + 2:
    big = rng.random() < 0.4
    RAMS.append({'t': t, 'x': rng.uniform(TANK_L + 80, TANK_R - 80), 'big': big, 'aim': rng.random() < 0.3})
    t += rng.uniform(1.3, 2.8)

TER = Terrain(DECK, seed=SEED, bumps=0, amp=0, soft=False)
POOL = Terrain(WATER + 20, seed=SEED, bumps=0, amp=0, soft=False)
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
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi] - (14 if T_FAIL else 0))
S.events = [[0.05, 'rumble', 1.0]]
for r in RAMS:
    if r['t'] < S.T_RES + 0.2: S.events.append([r['t'], 'thump', 1.0 if r['big'] else 0.7]); S.events.append([r['t'] - 0.2, 'splash']); S.events.append([r['t'] + 0.02, 'crackle'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.5 and (T_FAIL is None or tl <= T_FAIL): S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.3])
if T_FAIL: S.events += [[T_FAIL, 'whoosh'], [T_FAIL + 0.1, 'thump', 1.0], [T_FAIL + 0.35, 'splash']]
S.AMB = {'drone': 40, 'wind': 0.04}

def draw_bar(c, t, f):
    p = GL[f] / 100; recent = [d for d in DMG if d[0] <= t and t - d[0] < 0.3]
    bx = bar(c, p, f'BOAT {int(math.ceil(GL[f]))}%', good_bad_col(p), 0.12 if recent else 0, bw=640, x_off=36)
    c.save(); c.translate(bx - 52, 231)   # little pallet icon
    c.set_source_rgb(*rgb('#b89060')); c.move_to(-28, -6); c.line_to(28, -6); c.line_to(18, 14); c.line_to(-20, 14); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8a6a40')); c.rectangle(-28, -10, 56, 6); c.fill(); c.restore()
S.draw_bar = draw_bar

def beaver_pos(t):
    """Grouper cruising under the surface; for a ram it dives and lunges up under the boat at r['x']."""
    x = 540 + 330 * math.sin(t * 0.7); y = WATER + 300; d = 1 if math.cos(t * 0.7) >= 0 else -1; ang = 0.0; bite = 0.0
    for r in RAMS:
        if r['t'] - 0.5 <= t < r['t'] + 0.6 and r['t'] < S.T_RES + 0.1:
            if t < r['t']: k = ease((t - (r['t'] - 0.5)) / 0.5); x, y = lerp(x, r['x'], k), lerp(WATER + 300, DECK + 235, k); ang = -1.2 * k; bite = k
            else: k = ease((t - r['t']) / 0.6); x, y = lerp(r['x'], x, k), lerp(DECK + 235, WATER + 300, k); ang = -1.2 * (1 - k); bite = 1 - k
    return x, y, d, ang, bite

def draw_beaver(c, x, y, d, ang, bite, t):   # the giant grouper: fat mottled body, huge lips, rams mouth-first
    c.save(); c.translate(x, y - 40 * bite); c.rotate(ang * d if bite > 0 else 0.05 * math.sin(t * 1.6)); c.scale(d, 1)
    body, belly, dark, spot = rgb('#80805a'), rgb('#b8b088'), rgb('#525236'), rgb('#5e5e3e')
    fl = 12 * math.sin(t * 7)
    c.set_source_rgb(*dark); c.move_to(-170, 0); c.curve_to(-230, -70 + fl, -250, -80 + fl, -250, -60 + fl); c.line_to(-250, 60 + fl); c.curve_to(-240, 70 + fl, -220, 60 + fl, -170, 0); c.close_path(); c.fill()   # rounded tail
    c.move_to(-120, -60); c.curve_to(-60, -130, 40, -120, 80, -66); c.close_path(); c.fill()   # spiny dorsal fin
    c.set_source_rgb(*body); c.save(); c.scale(190, 78); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*belly); c.save(); c.translate(10, 36); c.scale(160, 30); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgb(*spot)
    for (sx, sy, sr) in ((-110, -20, 14), (-60, 10, 18), (-10, -36, 12), (30, 0, 15), (-140, 20, 10), (70, -30, 11), (-80, -44, 10)):
        c.arc(sx, sy, sr, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*dark); c.move_to(-10, 30); c.line_to(-60, 80); c.line_to(30, 40); c.close_path(); c.fill()   # pectoral fin
    c.set_source_rgb(*rgb('#3a3a28')); c.set_line_width(4); c.move_to(110, -50); c.curve_to(96, -20, 96, 20, 110, 50); c.stroke()   # gill line
    gap = 8 + 34 * bite
    c.set_source_rgb(*rgb('#1a1812')); c.save(); c.translate(178, 8); c.scale(30, gap); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # mouth
    c.set_source_rgb(*rgb('#a09a70'))
    c.save(); c.translate(176, 8 - gap); c.scale(40, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # upper lip
    c.save(); c.translate(180, 10 + gap); c.scale(44, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # big lower lip
    c.set_source_rgb(*rgb('#e8dca0')); c.arc(140, -34, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.05); c.arc(144, -34, 7, 0, 2 * math.pi); c.fill()
    c.restore()

def draw_head_wake(c, x, t):
    """Grouper's dorsal fin breaking the surface after the boat breaks."""
    c.set_source_rgb(*rgb('#44442e')); c.move_to(x - 50, WATER + 10); c.curve_to(x - 30, WATER - 40, x + 20, WATER - 44, x + 40, WATER + 10); c.close_path(); c.fill()

def draw_bg(c, t):   # coral reef lagoon at night: moon, palm islet, sea with a reef visible below the surface
    c.set_source_rgb(*rgb('#0e1628')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (sx, sy) in ((90, 420), (220, 520), (420, 400), (610, 480), (980, 430), (860, 380), (330, 470), (500, 560), (720, 620), (930, 560)):
        c.set_source_rgba(1, 1, 1, 0.5 + 0.3 * math.sin(t * 2 + sx)); c.arc(sx, sy, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e6dfc4')); c.arc(800, 600, 50, 0, 2 * math.pi); c.fill()   # full moon
    c.set_source_rgb(*rgb('#16202e'))   # palm islet
    c.move_to(120, 1160); c.curve_to(200, 1100, 380, 1100, 460, 1160); c.close_path(); c.fill()
    c.set_line_width(12); c.move_to(280, 1120); c.curve_to(290, 1040, 310, 980, 340, 930); c.stroke()
    for a in (-2.6, -2.0, -1.2, -0.5, 0.2):
        c.save(); c.translate(340, 930); c.rotate(a); c.scale(90, 18); c.arc(0.9, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#0f2234')); c.rectangle(0, 1155, W, H - 1155); c.fill()   # sea
    c.set_source_rgba(0.9, 0.9, 0.8, 0.10)
    for i in range(6): c.rectangle(800 - 60 + 10 * math.sin(t * 2 + i), 1175 + i * 22, 120 - i * 12, 5); c.fill()   # moon glitter
    c.set_source_rgba(1, 1, 1, 0.04)
    for i in range(8):
        off = (t * 30 + i * 137) % W
        c.rectangle(off - 200, 1200 + i * 90, 260, 4); c.fill()
    # coral reef on the sea floor (muted)
    for (cx, cy, col) in ((80, 1800, '#4a2e3e'), (300, 1830, '#2e4a46'), (560, 1810, '#4a3a2a'), (820, 1830, '#3e2e4a'), (1000, 1800, '#2e4a46')):
        c.set_source_rgb(*rgb(col))
        for k in range(5): a_ = math.pi + k * math.pi / 4; c.save(); c.translate(cx + 60 * math.cos(a_), cy + 60 * math.sin(a_)); c.scale(18, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.arc(cx, cy, 50, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2a30')); c.rectangle(0, H - 30, W, 30); c.fill()

def draw_water_front(c, t, f):
    c.set_source_rgba(0.05, 0.13, 0.2, 0.62); c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, WATER + 8 * math.sin(x * 0.02 + t * 2.2))
    c.line_to(W, H); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.10); c.set_line_width(4)
    for x in range(0, W + 20, 20): (c.move_to if x == 0 else c.line_to)(x, WATER + 8 * math.sin(x * 0.02 + t * 2.2))
    c.stroke()

NLOG = 5
BX0, BX1 = TANK_L - 70, TANK_R + 70; LOGW = (BX1 - BX0) / NLOG
def hull_path(c, yb):   # rowboat side-on: flat top rail at DECK, stern transom on the left, sweeping bow on the right
    c.move_to(BX0, yb - 150); c.line_to(BX0 + 46, yb - 150); c.line_to(BX0 + 60, yb)
    c.line_to(BX1 - 80, yb); c.curve_to(BX1 - 40, yb - 40, BX1 - 10, yb - 120, BX1 + 10, yb - 200); c.line_to(BX1 + 34, yb - 196)
    c.curve_to(BX1 + 20, yb - 60, BX1 - 20, yb + 90, BX1 - 160, yb + 96); c.line_to(BX0 + 90, yb + 96); c.curve_to(BX0 + 30, yb + 80, BX0 + 10, yb + 40, BX0, yb - 150); c.close_path()
def draw_raft(c, t, f):
    broke = T_FAIL is not None and t >= T_FAIL
    sp = 0.0 if not broke else ease((t - T_FAIL) / 0.8)
    bob = 3 * math.sin(t * 2); yb = DECK + bob
    for i in range(NLOG):   # the hull in 5 sections that drift apart when it breaks
        k = i - (NLOG - 1) / 2; dx = k * 50 * sp; dy = 40 * sp
        x_a = BX0 - 60 + i * (LOGW) + (60 if i else 0); x_b = BX0 + (i + 1) * LOGW + (60 if i == NLOG - 1 else 0)
        cxm = (x_a + x_b) / 2
        c.save(); c.translate(cxm + dx, yb + dy + 18 * sp); c.rotate(0.12 * k * sp); c.translate(-cxm, -yb)
        c.rectangle(x_a - (0 if broke else 1), yb - 260, x_b - x_a + (0 if broke else 2), 420); c.clip()
        hull_path(c, yb); c.set_source_rgb(*rgb('#6a4a2e')); c.fill()
        c.set_source_rgba(0.25, 0.16, 0.08, 0.7); c.set_line_width(3)
        for yy in (28, 56, 80): c.move_to(BX0, yb + yy); c.line_to(BX1, yb + yy); c.stroke()   # plank seams
        c.set_source_rgb(*rgb('#8a6440')); c.rectangle(BX0 + 50, yb - 4, BX1 - BX0 - 120, 16); c.fill()   # top rail
        c.set_source_rgb(*rgb('#4a5a6a')); c.rectangle(BX0 + 50, yb + 40, BX1 - BX0 - 160, 8); c.fill()   # old paint stripe
        c.set_source_rgb(*rgb('#5a5a60'))
        for nx in range(int(BX0) + 90, int(BX1) - 90, 70): c.arc(nx, yb + 4, 3, 0, 2 * math.pi); c.fill()
        c.restore()
    for (td, xd, d, kind) in DMG:   # ram dents / cracks on the hull
        if td > t: break
        if kind == 'ram' and not broke:
            c.set_source_rgb(*rgb('#2a1a0c')); c.save(); c.translate(xd, yb + 96); c.scale(30 if d > 10 else 20, 18 if d > 10 else 12); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgba(0.2, 0.14, 0.08, 0.8); c.set_line_width(3); c.move_to(xd - 10, yb + 82); c.line_to(xd + 6, yb + 60); c.line_to(xd - 4, yb + 40); c.stroke()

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
    after = T_FAIL is not None and t > T_FAIL + 0.5
    if not after: draw_beaver(c, bxp, byp, bd, bang, bbite, t)
    fell = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else:
        gx, gy = GX[fi], GYS[fi]
        if fell and gy > WATER - R * 0.6: gy = WATER - R * 0.6 + 6 * math.sin(t * 4)
    danger = any(r['t'] - 0.6 <= t < r['t'] + 0.2 and abs(r['x'] - GX[fi]) < 220 for r in RAMS)
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if danger or fell or GL[fi] < 30 else 'worried')
    draw_raft(c, t, f)
    if not fell and not END.carried(t):
        h = max(0, DECK - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, DECK + 4); c.scale(R * (0.5 + 0.4 * kk), 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=fell and t > T_FAIL + 0.6)
    draw_water_front(c, t, f)
    if after and not END.carried(t):
        draw_head_wake(c, gx + 230 * math.cos(t * 1.8), t)
    for (td, xd, d, kind) in DMG:
        if td <= t < td + 0.8 and (kind == 'ram' or d >= 2.5):
            k = (t - td) / 0.8; text_at(c, f'-{d:g}%', xd + (70 if xd < 540 else -70), DECK - 120 - 70 * k, 56 if kind == 'ram' else 44, rgb('#ff6b5a'))
        if abs(t - td) < 0.5 / FPS: PS.spawn(xd, DECK + 30, 6 if kind == 'land' else 18, CHIP, 300 if kind == 'land' else 550, 0.55, grav=1400, r=5 if kind == 'land' else 8)
    if T_FAIL and abs(t - T_FAIL - 0.35) < 0.5 / FPS: PS.spawn(GX[fi], WATER, 30, (0.5, 0.65, 0.8), 700, 0.8, grav=2200, r=9)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'final', round(GL[int(S.T_RES * FPS) - 1]), 'gnaws', len([d for d in DMG if d[3] == 'ram']), 'lands', len([d for d in DMG if d[3] == 'land']), 'dur', S.DUR); sys.exit()
    run(S, render)
