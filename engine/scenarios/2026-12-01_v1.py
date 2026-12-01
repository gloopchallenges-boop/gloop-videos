"""2026-12-01 v1 — WHO FIRST: the GIANT TOUCAN (based on 2026-11-29 v1 crab). Gloop (orange) + two rival blobs bounce as
passive rigid balls on the floor of a jungle clearing at night between a stack of mossy ruin stones and a huge tree trunk.
A giant toucan perched on a branch above stabs its huge beak down at seeded-random times at where a random remaining blob
WAS a moment ago; the beak snaps up whoever it touches. Gloop snapped = fail (tossed back out leafy & dizzy).
Timer ends unsnapped = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant toucan'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT TOUCAN?'; S.HOOK2_SIZE = 92; S.FAIL_WORD = 'SNAPPED!'; S.FAIL_SIZE = 160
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 640), _sr.uniform(1.2, 2.2)) for _ in range(26)]
BODY = (860, 860); ARM0 = (770, 930)
def draw_bg(c, t):   # jungle clearing at night: sky, moon, layered foliage silhouettes, hanging vines
    c.set_source_rgb(*rgb('#0f1a1e')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.9, 0.95, 1, 0.3)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#dcd8c0')); c.arc(230, 520, 40, 0, 2 * math.pi); c.fill()
    for (base, col, amp, step) in ((820, '#13262a', 70, 150), (980, '#16302a', 90, 120), (1140, '#1a3a2c', 60, 100)):
        c.set_source_rgb(*rgb(col)); c.move_to(0, H)
        for k in range(-1, W // step + 2):
            x = k * step; c.line_to(x, base); c.curve_to(x + step * 0.2, base - amp - (k % 3) * 20, x + step * 0.8, base - amp - ((k + 1) % 3) * 20, x + step, base)
        c.line_to(W, H); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#1c3426')); c.set_line_width(6)   # hanging vines (sway a little)
    for k, (x, ln) in enumerate(((330, 380), (420, 250), (520, 460), (600, 300), (980, 360))):
        sw = 10 * math.sin(t * 1.3 + k)
        c.move_to(x, HEAD); c.curve_to(x + sw, HEAD + ln * 0.4, x - sw, HEAD + ln * 0.7, x + sw * 0.5, HEAD + ln); c.stroke()
        c.set_source_rgb(*rgb('#24402e'))
        for j in range(3): c.save(); c.translate(x + sw * 0.3, HEAD + ln * (0.4 + j * 0.25)); c.rotate(0.6 * (1 if j % 2 else -1)); c.scale(16, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#1c3426'))
    # the big branch the toucan sits on (from the right tree)
    c.set_source_rgb(*rgb('#3a2e24')); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(W + 40, 900); c.curve_to(980, 930, 860, 950, 700, 930); c.stroke()
    c.set_line_width(16); c.move_to(760, 940); c.line_to(690, 880); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*rgb('#24402e'))
    for (lx, ly, a) in ((690, 875, -0.5), (720, 950, 0.4), (1010, 880, -0.3)):
        c.save(); c.translate(lx, ly); c.rotate(a); c.scale(34, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def heron_body(c, t):   # giant toucan perched on the branch (head is drawn with the beak)
    bob = 4 * math.sin(t * 1.8)
    c.save(); c.translate(0, bob)
    c.set_source_rgb(*rgb('#16161c'))
    c.move_to(BODY[0] + 40, BODY[1] - 40); c.curve_to(BODY[0] + 160, BODY[1] + 40, BODY[0] + 200, BODY[1] + 140, BODY[0] + 150, BODY[1] + 230); c.line_to(BODY[0] + 100, BODY[1] + 210); c.close_path(); c.fill()   # tail
    c.save(); c.translate(BODY[0], BODY[1]); c.rotate(0.35); c.scale(92, 120); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # body
    c.set_source_rgb(*rgb('#26262e')); c.save(); c.translate(BODY[0] + 30, BODY[1] + 10); c.rotate(0.45); c.scale(60, 96); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # wing
    c.set_source_rgb(*rgb('#8a3a34')); c.save(); c.translate(BODY[0] - 30, BODY[1] + 100); c.scale(34, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # red under-tail patch
    c.set_source_rgb(*rgb('#5a6a8a')); c.set_line_width(8)   # feet on the branch
    for dx in (-20, 20): c.move_to(BODY[0] + dx, BODY[1] + 100); c.line_to(BODY[0] + dx - 6, BODY[1] + 128); c.stroke()
    c.restore()

def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0] + 8 * math.sin(t * 2.1), MOUTH[1] + 6 * math.sin(t * 4.2), 0.0

BEAK = 200
def draw_snake(c, t, hx, hy, mo, bulge):   # toucan neck stretching from its body, head + huge beak with the tip at (hx, hy)
    nx0, ny0 = ARM0[0], ARM0[1] + 4 * math.sin(t * 1.8)
    d = math.hypot(hx - nx0, hy - ny0); ux, uy = (hx - nx0) / max(d, 1), (hy - ny0) / max(d, 1)
    hdx, hdy = hx - ux * BEAK, hy - uy * BEAK   # head centre
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*rgb('#16161c')); c.set_line_width(70 + 10 * bulge); c.move_to(nx0, ny0); c.line_to(hdx, hdy); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_source_rgb(*rgb('#16161c')); c.arc(hdx, hdy, 52, 0, 2 * math.pi); c.fill()
    ang = math.atan2(uy, ux); opn = 0.22 if mo >= 1 else (0.04 if mo > 0 else 0.1)
    c.save(); c.translate(hdx, hdy); c.rotate(ang)
    for s in (1, -1):   # lower then upper mandible
        c.save(); c.rotate(-s * opn * (0.6 if s > 0 else 1.0))
        c.move_to(10, -s * 2); c.curve_to(BEAK * 0.35, -s * (62 if s < 0 else 40), BEAK * 0.8, -s * 34, BEAK + 8, s * 4)
        c.curve_to(BEAK * 0.7, s * 4, BEAK * 0.3, s * 8, 10, s * 30); c.close_path()
        c.set_source_rgb(*rgb('#c8b448' if s < 0 else '#a8b040')); c.fill_preserve()
        c.save(); c.clip()
        c.set_source_rgb(*rgb('#6a9a48')); c.rectangle(BEAK * 0.62, -60, 60, 120); c.fill()   # green band
        c.set_source_rgb(*rgb('#b04034')); c.rectangle(BEAK * 0.86, -60, 60, 120); c.fill()   # red tip
        c.restore(); c.restore()
    c.restore()
    ex, ey = hdx - uy * 14 * (1 if ux > 0 else -1) - ux * 8, hdy - 18
    c.set_source_rgb(*rgb('#6aa0c8')); c.arc(ex, ey, 15, 0, 2 * math.pi); c.fill()   # blue eye ring
    c.set_source_rgb(0.04, 0.04, 0.06); c.arc(ex + ux * 3, ey + 2, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); c.arc(ex + ux * 3 - 2, ey - 1, 2.5, 0, 2 * math.pi); c.fill()

def draw_floor(c):
    c.set_source_rgb(*rgb('#2a3426')); c.rectangle(0, 1240, W, 400); c.fill()   # far floor (ferns)
    c.set_source_rgb(*rgb('#22382a'))
    for k in range(10):
        x = 50 + k * 110; c.save(); c.translate(x, 1260 + (k % 3) * 12)
        for a in (-0.9, -0.4, 0.1, 0.6):
            c.save(); c.rotate(a - math.pi / 2); c.scale(70, 14); c.arc(1, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.restore()
    c.set_source_rgba(0, 0, 0, 0.14)
    for k in range(12): c.save(); c.translate((k * 157) % W, 1330 + (k * 37) % 240); c.scale(30, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#4a3e2e')); c.fill()   # jungle dirt
    for k in range(22):   # fallen leaves
        c.set_source_rgba(0.35, 0.45, 0.26, 0.5); c.save(); c.translate((k * 173) % W, GROUND + 50 + (k * 61) % 260); c.rotate(k); c.scale(16, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#5a6a3a')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    (x0, x1) = (0, XMIN - R)   # stack of mossy ruin stones (left wall)
    for k, yy in enumerate(range(GROUND - 90, 880, -90)):
        off = 10 if k % 2 else -6
        c.set_source_rgb(*rgb('#4a4a44' if k % 2 else '#42423e')); rrect(c, x0 - 20 + off, yy, x1 - x0 + 20 - off, 86, 8); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3); c.move_to(x1 - 40 + off, yy + 10); c.line_to(x1 - 52 + off, yy + 40); c.stroke()
        c.set_source_rgb(*rgb('#3a5a34')); c.save(); c.translate(x1 - 40, yy + 4); c.scale(44, 10); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # moss
    c.set_source_rgb(*rgb('#42423e')); c.rectangle(x0, GROUND, x1 - x0, H - GROUND); c.fill()
    (x0, x1) = (XMAX + R, W)   # huge tree trunk (right wall) with buttress roots
    c.set_source_rgb(*rgb('#3a2e24')); c.rectangle(x0, HEAD, x1 - x0, H - HEAD); c.fill()
    c.move_to(x0, GROUND - 180); c.curve_to(x0 - 10, GROUND - 60, x0 - 30, GROUND, x0 - 40, GROUND + 30); c.line_to(x0, GROUND + 30); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(5)
    for k in range(4): xx = x0 + 22 + k * 26; c.move_to(xx, HEAD); c.curve_to(xx + 10, 900, xx - 10, 1300, xx + 4, H); c.stroke()
    c.set_source_rgb(*rgb('#2c4a2c'))
    for yy in (1000, 1240, 1460): c.save(); c.translate(x0 + 30, yy); c.scale(30, 70); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # moss patches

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
                c.set_source_rgba(0.45, 0.6, 0.32, 0.9)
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
