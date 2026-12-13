"""2026-12-13 v3 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT KETTLE (based on 2026-12-08 v1 treasure chest).
In a log-cabin kitchen at night (snowy window, oil lamp) a giant cast-iron kettle hangs from the rafter beam on a 6-link
chain. Gloop is a passive rigid ball (Ball) bouncing on the floorboards between a firewood stack and a stone chimney. Every landing shakes the floor (strain + a random swing kick), seeded gusts kick it, and the pendulum swing
itself strains the chain. Strain past a seeded threshold pops a link (piñata jerks lower). 0 links = it falls with real
gravity from wherever it has swung to (lid bursts open, gold coins spill); it only hurts Gloop if it actually touches him
(swept check over the round body + every cone). Timer ends first = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant kettle'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT KETTLE?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'CLONK!'; S.FAIL_SIZE = 160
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
FLAKES = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.uniform(2.5, 5)) for _ in range(26)]
def draw_bg(c, t, f=0):
    # log-cabin walls: horizontal round logs
    c.set_source_rgb(*rgb('#1c1612')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k, yy in enumerate(range(HEAD + 30, GROUND, 64)):
        c.set_source_rgb(*rgb('#3a2a1e' if k % 2 else '#42301f')); rrect(c, -20, yy, W + 40, 60, 28); c.fill()
        c.set_source_rgba(0, 0, 0, 0.3); c.rectangle(-20, yy + 56, W + 40, 6); c.fill()
    # window with the snowy night outside
    wx, wy, ww, wh = 300, 760, 300, 260
    c.set_source_rgb(*rgb('#2a1e16')); c.rectangle(wx - 18, wy - 18, ww + 36, wh + 36); c.fill()
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    c.set_source_rgb(*rgb('#18223e')); c.paint()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(wx + 220, wy + 70, 30, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1e2a24')); c.move_to(wx + 20, wy + wh); c.line_to(wx + 80, wy + 110); c.line_to(wx + 140, wy + wh); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#d8e0ec')); c.rectangle(wx, wy + wh - 40, ww, 40); c.fill()
    for (u, ph, sp) in FLAKES:
        k = (t / sp + ph) % 1; c.set_source_rgba(1, 1, 1, 0.8); c.arc(wx + u * ww, wy + k * wh, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#2a1e16')); c.rectangle(wx + ww / 2 - 8, wy, 16, wh); c.fill(); c.rectangle(wx, wy + wh / 2 - 8, ww, 16); c.fill()
    c.set_source_rgb(*rgb('#d8e0ec')); c.rectangle(wx - 18, wy - 26, ww + 36, 10); c.fill()   # snow on the sill outside
    # shelf with jars + a small oil lamp (the one quiet light)
    c.set_source_rgb(*rgb('#5a3e28')); c.rectangle(640, 1130, 200, 16); c.fill()
    for k, col in enumerate(('#6a8a9a', '#8a6a4a', '#7a9a6a')):
        c.set_source_rgb(*rgb(col)); rrect(c, 652 + k * 62, 1066, 46, 64, 8); c.fill()
        c.set_source_rgb(*rgb('#3a2a1e')); c.rectangle(656 + k * 62, 1060, 38, 10); c.fill()
    c.set_source_rgb(*rgb('#5a3e28')); c.rectangle(200, 1180, 160, 14); c.fill()
    c.set_source_rgb(*rgb('#3a3a40')); rrect(c, 250, 1140, 50, 40, 8); c.fill()
    c.set_source_rgba(0.98, 0.8, 0.45, 0.85); c.save(); c.translate(275, 1118); c.scale(14, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # rafter beam with the iron hook
    c.set_source_rgb(*rgb('#4a3426')); c.rectangle(-10, CEIL - 50, W + 20, 56); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(-10, CEIL + 4, W + 20, 8); c.fill()
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 40, CEIL - 6, 80, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # floorboards
    TER.fill(c, TER.h, '#6a4a32', '#2e221c', '#7a5a3e')
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k, yy in enumerate((GROUND + 60, GROUND + 130, GROUND + 210)):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for xx in range((k * 130) % 260, W, 260): c.move_to(xx, yy); c.line_to(xx, yy + 70); c.stroke()
    # left wall: stacked firewood (log ends)
    x1 = XMIN - R
    for k in range(9):
        for j in range(3):
            lx = 8 + j * 40 + (20 if k % 2 else 0); ly = GROUND - 40 - k * 74
            if lx > x1 - 10: continue
            c.set_source_rgb(*rgb('#8a6a44')); c.arc(lx, ly, 34, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#b08a5a')); c.arc(lx, ly, 26, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.4, 0.28, 0.16, 0.6); c.set_line_width(3); c.arc(lx, ly, 14, 0, 2 * math.pi); c.stroke()
    # right wall: stone chimney
    x0 = XMAX + R
    c.set_source_rgb(*rgb('#4a4650')); c.rectangle(x0 - 4, HEAD, W - x0 + 10, H - HEAD); c.fill()
    for k, yy in enumerate(range(HEAD + 20, GROUND, 70)):
        for xx in range(int(x0) + (30 if k % 2 else 0) - 30, W, 80):
            c.set_source_rgb(*rgb(('#5a5660', '#545060', '#625e6a')[(k + xx // 80) % 3])); rrect(c, max(x0, xx), yy, 72, 62, 12); c.fill()

KW = 170
def kettle(c, fallen, t):
    if not fallen:   # wire bail handle from ring to the kettle sides
        c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(9)
        c.move_to(-KW + 30, 170); c.curve_to(-KW + 10, 30, KW - 10, 30, KW - 30, 170); c.stroke()
        c.set_source_rgb(*rgb('#6a6e78')); c.set_line_width(10); c.arc(0, 50, 18, 0, 2 * math.pi); c.stroke()
    # spout (right side)
    c.set_source_rgb(*rgb('#3a3c44')); c.move_to(KW - 40, 210); c.curve_to(KW + 40, 200, KW + 70, 150, KW + 90, 110)
    c.line_to(KW + 118, 116); c.curve_to(KW + 90, 190, KW + 60, 260, KW - 30, 280); c.close_path(); c.fill()
    # round body
    c.set_source_rgb(*rgb('#3e4048')); c.save(); c.translate(0, 225); c.scale(KW, 108); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#4c4e58')); c.save(); c.translate(-40, 190); c.scale(KW * 0.6, 50); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.1); c.save(); c.translate(-80, 190); c.rotate(-0.3); c.scale(50, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2e3036')); rrect(c, -KW + 20, 300, 2 * KW - 40, 30, 12); c.fill()   # base ring
    if not fallen:   # lid + knob
        c.set_source_rgb(*rgb('#2e3036')); c.save(); c.translate(0, 128); c.scale(90, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#8a6a44')); c.arc(0, 104, 16, 0, 2 * math.pi); c.fill()
    else:
        c.set_source_rgb(*rgb('#1e1e24')); c.save(); c.translate(0, 128); c.scale(80, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#5a5c66')); c.set_line_width(5); c.move_to(-70, 220); c.line_to(-40, 260); c.line_to(-60, 300); c.stroke()   # dent

def draw_disco(c, t, f, fallen):   # the giant kettle on its chain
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
    if fallen:   # lid knocked off onto the floor + a puff of steam rising out
        lx = x + 300 if GX[min(f, len(GX) - 1)] < x else x - 300   # on the side away from Gloop
        c.set_source_rgb(*rgb('#2e3036')); c.save(); c.translate(lx, GROUND - 14); c.rotate(0.15); c.scale(90, 18); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#8a6a44')); c.arc(lx + 6, GROUND - 34, 14, 0, 2 * math.pi); c.fill()
        k0 = t - (T_LAND or t)
        for j in range(5):
            k = ((k0 * 0.6 + j / 5) % 1); c.set_source_rgba(0.9, 0.92, 0.96, 0.5 * (1 - k))
            c.arc(x + 30 * math.sin(j * 2 + k * 4), y + 110 - 260 * k, 22 + 26 * k, 0, 2 * math.pi); c.fill()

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
