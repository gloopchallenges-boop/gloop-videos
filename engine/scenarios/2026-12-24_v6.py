"""2026-12-24 v6 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT CHRISTMAS BELL (Christmas Eve special; reskin of
2026-12-19 v3 present). In a snowy church belfry at night (stone walls, arched openings onto snowy rooftops + stars, garland)
a giant brass bell with a holly sprig and red bow hangs from the oak bell beam on a 6-link chain. Gloop (Santa-hat skin) is a
passive rigid ball (Ball) bouncing on the wooden belfry floor between a stack of snowy hymn-book crates and a stone pillar
with a coiled bell rope. Every landing shakes the floor (strain + a random swing kick), seeded jolts kick it, and the
pendulum swing strains the chain. Strain past a seeded threshold pops a link (bell jerks lower). 0 links = it falls with real
gravity from wherever it has swung to (holly + bow knocked off); it only hurts Gloop if it actually touches him (swept check).
Timer ends first = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('santa')

SAY = 'the giant Christmas bell'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT CHRISTMAS BELL?'; S.HOOK2_SIZE = 72; S.FAIL_WORD = 'DONG!'; S.FAIL_SIZE = 160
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
S.AMB = {'drone': 40, 'wind': 0.05}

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
FLAKES = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.uniform(2.5, 5)) for _ in range(30)]
STARS = [(_r.uniform(0, 1), _r.uniform(0, 1)) for _ in range(20)]
def arch_window(c, t, x, y, w, h):
    c.save(); c.new_path(); c.move_to(x, y + h); c.line_to(x, y + w / 2); c.arc(x + w / 2, y + w / 2, w / 2, math.pi, 0); c.line_to(x + w, y + h); c.close_path(); c.clip()
    c.set_source_rgb(*rgb('#141c34')); c.paint()
    c.set_source_rgba(1, 1, 0.9, 0.8)
    for (u, v) in STARS: c.arc(x + u * w, y + v * h * 0.5, 2.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#26304a'))   # snowy rooftops
    for (rx, rw, rh) in ((0.0, 0.35, 0.35), (0.3, 0.3, 0.5), (0.58, 0.45, 0.3)):
        X0 = x + rx * w; c.move_to(X0, y + h); c.line_to(X0, y + h * (1 - rh)); c.line_to(X0 + rw * w / 2, y + h * (1 - rh) - 40); c.line_to(X0 + rw * w, y + h * (1 - rh)); c.line_to(X0 + rw * w, y + h); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#dce4f0')); c.move_to(X0 - 4, y + h * (1 - rh) + 6); c.line_to(X0 + rw * w / 2, y + h * (1 - rh) - 42); c.line_to(X0 + rw * w + 4, y + h * (1 - rh) + 6); c.line_to(X0 + rw * w / 2, y + h * (1 - rh) - 26); c.close_path(); c.fill()
        c.set_source_rgba(1, 0.8, 0.4, 0.85); c.rectangle(X0 + rw * w * 0.4, y + h * (1 - rh) + 30, 14, 18); c.fill()
        c.set_source_rgb(*rgb('#26304a'))
    for (u, ph, sp) in FLAKES:
        k = (t / sp + ph) % 1; c.set_source_rgba(1, 1, 1, 0.8); c.arc(x + u * w, y + k * h, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#dce4f0')); c.rectangle(x - 14, y + h - 4, w + 28, 16); c.fill()   # snow on the sill
def holly(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sd in (-1, 1):
        c.save(); c.rotate(sd * 0.5); c.translate(sd * 34, 0); c.scale(36, 15); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*rgb('#2e7a40')); c.fill()
    for (dx, dy) in ((-10, -4), (10, -4), (0, 8)): c.set_source_rgb(*rgb('#d8282e')); c.arc(dx, dy, 10, 0, 2 * math.pi); c.fill()
    c.restore()
def draw_bg(c, t, f=0):   # snowy church belfry at night: stone walls, arched openings, oak bell beam, garland
    c.set_source_rgb(*rgb('#2a2630')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k, yy in enumerate(range(HEAD + 10, GROUND, 70)):   # stone blocks
        for xx in range(-80 + (70 if k % 2 else 0), W, 140):
            c.set_source_rgb(*rgb(('#34303a', '#3a3640', '#302c36')[(k + xx // 140) % 3])); rrect(c, xx + 3, yy + 3, 134, 64, 6); c.fill()
    for wx in (250, 600):
        c.set_source_rgb(*rgb('#1e1a22')); c.new_path(); c.move_to(wx - 20, 1100); c.line_to(wx - 20, 660); c.arc(wx + 100, 660, 120, math.pi, 0); c.line_to(wx + 220, 1100); c.close_path(); c.fill()
        arch_window(c, t, wx, 560, 200, 520)
        c.set_source_rgb(*rgb('#1e1a22')); c.rectangle(wx + 94, 560, 12, 520); c.fill()
    # garland with bulbs under the beam
    c.set_source_rgb(*rgb('#22543a')); c.set_line_width(14)
    for k in range(4): x0 = k * 280 - 20; c.move_to(x0, CEIL + 20); c.curve_to(x0 + 90, CEIL + 90, x0 + 190, CEIL + 90, x0 + 280, CEIL + 20); c.stroke()
    for k in range(16):
        x0 = k * 70 + 10; yy = CEIL + 20 + 52 * math.sin(math.pi * ((x0 + 20) % 280) / 280)
        on = math.sin(t * 2.5 + k * 1.3) > -0.3
        c.set_source_rgba(*rgb(('#ff5a5a', '#ffd84a', '#6ab0ff', '#7dff8a')[k % 4]), 1 if on else 0.35); c.arc(x0, yy + 8, 9, 0, 2 * math.pi); c.fill()
    # oak bell beam with the iron hanger
    c.set_source_rgb(*rgb('#4a3222')); c.rectangle(-10, CEIL - 56, W + 20, 62); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for xx in range(40, W, 160): c.move_to(xx, CEIL - 50); c.line_to(xx + 60, CEIL - 50); c.stroke()
    c.set_source_rgb(*rgb('#dce4f0')); c.rectangle(-10, CEIL - 64, W + 20, 12); c.fill()   # snow drift on the beam
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 40, CEIL - 6, 80, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # wooden belfry floor
    TER.fill(c, TER.h, '#6a4a32', '#3a2618', '#7e5a3e')
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3)
    for x in range(-200, W + 200, 100): c.move_to(x, GROUND + 10); c.line_to(x + (x - 540) * 0.5, H); c.stroke()
    for yy in (GROUND + 80, GROUND + 180): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.5)
    for k in range(20): c.arc(30 + (k * 151) % 1020, GROUND + 40 + (k * 67) % 240, 4 + k % 3, 0, 2 * math.pi); c.fill()   # blown-in snow
    x1 = XMIN - R   # left wall: stack of snowy wooden hymn-book crates
    for k, yy in enumerate(range(GROUND - 110, 820, -110)):
        xo = -10 - (20 if k % 2 else 0); ww = x1 + 10 + (20 if k % 2 else 0)
        c.set_source_rgb(*rgb(('#7a5636', '#6a4a2e')[k % 2])); c.rectangle(xo, yy, ww, 106); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.rectangle(xo + 6, yy + 6, ww - 12, 94); c.stroke()
        for j in range(4):   # book spines peeking out
            c.set_source_rgb(*rgb(('#8a2a2a', '#2a4a6a', '#3a5a3a', '#6a2a4a')[(j + k) % 4])); c.rectangle(xo + 16 + j * 24, yy + 18, 18, 70); c.fill()
            c.set_source_rgb(*rgb('#d8b860')); c.rectangle(xo + 16 + j * 24, yy + 30, 18, 4); c.fill()
        c.set_source_rgb(*rgb('#e8eef6')); rrect(c, xo, yy - 8, ww, 16, 8); c.fill()
    x0 = XMAX + R   # right wall: stone pillar with a coiled bell rope
    c.set_source_rgb(*rgb('#4a4650')); c.rectangle(x0, 600, W - x0 + 10, GROUND + 60 - 600); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for yy in range(640, GROUND, 80): c.move_to(x0, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgb(*rgb('#dce4f0')); c.rectangle(x0 - 6, 592, W - x0 + 16, 16); c.fill()
    c.set_source_rgb(*rgb('#b8945a')); c.set_line_width(12)
    for j in range(4): c.save(); c.translate(x0 + 60, 1080 + j * 14); c.scale(1, 0.45); c.arc(0, 0, 44 - j * 3, 0, 2 * math.pi); c.restore(); c.stroke()
    c.move_to(x0 + 60, 1060); c.line_to(x0 + 60, 620); c.stroke()
    holly(c, x0 + 60, 900, 0.8)

KW = 170
def kettle(c, fallen, t):   # giant brass Christmas bell (body spans y 104..330 relative to the chain end)
    if not fallen:
        c.set_source_rgb(*rgb('#6a6e78')); c.set_line_width(10); c.arc(0, 40, 16, 0, 2 * math.pi); c.stroke()
        c.set_source_rgb(*rgb('#2a2a30')); rrect(c, -26, 52, 52, 56, 10); c.fill()   # crown/yoke
    c.set_source_rgb(*rgb('#b8862e'))
    c.move_to(-80, 104); c.curve_to(-90, 104, -96, 140, -100, 200); c.curve_to(-106, 270, -140, 300, -KW, 318)
    c.line_to(KW, 318); c.curve_to(140, 300, 106, 270, 100, 200); c.curve_to(96, 140, 90, 104, 80, 104); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d8a84a')); c.move_to(-60, 118); c.curve_to(-70, 160, -74, 220, -84, 268); c.line_to(-60, 268); c.curve_to(-50, 220, -46, 160, -40, 118); c.close_path(); c.fill()   # highlight
    c.set_source_rgb(*rgb('#8a6420')); rrect(c, -KW - 6, 306, 2 * KW + 12, 24, 10); c.fill()   # lip
    c.set_source_rgb(*rgb('#9a7228')); c.rectangle(-104, 220, 208, 10); c.fill(); c.rectangle(-100, 150, 200, 8); c.fill()   # bands
    c.set_source_rgb(*rgb('#5a3e14')); c.arc(0, 336, 22, 0, 2 * math.pi); c.fill()   # clapper
    if not fallen:
        c.set_source_rgb(*rgb('#c8282e'))   # red bow at the waist
        for s_ in (-1, 1):
            c.save(); c.translate(s_ * 40, 188); c.rotate(s_ * 0.3); c.scale(42, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.move_to(s_ * 8, 196); c.line_to(s_ * 34, 262); c.line_to(s_ * 16, 262); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#9a1a20')); c.arc(0, 192, 14, 0, 2 * math.pi); c.fill()
        holly(c, 0, 108, 1.0)

def draw_disco(c, t, f, fallen):   # the giant bell on its chain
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
    if fallen:   # holly sprig + bow knocked off onto the floor on the side away from Gloop
        lx = x + 300 if GX[min(f, len(GX) - 1)] < x else x - 300
        lx = clamp(lx, XMIN - 20, XMAX + 20)
        c.save(); c.translate(lx, GROUND - 22); c.rotate(0.2)
        holly(c, 0, -10, 1.0)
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
    xmas.header_snow(c, t)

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
