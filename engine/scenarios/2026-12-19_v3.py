"""2026-12-19 v3 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT PRESENT (based on 2026-12-13 v3 kettle).
In a parcel depot at night (brick wall, snowy high window, hanging lamp) a giant wrapped present hangs from the steel girder's
hoist on a 6-link chain. Gloop is a passive rigid ball (Ball) bouncing on the concrete floor between a stack of cardboard parcels
and a pile of mail sacks. Every landing shakes the floor (strain + a random swing kick), seeded jolts kick it, and the pendulum
swing itself strains the chain. Strain past a seeded threshold pops a link (present jerks lower). 0 links = it falls with real
gravity from wherever it has swung to (lid + bow knocked off); it only hurts Gloop if it actually touches him (swept check).
Timer ends first = win."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the giant present'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT PRESENT?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'BONK!'; S.FAIL_SIZE = 160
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
def parcel(c, x, y, w, h, col, tape=True):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(x, y + h - 6, w, 6); c.fill()
    if tape: c.set_source_rgba(0.85, 0.75, 0.55, 0.8); c.rectangle(x + w / 2 - 8, y, 16, h); c.fill()
def draw_bg(c, t, f=0):   # parcel depot at night: brick wall, snowy high window, mail-slot shelves, steel girder with the hoist hook
    c.set_source_rgb(*rgb('#1a1416')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    for k, yy in enumerate(range(HEAD + 10, GROUND, 46)):   # brick wall
        for xx in range(-60 + (50 if k % 2 else 0), W, 100):
            c.set_source_rgb(*rgb(('#3a2426', '#42282a', '#36221f')[(k + xx // 100) % 3])); c.rectangle(xx, yy, 94, 40); c.fill()
    wx, wy, ww, wh = 360, 640, 360, 220   # high window with the snowy night outside
    c.set_source_rgb(*rgb('#22262e')); c.rectangle(wx - 18, wy - 18, ww + 36, wh + 36); c.fill()
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    c.set_source_rgb(*rgb('#18223e')); c.paint()
    c.set_source_rgb(*rgb('#d8d4c0')); c.arc(wx + 280, wy + 60, 28, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2a3040'))
    for (rx, rw, rh) in ((20, 90, 90), (120, 70, 120), (210, 110, 70)): c.rectangle(wx + rx, wy + wh - rh, rw, rh); c.fill()   # far rooftops
    c.set_source_rgb(*rgb('#d8e0ec')); c.rectangle(wx, wy + wh - 24, ww, 24); c.fill()
    for (u, ph, sp) in FLAKES:
        k = (t / sp + ph) % 1; c.set_source_rgba(1, 1, 1, 0.8); c.arc(wx + u * ww, wy + k * wh, 3, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*rgb('#22262e')); c.rectangle(wx + ww / 3 - 6, wy, 12, wh); c.fill(); c.rectangle(wx + 2 * ww / 3 - 6, wy, 12, wh); c.fill()
    # mail-slot shelf with little parcels + a hanging lamp (the one quiet light)
    c.set_source_rgb(*rgb('#4a3626')); c.rectangle(230, 1120, 620, 18); c.fill()
    for k, (col, w_, h_) in enumerate((('#8a6a48', 80, 60), ('#6a7a8a', 60, 80), ('#8a5a5a', 90, 50), ('#7a6a48', 70, 70), ('#5a7a6a', 80, 56), ('#8a6a48', 60, 64))):
        parcel(c, 250 + k * 98, 1120 - h_, w_, h_, col)
    c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(4); c.move_to(170, CEIL); c.line_to(170, 760); c.stroke()
    c.move_to(140, 790); c.line_to(200, 790); c.line_to(186, 760); c.line_to(154, 760); c.close_path(); c.fill()
    c.set_source_rgba(0.98, 0.82, 0.5, 0.85); c.arc(170, 796, 12, 0, 2 * math.pi); c.fill()
    # steel girder with the hoist hook
    c.set_source_rgb(*rgb('#3a3e48')); c.rectangle(-10, CEIL - 50, W + 20, 56); c.fill()
    c.set_source_rgb(*rgb('#2a2e36'))
    for xx in range(0, W, 90): c.move_to(xx, CEIL - 46); c.line_to(xx + 45, CEIL); c.line_to(xx + 90, CEIL - 46); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 40, CEIL - 6, 80, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # concrete floor
    TER.fill(c, TER.h, '#5a5a60', '#2a2a2e', '#6e6e74')
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(3)
    for xx in range(90, W, 220): c.move_to(xx, GROUND + 10); c.line_to(xx - 40, H); c.stroke()
    c.set_source_rgba(0.85, 0.7, 0.2, 0.5); c.rectangle(0, GROUND + 120, W, 10); c.fill()   # painted floor line
    x1 = XMIN - R   # left wall: stack of cardboard parcels
    for k, yy in enumerate(range(GROUND - 110, 820, -110)):
        parcel(c, -10 - (20 if k % 2 else 0), yy, x1 + 10 + (20 if k % 2 else 0), 106, ('#8a6a48', '#7a5c3e')[k % 2])
    x0 = XMAX + R   # right wall: pile of stuffed canvas mail sacks
    for k, yy in enumerate(range(GROUND - 60, 860, -96)):
        for j, xx in enumerate(range(int(x0) + 44, W + 60, 90)):
            cx = xx - (45 if k % 2 else 0)
            c.set_source_rgb(*rgb(('#8a7e66', '#7a6e58')[(j + k) % 2])); c.save(); c.translate(cx, yy); c.scale(58, 52); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rgb('#4a4232')); c.set_line_width(4); c.move_to(cx - 14, yy - 46); c.line_to(cx + 14, yy - 46); c.stroke()
    c.set_source_rgb(*rgb('#5a5a60')); c.rectangle(x0, GROUND, W - x0, H - GROUND); c.fill()

KW = 170
def kettle(c, fallen, t):   # giant wrapped present: green paper, red ribbon + bow
    if not fallen:   # rope sling from the ring to the box corners
        c.set_source_rgb(*rgb('#2a2a30')); c.set_line_width(7)
        c.move_to(0, 50); c.line_to(-KW + 10, 104); c.stroke(); c.move_to(0, 50); c.line_to(KW - 10, 104); c.stroke()
        c.set_source_rgb(*rgb('#6a6e78')); c.set_line_width(10); c.arc(0, 40, 16, 0, 2 * math.pi); c.stroke()
    green, gd, red, rd = rgb('#2e6a4e'), rgb('#24563e'), rgb('#c43a3a'), rgb('#9a2a2c')
    c.set_source_rgb(*green); c.rectangle(-KW + 8, 146, 2 * KW - 16, 184); c.fill()   # box body
    c.set_source_rgb(*gd); c.rectangle(-KW + 8, 300, 2 * KW - 16, 30); c.fill()
    c.set_source_rgba(1, 1, 1, 0.12)
    for (dx, dy) in ((-110, 190), (-40, 250), (60, 200), (120, 270), (-120, 280)): c.arc(dx, dy, 8, 0, 2 * math.pi); c.fill()   # paper dots
    c.set_source_rgb(*red); c.rectangle(-20, 146, 40, 184); c.fill()   # vertical ribbon
    if not fallen:
        c.set_source_rgb(*rgb('#357858')); c.rectangle(-KW, 104, 2 * KW, 50); c.fill()   # lid
        c.set_source_rgb(*gd); c.rectangle(-KW, 146, 2 * KW, 8); c.fill()
        c.set_source_rgb(*red); c.rectangle(-20, 104, 40, 50); c.fill()
        for s_ in (-1, 1):   # bow loops
            c.set_source_rgb(*red); c.save(); c.translate(s_ * 46, 82); c.rotate(s_ * 0.35); c.scale(52, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(*rd); c.save(); c.translate(s_ * 46, 82); c.rotate(s_ * 0.35); c.scale(22, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rd); c.arc(0, 90, 18, 0, 2 * math.pi); c.fill()
    else:
        c.set_source_rgb(*rgb('#14261e')); c.rectangle(-KW + 8, 146, 2 * KW - 16, 16); c.fill()   # open top
        c.set_source_rgb(*rgb('#d8b070')); c.set_line_width(6)   # crinkle paper sticking out
        for k in range(7): c.move_to(-130 + k * 42, 150); c.line_to(-115 + k * 42, 120); c.line_to(-100 + k * 42, 150); c.stroke()

def draw_disco(c, t, f, fallen):   # the giant present on its chain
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
    if fallen:   # lid + bow knocked off onto the floor on the side away from Gloop
        lx = x + 330 if GX[min(f, len(GX) - 1)] < x else x - 330
        lx = clamp(lx, XMIN - 20, XMAX + 20)
        c.save(); c.translate(lx, GROUND - 26); c.rotate(0.12)
        c.set_source_rgb(*rgb('#357858')); c.rectangle(-150, -22, 300, 44); c.fill()
        c.set_source_rgb(*rgb('#c43a3a')); c.rectangle(-18, -22, 36, 44); c.fill()
        for s_ in (-1, 1): c.save(); c.translate(s_ * 40, -40); c.rotate(s_ * 0.35); c.scale(44, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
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
