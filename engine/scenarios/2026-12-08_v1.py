"""2026-12-08 v1 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT TREASURE CHEST (based on 2026-12-02 v2 piñata).
In a pirate ship's cargo hold at night (moonlit portholes, swinging lantern) a huge iron-banded treasure chest hangs from
the cargo-hoist beam on a 6-link chain. Gloop is a passive rigid ball (Ball) bouncing on the deck planks between a stack of barrels and a
wooden mast. Every landing shakes the floor (strain + a random swing kick), seeded gusts kick it, and the pendulum swing
itself strains the chain. Strain past a seeded threshold pops a link (piñata jerks lower). 0 links = it falls with real
gravity from wherever it has swung to (lid bursts open, gold coins spill); it only hurts Gloop if it actually touches him
(swept check over the round body + every cone). Timer ends first = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant treasure chest'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE TREASURE CHEST?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'CLONK!'; S.FAIL_SIZE = 160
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



STARS2 = [(random.Random(i * 7 + 1).uniform(0, W), random.Random(i).uniform(0, 1), 1.0 + (i % 3) * 0.5) for i in range(60)]
COINS = [(random.Random(i).uniform(-300, 300), random.Random(i + 50).uniform(-10, 0), random.Random(i + 9).uniform(0, 3)) for i in range(34)]
def draw_bg(c, t, f=0):
    # cargo-hold walls: dark curved hull planks
    c.set_source_rgb(*rgb('#1a1418')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k, yy in enumerate(range(HEAD + 40, GROUND, 74)):
        c.set_source_rgb(*rgb('#2a1e1c' if k % 2 else '#30221e')); c.rectangle(0, yy, W, 70); c.fill()
        c.set_source_rgba(0, 0, 0, 0.35); c.rectangle(0, yy + 70, W, 4); c.fill()
        c.set_source_rgba(0, 0, 0, 0.3)
        for xx in range((k * 170) % 340 - 340, W, 340): c.rectangle(xx, yy, 4, 70); c.fill()
    # ribs (curved frames)
    for xx in (120, 960):
        c.set_source_rgb(*rgb('#3a2a22')); c.rectangle(xx - 22, HEAD, 44, GROUND - HEAD); c.fill()
    # two round portholes with the moonlit sea + stars
    for (px, py) in ((300, 1080), (780, 1080)):
        c.set_source_rgb(*rgb('#5a5048')); c.arc(px, py, 78, 0, 2 * math.pi); c.fill()
        c.save(); c.arc(px, py, 62, 0, 2 * math.pi); c.clip()
        c.set_source_rgb(*rgb('#16203e')); c.paint()
        for (sx, u, r) in STARS2:
            c.set_source_rgba(1, 1, 0.95, 0.4); c.arc(px - 62 + (sx % 124), py - 62 + u * 70, r, 0, 2 * math.pi); c.fill()
        wy = py + 14 + 4 * math.sin(t * 1.6 + px)
        c.set_source_rgb(*rgb('#1e3050')); c.rectangle(px - 70, wy, 140, 80); c.fill()
        c.set_source_rgba(0.8, 0.85, 0.9, 0.35); c.rectangle(px - 20, wy + 6, 40, 4); c.fill()
        c.restore()
        c.set_source_rgb(*rgb('#2a2420')); c.set_line_width(5)
        for a in range(8): c.arc(px + 70 * math.cos(a * math.pi / 4), py + 70 * math.sin(a * math.pi / 4), 4, 0, 2 * math.pi); c.fill()
    # hanging oil lantern (the one quiet light), gently swinging
    sw = 0.12 * math.sin(t * 1.3)
    lx, ly = 540 + 330 * math.sin(sw), CEIL + 20 + 330 * math.cos(sw)
    c.set_source_rgb(*rgb('#3a3430')); c.set_line_width(3); c.move_to(860, CEIL); c.line_to(860 + 120 * math.sin(sw), CEIL + 120); c.stroke()
    lx, ly = 860 + 120 * math.sin(sw), CEIL + 120
    c.set_source_rgb(*rgb('#2a2622')); rrect(c, lx - 22, ly, 44, 14, 4); c.fill(); rrect(c, lx - 22, ly + 66, 44, 12, 4); c.fill()
    c.set_source_rgba(0.98, 0.8, 0.45, 0.85); rrect(c, lx - 16, ly + 14, 32, 52, 6); c.fill()
    # hoist beam the chest hangs from
    c.set_source_rgb(*rgb('#4a3426')); c.rectangle(-10, CEIL - 50, W + 20, 56); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(-10, CEIL + 4, W + 20, 8); c.fill()
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 40, CEIL - 6, 80, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # coiled rope + net on the back wall
    c.set_source_rgb(*rgb('#6a5a40')); c.set_line_width(7)
    for r in (40, 28, 16): c.arc(540, GROUND - 46, r, math.pi, 2 * math.pi); c.stroke()
    # deck planks
    TER.fill(c, TER.h, '#5a4232', '#2e221c', '#6a4e3a')
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for yy in (GROUND + 60, GROUND + 130, GROUND + 210): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    for k, yy in enumerate((GROUND + 60, GROUND + 130, GROUND + 210)):
        for xx in range((k * 130) % 260, W, 260): c.move_to(xx, yy); c.line_to(xx, yy + 70); c.stroke()
    # left wall: stack of barrels
    x0, x1 = 0, XMIN - R
    for k in range(6):
        y0 = GROUND - 110 - k * 110
        c.set_source_rgb(*rgb('#5e4030' if k % 2 else '#684834')); rrect(c, x0 - 14, y0, x1 - x0 + 18, 106, 26); c.fill()
        c.set_source_rgb(*rgb('#3a3a40'))
        c.rectangle(x0 - 14, y0 + 18, x1 - x0 + 18, 8); c.fill(); c.rectangle(x0 - 14, y0 + 80, x1 - x0 + 18, 8); c.fill()
    # right wall: the main mast + a ladder rung
    x0, x1 = XMAX + R, W
    c.set_source_rgb(*rgb('#5a3e2c')); c.rectangle(x0 - 4, HEAD, x1 - x0 + 10, GROUND - HEAD); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22)
    for xx in range(x0 + 20, W, 34): c.rectangle(xx, HEAD, 4, GROUND - HEAD); c.fill()
    c.set_source_rgb(*rgb('#3a3a40'))
    for yy in (900, 1250): c.rectangle(x0 - 4, yy, x1 - x0 + 10, 14); c.fill()

def draw_disco(c, t, f, fallen):   # the giant treasure chest on its chain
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
    if not fallen:
        c.set_source_rgb(*rgb('#6a6e78')); c.set_line_width(10); c.arc(0, 30, 20, 0, 2 * math.pi); c.stroke()   # hook ring
    if not fallen:   # two lifting straps from the ring to the lid corners
        c.set_source_rgb(*rgb('#3a3028')); c.set_line_width(9)
        for s in (-1, 1): c.move_to(0, 48); c.line_to(s * (CW - 30), CT + 40); c.stroke()
    LID = CT + 90
    if fallen:   # lid burst open, tilted back
        c.set_source_rgb(*rgb('#4a2a16')); rrect(c, -CW + 10, LID - 120, 2 * CW - 20, 110, 30); c.fill()   # lid flipped open (inside)
        c.set_source_rgb(*rgb('#2c2c34')); c.rectangle(-CW + 40, LID - 118, 22, 106); c.fill(); c.rectangle(CW - 62, LID - 118, 22, 106); c.fill()
        c.set_source_rgb(*rgb('#e0b030'))
        for k in range(7): c.arc(-CW + 40 + k * 46, LID + 4, 26, math.pi, 2 * math.pi); c.fill()
    else:   # closed arched lid
        c.set_source_rgb(*rgb('#6a3e22')); rrect(c, -CW, CT, 2 * CW, 100, 36); c.fill()
        c.set_source_rgba(1, 1, 1, 0.08); rrect(c, -CW + 20, CT + 12, 2 * CW - 40, 16, 8); c.fill()
    c.set_source_rgb(*rgb('#7a4a2a')); rrect(c, -CW, LID, 2 * CW, CB - LID, 14); c.fill()   # box
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3)
    for yy in (LID + 50, LID + 100, LID + 150): c.move_to(-CW + 6, yy); c.line_to(CW - 6, yy); c.stroke()
    c.set_source_rgb(*rgb('#2c2c34'))   # iron bands
    for bx in (-CW + 40, CW - 62):
        c.rectangle(bx, LID, 22, CB - LID); c.fill()
        if not fallen: c.rectangle(bx, CT + 6, 22, 94); c.fill()
    c.set_source_rgb(*rgb('#d8b040')); rrect(c, -26, LID - 20, 52, 60, 8); c.fill()   # gold lock
    c.set_source_rgb(*rgb('#2a1e14')); c.arc(0, LID + 8, 7, 0, 2 * math.pi); c.fill(); c.rectangle(-3, LID + 8, 6, 18); c.fill()
    for s in (-1, 1):
        c.set_source_rgb(*rgb('#d8b040')); c.arc(s * (CW - 16), CB - 16, 9, 0, 2 * math.pi); c.fill()
    if fallen:
        c.set_source_rgb(*rgb('#3a2418')); c.set_line_width(5); c.move_to(-90, LID + 10); c.line_to(-60, LID + 70); c.line_to(-80, LID + 120); c.stroke()
    c.restore()
    if fallen:
        for (dx, dy, sp) in COINS:
            c.set_source_rgb(*rgb('#e8c040')); c.save(); c.translate(x + dx, GROUND - 10 + dy); c.scale(1, 0.45 + 0.2 * math.sin(sp))
            c.arc(0, 0, 14, 0, 2 * math.pi); c.restore(); c.fill()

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
