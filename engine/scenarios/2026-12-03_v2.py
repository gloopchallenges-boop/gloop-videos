"""2026-12-03 v2 — WHO FIRST: the HUNGRY OSTRICH (based on 2026-12-01 v1 toucan). Gloop (orange) + two rival blobs bounce as
passive rigid balls on the dirt of an ostrich farm pen at night between a stack of wooden crates and a stack of hay bales.
A giant ostrich standing behind the fence darts its long neck down and pecks at seeded-random times at where a random remaining blob
WAS a moment ago; the beak snaps up whoever it touches. Gloop snapped = fail (spat back out dusty & dizzy).
Timer ends unsnapped = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the hungry ostrich'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE HUNGRY OSTRICH?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'PECKED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (660, 1060); TIP_R = 48; T_OUT, T_HOLD, T_BACK = 0.22, 0.08, 0.35
NAMES = ['GLOOP', 'BLUE', 'ROSIE']
SKINS = [('#ffd36b', '#ff8a1f', '#c45a00'), ('#b8dcff', '#4a90d0', '#2a5a8a'), ('#ffd0e4', '#e070a0', '#8a3a5a')]

TER = Terrain(GROUND, seed=SEED, bumps=4, amp=10, soft=False)
xs0 = rng.sample([250, 420, 600, 780], 3)
balls = [Ball(xs0[i], TER, R=R, seed=SEED * 3 + i, xmin=XMIN, xmax=XMAX, hop=rng.uniform(220, 300)) for i in range(3)]
STR = []; t = 0.45
while t < S.T_END + 1:
    STR.append({'t': t}); t += rng.uniform(1.2, 2.2)
N0 = int(40 * FPS); POS = [], ; POS = []; EATEN_AT = [None, None, None]; T_FAIL = None; HIST = []
caught = {}   # blob -> strike index
def tongue_tip(s, t):
    k = t - s['t']
    if k < 0 or k > T_OUT + T_HOLD + T_BACK: return None
    tx, ty = s['tx'], s['ty']
    if k < T_OUT: a = ease(k / T_OUT)
    elif k < T_OUT + T_HOLD: a = 1
    else: a = 1 - ease((k - T_OUT - T_HOLD) / T_BACK)
    return lerp(MOUTH[0], tx, a), lerp(MOUTH[1], ty, a), k < T_OUT + T_HOLD
for f in range(N0):
    t = f / FPS
    HIST.append([(b.x, b.y) for b in balls])
    for si, s in enumerate(STR):
        if 'tx' not in s and t >= s['t'] - 0.001:
            alive = [i for i in range(3) if EATEN_AT[i] is None and i not in caught.values()]
            if s['t'] < S.T_START or not alive or T_FAIL is not None:
                s['tx'], s['ty'], s['who'] = rng.choice((XMIN + 20, XMAX - 20)), GROUND - 40, None
            else:
                w = rng.choice(alive); lag = int(rng.uniform(0.45, 0.8) * FPS)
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
            for i, b in enumerate(balls):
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
if T_FAIL:   # toucan tosses Gloop out sticky & dizzy
    sx, sy = 540, GROUND - R
    S.GRAB = (sx, sy)
else:
    gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = POS[gi][0]
S.events = []
for s in STR:
    if s['t'] < S.T_RES + 0.1: S.events.append([s['t'], 'whoosh'])
    if 'got' in s and s['tcatch'] <= S.T_RES + 0.01: S.events.append([s['tcatch'], 'pop']); S.events.append([s['tcatch'] + 0.3, 'thump', 0.8])
for b in balls:
    for (tl, xl, imp) in b.landings:
        if tl < S.T_RES + 1.0: S.events.append([tl, 'hop'])
if T_FAIL: S.events.append([SPIT_T, 'pop'])
S.AMB = {'drone': 42, 'wind': 0.03}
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 700), _sr.uniform(1.2, 2.2)) for _ in range(30)]
BODY = (880, 800); ARM0 = (800, 760)
def acacia(c, x, y, s):
    c.set_source_rgb(*rgb('#141c24')); c.set_line_width(10 * s); c.move_to(x, y); c.line_to(x + 10 * s, y - 120 * s); c.stroke()
    c.save(); c.translate(x + 10 * s, y - 130 * s); c.scale(110 * s, 26 * s); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
def draw_bg(c, t):   # ostrich farm at night: sky, moon, savanna hills with acacias, wooden fence
    c.set_source_rgb(*rgb('#121624')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.92, 1, 0.35)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e2dcc0')); c.arc(240, 540, 44, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a2230')); c.move_to(0, 1060); c.curve_to(250, 960, 520, 1020, 760, 980); c.curve_to(900, 960, 1000, 990, W, 1000); c.line_to(W, 1260); c.line_to(0, 1260); c.close_path(); c.fill()
    acacia(c, 150, 1030, 1.0); acacia(c, 420, 1005, 0.7)
    c.set_source_rgb(*rgb('#2a2620')); c.rectangle(0, 1140, W, 120); c.fill()   # far dry grass
    # wooden fence behind the pen
    c.set_source_rgb(*rgb('#4a3a2c'))
    for x in range(30, W, 150): c.rectangle(x, 1090, 22, 160); c.fill()
    for y in (1110, 1170): c.rectangle(0, y, W, 18); c.fill()

def ostrich_legs(c, t):
    c.set_source_rgb(*rgb('#a07a78')); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx, ph in ((-24, 0), (30, 1.2)):
        kx = BODY[0] + dx + 26; ky = BODY[1] + 230
        c.move_to(BODY[0] + dx, BODY[1] + 70); c.line_to(kx, ky); c.line_to(BODY[0] + dx + 6, 1250); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)

def heron_body(c, t):   # giant ostrich standing behind the fence (neck + head drawn with the beak)
    bob = 4 * math.sin(t * 1.8)
    ostrich_legs(c, t)
    c.save(); c.translate(0, bob)
    c.set_source_rgb(*rgb('#1c1a20')); c.save(); c.translate(BODY[0], BODY[1]); c.rotate(-0.12); c.scale(150, 96); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # fluffy black body
    c.set_source_rgb(*rgb('#2a2830'))
    for k in range(5): c.save(); c.translate(BODY[0] - 70 + k * 38, BODY[1] + 70 + 8 * (k % 2)); c.scale(26, 22); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()   # feather fringe
    c.set_source_rgb(*rgb('#e8e4dc'))   # white tail plumes
    for k in range(4): c.save(); c.translate(BODY[0] + 140, BODY[1] - 30 + k * 22); c.rotate(-0.5 + k * 0.25); c.scale(46, 16); c.arc(1, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#e8e4dc')); c.save(); c.translate(BODY[0] + 10, BODY[1] - 10); c.rotate(-0.2); c.scale(40, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # white wing tip
    c.restore()

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0] + 8 * math.sin(t * 2.1), MOUTH[1] + 6 * math.sin(t * 4.2), 0.0

BEAK = 70
def draw_snake(c, t, hx, hy, mo, bulge):   # ostrich's long neck from its body, small head + flat beak with the tip at (hx, hy)
    nx0, ny0 = ARM0[0], ARM0[1] + 4 * math.sin(t * 1.8)
    d = math.hypot(hx - nx0, hy - ny0); ux, uy = (hx - nx0) / max(d, 1), (hy - ny0) / max(d, 1)
    hdx, hdy = hx - ux * BEAK, hy - uy * BEAK   # head centre
    mx, my = (nx0 + hdx) / 2 + 60, min(nx0, hdx) and min(ny0, hdy) - 120   # neck curves up and over (S-curve)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*rgb('#b08886')); c.set_line_width(36 + 16 * bulge)
    c.move_to(nx0, ny0); c.curve_to(nx0 - 10, my, mx - 40, my, hdx, hdy); c.stroke()
    c.set_source_rgb(*rgb('#1c1a20')); c.set_line_width(64); c.move_to(nx0 + 10, ny0 + 30); c.line_to(nx0 - 6, ny0 - 10); c.stroke()   # feather collar
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*rgb('#b08886')); c.save(); c.translate(hdx, hdy); c.rotate(math.atan2(uy, ux)); c.scale(46, 36); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    ang = math.atan2(uy, ux); opn = 0.32 if mo >= 1 else (0.05 if mo > 0 else 0.12)
    c.save(); c.translate(hdx, hdy); c.rotate(ang)
    for sg in (1, -1):   # flat wide beak (lower then upper)
        c.save(); c.rotate(-sg * opn * (0.6 if sg > 0 else 1.0))
        c.move_to(20, -sg * 2); c.curve_to(BEAK * 0.6, -sg * 18, BEAK, -sg * 12, BEAK + 14, sg * 2)
        c.curve_to(BEAK * 0.7, sg * 6, BEAK * 0.4, sg * 8, 20, sg * 16); c.close_path()
        c.set_source_rgb(*rgb('#d8c0a0' if sg < 0 else '#c0a888')); c.fill()
        c.restore()
    c.restore()
    ex, ey = hdx - ux * 4, hdy - 14
    c.set_source_rgb(1, 1, 1); c.arc(ex, ey, 17, 0, 2 * math.pi); c.fill()   # big eye
    c.set_source_rgb(0.04, 0.04, 0.06); c.arc(ex + ux * 5, ey + 2, 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.85); c.arc(ex + ux * 5 - 3, ey - 1, 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.1, 0.08, 0.1); c.set_line_width(4)
    for k in range(4): c.move_to(ex - 14 + k * 9, ey - 15); c.line_to(ex - 18 + k * 11, ey - 26); c.stroke()   # lashes

def draw_floor(c):
    c.set_source_rgb(*rgb('#3a3226')); c.rectangle(0, 1245, W, 400); c.fill()   # far pen dirt
    c.set_source_rgba(0, 0, 0, 0.14)
    for k in range(12): c.save(); c.translate((k * 157) % W, 1320 + (k * 37) % 240); c.scale(30, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(0.85, 0.75, 0.45, 0.18); c.set_line_width(3)
    for k in range(25):
        x = (k * 97) % W; y = 1270 + (k * 41) % 300; c.move_to(x, y); c.line_to(x + 20, y + 4); c.stroke()
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#5a4a36')); c.fill()   # packed dirt
    c.set_source_rgba(0.85, 0.75, 0.45, 0.35); c.set_line_width(3)   # scattered straw
    for k in range(40):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; a = (k * 0.7) % 3
        c.move_to(x, y); c.line_to(x + 26 * math.cos(a), y + 8 * math.sin(a)); c.stroke()
    c.set_source_rgb(*rgb('#7a6648')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: stacked wooden crates
    for k, yy in enumerate(range(GROUND - 110, 900, -110)):
        off = 8 if k % 2 else -8
        c.set_source_rgb(*rgb('#6a5034' if k % 2 else '#5e462e')); c.rectangle(-20 + off, yy, x1 + 20 - off, 106); c.fill()
        c.set_source_rgb(*rgb('#4a3622')); c.set_line_width(6); c.rectangle(-20 + off + 6, yy + 6, x1 + 8 - off, 94); c.stroke()
        c.move_to(-14 + off, yy + 8); c.line_to(x1 - 8, yy + 98); c.stroke()
    c.set_source_rgb(*rgb('#5e462e')); c.rectangle(0, GROUND, x1, H - GROUND); c.fill()
    x0 = XMAX + R   # right wall: stacked hay bales
    for k, yy in enumerate(range(GROUND - 100, 860, -100)):
        c.set_source_rgb(*rgb('#8a7444' if k % 2 else '#7e6a3e')); rrect(c, x0, yy, W - x0 + 30, 96, 10); c.fill()
        c.set_source_rgba(0.3, 0.24, 0.12, 0.6); c.set_line_width(3)
        for j in range(5): c.move_to(x0 + 6, yy + 14 + j * 17); c.line_to(W, yy + 10 + j * 17); c.stroke()
        c.set_source_rgb(*rgb('#4a3a22')); c.rectangle(x0 + 30, yy, 6, 96); c.fill(); c.rectangle(x0 + 70, yy, 6, 96); c.fill()   # twine
    c.set_source_rgb(*rgb('#7e6a3e')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def render(f, c):
    t = f / FPS; fi = min(f, len(POS) - 1)
    c.save()
    draw_bg(c, t); heron_body(c, t); draw_floor(c)
    hx, hy, mo = snake_head(t)
    active = (None, (hx, hy, True)) if mo > 0 else None
    if SPIT_T and SPIT_T - 0.15 <= t < SPIT_T + 0.3: mo = 1.0
    bulge = 0.0
    for i in range(3):
        if EATEN_AT[i] and EATEN_AT[i] <= t < EATEN_AT[i] + 1.4 and not (i == 0 and SPIT_T and t >= SPIT_T): bulge = max(bulge, 1 - (t - EATEN_AT[i]) / 1.4 * 0.6)
    draw_snake(c, t, hx, hy, mo, bulge)
    for i in range(3):
        if eaten(i, t) and not (i == 0 and SPIT_T and t >= SPIT_T): continue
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
                c.set_source_rgba(0.85, 0.75, 0.45, 0.9)
                for j in range(4): c.arc(x - 45 + j * 30, y - R - 10 - 30 * ((t * 1.2 + j * 0.27) % 1), 6, 0, 2 * math.pi); c.fill()
        else:
            draw_blob(c, t + i, x, y, 'scared' if danger else 'worried', 0, R=R, skin=SKINS[i], sweat=False)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'eaten', [(NAMES[i], round(EATEN_AT[i] - S.T_START, 1)) for i in range(3) if EATEN_AT[i]], 'strikes', len([s for s in STR if S.T_START <= s['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
