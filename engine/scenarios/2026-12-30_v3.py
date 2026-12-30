"""2026-12-30 v3 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT BIRDCAGE (reskin of 2026-12-19 v3 present).
In an old attic at night (round moonlit window, rafters, rocking horse + dress-form silhouettes) an empty giant brass birdcage
hangs from the rafter beam on a 6-link chain. Gloop is a passive rigid ball (Ball) bouncing on the plank floor between a stack
of old suitcases and a tall wooden wardrobe. Every landing shakes the floor (strain + a random swing kick), seeded jolts kick it,
and the pendulum swing itself strains the chain. Strain past a seeded threshold pops a link (cage jerks lower). 0 links = it
falls with real gravity from wherever it has swung to (dome dented, door flaps open, ring + perch knocked off); it only hurts
Gloop if it actually touches him (swept check). Timer ends first = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant birdcage'
SEED = int(os.environ.get('SEED', 40))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT BIRDCAGE?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 160
S.T_START = HOOK_T; S.TL = float(os.environ.get('TL', 12.0)); S.T_END = S.T_START + S.TL
GROUND = 1600; R = 58; XMIN, XMAX = 175, 905
NLINK = 6; LINK = 40; CEIL = 430; CX = 540; PIV = (CX, CEIL)
STR = float(os.environ.get('STR', 1.5))
THR = [rng.uniform(9, 20) for _ in range(NLINK)]
JOLTS = []; tt = 0.4
while tt < 40: JOLTS.append((tt, rng.uniform(2, 6), rng.choice((-1, 1)) * rng.uniform(0.15, 0.4))); tt += rng.uniform(1.2, 2.8)

TER = Terrain(GROUND, seed=SEED, bumps=3, amp=6, soft=False)
ball = Ball(rng.uniform(220, 860), TER, R=R, seed=SEED, xmin=XMIN, xmax=XMAX)
CW, CT, CB = 170, 90, 330   # chest half-width, top and bottom (relative to the chain end)
def body_circles(x, ytop):
    return [(x + dx, ytop + dy, 60) for dx in (-110, -55, 0, 55, 110) for dy in (150, 270)]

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
        rest = GROUND - CB + 4
        for k in range(1, 9):   # swept check vs Gloop
            yy = lerp(py, fy, k / 8)
            for (cx, cy, r) in body_circles(fx, yy):
                if CONTACT is None and math.hypot(ball.x - cx, ball.y - cy) < r + R * 0.95:
                    CONTACT = (t, ball.x, ball.y)
                    if S.T_START <= t < S.T_END: T_FAIL = t; FX, FY = ball.x, ball.y
        if fy >= rest:
            fy = rest; T_LAND = t
            if T_FAIL is None and abs(ball.x - fx) < 400 and ball.height() < 25:
                kk = 1 - abs(ball.x - fx) / 400; ball.push(math.copysign(360 * kk, ball.x - fx), -380 * kk)
            if T_FAIL is None:   # the landed piñata is now a solid obstacle: he bounces off its side
                if ball.x >= fx: ball.xmin = max(XMIN, fx + CW + R)
                else: ball.xmax = min(XMAX, fx - CW - R)
                LANDWALL = (ball.xmin, ball.xmax)
        chx, chy = fx, fy
    elif T_LAND is not None: chx, chy = fx, fy
    if T_FAIL is not None: ball.frozen = True
    GX.append(ball.x); GYS.append(ball.y); CHX.append(chx); CHY.append(chy); CTH.append(th if T_DROP is None else 0.0)
    LK.append(links); STRN.append(strain)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
if T_FAIL:   # squashed, then squirts out to the side of the ball
    sg = 1 if FX >= fx else -1; SX = fx + sg * (CW + 25 + R + 8)
    if not (XMIN <= SX <= XMAX): sg = -sg; SX = fx + sg * (CW + 25 + R + 8)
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
S.AMB = {'drone': 40, 'wind': 0.02}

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




_r = random.Random(3)
MOTES = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.uniform(5, 9)) for _ in range(18)]
def trunk(c, x, y, w, h, col):
    c.set_source_rgb(*rgb(col)); rrect(c, x, y, w, h, 8); c.fill()
    c.set_source_rgba(0, 0, 0, 0.3); c.rectangle(x, y + 14, w, 6); c.fill()
    c.set_source_rgb(*rgb('#8a7448')); c.rectangle(x + 14, y, 10, h); c.fill(); c.rectangle(x + w - 24, y, 10, h); c.fill()
    c.set_source_rgb(*rgb('#c8a860')); c.rectangle(x + w / 2 - 10, y + 8, 20, 22); c.fill()
def draw_bg(c, t, f=0):   # old attic at night: sloped roof boards + rafters, round moonlit window, dust motes, rocking horse + dress form silhouettes
    c.set_source_rgb(*rgb('#1e1814')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(1, 1, 1, 0.03); c.set_line_width(3)
    for xx in range(-40, W, 54): c.move_to(xx, HEAD); c.line_to(xx, GROUND); c.stroke()   # plank wall
    # sloped roof boards at the top corners
    c.set_source_rgb(*rgb('#2a2018'))
    c.move_to(0, HEAD); c.line_to(300, HEAD); c.line_to(0, 760); c.close_path(); c.fill()
    c.move_to(W, HEAD); c.line_to(W - 300, HEAD); c.line_to(W, 760); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#3a2c20')); c.set_line_width(22)
    c.move_to(300, HEAD); c.line_to(0, 760); c.stroke(); c.move_to(W - 300, HEAD); c.line_to(W, 760); c.stroke()
    # round attic window with moon + cobweb
    wx, wy = 540, 760
    c.set_source_rgb(*rgb('#141c34')); c.arc(wx, wy, 120, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(wx, wy, 120, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*rgb('#d8d4bc')); c.arc(wx + 50, wy - 40, 30, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#242c40')); c.move_to(wx - 130, wy + 130); c.line_to(wx - 130, wy + 50); c.line_to(wx - 60, wy + 20); c.line_to(wx, wy + 60); c.line_to(wx + 70, wy + 30); c.line_to(wx + 130, wy + 70); c.line_to(wx + 130, wy + 130); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#4a3826')); c.set_line_width(16); c.arc(wx, wy, 122, 0, 2 * math.pi); c.stroke()
    c.set_line_width(8); c.move_to(wx, wy - 120); c.line_to(wx, wy + 120); c.stroke(); c.move_to(wx - 120, wy); c.line_to(wx + 120, wy); c.stroke()
    c.set_source_rgba(0.85, 0.85, 0.85, 0.22); c.set_line_width(2)   # cobweb in the corner
    for a in range(5): c.move_to(0, 760 - 260); c.line_to(150 * math.cos(a * 0.35), 500 + 150 * math.sin(a * 0.35)); c.stroke()
    for r_ in (50, 95, 140): c.arc(0, 500, r_, 0, 1.4); c.stroke()
    # moonbeam dust motes
    for (u, ph, sp) in MOTES:
        k = (t / sp + ph) % 1; c.set_source_rgba(0.9, 0.88, 0.75, 0.35 * math.sin(math.pi * k)); c.arc(380 + u * 320, 880 + k * 500, 3, 0, 2 * math.pi); c.fill()
    # silhouettes in the back: rocking horse + dress form
    c.set_source_rgb(*rgb('#2c241c'))
    c.save(); c.translate(330, 1360); c.rotate(0.04 * math.sin(t * 0.8))
    c.move_to(-110, 80); c.curve_to(-40, 110, 40, 110, 110, 80); c.set_line_width(14); c.stroke()
    c.rectangle(-70, 0, 140, 50); c.fill(); c.rectangle(-60, 40, 14, 50); c.fill(); c.rectangle(46, 40, 14, 50); c.fill()
    c.move_to(50, 10); c.line_to(90, -70); c.line_to(130, -60); c.line_to(110, -20); c.line_to(70, 20); c.close_path(); c.fill()
    c.restore()
    c.save(); c.translate(760, 1300)
    c.move_to(-50, 0); c.curve_to(-60, -80, -40, -140, 0, -150); c.curve_to(40, -140, 60, -80, 50, 0); c.curve_to(40, 60, -40, 60, -50, 0); c.fill()
    c.rectangle(-6, 40, 12, 140); c.fill(); c.rectangle(-50, 176, 100, 14); c.fill(); c.arc(0, -160, 14, 0, 2 * math.pi); c.fill()
    c.restore()
    # big wooden rafter beam with the hook
    c.set_source_rgb(*rgb('#4a3826')); c.rectangle(-10, CEIL - 54, W + 20, 60); c.fill()
    c.set_source_rgb(*rgb('#3a2c1e')); c.rectangle(-10, CEIL - 54, W + 20, 10); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for xx in range(40, W, 160): c.move_to(xx, CEIL - 40); c.curve_to(xx + 40, CEIL - 30, xx + 80, CEIL - 20, xx + 120, CEIL - 26); c.stroke()
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 30, CEIL - 6, 60, 26, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # an old hanging bulb (the one quiet light)
    c.set_source_rgb(*rgb('#1a1612')); c.set_line_width(4); c.move_to(860, CEIL); c.line_to(860, 620); c.stroke()
    c.set_source_rgba(0.98, 0.82, 0.5, 0.85); c.arc(860, 636, 15, 0, 2 * math.pi); c.fill()
    # plank floor
    TER.fill(c, TER.h, '#6a4c34', '#3a2a1e', '#7e5c40')
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for yy in range(GROUND + 50, H, 60): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    for k, yy in enumerate(range(GROUND + 50, H, 60)):
        for xx in range(60 + (k % 3) * 120, W, 360): c.move_to(xx, yy); c.line_to(xx, yy + 60); c.stroke()
    x1 = XMIN - R   # left wall: stack of old suitcases
    for k, yy in enumerate(range(GROUND - 100, 820, -100)):
        trunk(c, -20 - (16 if k % 2 else 0), yy, x1 + 20 + (16 if k % 2 else 0), 96, ('#6a3a2a', '#3a5a5a', '#5a4a6a', '#7a5a34')[k % 4])
    x0 = XMAX + R   # right wall: tall old wooden wardrobe
    c.set_source_rgb(*rgb('#4e3624')); c.rectangle(x0, 820, W - x0 + 20, GROUND - 820); c.fill()
    c.set_source_rgb(*rgb('#3a281a')); c.rectangle(x0, 820, W - x0 + 20, 30); c.fill(); c.rectangle(x0, 820, 14, GROUND - 820); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); rrect(c, x0 + 30, 880, W - x0 - 10, 620, 10); c.stroke()
    c.set_source_rgb(*rgb('#c8a860')); c.arc(x0 + 46, 1200, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#6a4c34')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

KW = 170
BRASS, BRASS_D, BRASS_L = rgb('#c8a24a'), rgb('#8a6a2a'), rgb('#e8cc7a')
def kettle(c, fallen, t):   # giant brass birdcage: domed top, vertical bars, a little swing perch, solid base
    tilt = 0.0
    c.set_line_width(9); c.set_source_rgb(*BRASS)
    if not fallen:
        c.set_line_width(10); c.arc(0, 34, 18, 0, 2 * math.pi); c.stroke()   # hanging ring
        c.set_source_rgb(*BRASS_D); c.rectangle(-8, 50, 16, 26); c.fill()   # finial
    # dome
    if not fallen:
        c.set_source_rgb(*BRASS); c.set_line_width(9)
        for k in range(-3, 4):
            c.move_to(0, 76); c.curve_to(k * 40, 76, k * 54, 110, k * 52, 146); c.stroke()
    else:
        c.set_source_rgb(*BRASS); c.set_line_width(9)   # dome dented flat
        for k in range(-3, 4): c.move_to(k * 30, 118); c.line_to(k * 52, 146); c.stroke()
    c.set_source_rgb(*BRASS_D); rrect(c, -KW + 10, 140, 2 * KW - 20, 14, 6); c.fill()   # top rim
    # bars
    c.set_source_rgb(*BRASS); c.set_line_width(7)
    for k in range(-7, 8): c.move_to(k * 21, 154); c.line_to(k * 21, 300); c.stroke()
    c.set_source_rgb(*BRASS_D); c.rectangle(-KW + 10, 222, 2 * KW - 20, 8); c.fill()   # middle band
    # little swing perch inside (empty cage)
    if not fallen:
        sw = 0.15 * math.sin(t * 2.2)
        c.save(); c.translate(0, 160); c.rotate(sw)
        c.set_source_rgb(*BRASS_L); c.set_line_width(4); c.move_to(-40, 0); c.line_to(-40, 60); c.stroke(); c.move_to(40, 0); c.line_to(40, 60); c.stroke()
        c.set_source_rgb(*rgb('#8a6a48')); c.rectangle(-48, 58, 96, 10); c.fill()
        c.restore()
    else:   # the cage door flapped open on the side
        c.set_source_rgb(*BRASS_L); c.set_line_width(5)
        c.move_to(KW - 10, 190); c.line_to(KW + 60, 170); c.line_to(KW + 60, 260); c.line_to(KW - 10, 280); c.stroke()
        for k in range(1, 3): c.move_to(KW - 10 + k * 23, 190 - k * 7); c.line_to(KW - 10 + k * 23, 280 - k * 7); c.stroke()
    # base tray
    c.set_source_rgb(*BRASS_D); rrect(c, -KW, 296, 2 * KW, 34, 8); c.fill()
    c.set_source_rgb(*BRASS); c.rectangle(-KW, 296, 2 * KW, 8); c.fill()

def draw_disco(c, t, f, fallen):   # the giant birdcage on its chain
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
    c.save(); c.translate(x, y); c.rotate(-th if not fallen else 0); kettle(c, fallen, t); c.restore()
    if fallen:   # hanging ring + swing perch knocked off onto the floor on the side away from Gloop
        lx = x + 300 if GX[min(f, len(GX) - 1)] < x else x - 300
        lx = clamp(lx, XMIN - 20, XMAX + 20)
        c.save(); c.translate(lx, GROUND - 22); c.rotate(0.2)
        c.set_source_rgb(*BRASS); c.set_line_width(8); c.arc(-40, -6, 18, 0, 2 * math.pi); c.stroke()
        c.set_source_rgb(*rgb('#8a6a48')); c.rectangle(0, -6, 90, 10); c.fill()
        c.set_source_rgb(*BRASS_L); c.set_line_width(4); c.move_to(6, -2); c.line_to(30, -50); c.stroke(); c.move_to(84, -2); c.line_to(60, -50); c.stroke()
        c.restore()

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
