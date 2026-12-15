"""2026-12-15 v2 — WHO FIRST: the GIANT SEAGULL (based on 2026-12-13 v1 crow). Gloop (orange) + two rival blobs bounce as passive
rigid balls on a moonlit beach below the seaside promenade, between a striped beach hut and a stack of deck chairs. A giant seagull
perched on an old promenade lamp post swoops down feet-first at seeded-random times at where a random remaining blob WAS a moment ago;
the talons snatch whoever they touch and carry them up. Gloop snatched = fail (dropped back feathery & dizzy). Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant seagull'
SEED = int(os.environ.get('SEED', 4))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT SEAGULL?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.0; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (400, 900); TIP_R = 52; T_OUT, T_HOLD, T_BACK = 0.32, 0.08, 0.45
NAMES = ['GLOOP', 'BLUE', 'ROSIE']
SKINS = [('#ffd36b', '#ff8a1f', '#c45a00'), ('#b8dcff', '#4a90d0', '#2a5a8a'), ('#ffd0e4', '#e070a0', '#8a3a5a')]

TER = Terrain(GROUND, seed=SEED, bumps=4, amp=10, soft=False)
xs0 = rng.sample([250, 420, 600, 780], 3)
balls = [Ball(xs0[i], TER, R=R, seed=SEED * 3 + i, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 300)) for i in range(3)]
STR = []; t = 0.45
while t < S.T_END + 1:
    STR.append({'t': t}); t += rng.uniform(1.4, 2.4)
N0 = int(40 * FPS); POS = [], ; POS = []; EATEN_AT = [None, None, None]; T_FAIL = None; HIST = []
caught = {}   # blob -> strike index
def tongue_tip(s, t):
    k = t - s['t']
    if k < 0 or k > T_OUT + T_HOLD + T_BACK: return None
    tx, ty = s['tx'], s['ty']
    if k < T_OUT: a = ease(k / T_OUT)
    elif k < T_OUT + T_HOLD: a = 1
    else: a = 1 - ease((k - T_OUT - T_HOLD) / T_BACK)
    ax = clamp(a / 0.55, 0, 1); ay = clamp((a - 0.35) / 0.65, 0, 1)   # owl swoop: glide across high first, then drop talons-first
    return lerp(MOUTH[0], tx, ease(ax)), lerp(MOUTH[1], ty, ay * ay * (3 - 2 * ay)), k < T_OUT + T_HOLD
for f in range(N0):
    t = f / FPS
    HIST.append([(b.x, b.y) for b in balls])
    for si, s in enumerate(STR):
        if 'tx' not in s and t >= s['t'] - 0.001:
            alive = [i for i in range(3) if EATEN_AT[i] is None and i not in caught.values()]
            if s['t'] > S.T_END - T_OUT - T_HOLD: s['tx'], s['ty'], s['who'], s['skip'] = MOUTH[0], MOUTH[1], None, True   # too late to land before TIME: owl stays perched
            elif s['t'] < S.T_START or not alive or T_FAIL is not None:
                s['tx'], s['ty'], s['who'] = rng.choice((XMIN + 20, XMAX - 20)), GROUND - 40, None
            else:
                w = rng.choice(alive); lag = int(rng.uniform(0.7, 1.1) * FPS)
                px, py = HIST[max(0, f - lag)][w]; s['tx'], s['ty'], s['who'] = px, py, w
    for i, b in enumerate(balls):
        if EATEN_AT[i] is None and i not in caught: b.step(t)
    for i in range(3):   # rival collisions
        for j in range(i + 1, 3):
            a, b = balls[i], balls[j]
            if EATEN_AT[i] is not None or EATEN_AT[j] is not None or i in caught or j in caught: continue
            dx, dy = b.x - a.x, b.y - a.y; d = math.hypot(dx, dy)
            if 0 < d < 2 * R:
                nx, ny = dx / d, dy / d; ov = 2 * R - d
                a.x -= nx * ov / 2; a.y -= ny * ov / 2; b.x += nx * ov / 2; b.y += ny * ov / 2
                rel = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
                if rel > 0:
                    j_ = rel * 0.95; a.vx -= j_ * nx; a.vy -= j_ * ny; b.vx += j_ * nx; b.vy += j_ * ny
    for si, s in enumerate(STR):   # tongue catches whoever the extending tip touches
        if 'tx' not in s or s['t'] < S.T_START or T_FAIL is not None and s['t'] > T_FAIL: continue
        tip = tongue_tip(s, t)
        if tip and tip[2] and si not in caught.values():
            for i, b in sorted(enumerate(balls), key=lambda ib: math.hypot(ib[1].x - tip[0], ib[1].y - tip[1])):   # nearest blob first
                if EATEN_AT[i] is None and i not in caught and t < S.T_END and math.hypot(b.x - tip[0], b.y - tip[1]) < R + TIP_R:
                    caught[i] = si; s['got'] = i; s['tcatch'] = t
                    if i == 0 and T_FAIL is None: T_FAIL = t
                    break
    for i, si in list(caught.items()):
        s = STR[si]; tip = tongue_tip(s, t)
        if tip is None: EATEN_AT[i] = t; del caught[i]
    POS.append([(b.x, b.y) for b in balls])
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
END = S.END = Ending(S)
SPIT_T = (EATEN_AT[0] + 0.5) if T_FAIL else None
if T_FAIL:   # yeti tosses Gloop out snowy & dizzy
    sx, sy = 540, GROUND - R
    S.GRAB = (sx, sy)
else:
    gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = POS[gi][0]
S.events = []
for s in STR:
    if s['t'] < S.T_RES + 0.1 and not s.get('skip'): S.events.append([s['t'], 'whoosh'])
    if 'got' in s and s['tcatch'] <= S.T_RES + 0.01: S.events.append([s['tcatch'], 'pop']); S.events.append([s['tcatch'] + 0.3, 'thump', 0.8])
for b in balls:
    for (tl, xl, imp) in b.landings:
        if tl < S.T_RES + 1.0: S.events.append([tl, 'hop'])
if T_FAIL: S.events.append([SPIT_T, 'pop'])
S.AMB = {'drone': 40, 'wind': 0.03}
def eaten(i, t): return EATEN_AT[i] is not None and t >= EATEN_AT[i]

def draw_bar(c, t, f):
    for i in range(3):
        x = W / 2 - 170 + i * 170; y = 232; gone = eaten(i, t) or (i in [s.get('got') for s in STR if s.get('tcatch', 99) <= t])
        sk = SKINS[i] if not gone else ('#5a5664', '#3a3644', '#2a2634')
        c.save(); c.translate(x, y)
        c.set_source_rgb(0, 0, 0); c.arc(0, 0, 36, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb(sk[1])); c.arc(0, 0, 30, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(-10, -4, 7, 0, 2 * math.pi); c.fill(); c.arc(10, -4, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.06, 0.05); c.arc(-9, -3, 3.5, 0, 2 * math.pi); c.fill(); c.arc(11, -3, 3.5, 0, 2 * math.pi); c.fill()
        if gone:
            c.set_source_rgb(*rgb('#ff4d4d')); c.set_line_width(8); c.move_to(-26, -26); c.line_to(26, 26); c.stroke(); c.move_to(26, -26); c.line_to(-26, 26); c.stroke()
        c.restore()
        if i == 0: text_at(c, 'YOU?', x, y + 52, 0.0001 + 22, rgb('#ffd36b'), lw=5) if False else None
S.draw_bar = draw_bar


_sr = random.Random(7)
STALKS = [(x + _sr.uniform(-14, 14), _sr.uniform(120, 220), _sr.uniform(-0.15, 0.15)) for x in range(-10, W + 30, 46)]
STARS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 20, 820), _sr.uniform(1.5, 3.2), _sr.uniform(0, 6.3)) for _ in range(40)]
FLAKES = [(_sr.uniform(0, W), _sr.uniform(0, 1), _sr.uniform(5, 9), _sr.uniform(2, 4)) for _ in range(22)]
def draw_bg(c, t):   # moonlit beach at night: navy sky, moon over the sea, far pier lights, the promenade lamp post the gull sits on
    c.set_source_rgb(*rgb('#141a2e')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r, ph) in STARS:
        c.set_source_rgba(0.85, 0.88, 1, 0.35 + 0.25 * math.sin(t * 2 + ph)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(800, 600, 50, 0, 2 * math.pi); c.fill()
    # sea
    c.set_source_rgb(*rgb('#1a2a44')); c.rectangle(0, 1060, W, GROUND - 1060); c.fill()
    c.set_source_rgba(0.85, 0.83, 0.7, 0.35)
    for i in range(7):
        y = 1080 + i * 30; w = 90 - i * 6 + 20 * math.sin(t * 1.5 + i)
        c.rectangle(800 - w / 2, y, w, 5); c.fill()
    c.set_source_rgba(1, 1, 1, 0.12)
    for i in range(6):
        for k in range(3): c.rectangle((k * 400 + i * 90 + t * 30) % (W + 100) - 50, 1100 + i * 40, 80, 3); c.fill()
    # far pier on stilts with a few warm lights
    c.set_source_rgb(*rgb('#0e1424')); c.rectangle(560, 1020, 520, 16); c.fill()
    for k in range(9): c.rectangle(580 + k * 60, 1036, 8, 50); c.fill()
    for k in range(5): c.set_source_rgb(*rgb('#d8b870')); c.arc(600 + k * 110, 1010, 5, 0, 2 * math.pi); c.fill()
    # gentle wave line onto the sand
    c.set_source_rgba(0.8, 0.85, 0.95, 0.35); c.set_line_width(5); c.move_to(0, 1240)
    for x in range(0, W + 1, 30): c.line_to(x, 1240 + 8 * math.sin(x / 70 + t * 1.2))
    c.stroke()
    c.set_source_rgb(*rgb('#2a2a34')); c.move_to(0, 1250)
    for x in range(0, W + 1, 30): c.line_to(x, 1250 + 8 * math.sin(x / 70 + t * 1.2))
    c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()   # wet dark sand
    # old promenade lamp post (the gull's perch) at MOUTH
    px, py = MOUTH
    c.set_source_rgb(*rgb('#2c3a40')); c.rectangle(px - 10, py, 20, GROUND - py); c.fill()
    c.rectangle(px - 22, GROUND - 60, 44, 60); c.fill()
    c.rectangle(px - 120, py - 6, 240, 14); c.fill()   # cross arm the gull stands on
    for s_ in (-1, 1):
        c.set_source_rgb(*rgb('#2c3a40')); c.move_to(px + s_ * 120, py + 8); c.line_to(px + s_ * 120, py + 30); c.set_line_width(6); c.stroke()
        c.move_to(px + s_ * 100, py + 30); c.line_to(px + s_ * 140, py + 30); c.line_to(px + s_ * 132, py + 70); c.line_to(px + s_ * 108, py + 70); c.close_path(); c.fill()
        c.set_source_rgba(0.95, 0.85, 0.55, 0.8); c.rectangle(px + s_ * 120 - 10, py + 38, 20, 26); c.fill()
def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0


def draw_snake(c, t, hx, hy, mo, bulge):   # the giant crow, talons at (hx, hy); wings folded when perched, flapping while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -120; body, wing, feat = rgb('#e6eaf0'), rgb('#9aa6b8'), rgb('#f4f6fa')
    fl = math.sin(t * 18) * 0.7 if fly else 0
    if not fly:   # tail feathers pointing back-down
        c.set_source_rgb(*wing); c.move_to(-40, by + 40); c.line_to(-150, by + 130); c.line_to(-120, by + 150); c.line_to(-20, by + 70); c.close_path(); c.fill()
    for s_ in (-1, 1):
        if fly:   # big feathered wings, fingered tips
            c.set_source_rgb(*wing); c.move_to(s_ * 40, by - 30)
            c.curve_to(s_ * 160, by - 120 - 90 * fl, s_ * 260, by - 110 - 120 * fl, s_ * 330, by - 80 - 120 * fl)
            for k in range(4):
                ex = s_ * (330 - k * 40); ey = by - 80 - 120 * fl + k * 34
                c.line_to(ex - s_ * 12, ey + 40); c.line_to(ex - s_ * 30, ey + 30)
            c.curve_to(s_ * 180, by + 30, s_ * 100, by + 40, s_ * 40, by + 30); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#22222a')); c.set_line_width(9)
            for k in range(3): c.move_to(s_ * (90 + k * 60), by - 30 - 30 * fl - k * 10); c.line_to(s_ * (120 + k * 60), by + 10 - 20 * fl); c.stroke()
        else:
            c.set_source_rgb(*wing); c.move_to(s_ * 30, by - 70); c.curve_to(s_ * 110, by - 40, s_ * 100, by + 60, s_ * 40, by + 100); c.line_to(s_ * 20, by); c.close_path(); c.fill()
    c.set_source_rgb(*body); c.save(); c.translate(0, by); c.scale(72, 96); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*feat); c.save(); c.translate(0, by + 18); c.scale(44, 60); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if fly:   # tail fan below
        c.set_source_rgb(*wing); c.move_to(-26, by + 80); c.line_to(-60, by + 150); c.line_to(60, by + 150); c.line_to(26, by + 80); c.close_path(); c.fill()
    hy_ = by - 112 + 3 * math.sin(t * 1.6)
    c.set_source_rgb(*body); c.arc(0, hy_, 60, 0, 2 * math.pi); c.fill()
    
    op = 14 if mo > 0 else 4   # big grey beak, opens when striking
    c.set_source_rgb(*rgb('#e8c040')); c.move_to(-26, hy_ + 6); c.line_to(-4, hy_ + 82); c.curve_to(2, hy_ + 92, 12, hy_ + 84, 26, hy_ + 6); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#c8a028')); c.move_to(-22, hy_ + 18 + op); c.line_to(0, hy_ + 74 + op); c.line_to(22, hy_ + 18 + op); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d84a3a')); c.arc(4, hy_ + 62 + op * 0.6, 7, 0, 2 * math.pi); c.fill()   # red beak spot
    for s_ in (-1, 1):
        c.set_source_rgb(*rgb('#f0e090')); c.arc(s_ * 26, hy_ - 10, 15, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 24, hy_ - 8, 8 if mo > 0 else 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a3a46')); c.set_line_width(7)   # angry brows
    c.move_to(-50, hy_ - 34); c.line_to(-10, hy_ - 20); c.stroke(); c.move_to(50, hy_ - 34); c.line_to(10, hy_ - 20); c.stroke()
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # legs + talons reaching down to (0, 0)
        c.set_source_rgb(*rgb('#d89a70')); c.set_line_width(10); c.move_to(s_ * 22, by + 80); c.line_to(s_ * 22, -16); c.stroke()
        c.set_source_rgb(*rgb('#b87a54')); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-1, 0, 1): c.move_to(s_ * 22, -16); c.line_to(s_ * 22 + k * 20 * sp + s_ * 6, 4); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.restore()

def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#4a4436')); c.fill()   # dry sand at night
    c.set_source_rgba(0.2, 0.18, 0.14, 0.5)
    for k in range(30):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; c.save(); c.translate(x, y); c.scale(16, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#6a6250')); c.set_line_width(7)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    for (sx, sy) in ((300, GROUND + 140), (700, GROUND + 220)):   # shells
        c.set_source_rgb(*rgb('#8a7a6a')); c.arc(sx, sy, 12, math.pi, 0); c.fill()
    x1 = XMIN - R   # left wall: striped beach hut
    c.set_source_rgb(*rgb('#3a4660')); c.rectangle(-20, 940, x1 + 20, GROUND - 940); c.fill()
    c.set_source_rgb(*rgb('#5a3a44'))
    for xx in range(-20, int(x1), 36): c.rectangle(xx, 940, 18, GROUND - 940); c.fill()
    c.set_source_rgb(*rgb('#2a2a3a')); c.move_to(-30, 944); c.line_to(x1 / 2, 860); c.line_to(x1 + 12, 944); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.rectangle(-20, 940, x1 + 20, 10); c.fill()
    c.set_source_rgb(*rgb('#4a4436')); c.rectangle(-40, GROUND, x1 + 40, H - GROUND); c.fill()
    x0 = XMAX + R   # right wall: stack of folded wooden deck chairs
    c.set_source_rgb(*rgb('#3c3a3a')); c.rectangle(x0, 900, W - x0 + 20, H - 900); c.fill()
    for k, yy in enumerate(range(GROUND - 70, 900, -70)):
        c.set_source_rgb(*rgb('#5a4632')); c.rectangle(x0, yy, W - x0 + 20, 22); c.fill()
        c.set_source_rgb(*rgb(('#3a5a6a', '#5a3a4a')[k % 2])); c.rectangle(x0 + 6, yy + 22, W - x0, 40); c.fill()
    c.set_source_rgba(0.85, 0.9, 1, 0.25); c.rectangle(x0, 900, W - x0 + 20, 6); c.fill()

def draw_snow(c, t): pass

def render(f, c):
    t = f / FPS; fi = min(f, len(POS) - 1)
    c.save()
    draw_bg(c, t); draw_floor(c)
    hx, hy, mo = snake_head(t)
    active = (None, (hx, hy, True)) if mo > 0 else None
    if SPIT_T and SPIT_T - 0.15 <= t < SPIT_T + 0.3: mo = 1.0
    bulge = 0.0
    for i in range(3):
        if EATEN_AT[i] and EATEN_AT[i] <= t < EATEN_AT[i] + 1.4 and not (i == 0 and SPIT_T and t >= SPIT_T): bulge = max(bulge, 1 - (t - EATEN_AT[i]) / 1.4 * 0.6)
    draw_snake(c, t, hx, hy, mo, bulge)
    for i in range(3):
        if eaten(i, t) and not (i == 0 and SPIT_T and t >= SPIT_T):
            k = clamp((t - EATEN_AT[i]) / 0.45, 0, 1)
            if i == 0:
                if SPIT_T and t < SPIT_T: draw_blob(c, t, hx, hy - 10, 'scared', 0, R=R)
                continue
            if k >= 1: continue
            x = lerp(MOUTH[0], 760, k); y = lerp(MOUTH[1], 420, k) - 120 * math.sin(math.pi * k); sc = 1 - 0.6 * k
            c.save(); c.translate(x, y); c.scale(sc, sc); draw_blob(c, t + i, 0, 0, 'scared', 0, R=R, skin=SKINS[i], sweat=False); c.restore(); continue
        x, y = POS[fi][i]
        for s in STR:   # being reeled in
            if s.get('got') == i and s['tcatch'] <= t:
                tip = tongue_tip(s, t)
                if tip: x, y = tip[0], tip[1]
        if i == 0 and SPIT_T and t >= SPIT_T:
            k = clamp((t - SPIT_T) / 0.5, 0, 1); x = lerp(MOUTH[0], S.GRAB[0], k); y = lerp(MOUTH[1], S.GRAB[1], k) - 260 * math.sin(math.pi * k)
            if t >= END.T_GRAB: x, y = S.GRAB
        if i == 0 and (END.carried(t) or (t >= END.T_GRAB)): x, y = (END.carry_xy(t) if END.carried(t) else S.GRAB)
        hh = max(0, TER.y(x) - R - y); kk = 1 / (1 + hh / 220)
        if not END.carried(t) or i:
            c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(x, TER.y(x) + 3); c.scale(R * (0.5 + 0.4 * kk), 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        danger = active is not None and math.hypot(active[1][0] - x, active[1][1] - y) < 300
        if i == 0:
            mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if danger or T_FAIL and t >= T_FAIL else 'worried')
            slimy = SPIT_T and t >= SPIT_T
            draw_blob(c, t, x, y, mood, 0, R=R, skin=SKINS[0], dizzy=bool(slimy))
            if slimy:
                c.set_source_rgba(1, 1, 1, 0.95)
                for j in range(4): c.arc(x - 45 + j * 30, y - R - 10 - 30 * ((t * 1.2 + j * 0.27) % 1), 6, 0, 2 * math.pi); c.fill()
        else:
            draw_blob(c, t + i, x, y, 'scared' if danger else 'worried', 0, R=R, skin=SKINS[i], sweat=False)
    draw_snow(c, t)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'eaten', [(NAMES[i], round(EATEN_AT[i] - S.T_START, 1)) for i in range(3) if EATEN_AT[i]], 'strikes', len([s for s in STR if S.T_START <= s['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
