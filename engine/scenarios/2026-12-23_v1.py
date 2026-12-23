"""2026-12-23 v1 — WHO FIRST: the GIANT VULTURE (reskin of 2026-12-21 v2 puffin). Old western ghost town at night. Gloop (orange)
+ two rival blobs bounce as passive rigid balls on the dusty street between a saloon plank wall and a stack of barrels.
A giant vulture perched on the saloon balcony beam swoops down talons-first at seeded-random times at where a random
remaining blob WAS a moment ago; the talons snatch whoever they touch. Gloop snatched = fail (dropped back dusty & dizzy).
Timer ends unsnatched = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant vulture'
SEED = int(os.environ.get('SEED', 21))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT VULTURE?'; S.HOOK2_SIZE = 82; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (450, 882); TIP_R = 52; T_OUT, T_HOLD, T_BACK = 0.32, 0.08, 0.45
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
if T_FAIL:   # eagle drops Gloop back feathery & dizzy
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
S.AMB = {'drone': 44, 'wind': 0.04}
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 820), _sr.uniform(1.2, 2.2)) for _ in range(44)]
DUST = [(_sr.uniform(0, W), _sr.uniform(0, H), _sr.uniform(1.5, 3), _sr.uniform(60, 130)) for _ in range(22)]
def draw_bg(c, t):   # old western ghost town at night: moon, far mesas + saguaros, the saloon's wooden balcony beam the vulture sits on
    c.set_source_rgb(*rgb('#1a1626')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.95, 0.92, 1, 0.4)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ece2c8')); c.arc(790, 600, 66, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2c2030')); c.move_to(0, 1180)   # far mesas
    c.line_to(80, 1180); c.line_to(110, 1080); c.line_to(330, 1080); c.line_to(360, 1180); c.line_to(560, 1180); c.line_to(590, 1120); c.line_to(760, 1120); c.line_to(790, 1180)
    c.line_to(W, 1180); c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a2a32')); c.rectangle(0, 1260, W, GROUND - 1260); c.fill()   # desert plain
    for (sx, sh) in ((480, 150), (700, 110)):   # saguaros
        c.set_source_rgb(*rgb('#24322a')); rrect(c, sx - 14, 1290 - sh, 28, sh, 14); c.fill()
        rrect(c, sx - 46, 1290 - sh * 0.7, 18, sh * 0.35, 9); c.fill(); rrect(c, sx - 46, 1290 - sh * 0.42, 40, 16, 8); c.fill()
        rrect(c, sx + 28, 1290 - sh * 0.85, 18, sh * 0.4, 9); c.fill(); rrect(c, sx + 6, 1290 - sh * 0.5, 40, 16, 8); c.fill()
    # saloon balcony beam sticking out of the left wall, held by a post; the vulture perches near its tip
    c.set_source_rgb(*rgb('#5a3c2a')); c.rectangle(XMIN - R, 882, 600 - (XMIN - R), 30); c.fill()
    c.set_source_rgb(*rgb('#6e4a32')); c.rectangle(XMIN - R, 876, 600 - (XMIN - R), 10); c.fill()
    c.set_source_rgb(*rgb('#4a3020')); c.set_line_width(14); c.move_to(XMIN - R, 1040); c.line_to(330, 912); c.stroke()   # brace
    c.set_source_rgb(*rgb('#2a1c16')); c.set_line_width(5); c.move_to(560, 912); c.line_to(560, 980); c.stroke()   # hanging sign
    c.move_to(420, 912); c.line_to(420, 980); c.stroke()
    c.set_source_rgb(*rgb('#6a4a30')); rrect(c, 400, 980, 180, 56, 6); c.fill()
    c.set_source_rgba(0.95, 0.85, 0.6, 0.5); c.set_line_width(3); rrect(c, 408, 988, 164, 40, 4); c.stroke()
    c.set_source_rgba(0.75, 0.72, 0.7, 0.85); c.set_line_width(9); c.arc(490, 1004, 15, 0.4, math.pi - 0.4); c.stroke()   # horseshoe

def yeti_body(c, t): pass

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant vulture, feet at (hx, hy); hunched when perched, big ragged wings spread while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -170; dark, ruff = rgb('#2e2630'), rgb('#e6e0d4')
    if fly:   # big ragged wings with fingered tips, slow strong beats
        fl = math.sin(t * 16) * 0.5
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 70, by - 10); c.rotate(s_ * (-0.35 - 0.6 * fl))
            c.set_source_rgb(*dark); c.move_to(0, -40); c.line_to(s_ * 230, -60); c.line_to(s_ * 250, 0)
            for k in range(5): c.line_to(s_ * (240 - k * 30), 30 + (k % 2) * 22)
            c.line_to(0, 40); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#4a3e48')); c.move_to(0, 0); c.line_to(s_ * 200, -30); c.line_to(s_ * 200, -12); c.line_to(0, 16); c.close_path(); c.fill()
            c.restore()
    c.set_source_rgb(*dark); c.save(); c.translate(0, by + 30); c.scale(100, 130); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    if not fly:
        for s_ in (-1, 1):
            c.set_source_rgb(*rgb('#241c26')); c.save(); c.translate(s_ * 84, by + 40); c.rotate(s_ * -0.15); c.scale(38, 120); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wings (hunched)
    c.set_source_rgb(*ruff); c.save(); c.translate(0, by - 64); c.scale(84, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # fluffy white neck ruff
    for k in range(7):
        c.arc(-72 + k * 24, by - 44, 14, 0, 2 * math.pi); c.fill()
    hy_ = by - 128 + 3 * math.sin(t * 1.3)
    c.set_source_rgb(*rgb('#d88a8a')); c.set_line_width(26); c.move_to(0, by - 70); c.line_to(0, hy_ + 20); c.stroke()   # bare neck
    c.set_source_rgb(*rgb('#e09a96')); c.save(); c.translate(0, hy_); c.scale(56, 50); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # bald pink head
    c.set_source_rgba(0.6, 0.3, 0.3, 0.5); c.set_line_width(3)
    for k in range(3): c.move_to(-26 + k * 20, hy_ - 40); c.line_to(-22 + k * 20, hy_ - 30); c.stroke()   # wrinkles
    for s_ in (-1, 1):
        c.set_source_rgb(0.95, 0.9, 0.6); c.arc(s_ * 22, hy_ - 6, 11, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(s_ * 22, hy_ - 5, 6 if mo > 0 else 5, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#8a4a4a')); c.set_line_width(5); c.move_to(s_ * 10, hy_ - 22); c.line_to(s_ * 38, hy_ - 12 - (6 if mo > 0 else 0)); c.stroke()   # grumpy brow
    # hooked beak (pale with a dark hooked tip)
    c.set_source_rgb(*rgb('#d8cca8')); c.move_to(-18, hy_ + 10); c.line_to(18, hy_ + 10); c.curve_to(20, hy_ + 40, 10, hy_ + 58, -4, hy_ + 62); c.curve_to(-2, hy_ + 48, -16, hy_ + 34, -18, hy_ + 10); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a3030')); c.move_to(4, hy_ + 44); c.curve_to(10, hy_ + 54, 4, hy_ + 62, -4, hy_ + 62); c.curve_to(-2, hy_ + 54, 0, hy_ + 48, 4, hy_ + 44); c.fill()
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # grey legs + talons reaching down to (0, 0)
        c.set_source_rgb(*rgb('#8a8278')); rrect(c, s_ * 30 - 10, by + 130, 20, -by - 150, 9); c.fill()
        c.set_source_rgb(*rgb('#3a3434')); c.set_line_width(7)
        for k in (-1, 0, 1): c.move_to(s_ * 30, -14); c.line_to(s_ * 30 + k * 26 * sp, 4); c.stroke()
    c.restore()

PEBBLES = [(_sr.uniform(20, W - 20), _sr.uniform(GROUND + 30, H - 20), _sr.uniform(5, 12)) for _ in range(26)]
def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#6a5240')); c.fill()   # dusty street
    c.set_source_rgba(0.2, 0.14, 0.1, 0.5)
    for (x, y, r) in PEBBLES: c.save(); c.translate(x, y); c.scale(r, r * 0.6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(0.25, 0.18, 0.12, 0.5); c.set_line_width(6)   # wagon-wheel ruts
    for yy in (GROUND + 120, GROUND + 160): c.move_to(0, yy); c.curve_to(300, yy + 10, 700, yy - 10, W, yy); c.stroke()
    c.set_source_rgb(*rgb('#7e6448')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: weathered saloon plank wall with a swinging-door edge
    c.set_source_rgb(*rgb('#5a3c2a')); c.rectangle(-20, 870, x1 + 20, H - 870); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3)
    for xx in range(10, int(x1), 26): c.move_to(xx, 870); c.line_to(xx, H); c.stroke()
    c.set_source_rgb(*rgb('#6e4a32')); c.rectangle(x1 - 14, 870, 14, H - 870); c.fill()
    x0 = XMAX + R   # right wall: stack of old wooden barrels
    for k, yy in enumerate(range(GROUND - 130, 860, -130)):
        for j, xx in enumerate(range(int(x0) - (30 if k % 2 else 0), W + 60, 120)):
            c.set_source_rgb(*rgb(('#6a4a30', '#5e4028')[(j + k) % 2])); rrect(c, xx, yy, 112, 126, 20); c.fill()
            c.set_source_rgb(*rgb('#3a3036')); c.rectangle(xx, yy + 22, 112, 10); c.fill(); c.rectangle(xx, yy + 94, 112, 10); c.fill()
            c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
            for g in (28, 56, 84): c.move_to(xx + g, yy + 4); c.line_to(xx + g, yy + 122); c.stroke()
    c.set_source_rgb(*rgb('#3a2a22')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

TUMBLE = {'x0': -150}
def draw_snow(c, t):   # drifting desert dust + a slow tumbleweed in the far plain
    k = (t * 0.06) % 1; tx = -120 + k * (W + 240); ty = 1240 - abs(math.sin(t * 2.2)) * 30
    c.save(); c.translate(tx, ty); c.rotate(t * 2.5); c.set_source_rgb(*rgb('#4e3c30')); c.arc(0, 0, 28, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#6a5240')); c.set_line_width(3)
    for a in range(7): c.arc(4 * math.cos(a), 4 * math.sin(a), 18, a, a + 2.4); c.stroke()
    c.restore()
    c.set_source_rgba(0.85, 0.75, 0.6, 0.2)
    for (x, y, r, v) in DUST:
        xx = (x + t * v) % W; yy = (y + 15 * math.sin(t + x)) % (H - HEAD) + HEAD
        c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()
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
