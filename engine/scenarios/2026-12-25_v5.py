"""2026-12-25 v5 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the CHRISTMAS CHANDELIER (Christmas special; reskin of 2026-12-24 v6
bell). Grand dining hall on Christmas night (panelling, arched snowy windows with velvet curtains, garland swags); a giant brass
candle chandelier with a garland ring + baubles hangs on a 6-link chain. Walls: oak dresser with plates + pudding / stone
chimney breast with stockings. Skin snowman. Base notes follow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('snowman')

SAY = 'the Christmas chandelier'
SEED = int(os.environ.get('SEED', 12))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE CHRISTMAS CHANDELIER?'; S.HOOK2_SIZE = 70; S.FAIL_WORD = 'CRASH!'; S.FAIL_SIZE = 160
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
def draw_bg(c, t, f=0):   # grand dining hall on Christmas night: wood panelling, tall arched snowy windows, garland swags, a long ceiling beam
    c.set_source_rgb(*rgb('#2a1e1e')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#3a2620')); c.rectangle(0, 1150, W, GROUND - 1150); c.fill()   # panelled dado
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)
    for xx in range(20, W, 150): c.rectangle(xx, 1190, 120, GROUND - 1230); c.stroke()
    c.set_source_rgb(*rgb('#4a3226')); c.rectangle(0, 1140, W, 18); c.fill()
    c.set_source_rgb(*rgb('#3a2a28')); c.set_line_width(2)
    for xx in range(0, W, 90): c.move_to(xx, CEIL + 20); c.line_to(xx, 1140); c.stroke()   # wallpaper stripes
    for wx in (230, 630):
        c.set_source_rgb(*rgb('#1e1618')); c.new_path(); c.move_to(wx - 20, 1110); c.line_to(wx - 20, 680); c.arc(wx + 100, 680, 120, math.pi, 0); c.line_to(wx + 220, 1110); c.close_path(); c.fill()
        arch_window(c, t, wx, 580, 200, 520)
        c.set_source_rgb(*rgb('#1e1618')); c.rectangle(wx + 94, 580, 12, 520); c.fill(); c.rectangle(wx, 840, 200, 10); c.fill()
        c.set_source_rgb(*rgb('#6a1e24'))   # velvet curtains tied back
        c.move_to(wx - 40, 560); c.curve_to(wx - 10, 800, wx - 50, 950, wx - 20, 1120); c.line_to(wx - 60, 1120); c.line_to(wx - 60, 560); c.close_path(); c.fill()
        c.move_to(wx + 240, 560); c.curve_to(wx + 210, 800, wx + 250, 950, wx + 220, 1120); c.line_to(wx + 260, 1120); c.line_to(wx + 260, 560); c.close_path(); c.fill()
    # garland swags with bulbs under the beam
    c.set_source_rgb(*rgb('#22543a')); c.set_line_width(14)
    for k in range(4): x0 = k * 280 - 20; c.move_to(x0, CEIL + 20); c.curve_to(x0 + 90, CEIL + 90, x0 + 190, CEIL + 90, x0 + 280, CEIL + 20); c.stroke()
    for k in range(16):
        x0 = k * 70 + 10; yy = CEIL + 20 + 52 * math.sin(math.pi * ((x0 + 20) % 280) / 280)
        on = math.sin(t * 2.5 + k * 1.3) > -0.3
        c.set_source_rgba(*rgb(('#ff5a5a', '#ffd84a', '#6ab0ff', '#7dff8a')[k % 4]), 1 if on else 0.35); c.arc(x0, yy + 8, 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3e2a1e')); c.rectangle(-10, CEIL - 56, W + 20, 62); c.fill()   # ceiling beam + plaster rose
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for xx in range(40, W, 160): c.move_to(xx, CEIL - 50); c.line_to(xx + 60, CEIL - 50); c.stroke()
    c.set_source_rgb(*rgb('#c8a050')); rrect(c, CX - 40, CEIL - 6, 80, 30, 10); c.fill()
    c.set_source_rgb(*rgb('#8a6a30')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # parquet floor
    TER.fill(c, TER.h, '#7a5236', '#3a2618', '#8e6242')
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3)
    for x in range(-200, W + 200, 100): c.move_to(x, GROUND + 10); c.line_to(x + (x - 540) * 0.5, H); c.stroke()
    for yy in (GROUND + 80, GROUND + 180): c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    c.set_source_rgba(0.6, 0.1, 0.12, 0.5); c.rectangle(0, GROUND + 110, W, 50); c.fill()   # red runner rug edge
    x1 = XMIN - R   # left wall: tall oak dresser with Christmas plates + a pudding on top
    c.set_source_rgb(*rgb('#5a3a26')); c.rectangle(-20, 860, x1 + 20, GROUND - 860 + 60); c.fill()
    c.set_source_rgb(*rgb('#4a2e1e'))
    for yy in (1020, 1180): c.rectangle(-20, yy, x1 + 20, 14); c.fill()
    for k, yy in enumerate((960, 1120)):
        for j in range(2):
            px = 26 + j * 60; c.set_source_rgb(*rgb(('#d8d2c4', '#b84a4a', '#3a7a50')[(k + j) % 3])); c.arc(px, yy, 26, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0, 0, 0, 0.15); c.arc(px, yy, 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3a2418')); c.rectangle(10, 1240, x1 - 30, 300); c.fill()
    c.set_source_rgb(*rgb('#c8a050')); c.arc(x1 - 40, 1390, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#4a2a1e')); c.arc(x1 / 2, 820, 54, math.pi, 0); c.fill(); c.rectangle(x1 / 2 - 54, 820, 108, 30); c.fill()   # Christmas pudding
    c.set_source_rgb(*rgb('#f0ece4')); c.move_to(x1 / 2 - 50, 790); c.curve_to(x1 / 2 - 30, 760, x1 / 2 + 30, 760, x1 / 2 + 50, 790); c.curve_to(x1 / 2 + 30, 810, x1 / 2 + 10, 790, x1 / 2, 806); c.curve_to(x1 / 2 - 20, 790, x1 / 2 - 40, 812, x1 / 2 - 50, 790); c.fill()
    holly(c, x1 / 2, 768, 0.5)
    c.set_source_rgb(*rgb('#c8a050')); rrect(c, x1 / 2 - 70, 846, 140, 14, 6); c.fill()
    x0 = XMAX + R   # right wall: stone fireplace chimney breast with stockings
    c.set_source_rgb(*rgb('#5a5258')); c.rectangle(x0, 640, W - x0 + 10, GROUND + 60 - 640); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for k, yy in enumerate(range(680, GROUND, 70)):
        c.move_to(x0, yy); c.line_to(W, yy); c.stroke()
        for xx in range(int(x0) + (40 if k % 2 else 0), W, 80): c.move_to(xx, yy - 70); c.line_to(xx, yy); c.stroke()
    c.set_source_rgb(*rgb('#3e2a1e')); c.rectangle(x0 - 20, 1120, W - x0 + 30, 34); c.fill()   # mantel
    for k in range(2):
        sx = x0 + 34 + k * 80; col = ('#b0282e', '#2e7a48')[k]
        c.set_source_rgb(*rgb(col)); c.move_to(sx - 20, 1154); c.line_to(sx - 20, 1260); c.curve_to(sx - 20, 1290, sx + 10, 1296, sx + 34, 1290); c.line_to(sx + 34, 1270); c.line_to(sx + 18, 1260); c.line_to(sx + 18, 1154); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#f0ece4')); c.rectangle(sx - 24, 1154, 46, 22); c.fill()
    holly(c, x0 + 70, 1110, 0.6)

KW = 170
FLAME = ('#ffd36b', '#ff9a3a')
def kettle(c, fallen, t):   # giant brass Christmas chandelier (spans y ~40..330 relative to the chain end): stem, curved arms, candles, hanging baubles, garland ring
    c.set_source_rgb(*rgb('#6a5a30')); c.set_line_width(10)
    if not fallen: c.arc(0, 40, 16, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*rgb('#b8902e')); rrect(c, -14, 52, 28, 190, 12); c.fill()   # central stem
    c.arc(0, 120, 26, 0, 2 * math.pi); c.fill(); c.arc(0, 250, 36, 0, 2 * math.pi); c.fill()
    c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):   # curved arms up to the candle cups
        for (ex, ey) in ((150, 170), (88, 150)):
            c.move_to(0, 250); c.curve_to(sx * ex * 0.4, 300, sx * ex, 290, sx * ex, ey + 30); c.stroke()
    c.set_source_rgb(*rgb('#1e4a30')); c.set_line_width(22)   # garland ring around the arms
    c.save(); c.translate(0, 262); c.scale(1, 0.22); c.arc(0, 0, 160, 0, math.pi); c.restore(); c.stroke()
    c.set_source_rgb(*rgb('#c8282e'))
    for k in range(5): a = math.pi * (0.1 + 0.2 * k); c.arc(160 * math.cos(a), 262 + 35 * math.sin(a), 8, 0, 2 * math.pi); c.fill()
    for sx in (-1, 1):
        for (ex, ey) in ((150, 170), (88, 150)):
            x = sx * ex
            c.set_source_rgb(*rgb('#b8902e')); rrect(c, x - 22, ey + 22, 44, 14, 6); c.fill()   # cup
            c.set_source_rgb(*rgb('#f2ecdc')); rrect(c, x - 11, ey - 40, 22, 64, 4); c.fill()   # candle
            if not fallen:
                fl = 1 + 0.12 * math.sin(t * 13 + x)
                c.set_source_rgb(*rgb(FLAME[1])); c.save(); c.translate(x, ey - 54); c.scale(9, 16 * fl); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
                c.set_source_rgb(*rgb(FLAME[0])); c.save(); c.translate(x, ey - 50); c.scale(5, 9 * fl); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            else:
                c.set_source_rgba(0.8, 0.8, 0.8, 0.5); c.set_line_width(3); c.move_to(x, ey - 42); c.curve_to(x + 6, ey - 60, x - 6, ey - 70, x + 2, ey - 86); c.stroke()
    bc = ('#c83a3a', '#d8b040', '#3a7ad0', '#c83a3a')
    for k, bx in enumerate((-110, -40, 40, 110)):   # baubles hanging under the arms
        c.set_source_rgb(*rgb('#8a6a30')); c.set_line_width(2); c.move_to(bx, 286); c.line_to(bx, 300); c.stroke()
        c.set_source_rgb(*rgb(bc[k])); c.arc(bx, 314, 16, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.45); c.arc(bx - 5, 309, 4, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d8a84a')); c.arc(0, 300, 14, 0, 2 * math.pi); c.fill()   # finial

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
    if fallen:   # one bauble knocked off and rolled away on the side away from Gloop
        lx = x + 300 if GX[min(f, len(GX) - 1)] < x else x - 300
        lx = clamp(lx, XMIN - 20, XMAX + 20)
        c.save(); c.translate(lx, TER.y(lx) - 18)
        c.set_source_rgb(*rgb('#d8b040')); c.arc(0, 0, 18, 0, 2 * math.pi); c.fill(); c.set_source_rgba(1, 1, 1, 0.45); c.arc(-5, -5, 4, 0, 2 * math.pi); c.fill()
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
