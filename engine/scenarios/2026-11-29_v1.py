"""2026-11-29 v1 — WHO FIRST: the GIANT CRAB (based on 2026-11-27 v2 mantis). Gloop (orange) + two rival blobs bounce as
passive rigid balls on the wet sand of a rocky beach at night between a stack of driftwood logs and a pile of rocks.
A giant crab behind the rock ledge shoots its pincer arm at seeded-random times at where a random remaining blob WAS a
moment ago; the pincer grabs whoever it touches. Gloop grabbed = fail (tossed back out sandy & dizzy).
Timer ends ungrabbed = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant crab'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT CRAB?'; S.HOOK2_SIZE = 92; S.FAIL_WORD = 'PINCHED!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = 12.5; S.T_END = S.T_START + S.TL
GROUND = 1600; R = 56; XMIN, XMAX = 160, 920
MOUTH = (640, 1110); TIP_R = 48; T_OUT, T_HOLD, T_BACK = 0.22, 0.08, 0.35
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
if T_FAIL:   # anteater spits Gloop out sticky & dizzy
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 760), _sr.uniform(1.2, 2.4)) for _ in range(40)]
BODY = (840, 1090); ARM0 = (720, 1010)
def draw_bg(c, t):   # rocky beach at night: sky, moon, dark sea with soft wave lines
    c.set_source_rgb(*rgb('#111a2c')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.9, 1, 0.35)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e2dcc2')); c.arc(220, 560, 44, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#16263a')); c.rectangle(0, 860, W, 400); c.fill()   # sea
    c.set_source_rgba(0.85, 0.85, 0.75, 0.18)   # moon reflection
    for k in range(6): c.rectangle(170 + 10 * math.sin(t * 2 + k), 880 + k * 30, 100 - k * 10, 6); c.fill()
    c.set_source_rgba(0.7, 0.8, 0.9, 0.12); c.set_line_width(4)
    for k in range(5):
        y = 900 + k * 60; off = (t * 30 + k * 90) % 180
        for x in range(-180, W, 180): c.move_to(x + off, y); c.curve_to(x + off + 40, y - 8, x + off + 80, y - 8, x + off + 120, y); c.stroke()
    c.set_source_rgb(*rgb('#1c2436'))   # far headland + lighthouse silhouette
    c.move_to(W, 860); c.line_to(860, 860); c.curve_to(900, 800, 980, 780, W, 790); c.close_path(); c.fill()
    c.rectangle(985, 700, 26, 90); c.fill(); c.set_source_rgb(*rgb('#c8c0a0')); c.rectangle(988, 706, 20, 14); c.fill()

def heron_body(c, t):   # giant crab sitting behind the rock ledge
    bob = 6 * math.sin(t * 1.8)
    c.save(); c.translate(0, bob)
    R1, R2, R3 = rgb('#a8443a'), rgb('#c45a48'), rgb('#7a2e2a')
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*R3); c.set_line_width(18)   # walking legs
    for k in range(3):
        x0 = 900 + k * 40; c.move_to(x0, 1060); c.line_to(x0 + 60 + k * 10, 990 - k * 6); c.line_to(x0 + 90 + k * 14, 1120); c.stroke()
    c.save(); c.translate(BODY[0], BODY[1] - 40); c.scale(170, 100); c.set_source_rgb(*R1); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.close_path(); c.restore(); c.fill()   # shell
    c.set_source_rgb(*R2); c.save(); c.translate(BODY[0] - 20, BODY[1] - 80); c.scale(110, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*R3)
    for k in range(4): c.arc(BODY[0] - 60 + k * 44, BODY[1] - 110 + (k % 2) * 14, 8, 0, 2 * math.pi); c.fill()   # shell bumps
    for s in (-1, 1):   # eye stalks
        ex = BODY[0] - 40 + s * 40; ey = BODY[1] - 190 + 6 * math.sin(t * 2.4 + s)
        c.set_source_rgb(*R1); c.set_line_width(14); c.move_to(BODY[0] - 40 + s * 30, BODY[1] - 120); c.line_to(ex, ey); c.stroke()
        c.set_source_rgb(*rgb('#e8e4d4')); c.arc(ex, ey, 20, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.05, 0.05, 0.08); c.arc(ex - 6, ey + 4, 9, 0, 2 * math.pi); c.fill()
    # the resting second claw on the right
    c.set_source_rgb(*R1); c.save(); c.translate(1010, 960); c.rotate(-0.4); c.scale(70, 46); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.restore()

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0] + 8 * math.sin(t * 2.1), MOUTH[1] + 6 * math.sin(t * 4.2), 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # crab's segmented arm with a big pincer at (hx, hy)
    nx0, ny0 = ARM0[0], ARM0[1] + 6 * math.sin(t * 1.8)
    d = math.hypot(hx - nx0, hy - ny0)
    mx, my = (nx0 + hx) / 2 + 20 * math.sin(t * 3), min(ny0, hy) - 70 - 0.15 * d   # elbow
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for wdt, col in ((44 + 8 * bulge, '#7a2e2a'), (30 + 6 * bulge, '#b04c3e')):
        c.set_source_rgb(*rgb(col)); c.set_line_width(wdt); c.move_to(nx0, ny0); c.line_to(mx, my); c.line_to(hx, hy); c.stroke()
    c.set_source_rgb(*rgb('#7a2e2a')); c.arc(mx, my, 26, 0, 2 * math.pi); c.fill()   # elbow joint
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    ang = math.atan2(hy - my, hx - mx)
    opn = 0.55 if mo >= 1 else (0.1 if mo > 0 else 0.22)
    c.save(); c.translate(hx, hy); c.rotate(ang)
    c.set_source_rgb(*rgb('#a8443a')); c.save(); c.translate(-20, 0); c.scale(52, 36); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # palm
    for s, ln in ((-1, 84), (1, 70)):   # fixed + moving finger
        c.save(); c.rotate(s * opn)
        c.set_source_rgb(*rgb('#c45a48')); c.move_to(10, s * 4); c.curve_to(40, s * 34, ln, s * 24, ln + 6, -s * 2); c.curve_to(ln - 20, s * 6, 40, s * 2, 10, -s * 14); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#e8e0cc'))
        for k in range(3): xx = 26 + k * 14; c.move_to(xx, -s * 2); c.line_to(xx + 4, -s * 9); c.line_to(xx + 8, -s * 2); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#3a1a18')); c.arc(ln + 2, -s * 1, 5, 0, 2 * math.pi); c.fill()   # dark tip
        c.restore()
    c.restore()

def draw_floor(c):
    # rock ledge the crab sits behind (with seaweed)
    c.set_source_rgb(*rgb('#2a3038')); c.move_to(0, 1210)
    for k in range(9): x = k * 135; c.curve_to(x + 30, 1150 - 15 * (k % 3), x + 100, 1150 - 15 * ((k + 1) % 3), x + 135, 1195)
    c.line_to(W, 1260); c.line_to(0, 1260); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#2e4a3a')); c.set_line_width(6)
    for k in range(12): x = 40 + k * 90; c.move_to(x, 1200); c.curve_to(x - 10, 1180, x + 12, 1170, x + 4, 1150 + (k % 3) * 8); c.stroke()
    c.set_source_rgb(*rgb('#4a4436')); c.rectangle(0, 1240, W, 400); c.fill()   # dry sand in perspective
    c.set_source_rgba(0, 0, 0, 0.14)
    for k in range(14): c.save(); c.translate((k * 157) % W, 1290 + (k * 37) % 280); c.scale(30, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#c8b8a0'))
    for k in range(5): c.arc(140 + k * 190, 1330 + (k * 71) % 200, 7, math.pi, 2 * math.pi); c.fill()   # little shells
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#5e5440')); c.fill()   # packed wet sand
    c.set_source_rgba(0, 0, 0, 0.16)
    for k in range(16): c.arc((k * 173) % W, GROUND + 60 + (k * 61) % 240, 5 + k % 3 * 3, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#72684e')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    (x0, x1) = (0, XMIN - R)   # stack of driftwood logs (left wall)
    for k, yy in enumerate(range(GROUND - 70, 900, -70)):
        c.set_source_rgb(*rgb('#6a5a48' if k % 2 else '#5a4c3e')); rrect(c, x0 - 20, yy, x1 - x0 + 26, 64, 30); c.fill()
        c.set_source_rgb(*rgb('#8a7a64')); c.arc(x1 - 22, yy + 32, 24, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#6a5a48')); c.set_line_width(3); c.arc(x1 - 22, yy + 32, 12, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*rgb('#5a4c3e')); c.rectangle(x0, GROUND, x1 - x0, H - GROUND); c.fill()
    (x0, x1) = (XMAX + R, W)   # pile of rocks (right wall)
    c.set_source_rgb(*rgb('#2c3038')); c.rectangle(x0, 1020, x1 - x0, H - 1020); c.fill()
    for k, (yy, rr) in enumerate(((1060, 70), (1180, 80), (1320, 75), (1460, 85), (1580, 80))):
        c.set_source_rgb(*rgb('#3c424c' if k % 2 else '#343a44')); c.arc(x0 + 60 + (k % 2) * 30, yy, rr, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.06); c.arc(x0 + 40 + (k % 2) * 30, yy - 25, rr * 0.4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2c3038')); c.rectangle(x0, 1020, 30, H - 1020); c.fill()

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
                c.set_source_rgba(0.85, 0.78, 0.6, 0.85)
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
