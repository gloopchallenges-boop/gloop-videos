"""2026-12-02 v2 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT PIÑATA (based on 2026-11-27 v3 punching bag).
In an adobe courtyard at night (papel picado + string lights) a huge 7-point star piñata hangs from the pergola beam on a
6-link chain. Gloop is a passive rigid ball (Ball) bouncing on the terracotta floor between a stack of fruit crates and an
adobe pillar. Every landing shakes the floor (strain + a random swing kick), seeded gusts kick it, and the pendulum swing
itself strains the chain. Strain past a seeded threshold pops a link (piñata jerks lower). 0 links = it falls with real
gravity from wherever it has swung to (cracks open, candy spills); it only hurts Gloop if it actually touches him
(swept check over the round body + every cone). Timer ends first = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant piñata'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PIÑATA?'; S.HOOK2_SIZE = 90; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 12.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 175, 905
NLINK = 6; LINK = 40; CEIL = 430; CX = 540; PIV = (CX, CEIL)
STR = float(os.environ.get('STR', 1.5))
THR = [rng.uniform(9, 20) for _ in range(NLINK)]
JOLTS = []; tt = 0.4
while tt < 40: JOLTS.append((tt, rng.uniform(2, 6), rng.choice((-1, 1)) * rng.uniform(0.15, 0.4))); tt += rng.uniform(1.2, 2.8)

TER = Terrain(GROUND, seed=SEED, bumps=3, amp=6, soft=False)
ball = Ball(rng.uniform(220, 860), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX)
BR_ = 95
def body_circles(x, ytop):
    out = [(x, ytop + 200, 100)]
    for a in (math.pi, 0.0, math.radians(140), math.radians(40), math.radians(90), math.radians(-140), math.radians(-40)):
        out += [(x + math.cos(a) * 128, ytop + 200 + math.sin(a) * 128, 32), (x + math.cos(a) * 166, ytop + 200 + math.sin(a) * 166, 14)]
    return out

N0 = int(40 * FPS)
th, om = rng.uniform(-0.08, 0.08), 0.0
links = NLINK; strain = 0.0; POPS = []; T_DROP = None; T_FAIL = None; T_LAND = None
fx = fy = 0.0; fvy = 0.0; nl = 0; ji = 0
GX, GYS, CHX, CHY, CTH, LK, STRN = [], [], [], [], [], [], []
CONTACT = None; LANDWALL = None
for f in range(N0):
    t = f / FPS; live = S.T_START <= t < S.T_END and T_FAIL is None
    nl0 = len(ball.landings)
    ball.step(t)
    for (tl, xl, imp) in ball.landings[nl0:]:
        k = min(1.0, imp / 1500)
        om += rng.choice((-1, 1)) * 0.25 * k
        if live and T_DROP is None: strain += 1.6 * k * STR
    while ji < len(JOLTS) and JOLTS[ji][0] <= t:
        om += JOLTS[ji][2]
        if live and T_DROP is None: strain += JOLTS[ji][1] * STR * 0.6
        ji += 1
    HL = NLINK * LINK + 30 + 16 * (NLINK - links)   # each popped link lets it slip lower
    Lp = HL + 70
    if T_DROP is None:
        om += (-3200 / max(200, Lp * 1.6) * math.sin(th)) / FPS; om *= (1 - 0.35 / FPS); th += om / FPS
        if live: strain += 10 * abs(om) * STR / FPS
        if links > 0 and strain >= THR[NLINK - links] and live:
            strain -= THR[NLINK - links]; links -= 1; POPS.append(t); om += rng.choice((-1, 1)) * 0.12
            if links == 0:
                T_DROP = t; fx = CX + math.sin(th) * HL; fy = CEIL + HL * math.cos(th); fvy = 0
    HL = NLINK * LINK + 30 + 16 * (NLINK - links)
    chx = CX + math.sin(th) * HL; chy = CEIL + HL * math.cos(th)
    if T_DROP is not None and T_LAND is None:
        py = fy; fvy += 3200 / FPS; fy += fvy / FPS
        rest = GROUND - 386 + 4
        for k in range(1, 9):   # swept check vs Gloop
            yy = lerp(py, fy, k / 8)
            for (cx, cy, r) in body_circles(fx, yy):
                if CONTACT is None and math.hypot(ball.x - cx, ball.y - cy) < r + R * 0.95:
                    CONTACT = (t, ball.x, ball.y)
                    if S.T_START <= t < S.T_END: T_FAIL = t; FX, FY = ball.x, ball.y
        if fy >= rest:
            fy = rest; T_LAND = t
            if T_FAIL is None and abs(ball.x - fx) < 380 and ball.height() < 25:
                kk = 1 - abs(ball.x - fx) / 380; ball.push(math.copysign(360 * kk, ball.x - fx), -380 * kk)
            if T_FAIL is None:   # the landed piñata is now a solid obstacle: he bounces off its side
                if ball.x >= fx: ball.xmin = max(XMIN, fx + 200)
                else: ball.xmax = min(XMAX, fx - 200)
                LANDWALL = (ball.xmin, ball.xmax)
        chx, chy = fx, fy
    elif T_LAND is not None: chx, chy = fx, fy
    if T_FAIL is not None: ball.frozen = True
    GX.append(ball.x); GYS.append(ball.y); CHX.append(chx); CHY.append(chy); CTH.append(th if T_DROP is None else 0.0)
    LK.append(links); STRN.append(strain)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
if T_FAIL:   # squashed, then squirts out to the side of the ball
    sg = 1 if FX >= fx else -1; SX = fx + sg * (195 + R + 8)
    if not (XMIN <= SX <= XMAX): sg = -sg; SX = fx + sg * (195 + R + 8)
    S.GRAB = (SX, GROUND - R - 40)
else: S.GRAB = (540, GROUND - R)
END = S.END = Ending(S)
if not T_FAIL: gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = []
for p in POPS:
    if p <= S.T_RES + 0.01: S.events += [[p, 'clink'], [p + 0.02, 'thump', 0.35]]
for (tj, a, kk) in JOLTS:
    if 0.3 < tj < S.T_RES: S.events.append([tj, 'creak'])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.4])
if T_DROP and T_DROP < S.T_RES + 0.5: S.events.append([T_DROP, 'whoosh'])
if T_LAND and T_LAND < S.T_RES + 0.6: S.events += [[T_LAND, 'crash'], [T_LAND + 0.02, 'pop']]
if T_FAIL: S.events += [[T_FAIL, 'crash'], [T_FAIL + 0.05, 'thump', 0.8], [T_FAIL + 0.6, 'pop']]
S.AMB = {'drone': 44, 'wind': 0.015}

def link_icon(c, x, y, ok, pop):
    c.save(); c.translate(x, y); c.rotate(0.5); c.scale(1 + pop, 1 + pop)
    c.set_line_width(12); c.set_source_rgb(0, 0, 0); rrect(c, -30, -16, 60, 32, 16); c.stroke()
    c.set_line_width(7); c.set_source_rgb(*(rgb('#d7dde8') if ok else rgb('#4a4458'))); rrect(c, -30, -16, 60, 32, 16); c.stroke()
    c.restore()
def draw_bar(c, t, f):
    n = LK[f]; last = [p for p in POPS if p <= t]
    pop = max(0, 1 - (t - last[-1]) / 0.3) if last else 0
    for i in range(NLINK):
        link_icon(c, 190 + i * 70, 232, i < n, 0.4 * pop if i == n else 0)
    col = rgb('#7dff8a') if n > 3 else (rgb('#ffd84a') if n > 1 else rgb('#ff4d4d'))
    text_at(c, f'CHAIN: {n}', 790, 232, 54, col, 1 + 0.2 * pop, lw=9)
S.draw_bar = draw_bar


PAPEL = ['#7a4a6a', '#3a6a7a', '#7a6a3a', '#4a7a5a', '#7a3a3a']
STARS2 = [(random.Random(i * 7 + 1).uniform(0, W), random.Random(i).uniform(CEIL + 40, 900), 1.2 + (i % 3) * 0.6) for i in range(40)]
CANDY = [(random.Random(i).uniform(-260, 260), random.Random(i + 50).uniform(-8, 0), ('#e86a9a', '#5ac0e0', '#f0d040', '#7ad07a', '#ffffff')[i % 5]) for i in range(26)]
def draw_bg(c, t, f=0):
    c.set_source_rgb(*rgb('#10142a')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()   # night sky over a courtyard
    for (sx, sy, r) in STARS2:
        c.set_source_rgba(1, 1, 0.95, 0.25 + 0.2 * math.sin(t * 1.7 + sx)); c.arc(sx, sy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(860, 640, 30, 0, 2 * math.pi); c.fill()
    # adobe back wall with an arched doorway + two small windows
    c.set_source_rgb(*rgb('#3a2a2a')); c.rectangle(0, 940, W, GROUND - 940); c.fill()
    c.set_source_rgb(*rgb('#4a3430')); c.rectangle(0, 930, W, 20); c.fill()
    c.set_source_rgb(*rgb('#1c1418')); c.move_to(450, GROUND); c.line_to(450, 1220); c.arc(540, 1220, 90, math.pi, 2 * math.pi); c.line_to(630, GROUND); c.close_path(); c.fill()
    for xx in (220, 800):
        c.set_source_rgb(*rgb('#1c1418')); rrect(c, xx - 50, 1080, 100, 120, 10); c.fill()
        c.set_source_rgba(0.95, 0.75, 0.4, 0.45); rrect(c, xx - 40, 1090, 80, 100, 8); c.fill()
    # potted cactus + clay pots along the wall
    c.set_source_rgb(*rgb('#8a4a30')); c.move_to(330, GROUND); c.line_to(318, GROUND - 70); c.line_to(392, GROUND - 70); c.line_to(380, GROUND); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a6a4a')); rrect(c, 340, GROUND - 200, 30, 136, 15); c.fill(); rrect(c, 312, GROUND - 160, 20, 60, 10); c.fill(); rrect(c, 378, GROUND - 180, 20, 70, 10); c.fill()
    # pergola beam the piñata hangs from
    c.set_source_rgb(*rgb('#4a3426')); c.rectangle(-10, CEIL - 50, W + 20, 56); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(-10, CEIL + 4, W + 20, 8); c.fill()
    for x in range(30, W, 200): c.rectangle(x, CEIL - 40, 120, 4); c.fill()
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 40, CEIL - 6, 80, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # papel picado banners (muted) + string of warm bulbs
    for row, (y0, sag) in enumerate(((560, 60), (760, 70))):
        c.set_source_rgb(*rgb('#5a5050')); c.set_line_width(3); c.move_to(0, y0); c.curve_to(W * 0.3, y0 + sag, W * 0.7, y0 + sag, W, y0); c.stroke()
        for i in range(10):
            u = (i + 0.5) / 10; x = u * W; y = y0 + sag * 4 * u * (1 - u) * 0.75 + 4
            sw = 3 * math.sin(t * 2 + i + row)
            c.set_source_rgb(*rgb(PAPEL[(i + row) % 5])); c.move_to(x - 40, y); c.line_to(x + 40, y); c.line_to(x + 40 + sw, y + 70); c.line_to(x + 20 + sw, y + 60); c.line_to(x + sw, y + 72); c.line_to(x - 20 + sw, y + 60); c.line_to(x - 40 + sw, y + 70); c.close_path(); c.fill()
            if row == 1 and i % 2 == 0:
                c.set_source_rgba(0.95, 0.8, 0.45, 0.85); c.arc(x + 50, y + 4, 6, 0, 2 * math.pi); c.fill()
    # terracotta tile floor
    TER.fill(c, TER.h, '#6a4234', '#3a2620', '#7e5040')
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
    for x in range(0, W, 100): c.move_to(x, GROUND + 10); c.line_to(x - 40 + (x - 540) * 0.2, H); c.stroke()
    for yy in (GROUND + 90, GROUND + 200): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    # left wall: stack of wooden fruit crates
    x0, x1 = 0, XMIN - R
    for k in range(7):
        y0 = GROUND - 96 - k * 96
        c.set_source_rgb(*rgb('#5a4030' if k % 2 else '#664a36')); c.rectangle(x0 - 10, y0, x1 - x0 + 14, 92); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(x0 - 10, y0 + 40, x1 - x0 + 14, 6); c.fill()
    c.set_source_rgb(*rgb('#c8702a'))
    for k in range(3): c.arc(30 + k * 34, GROUND - 7 * 96 - 14, 16, 0, 2 * math.pi); c.fill()   # oranges on top
    # right wall: adobe pillar with a clay pot
    x0, x1 = XMAX + R, W
    c.set_source_rgb(*rgb('#5a3c34')); c.rectangle(x0 - 4, 920, x1 - x0 + 10, GROUND - 920); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2)
    for yy in range(980, GROUND, 110): c.rectangle(x0 - 4, yy, x1 - x0 + 10, 5); c.fill()
    c.set_source_rgb(*rgb('#8a4a30')); c.arc((x0 + x1) / 2, 880, 50, 0, 2 * math.pi); c.fill(); c.rectangle((x0 + x1) / 2 - 30, 820, 60, 20); c.fill()

SPIKES = [(math.pi, '#c8507a'), (0.0, '#3a9ac0'), (math.radians(140), '#d0b030'), (math.radians(40), '#4aa060'), (math.radians(90), '#d06a30'), (math.radians(-140), '#8a5ac0'), (math.radians(-40), '#c84a4a')]
def draw_disco(c, t, f, fallen):   # the giant star piñata on its chain
    x, y = CHX[f], CHY[f]; th = CTH[f]; n = LK[f]
    if not fallen:
        c.set_source_rgb(*rgb('#9aa3b5'))
        HL = NLINK * LINK + 30 + 16 * (NLINK - n); sp = HL / max(1, n)
        c.set_line_width(3)
        if n > 0: c.move_to(CX, CEIL); c.line_to(x, y); c.stroke()
        c.set_line_width(8)
        for i in range(n):
            a0 = i * sp; cx = CX + math.sin(th) * (a0 + sp / 2); cy = CEIL + math.cos(th) * (a0 + sp / 2)
            c.save(); c.translate(cx, cy); c.rotate(-th)
            if i % 2: c.scale(0.45, 1)
            rrect(c, -14, -LINK / 2 - 3, 28, LINK + 6, 14); c.restore(); c.stroke()
        last = [p for p in POPS if p <= t]
        if last and t - last[-1] < 0.5:
            k = (t - last[-1]) / 0.5; c.set_source_rgba(0.6, 0.64, 0.7, 1 - k)
            c.arc(x + 30 * k, y + 600 * k * k, 10, 0, 2 * math.pi); c.stroke()
    c.save(); c.translate(x, y); c.rotate(-th if not fallen else 0)
    c.set_source_rgb(*rgb('#6a6e78')); c.set_line_width(10); c.arc(0, 30, 20, 0, 2 * math.pi); c.stroke()   # hook ring
    BY = 200
    for (a, col) in SPIKES:   # paper cones with tassels
        dx, dy = math.cos(a), math.sin(a); px, py = -dy, dx
        bx, by = dx * 96, BY + dy * 96; tx, ty = dx * 186, BY + dy * 186
        c.set_source_rgb(*rgb(col)); c.move_to(bx + px * 40, by + py * 40); c.line_to(tx, ty); c.line_to(bx - px * 40, by - py * 40); c.close_path(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(4); c.move_to(lerp(bx, tx, 0.4) + px * 24, lerp(by, ty, 0.4) + py * 24); c.line_to(lerp(bx, tx, 0.4) - px * 24, lerp(by, ty, 0.4) - py * 24); c.stroke()
        sw = 0.25 * math.sin(t * 5 + a)
        c.set_source_rgb(*rgb(PAPEL[int(a * 3) % 5])); c.set_line_width(5)
        for k in (-1, 0, 1): c.move_to(tx, ty); c.line_to(tx + 8 * k + 26 * math.sin(sw), ty + 34); c.stroke()
    c.set_source_rgb(*rgb('#e8c84a')); c.arc(0, BY, 100, 0, 2 * math.pi); c.fill()   # round body
    c.set_source_rgb(*rgb('#d06a8a')); c.rectangle(-100, BY - 20, 200, 18); c.fill()
    c.set_source_rgb(*rgb('#4a9ac0')); c.rectangle(-96, BY + 12, 192, 14); c.fill()
    c.save(); c.arc(0, BY, 100, 0, 2 * math.pi); c.clip()
    c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(3)
    for yy in range(BY - 90, BY + 100, 22): c.move_to(-100, yy); c.line_to(100, yy); c.stroke()   # fringe lines
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.18); c.save(); c.translate(-40, BY - 46); c.scale(22, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if fallen:   # cracked open: a split + candy spilled around it
        c.set_source_rgb(*rgb('#3a2418')); c.set_line_width(6); c.move_to(-60, BY - 50); c.line_to(-10, BY); c.line_to(-40, BY + 40); c.line_to(10, BY + 90); c.stroke()
    c.restore()
    if fallen:
        for (dx, dy, col) in CANDY:
            c.set_source_rgb(*rgb(col)); c.save(); c.translate(x + dx, GROUND - 10 + dy); c.rotate(dx * 0.1); rrect(c, -12, -7, 24, 14, 6); c.restore(); c.fill()


PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); shake = (0, 0)
    if T_LAND and T_LAND <= t < T_LAND + 0.3 and T_LAND < S.T_RES + 0.6: shake = (rng.uniform(-8, 8), rng.uniform(-8, 8))
    if T_LAND and f == int(round(T_LAND * FPS)):
        PS.spawn(CHX[fi], GROUND - 20, 30, (0.5, 0.4, 0.3), 650, 0.55, grav=1500, r=8)
    c.save(); c.translate(*shake)
    draw_bg(c, t, fi)
    landed = T_LAND is not None and t >= T_LAND
    squashed = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB:
        gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    elif squashed:
        gx, gy = FX, FY
    else:
        gx, gy = GX[fi], GYS[fi]
        h = max(0, TER.y(gx) - R - gy); kk = 1 / (1 + h / 220)
        c.set_source_rgba(0, 0, 0, 0.25 * kk); c.save(); c.translate(gx, TER.y(gx) + 3); c.scale(R * (0.5 + 0.4 * kk), 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    nlinks = LK[fi]
    danger = nlinks <= 2 or (T_DROP is not None and t >= T_DROP and not landed)
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if danger or squashed else 'worried')
    pulled = squashed and t >= END.T_GRAB
    drawn = False
    if squashed and not pulled:   # flattened under it, then squirts out to the side, dizzy
        draw_disco(c, t, fi, landed); drawn = True
        k = clamp((t - T_FAIL) / 0.25, 0, 1); gx2 = lerp(FX, SX, ease(k)); gy2 = GROUND - R * (1 - 0.35 * min(1, k * 2))
        draw_blob(c, t, gx2, gy2, 'scared', 0.35 * min(1, k * 2), R=R, dizzy=t > T_FAIL + 0.4)
    elif not (landed and gy > CHY[fi] + 30 and abs(gx - CHX[fi]) < 150 and False):
        draw_blob(c, t, gx, gy, mood, 0, R=R, dizzy=pulled)
    if not drawn: draw_disco(c, t, fi, landed)
    if CONTACT and abs(t - CONTACT[0]) < 0.5 / FPS: PS.spawn(CONTACT[1], CONTACT[2] - R, 14, (0.8, 0.8, 0.85), 380, 0.5, grav=600, r=7)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        best = 1e9
        for f in range(min(N0, int(END.T_GRAB * FPS))):
            if T_DROP and f / FPS >= T_DROP: break
            for (cx, cy, r) in body_circles(CHX[f], CHY[f]): best = min(best, math.hypot(GX[f] - cx, GYS[f] - cy) - r - R)
        print('hangclear', round(best), 'landwall', LANDWALL, end=' ')
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'links', LK[int(S.T_RES * FPS) - 1], 'pops', [round(p - S.T_START, 1) for p in POPS],
              'drop', T_DROP and round(T_DROP - S.T_START, 1), 'dur', S.DUR); sys.exit()
    run(S, render)
