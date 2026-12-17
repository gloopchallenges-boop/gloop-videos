"""2026-12-17 v1 — WHO FIRST: the GIANT PENGUIN (based on 2026-12-15 v2 seagull). Gloop (orange) + two rival blobs bounce as passive
rigid balls on a snowy ice shelf at night under an aurora, between a wall of ice blocks and a stack of snowy fish crates. A giant
emperor penguin standing on a tall ice pillar leaps down beak-first at seeded-random times at where a random remaining blob WAS a moment
ago; the beak snaps whoever it touches and carries them up. Gloop snapped = fail (dropped back frosty & dizzy). Timer ends = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant penguin'
SEED = int(os.environ.get('SEED', 15))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PENGUIN?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'SNAPPED!'; S.FAIL_SIZE = 160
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
if T_FAIL:   # penguin drops Gloop back frosty & dizzy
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
STARS = [(_sr.uniform(0, W), _sr.uniform(HEAD + 20, 820), _sr.uniform(1.5, 3.2), _sr.uniform(0, 6.3)) for _ in range(40)]
FLAKES = [(_sr.uniform(0, W), _sr.uniform(0, 1), _sr.uniform(4, 8), _sr.uniform(1.5, 3)) for _ in range(26)]
def draw_bg(c, t):   # polar night: dark teal sky, soft aurora band, far icebergs on a black sea, the ice pillar the penguin stands on
    c.set_source_rgb(*rgb('#0f1a26')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for (x, y, r, ph) in STARS:
        c.set_source_rgba(0.85, 0.92, 1, 0.3 + 0.25 * math.sin(t * 2 + ph)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for k in range(3):   # flat aurora ribbons
        c.set_source_rgba(0.35, 0.8, 0.6, 0.10 + 0.03 * k); c.move_to(0, 520 + k * 40)
        for x in range(0, W + 1, 40): c.line_to(x, 520 + k * 40 + 50 * math.sin(x / 210 + t * 0.4 + k))
        for x in range(W, -1, -40): c.line_to(x, 600 + k * 40 + 50 * math.sin(x / 210 + t * 0.4 + k) + 30)
        c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#0a1420')); c.rectangle(0, 1080, W, GROUND - 1080); c.fill()   # sea
    c.set_source_rgb(*rgb('#3a5068'))
    for (bx, bw, bh) in ((700, 220, 110), (930, 180, 70), (90, 140, 60)):   # far icebergs
        c.move_to(bx - bw / 2, 1090); c.line_to(bx - bw / 4, 1090 - bh); c.line_to(bx + bw / 6, 1090 - bh * 0.8); c.line_to(bx + bw / 2, 1090); c.close_path(); c.fill()
    c.set_source_rgba(0.7, 0.85, 1, 0.12)
    for i in range(6):
        for k in range(3): c.rectangle((k * 400 + i * 90 + t * 25) % (W + 100) - 50, 1110 + i * 30, 80, 3); c.fill()
    c.set_source_rgb(*rgb('#c8d6e4')); c.move_to(0, 1230)   # snowy shelf behind
    for x in range(0, W + 1, 60): c.line_to(x, 1230 + 14 * math.sin(x / 130))
    c.line_to(W, GROUND); c.line_to(0, GROUND); c.close_path(); c.set_source_rgb(*rgb('#5a6e84')); c.fill()
    px, py = MOUTH   # tall ice pillar under the penguin's perch
    c.set_source_rgb(*rgb('#6a88a4')); c.move_to(px - 95, GROUND); c.line_to(px - 70, py + 10); c.line_to(px + 70, py + 10); c.line_to(px + 95, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#86a4c0')); c.move_to(px - 70, py + 10); c.line_to(px - 20, py + 10); c.line_to(px - 40, GROUND); c.line_to(px - 95, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e4eef6')); c.rectangle(px - 80, py - 4, 160, 18); c.fill()
def snake_head(t):
    for s in STR:
        if s['t'] > S.T_RES + 0.05 and not (T_FAIL and s['t'] <= T_FAIL): continue
        if s.get('skip'): continue
        tip = tongue_tip(s, t)
        if tip: return tip[0], tip[1], (1.0 if tip[2] else 0.15)
    return MOUTH[0], MOUTH[1], 0.0


def draw_snake(c, t, hx, hy, mo, bulge):   # the giant emperor penguin, beak tip at (hx, hy); standing on the pillar, diving beak-first while leaping
    fly = mo > 0 or math.hypot(hx - MOUTH[0], hy - MOUTH[1]) > 4
    c.save(); c.translate(hx, hy)
    if fly:   # head-first dive: bird flipped upside down, beak tip at (0, 0)
        c.rotate(math.pi); c.scale(0.85, 0.85); by = 54
    else: by = -136   # standing: feet on the pillar top

    black, white, yel = rgb('#1c2230'), rgb('#eef2f6'), rgb('#f0b840')
    fl = math.sin(t * 16) * 0.5 if fly else 0
    for s_ in (-1, 1):   # flippers
        c.set_source_rgb(*black); c.save(); c.translate(s_ * 70, by - 10); c.rotate(s_ * (0.25 + (1.1 + fl if fly else 0)))
        c.move_to(0, 0); c.curve_to(s_ * 30, 40, s_ * 26, 130, s_ * 6, 160); c.curve_to(-s_ * 6, 110, -s_ * 10, 40, 0, 0); c.fill(); c.restore()
    c.set_source_rgb(*black); c.save(); c.translate(0, by); c.scale(84, 130); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*white); c.save(); c.translate(0, by + 20); c.scale(60, 104); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#f4d070')); c.save(); c.translate(0, by - 70); c.scale(46, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for s_ in (-1, 1):   # feet
        c.set_source_rgb(*rgb('#3a3020')); c.save(); c.translate(s_ * 34, by + 126); c.scale(30, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    hy_ = by - 150 + (0 if fly else 3 * math.sin(t * 1.6))   # head on top, beak pointing DOWN-front toward (0,0) when diving
    c.set_source_rgb(*black); c.arc(0, hy_, 62, 0, 2 * math.pi); c.fill()
    for s_ in (-1, 1):
        c.set_source_rgb(*yel); c.save(); c.translate(s_ * 50, hy_ + 14); c.scale(14, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(s_ * 24, hy_ - 10, 14, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.05, 0.05, 0.06); c.arc(s_ * 22, hy_ - 8, 8 if mo > 0 else 5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#8aa0b8')); c.set_line_width(7)   # grumpy brows
    c.move_to(-48, hy_ - 34); c.line_to(-10, hy_ - 22); c.stroke(); c.move_to(48, hy_ - 34); c.line_to(10, hy_ - 22); c.stroke()
    op = 14 if mo > 0 else 3   # long beak with orange stripe, opens when striking
    c.set_source_rgb(*rgb('#2a2a34')); c.move_to(-20, hy_ + 20); c.line_to(0, hy_ + 96); c.line_to(20, hy_ + 20); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#e8803a')); c.move_to(-16, hy_ + 30 + op); c.line_to(0, hy_ + 88 + op); c.line_to(16, hy_ + 30 + op); c.close_path(); c.fill()
    c.restore()

def draw_floor(c):
    c.move_to(0, H)
    for x in range(0, W + 1, 6): c.line_to(x, TER.h[x])
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*rgb('#8aa2ba')); c.fill()   # packed snow at night
    c.set_source_rgba(0.35, 0.45, 0.58, 0.5)
    for k in range(30):
        x = (k * 131) % W; y = GROUND + 40 + (k * 53) % 280; c.save(); c.translate(x, y); c.scale(18, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#d8e4ee')); c.set_line_width(7)
    for x in range(0, W + 1, 6): (c.move_to if x == 0 else c.line_to)(x, TER.h[x] + 3)
    c.stroke()
    x1 = XMIN - R   # left wall: stacked ice blocks
    for r_, yy in enumerate(range(GROUND - 90, 900, -90)):
        for k in range(-1, 3):
            bx = k * 70 - (35 if r_ % 2 else 0)
            if bx > x1: continue
            c.set_source_rgb(*rgb(('#5a7c9c', '#6688a8')[(k + r_) % 2])); c.rectangle(bx, yy, min(70, x1 - bx), 86); c.fill()
    c.set_source_rgb(*rgb('#e4eef6')); c.rectangle(-10, 890, x1 + 14, 20); c.fill()
    c.set_source_rgb(*rgb('#8aa2ba')); c.rectangle(-40, GROUND, x1 + 40, H - GROUND); c.fill()
    x0 = XMAX + R   # right wall: stack of snowy wooden fish crates
    c.set_source_rgb(*rgb('#3a3230')); c.rectangle(x0, 900, W - x0 + 20, H - 900); c.fill()
    for k, yy in enumerate(range(GROUND - 100, 900, -100)):
        c.set_source_rgb(*rgb(('#6a5038', '#5a4430')[k % 2])); c.rectangle(x0 + 4, yy + 4, W - x0, 92); c.fill()
        c.set_source_rgb(*rgb('#3a2a1e')); c.rectangle(x0 + 4, yy + 40, W - x0, 8); c.fill()
    c.set_source_rgb(*rgb('#e4eef6')); c.rectangle(x0 - 4, 886, W - x0 + 24, 22); c.fill()

def draw_snow(c, t):
    for (x, ph, r, sp) in FLAKES:
        y = HEAD + ((ph + t * sp * 0.06) % 1) * (H - HEAD); xx = (x + 30 * math.sin(t + ph * 6)) % W
        c.set_source_rgba(1, 1, 1, 0.55); c.arc(xx, y, r, 0, 2 * math.pi); c.fill()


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
