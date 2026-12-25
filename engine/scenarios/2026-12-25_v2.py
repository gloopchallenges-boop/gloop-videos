"""2026-12-25 v2 — WHO FIRST: the SNOWY OWL (Christmas special; reskin of 2026-12-24 v3 robin). Snowy Christmas tree farm at
night; a giant snowy owl perched on a giant snowman's stick arm swoops talons-first. Walls: stack of netted cut trees / Santa's sleigh.
Gloop wears the gift-wrap skin. Base notes follow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('gift')

SAY = 'the snowy owl'
SEED = int(os.environ.get('SEED', 4))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE SNOWY OWL?'; S.HOOK2_SIZE = 86; S.FAIL_WORD = 'SNATCHED!'; S.FAIL_SIZE = 160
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
stars = [(_sr.uniform(0, W), _sr.uniform(HEAD, 760), _sr.uniform(1.2, 2.2)) for _ in range(40)]
SNOWF = [(_sr.uniform(0, W), _sr.uniform(0, H), _sr.uniform(2, 4.5), _sr.uniform(40, 90)) for _ in range(60)]
LIGHTC = ('#ff5a5a', '#ffd84a', '#5ad0ff', '#7dff8a', '#ff8ad8')
def bulbs(c, t, pts, r=7):
    for k, (x, y) in enumerate(pts):
        on = 0.55 + 0.45 * (math.sin(t * 3 + k * 1.7) > -0.3)
        cr, cg, cb = rgb(LIGHTC[k % 5]); c.set_source_rgb(cr * on, cg * on, cb * on); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def tree_layer(c, cx, ytop, w, h, col):
    c.move_to(cx, ytop); c.line_to(cx + w / 2, ytop + h); c.line_to(cx - w / 2, ytop + h); c.close_path(); c.set_source_rgb(*rgb(col)); c.fill()
def draw_bg(c, t):   # snowy Christmas tree farm at night: far hills, rows of little snowy firs, a log cabin with lit windows; giant snowman on the left
    c.set_source_rgb(*rgb('#121a30')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(0.95, 0.95, 1, 0.45)
    for x, y, r in stars: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8e4d4')); c.arc(860, 540, 54, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3450')); c.move_to(0, 1080); c.curve_to(250, 1000, 520, 1060, 760, 1010); c.curve_to(900, 985, 1000, 1010, W, 1000); c.line_to(W, 1300); c.line_to(0, 1300); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3c4866')); c.move_to(0, 1180); c.curve_to(300, 1130, 600, 1170, W, 1120); c.line_to(W, 1300); c.line_to(0, 1300); c.close_path(); c.fill()
    # log cabin with lit windows + smoke
    x0, y0 = 620, 1080
    c.set_source_rgb(*rgb('#4a3424')); c.rectangle(x0, y0, 240, 130); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for yy in range(y0 + 16, y0 + 130, 22): c.move_to(x0, yy); c.line_to(x0 + 240, yy); c.stroke()
    c.set_source_rgb(*rgb('#e8eef6')); c.move_to(x0 - 24, y0 + 6); c.line_to(x0 + 120, y0 - 80); c.line_to(x0 + 264, y0 + 6); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e8c870')); c.rectangle(x0 + 30, y0 + 40, 44, 40); c.fill(); c.rectangle(x0 + 166, y0 + 40, 44, 40); c.fill()
    c.set_source_rgb(*rgb('#2a1a12')); c.rectangle(x0 + 100, y0 + 50, 40, 80); c.fill()
    c.set_source_rgb(*rgb('#3a3036')); c.rectangle(x0 + 180, y0 - 70, 24, 50); c.fill()
    for k in range(4):
        u = (t * 0.25 + k / 4) % 1; c.set_source_rgba(0.8, 0.82, 0.9, 0.25 * (1 - u)); c.arc(x0 + 192 + 30 * u + 8 * math.sin(t + k), y0 - 80 - 160 * u, 14 + 20 * u, 0, 2 * math.pi); c.fill()
    # rows of little snowy firs (tree farm)
    for row, (yb, sc, col) in enumerate(((1200, 0.7, '#1a3a2c'), (1290, 1.0, '#1e4432'))):
        for k in range(9):
            px = 30 + k * 125 + (60 if row else 0); h_ = 130 * sc
            if row == 0 and 600 < px < 880: continue
            c.set_source_rgb(*rgb(col)); c.move_to(px, yb - h_); c.line_to(px - 44 * sc, yb); c.line_to(px + 44 * sc, yb); c.close_path(); c.fill()
            c.set_source_rgb(*rgb('#e4ecf4')); c.move_to(px, yb - h_); c.line_to(px - 16 * sc, yb - h_ + 34 * sc); c.line_to(px + 16 * sc, yb - h_ + 34 * sc); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a5470')); c.rectangle(0, 1290, W, GROUND - 1290); c.fill()
    c.set_source_rgb(*rgb('#6a7490')); c.rectangle(0, 1290, W, 14); c.fill()
    # giant snowman on the left (stands behind the scene); its stick arm reaches out = the owl's perch
    cx = 190
    for (yy, rr) in ((1150, 200), (840, 150), (600, 110)):
        c.set_source_rgb(*rgb('#dfe6ee')); c.arc(cx, yy, rr, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#b8c4d4')); c.arc(cx + rr * 0.25, yy + rr * 0.2, rr * 0.85, 0.2, 1.9); c.arc_negative(cx, yy, rr, 1.9, 0.2); c.close_path(); c.fill()
    for k in range(3): c.set_source_rgb(*rgb('#2a2a30')); c.arc(cx + 10, 780 + k * 55, 12, 0, 2 * math.pi); c.fill()   # coal buttons
    c.set_source_rgb(*rgb('#b83a3a')); rrect(c, cx - 110, 690, 220, 40, 18); c.fill(); rrect(c, cx + 30, 700, 40, 120, 14); c.fill()   # scarf
    c.set_source_rgb(*rgb('#1e1c24')); c.rectangle(cx - 70, 400, 140, 110); c.fill(); rrect(c, cx - 110, 500, 220, 24, 10); c.fill()   # top hat
    c.set_source_rgb(*rgb('#2e7a48')); c.rectangle(cx - 70, 474, 140, 22); c.fill()
    c.set_source_rgb(*rgb('#c83a3a')); c.arc(cx + 40, 476, 10, 0, 2 * math.pi); c.fill(); c.arc(cx + 56, 470, 10, 0, 2 * math.pi); c.fill()   # holly berries
    c.set_source_rgb(*rgb('#2a2a30')); c.arc(cx - 30, 580, 12, 0, 2 * math.pi); c.fill(); c.arc(cx + 36, 580, 12, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ff7a1a')); c.move_to(cx, 604); c.line_to(cx + 90, 620); c.line_to(cx, 628); c.close_path(); c.fill()   # carrot nose
    c.set_source_rgb(*rgb('#2a2a30'))
    for k in range(5): c.arc(cx - 36 + k * 18, 652 + 6 * math.sin(k / 4 * math.pi), 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#4a3424')); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND)   # stick arm (the perch)
    c.move_to(300, 860); c.curve_to(380, 880, 470, 890, 590, 884); c.stroke()
    c.set_line_width(10); c.move_to(560, 885); c.line_to(600, 850); c.stroke(); c.move_to(520, 887); c.line_to(560, 918); c.stroke()
    c.set_source_rgb(*rgb('#eef2f8')); c.move_to(310, 852)
    for k in range(7): c.curve_to(318 + k * 40, 834, 336 + k * 40, 834, 350 + k * 40, 848)
    c.line_to(590, 874); c.line_to(310, 858); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#4a3424')); c.set_line_width(20); c.move_to(80, 860); c.line_to(-20, 780); c.stroke()   # other arm


def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0

def draw_snake(c, t, hx, hy, mo, bulge):   # the giant snowy owl, feet at (hx, hy); round & fluffed when perched, wings out while swooping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    sc = 0.85 if fly else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc, sc)
    by = -160; white, spot, shade = rgb('#f2f2ee'), rgb('#3a3a40'), rgb('#cfd4dc')
    if fly:
        fl = math.sin(t * 16) * 0.55
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 60, by - 20); c.rotate(s_ * (-0.3 - 0.6 * fl))
            c.set_source_rgb(*white); c.move_to(0, -34); c.curve_to(s_ * 130, -100, s_ * 240, -40, s_ * 260, 0)
            for k in range(5): c.line_to(s_ * (236 - k * 40), 26 + (k % 2) * 16)
            c.line_to(0, 34); c.close_path(); c.fill()
            c.set_source_rgb(*spot)
            for k in range(4): c.arc(s_ * (70 + k * 45), -6 + (k % 2) * 12, 6, 0, 2 * math.pi); c.fill()
            c.restore()
    c.set_source_rgb(*white); c.save(); c.translate(0, by); c.scale(118, 132); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # round body
    c.set_source_rgb(*shade); c.save(); c.translate(0, by); c.scale(118, 132); c.arc(0, 0, 1, 0.3, 1.6); c.restore(); c.line_to(0, by); c.close_path(); c.fill()
    c.set_source_rgb(*spot)
    for (sx, sy) in ((-60, 0), (-30, 30), (0, 10), (30, 40), (60, 10), (-50, 60), (10, 70), (50, 70), (-20, 90)): c.save(); c.translate(sx, by + sy); c.scale(9, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if not fly:
        c.set_source_rgb(*shade); c.save(); c.translate(-70, by + 20); c.rotate(0.2); c.scale(46, 90); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # folded wing
    c.set_source_rgb(*rgb('#f4f8fc')); c.save(); c.translate(-10, by - 124); c.scale(48, 14); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()   # snow on its head
    ey = by - 50 + 2 * math.sin(t * 1.3)
    for s_ in (-1, 1):
        ex = s_ * 40
        c.set_source_rgb(*rgb('#e8edf2')); c.arc(ex, ey, 34, 0, 2 * math.pi); c.fill()   # facial disc
        c.set_source_rgb(*rgb('#f2c22e')); c.arc(ex, ey, 18, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.06, 0.05, 0.05); c.arc(ex, ey + 1, 10 if mo > 0 else 8, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#3a3a40')); c.set_line_width(6); c.move_to(ex - 22, ey - 24 - (s_ * 5 if mo > 0 else 0)); c.line_to(ex + 22, ey - 24 + (s_ * 5 if mo > 0 else 0)); c.stroke()   # grumpy brow
    c.set_source_rgb(*rgb('#3a3036')); c.move_to(-12, ey + 12); c.line_to(12, ey + 12); c.line_to(0, ey + 40); c.close_path(); c.fill()   # hooked beak
    sp = 1.0 if mo >= 1 else (0.35 if mo > 0 else 0.5)
    for s_ in (-1, 1):   # feathery legs + dark talons down to (0, 0)
        c.set_source_rgb(*white); rrect(c, s_ * 28 - 14, by + 100, 28, -by - 100 - 6, 12); c.fill()
        c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(6)
        for k in (-1, 0, 1): c.move_to(s_ * 28, -10); c.line_to(s_ * 28 + k * 24 * sp, 6); c.stroke()
    c.restore()

def gift(c, x, y, w, h, col, rib):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgb(*rgb(rib)); c.rectangle(x + w / 2 - 8, y, 16, h); c.fill(); c.rectangle(x, y + h / 2 - 8, w, 16); c.fill()
    c.set_source_rgba(0, 0, 0, 0.15); c.rectangle(x + w - 12, y, 12, h); c.fill()
PEBBLES = [(_sr.uniform(20, W - 20), _sr.uniform(GROUND + 30, H - 20), _sr.uniform(6, 14)) for _ in range(20)]
def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#c8d2e2')); c.fill()   # packed snow
    c.set_source_rgba(0.6, 0.66, 0.8, 0.5)
    for (x, y, r) in PEBBLES: c.save(); c.translate(x, y); c.scale(r, r * 0.45); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # footprints
    c.set_source_rgb(*rgb('#eef2f8')); c.set_line_width(8)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: stack of cut, netted Christmas trees (log ends facing us) topped with snow
    for k, yy in enumerate(range(GROUND - 100, 1000, -100)):
        off = (k % 2) * 26 - 13
        c.set_source_rgb(*rgb('#1e4432')); c.rectangle(-30, yy, x1 + 30, 98); c.fill()
        c.set_source_rgb(*rgb('#2a5a40'))
        for q in range(4): c.move_to(-30 + q * 40 + off, yy + 98); c.line_to(-10 + q * 40 + off, yy + 4); c.line_to(10 + q * 40 + off, yy + 98); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#a88a62')); c.arc(x1 - 34 + off * 0.3, yy + 50, 26, 0, 2 * math.pi); c.fill()   # trunk end
        c.set_source_rgb(*rgb('#8a6e4a')); c.set_line_width(3); c.arc(x1 - 34 + off * 0.3, yy + 50, 13, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*rgb('#f4f8fc')); rrect(c, -40, 986, x1 + 50, 26, 12); c.fill()
    x0 = XMAX + R   # right wall: Santa's sleigh parked nose-up, tall curled back
    c.set_source_rgb(*rgb('#b0282e')); c.move_to(x0, GROUND - 120); c.line_to(x0, 1060); c.curve_to(x0 + 20, 980, x0 + 120, 960, W + 20, 1000); c.line_to(W + 20, GROUND - 120); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#8a1e24')); c.rectangle(x0, 1260, W - x0 + 20, 26); c.fill()
    c.set_source_rgb(*rgb('#d8b040')); c.set_line_width(10); c.move_to(x0 + 6, 1070); c.curve_to(x0 + 26, 1000, x0 + 110, 984, W + 20, 1016); c.stroke()   # gold trim
    c.arc(x0 + 70, 1160, 30, 0, 2 * math.pi); c.set_line_width(7); c.stroke()
    c.set_source_rgb(*rgb('#d8b040')); c.set_line_width(12)   # runner
    c.move_to(W + 20, GROUND - 10); c.line_to(x0 + 10, GROUND - 10); c.curve_to(x0 - 30, GROUND - 10, x0 - 30, GROUND - 70, x0 + 4, GROUND - 80); c.stroke()
    for xx in (x0 + 40, x0 + 130): c.move_to(xx, GROUND - 10); c.line_to(xx, GROUND - 120); c.stroke()
    c.set_source_rgb(*rgb('#f4f8fc')); c.move_to(x0 - 4, 1044); c.curve_to(x0 + 40, 968, x0 + 120, 950, W + 20, 990); c.line_to(W + 20, 1004); c.curve_to(x0 + 120, 972, x0 + 40, 990, x0 + 6, 1060); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a4458')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

def draw_snow(c, t):   # gently falling snow
    c.set_source_rgba(1, 1, 1, 0.7)
    for (x, y, r, v) in SNOWF:
        yy = (y + t * v) % (H - HEAD) + HEAD; xx = (x + 20 * math.sin(t * 0.8 + y)) % W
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
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'eaten', [(NAMES[i], round(EATEN_AT[i] - S.T_START, 1)) for i in range(3) if EATEN_AT[i]], 'strikes', len([s for s in STR if S.T_START <= s['t'] < S.T_RES]), 'dur', S.DUR); sys.exit()
    run(S, render)
