"""2026-12-31 v5 — FALLING OBJECT ABOVE – CHAIN 6 LINKS: the GIANT 2027 SIGN (New Year's Eve special; reskin of 2026-12-24 v6
bell). A giant gold marquee 2027 sign with bulbs hangs from a steel gantry over a city rooftop party (skyline + fireworks).
Top-hat skin. Older notes: (bell, reskin of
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
import newyear as NY; draw_blob = NY.apply('tophat')

SAY = 'the giant 2027 sign'
SEED = int(os.environ.get('SEED', 3))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT 2027 SIGN?'; S.HOOK2_SIZE = 84; S.FAIL_WORD = 'CRASH!'; S.FAIL_SIZE = 160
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
STARS = [(_r.uniform(0, W), _r.uniform(HEAD, 900)) for _ in range(26)]
def draw_bg(c, t, f=0):   # city rooftop party on New Year's Eve: skyline, fireworks, a steel gantry, gravel roof
    c.set_source_rgb(*rgb('#121834')); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgba(1, 1, 0.9, 0.7)
    for (x, y) in STARS: c.arc(x, y, 2.2, 0, 2 * math.pi); c.fill()
    NY.firework(c, t, 220, 640, 0.1, 2.6, '#ff5a8a', 120); NY.firework(c, t, 820, 560, 1.0, 3.0, '#ffd84a', 110)
    NY.firework(c, t, 560, 720, 1.9, 2.8, '#4ac0ff', 100); NY.firework(c, t, 380, 520, 2.4, 3.3, '#7ae070', 80)
    # far skyline
    r_ = random.Random(8); x = -20
    while x < W:
        w = r_.uniform(70, 150); h = r_.uniform(260, 620)
        c.set_source_rgb(*rgb(('#1c2244', '#20284c', '#1a2040')[int(x) % 3])); c.rectangle(x, 1350 - h, w, h + 10); c.fill()
        if r_.random() < 0.35: c.move_to(x + w / 2, 1350 - h - 90); c.line_to(x + w / 2 + 4, 1350 - h); c.line_to(x + w / 2 - 4, 1350 - h); c.close_path(); c.fill()
        c.set_source_rgba(1, 0.85, 0.5, 0.6)
        for j in range(int(h // 50)):
            for i in range(int(w // 34)):
                if r_.random() < 0.3: c.rectangle(x + 10 + i * 34, 1350 - h + 20 + j * 50, 12, 18); c.fill()
        x += w + r_.uniform(4, 20)
    # roof parapet
    c.set_source_rgb(*rgb('#3a3440')); c.rectangle(0, 1340, W, 60); c.fill()
    c.set_source_rgb(*rgb('#4a4450')); c.rectangle(0, 1334, W, 12); c.fill()
    # bulb string across the roof
    c.set_source_rgb(*rgb('#1a1a20')); c.set_line_width(3); c.move_to(0, 1080); c.curve_to(300, 1180, 780, 1180, W, 1080); c.stroke()
    for k in range(16):
        u = k / 15; xx = u * W; yy = 1080 + 75 * 4 * u * (1 - u) * 0.98 + 10
        on = 0.6 + 0.4 * math.sin(t * 3 + k)
        c.set_source_rgb(*(v * on for v in rgb(('#ffd84a', '#ff5a8a', '#4ac0ff', '#7ae070')[k % 4]))); c.arc(xx, yy, 9, 0, 2 * math.pi); c.fill()
    # steel gantry beam with the hook
    c.set_source_rgb(*rgb('#3a4050')); c.rectangle(-10, CEIL - 56, W + 20, 62); c.fill()
    c.set_source_rgb(*rgb('#2a2e3a')); c.set_line_width(5)
    for xx in range(0, W, 60): c.move_to(xx, CEIL - 54); c.line_to(xx + 30, CEIL + 4); c.line_to(xx + 60, CEIL - 54); c.stroke()
    c.set_source_rgb(*rgb('#c8a030')); c.rectangle(-10, CEIL - 62, W + 20, 8); c.fill()
    c.set_source_rgb(*rgb('#2a2a30')); rrect(c, CX - 40, CEIL - 6, 80, 30, 6); c.fill()
    c.set_source_rgb(*rgb('#8a8a90')); c.arc(CX, CEIL + 16, 9, 0, 2 * math.pi); c.fill()
    # gravel roof
    TER.fill(c, TER.h, '#4a4652', '#2a2830', '#5c5866')
    c.set_source_rgba(1, 1, 1, 0.08)
    for k in range(70): c.arc((k * 97) % W, GROUND + 20 + (k * 53) % 290, 3 + k % 3, 0, 2 * math.pi); c.fill()
    NY.confetti_air(c, t, 10, GROUND + 30, H, 0.4)
    x1 = XMIN - R   # left wall: brick chimney stack wrapped in fairy lights
    c.set_source_rgb(*rgb('#6a3a32')); c.rectangle(-10, 760, x1 + 10, GROUND + 60 - 760); c.fill()
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(3)
    for j, yy in enumerate(range(780, GROUND + 40, 40)):
        c.move_to(0, yy); c.line_to(x1, yy); c.stroke()
        for xx in range(10 + (30 if j % 2 else 0), int(x1), 60): c.move_to(xx, yy - 40); c.line_to(xx, yy); c.stroke()
    c.set_source_rgb(*rgb('#4a2a24')); c.rectangle(-16, 740, x1 + 26, 30); c.fill()
    for k in range(14):
        yy = 800 + k * 58; xx = 14 + (k % 3) * 26
        c.set_source_rgb(*(v * (0.6 + 0.4 * math.sin(t * 3 + k)) for v in rgb(NY.CONF[k % 5]))); c.arc(xx, yy, 7, 0, 2 * math.pi); c.fill()
    x0 = XMAX + R   # right wall: rooftop stair hut with a lit door
    c.set_source_rgb(*rgb('#3e4656')); c.rectangle(x0, 820, W - x0 + 10, GROUND + 60 - 820); c.fill()
    c.set_source_rgb(*rgb('#2c3240')); c.rectangle(x0 - 10, 800, W - x0 + 20, 30); c.fill()
    c.set_source_rgb(*rgb('#e8c070')); c.rectangle(x0 + 26, GROUND - 330, W - x0, 330); c.fill()
    c.set_source_rgb(*rgb('#2c3240')); c.rectangle(x0 + 20, GROUND - 336, 8, 336); c.fill()
    c.set_source_rgb(*rgb('#c83a3a')); rrect(c, x0 + 22, 880, 60, 34, 6); c.fill()
    text_at(c, 'EXIT', x0 + 52, 897, 22, rgb('#ffffff'), lw=0)

KW = 170
def kettle(c, fallen, t):   # giant marquee "2027" sign (body spans y 104..318 relative to the chain end)
    if not fallen:
        c.set_source_rgb(*rgb('#6a6e78')); c.set_line_width(10); c.arc(0, 40, 16, 0, 2 * math.pi); c.stroke()
        c.set_source_rgb(*rgb('#9aa3b5')); c.set_line_width(5); c.move_to(0, 54); c.line_to(-140, 106); c.stroke(); c.move_to(0, 54); c.line_to(140, 106); c.stroke()
    c.set_source_rgb(*rgb('#c89a2a')); rrect(c, -KW, 104, 2 * KW, 214, 22); c.fill()
    c.set_source_rgb(*rgb('#1e1a30')); rrect(c, -KW + 20, 124, 2 * KW - 40, 174, 12); c.fill()
    n = 0
    for (x0, y0, x1, y1, m) in ((-KW + 10, 114, KW - 10, 114, 11), (-KW + 10, 308, KW - 10, 308, 11), (-KW + 10, 140, -KW + 10, 282, 4), (KW - 10, 140, KW - 10, 282, 4)):
        for j in range(m):
            u = j / max(1, m - 1); bx = lerp(x0, x1, u); by = lerp(y0, y1, u); n += 1
            on = (int(t * 6) + n) % 3 != 0
            if fallen and n % 4 == 1: col = (0.3, 0.28, 0.32)
            else: col = rgb('#fff2b0') if on else rgb('#b89040')
            c.set_source_rgb(*col); c.arc(bx, by, 7, 0, 2 * math.pi); c.fill()
    text_at(c, NY.YEAR, 0, 214, 120, rgb('#ffd84a'), lw=8)
    if fallen:
        c.set_source_rgb(*rgb('#0e0c18')); c.set_line_width(4); c.move_to(-60, 124); c.line_to(-40, 170); c.line_to(-70, 210); c.line_to(-50, 260); c.stroke()

def draw_disco(c, t, f, fallen):   # the giant sign on its chain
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
    if fallen:   # a few loose bulbs rolled off on the side away from Gloop
        lx = x + 280 if GX[min(f, len(GX) - 1)] < x else x - 280
        lx = clamp(lx, XMIN - 20, XMAX + 20)
        for j in range(3): c.set_source_rgb(*rgb('#d8c890')); c.arc(lx + j * 24, GROUND - 8, 7, 0, 2 * math.pi); c.fill()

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
    NY.header_confetti(c, t)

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
