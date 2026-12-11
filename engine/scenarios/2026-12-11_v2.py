"""2026-12-11 v2 — WHO FIRST: the GIANT BAT (based on 2026-12-09 v2 owl). Gloop (orange) + two rival blobs bounce as passive
rigid balls on a cave floor at night, between a thick rock column and a boulder pile. A giant bat clinging to a rock ledge
swoops down claws-first at seeded-random times at where a random remaining blob WAS a moment ago; the claws snatch whoever
they touch and carry them up. Gloop snatched = fail (dropped back dusty & dizzy). Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant bat'
SEED = int(os.environ.get('SEED', 5))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT BAT?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (420, 872); TIP_R = 52; T_OUT, T_HOLD, T_BACK = 0.32, 0.08, 0.45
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
S.AMB = {'drone': 40, 'wind': 0.01}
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

_sr = random.Random(5)
DRIPS = [(_sr.uniform(60, W - 60), _sr.uniform(0, 1), _sr.uniform(1.2, 2.2)) for _ in range(10)]
STALAC = [(x, _sr.uniform(60, 190), _sr.uniform(26, 50)) for x in range(-20, W + 40, 70)]
CRYST = [(_sr.uniform(120, W - 120), _sr.uniform(560, 1150), _sr.uniform(10, 22)) for _ in range(9)]
def draw_bg(c, t):   # cave at night: dark rock, stalactites, a far cave mouth with the moon, the rock ledge the bat clings to
    c.set_source_rgb(*rgb('#14121c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    # far cave mouth with moonlit sky
    c.set_source_rgb(*rgb('#1e2a40')); c.save(); c.translate(760, 980); c.scale(170, 210); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(800, 900, 30, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1e2a40')); c.arc(814, 890, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#24202c')); c.move_to(590, 1190); c.line_to(660, 1080); c.line_to(720, 1140); c.line_to(800, 1050); c.line_to(880, 1130); c.line_to(940, 1190); c.close_path(); c.fill()
    # back rock layers
    c.set_source_rgb(*rgb('#1c1a26')); c.move_to(0, 1300); c.curve_to(200, 1180, 420, 1260, 560, 1200); c.curve_to(700, 1250, 900, 1220, W, 1280); c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    c.set_source_rgba(0.55, 0.65, 0.85, 0.45)   # small dim crystals
    for (x, y, s) in CRYST: c.move_to(x, y - s); c.line_to(x + s * 0.5, y); c.line_to(x, y + s * 0.6); c.line_to(x - s * 0.5, y); c.close_path(); c.fill()
    # ceiling + stalactites
    c.set_source_rgb(*rgb('#2a2632')); c.rectangle(0, HEAD, W, 80); c.fill()
    for (x, h, w_) in STALAC:
        c.move_to(x - w_, HEAD + 70); c.line_to(x, HEAD + 70 + h); c.line_to(x + w_, HEAD + 70); c.close_path(); c.fill()
    # water drips falling from stalactites
    for (x, ph, sp) in DRIPS:
        k = ((t / sp) + ph) % 1; y = HEAD + 200 + k * (GROUND - HEAD - 200)
        c.set_source_rgba(0.6, 0.75, 0.95, 0.5 * (1 - k * 0.5)); c.save(); c.translate(x, y); c.scale(4, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # rock ledge sticking out of the left wall (the bat's perch)
    c.set_source_rgb(*rgb('#3a3442')); c.move_to(XMIN - R, 1020); c.line_to(XMIN - R, 860); c.curve_to(300, 870, 440, 868, 560, 874)
    c.line_to(548, 900); c.curve_to(430, 920, 300, 940, XMIN - R, 1020); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a4454')); c.move_to(XMIN - R, 860); c.curve_to(300, 870, 440, 868, 560, 874); c.line_to(556, 882); c.curve_to(440, 878, 300, 880, XMIN - R, 870); c.close_path(); c.fill()

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant bat, feet/claws at (hx, hy); wings folded when perched, flapping while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -150; body, wing, belly, bone = rgb('#5a4658'), rgb('#3e2e40'), rgb('#7a6478'), rgb('#6a5468')
    fl = math.sin(t * 20) * 0.6 if fly else 0
    for s_ in (-1, 1):
        if fly:   # big membrane wings with finger bones
            sh = (s_ * 300, by - 60 - 110 * fl); tips = [(s_ * 310, by - 70 - 110 * fl), (s_ * 250, by + 30 - 60 * fl), (s_ * 170, by + 60 - 30 * fl), (s_ * 80, by + 60)]
            c.set_source_rgb(*wing); c.move_to(s_ * 50, by - 40); c.line_to(s_ * 140, by - 90 - 60 * fl); c.line_to(*tips[0])
            for k in range(1, 4):
                px, py = tips[k - 1]; qx, qy = tips[k]; c.curve_to(lerp(px, qx, 0.3), lerp(py, qy, 0.3) - 30, lerp(px, qx, 0.7), lerp(py, qy, 0.7) - 30, qx, qy)
            c.close_path(); c.fill()
            c.set_source_rgb(*bone); c.set_line_width(6)
            for (px, py) in tips[:3]: c.move_to(s_ * 140, by - 90 - 60 * fl); c.line_to(px, py); c.stroke()
            c.move_to(s_ * 50, by - 40); c.line_to(s_ * 140, by - 90 - 60 * fl); c.stroke()
        else:   # folded wings wrapped at the sides
            c.set_source_rgb(*wing); c.move_to(s_ * 40, by - 90); c.curve_to(s_ * 130, by - 70, s_ * 120, by + 80, s_ * 50, by + 120); c.line_to(s_ * 30, by); c.close_path(); c.fill()
            c.set_source_rgb(*bone); c.set_line_width(6); c.move_to(s_ * 40, by - 90); c.line_to(s_ * 72, by - 120); c.stroke()
    c.set_source_rgb(*body); c.save(); c.translate(0, by); c.scale(78, 110); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*belly); c.save(); c.translate(0, by + 20); c.scale(48, 74); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    hy_ = by - 120 + 3 * math.sin(t * 1.6)
    c.set_source_rgb(*body); c.save(); c.translate(0, hy_); c.scale(74, 64); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for s_ in (-1, 1):   # big pointy ears
        c.set_source_rgb(*body); c.move_to(s_ * 22, hy_ - 50); c.line_to(s_ * 70, hy_ - 140); c.line_to(s_ * 70, hy_ - 30); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#8a6a80')); c.move_to(s_ * 36, hy_ - 52); c.line_to(s_ * 64, hy_ - 116); c.line_to(s_ * 62, hy_ - 44); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#f2d64a')); c.arc(s_ * 28, hy_ - 6, 16, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 28, hy_ - 4, 9 if mo > 0 else 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2e222e')); c.set_line_width(7)   # angry brows
    c.move_to(-54, hy_ - 32); c.line_to(-10, hy_ - 18); c.stroke(); c.move_to(54, hy_ - 32); c.line_to(10, hy_ - 18); c.stroke()
    c.set_source_rgb(*rgb('#3a2a36')); c.save(); c.translate(0, hy_ + 18); c.scale(20, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # snout
    c.set_source_rgb(*rgb('#2a1a26')); c.move_to(-22, hy_ + 34); c.curve_to(-8, hy_ + 46 + 10 * (mo > 0), 8, hy_ + 46 + 10 * (mo > 0), 22, hy_ + 34); c.close_path(); c.fill()   # mouth
    c.set_source_rgb(1, 1, 1)
    for s_ in (-1, 1): c.move_to(s_ * 14, hy_ + 36); c.line_to(s_ * 10, hy_ + 50); c.line_to(s_ * 6, hy_ + 37); c.close_path(); c.fill()   # fangs
    # legs + claws reaching down to (0, 0)
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):
        c.set_source_rgb(*body); c.set_line_width(14); c.move_to(s_ * 26, by + 90); c.line_to(s_ * 26, -16); c.stroke()
        c.set_source_rgb(*rgb('#2a2028')); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-1, 0, 1):
            c.move_to(s_ * 26, -16); c.line_to(s_ * 26 + k * 20 * sp + s_ * 6, 4); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.restore()

def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#4a4252')); c.fill()   # cave floor
    c.set_source_rgba(0.12, 0.1, 0.16, 0.5)
    for k in range(30):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; c.save(); c.translate(x, y); c.scale(20, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#5e566a')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: a thick rock column (stalactite + stalagmite joined)
    c.set_source_rgb(*rgb('#3a3442')); c.move_to(-20, 820); c.line_to(x1, 820); c.curve_to(x1 - 30, 1100, x1 + 6, 1300, x1, H); c.line_to(-20, H); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(5)
    for xx in (20, 55, 85): c.move_to(xx, 860); c.curve_to(xx - 10, 1100, xx + 10, 1300, xx, GROUND + 200); c.stroke()
    x0 = XMAX + R   # right wall: a pile of big boulders
    for k, yy in enumerate(range(GROUND - 60, 940, -120)):
        for j, xx in enumerate(range(int(x0) + 60 - (40 if k % 2 else 0), W + 80, 120)):
            c.set_source_rgb(*rgb(('#3e3848', '#4a4454', '#363040')[(j + k) % 3])); c.save(); c.translate(xx, yy); c.scale(66, 62); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgba(1, 1, 1, 0.06); c.save(); c.translate(xx - 18, yy - 22); c.scale(26, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#3e3848')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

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
