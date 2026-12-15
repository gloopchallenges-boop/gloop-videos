"""2026-12-15 v1 [STYLE] — BALANCE – TILT: the CURIOUS MANATEE (bright sunny mangrove canal with pastel stilt houses, style-test scene).
Based on 2026-12-09 v1 (otter): a giant grey manatee surfaces nose-first out of the canal under the plank ends. Gloop is a passive rigid
ball bouncing on a plank balanced on a coral-stone piling; the plank angle follows a damped spring, every landing kicks it by impact x
lever arm and the manatee shoves an end up at seeded-random times (sometimes the end Gloop is on). |TILT| past 20 deg = Gloop falls in."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *

SAY = 'the curious manatee'
SEED = int(os.environ.get('SEED', 1))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE CURIOUS MANATEE?'; S.HOOK2_SIZE = 76; S.FAIL_WORD = 'SPLASH!'; S.FAIL_SIZE = 150
S.CARD = ['Every manatee nudge *TILTS* the plank', 'Will Gloop stay *DRY*?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
S.T_START = HOOK_T; S.TL = 13.0; S.T_END = S.T_START + S.TL
PX, PY = 540, 1430; HALF = 400; R = 58; MUD = 1790
LIM = 20.0; KICK = float(os.environ.get('KICK', 1.5)); K, D, B = 9.0, 1.6, 6.5e-7
AW, AH = 110, 66; AG = 2000.0

BUMPS = []; t = 0.3
while t < S.T_END + 2:
    BUMPS.append({'t': t, 'side': rng.choice((-1, 1)), 'aim': rng.random() < 0.4, 's': rng.uniform(0.45, 1.0)})
    t += rng.uniform(1.3, 2.6)
RISE = 0.35   # hippo rises for RISE s, shoves at the top, then sinks back
ANV = []; AW = AH = 0
class Plank:
    soft = False
    def __init__(self): self.th = 0.0; self.w = 0.0; self.loads = []
    def top(self, d):   # extra height from anvils sitting at lever offset d
        for a in self.loads:
            if abs(d - a) < AW / 2: return AH
        return 0
    def y(self, x):
        d = (x - PX) / math.cos(self.th); return PY + (x - PX) * math.tan(self.th) - self.top(d) / math.cos(self.th)
    def slope(self, x, dd=30): return (self.y(x + dd) - self.y(x - dd)) / (2 * dd)
    def dig(self, *a): pass
PL = Plank()
PIT = Terrain(MUD - 10, seed=SEED, bumps=0, amp=0, soft=False)

def anv_drop_pos(a, t):
    k = t - a['t0']; y = a['y0'] + 0.5 * AG * k * k; return a['x'], y, AG * k

N0 = int(40 * FPS); GX, GYS, TH, LOADS, AST = [], [], [], [], []
ball = Ball(rng.uniform(380, 700), PL, R=R, seed=SEED, xmin=PX - HALF + R + 18, xmax=PX + HALF - R - 18, hop=rng.uniform(220, 280))
T_FAIL = None; HITS = []; nl = 0; tipdir = 0
for f in range(N0):
    t = f / FPS
    live = T_FAIL is None and S.T_START <= t < S.T_END
    for bp in BUMPS:
        if 'side_f' not in bp and t >= bp['t']:
            bp['side_f'] = (1 if ball.x > PX else -1) if bp['aim'] else bp['side']
        if 'done' not in bp and t >= bp['t'] + RISE and T_FAIL is None:
            bp['done'] = True; HITS.append(t) if live else None
            if 0.6 <= t < S.T_END: PL.w += -bp['side_f'] * KICK * bp['s']
    ball.step(t)
    while nl < len(ball.landings):
        tl, xl, imp = ball.landings[nl]; nl += 1
        if T_FAIL is None and ball.T is PL: PL.w += B * imp * (xl - PX)
    if T_FAIL is None:
        th_load = 0.0
        PL.w += (-K * (PL.th - th_load) - D * PL.w) / FPS; PL.th += PL.w / FPS
        if live and abs(math.degrees(PL.th)) >= LIM:
            T_FAIL = t; tipdir = 1 if PL.th > 0 else -1
            ball.vx += -tipdir * 120; ball.vy = -1500; ball._pushed = True; ball.xmin, ball.xmax = R + 120, W - R - 120
            ball.T = PIT; ball.vmin = 0; ball.e = 0.12
    else:
        PL.th = lerp(PL.th, tipdir * math.radians(34), 0.25)
    if ball.T is PIT and ball.y > MUD - R - 5: ball.vx *= 0.8
    if not live and T_FAIL is None and t < S.T_START: PL.th *= 1.0
    GX.append(ball.x); GYS.append(ball.y); TH.append(PL.th); LOADS.append(list(PL.loads)); AST.append(None)
S.OUTCOME = 'fail' if T_FAIL else 'win'
S.T_RES = T_FAIL if T_FAIL else S.T_END
S.GRAB = (540, PY - R)
END = S.END = Ending(S)
gi = min(int(END.T_GRAB * FPS), N0 - 1); S.GRAB = (GX[gi], GYS[gi])
S.events = [[0.05, 'whoosh']]
for bp in BUMPS:
    if bp['t'] + RISE < min(S.T_END, S.T_RES + 0.01): S.events.append([bp['t'], 'rumble', 0.6]); S.events.append([bp['t'] + RISE, 'thump', 0.9 * bp['s'] + 0.2])
for (tl, xl, imp) in ball.landings:
    if tl < S.T_RES + 1.5: S.events.append([tl, 'hop'])
for tw in ball.walls:
    if tw < S.T_RES: S.events.append([tw, 'thump', 0.3])
if T_FAIL: S.events += [[T_FAIL, 'creak'], [T_FAIL + 0.05, 'whoosh'], [T_FAIL + 0.9, 'thump', 0.8], [T_FAIL + 0.9, 'crackle']]
S.AMB = {'drone': 45, 'wind': 0.04}

def draw_bar(c, t, f):
    deg = math.degrees(TH[f]); bw, by_ = 680, 205; bx = (W - bw) / 2 + 30
    c.set_source_rgb(0.2, 0.2, 0.25); rrect(c, bx, by_, bw, 52, 26); c.fill()
    z = bw / 2 * (1 - 14 / 26)   # red zones beyond +-14 deg on a +-26 deg scale (tips at +-20)
    c.set_source_rgb(*rgb('#6a2a2e')); rrect(c, bx, by_, z, 52, 26); c.fill(); rrect(c, bx + bw - z, by_, z, 52, 26); c.fill()
    lim = bw / 2 * LIM / 26
    c.set_source_rgb(*rgb('#ff4d4d')); c.rectangle(bx + bw / 2 - lim - 3, by_ - 6, 6, 64); c.fill(); c.rectangle(bx + bw / 2 + lim - 3, by_ - 6, 6, 64); c.fill()
    c.set_source_rgb(1, 1, 1); c.rectangle(bx + bw / 2 - 2, by_ + 8, 4, 36); c.fill()
    mx = bx + bw / 2 + clamp(deg / 26, -1, 1) * bw / 2
    col = rgb('#7dff8a') if abs(deg) < 8 else (rgb('#ffd84a') if abs(deg) < 14 else rgb('#ff4d4d'))
    c.set_source_rgb(0, 0, 0); c.arc(mx, by_ + 26, 30, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*col); c.arc(mx, by_ + 26, 24, 0, 2 * math.pi); c.fill()
    text_at(c, f'TILT {abs(deg):.0f}°', bx - 92, by_ + 26, 34, (1, 1, 1), lw=7)
S.draw_bar = draw_bar



SKY = '#9fd8f4'; SEA = '#3fb0a8'; SEA_D = '#2f9a94'; WATER_C = SEA
clouds = [(rng.uniform(0, W), rng.uniform(470, 640), rng.uniform(0.8, 1.3)) for _ in range(4)]
def cloud(c, x, y, s):
    c.set_source_rgb(1, 1, 1)
    for dx, dy, r in ((-60, 0, 40), (-10, -22, 52), (50, -4, 42), (90, 8, 30)): c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()
    c.rectangle(x - 60 * s, y, 150 * s, 30 * s); c.fill()
def palm(c, x, y, s, t):
    c.set_source_rgb(*rgb('#9a7a5a')); c.set_line_width(22 * s); c.move_to(x, y); c.curve_to(x + 10 * s, y - 120 * s, x + 40 * s, y - 220 * s, x + 30 * s, y - 300 * s); c.stroke()
    tx, ty = x + 30 * s, y - 300 * s; c.set_source_rgb(*rgb('#4fae5e'))
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.55 + 0.04 * math.sin(t * 2 + k)
        c.save(); c.translate(tx, ty); c.rotate(a); c.scale(120 * s, 26 * s); c.arc(1, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
def stilt_house(c, x, y, wall, roof):
    c.set_source_rgb(*rgb('#8a6a50'))
    for k in range(4): c.rectangle(x + 8 + k * 46, y, 10, 70); c.fill()
    c.set_source_rgb(*rgb(wall)); c.rectangle(x, y - 110, 160, 110); c.fill()
    c.set_source_rgb(*rgb(roof)); c.move_to(x - 16, y - 108); c.line_to(x + 80, y - 168); c.line_to(x + 176, y - 108); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.rectangle(x + 22, y - 80, 36, 36); c.fill(); c.rectangle(x + 100, y - 80, 36, 36); c.fill()
def mangrove(c, x, y, s):
    c.set_source_rgb(*rgb('#7a6450')); c.set_line_width(7 * s)
    for k in range(5):
        dx = (k - 2) * 26 * s; c.move_to(x + dx * 0.3, y - 70 * s); c.curve_to(x + dx * 0.6, y - 40 * s, x + dx, y - 20 * s, x + dx * 1.2, y); c.stroke()
    c.set_source_rgb(*rgb('#3f9a52'))
    for dx, dy, r in ((-50, -100, 52), (10, -128, 62), (64, -96, 48), (-10, -80, 44)): c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()
def draw_bg(c, t):
    c.set_source_rgb(*rgb(SKY)); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#fff6d0')); c.arc(170, 560, 50, 0, 2 * math.pi); c.fill()
    for (x, y, s) in clouds: cloud(c, (x + t * 12 * s) % (W + 300) - 150, y, s)
    # far mangrove line
    c.set_source_rgb(*rgb('#6cc07a'))
    for k in range(12): c.arc(k * 100 + 20, 1010 + 14 * math.sin(k * 1.7), 70, 0, 2 * math.pi); c.fill()
    c.rectangle(0, 1010, W, 120); c.fill()
    stilt_house(c, 70, 1060, '#f7b8c8', '#5a7fc0')
    stilt_house(c, 300, 1050, '#bfe6d0', '#e07a8a')
    stilt_house(c, 760, 1056, '#c8d0f6', '#3fa69a')
    mangrove(c, 640, 1130, 0.9); mangrove(c, 1020, 1130, 0.8)
    palm(c, 980, 1110, 0.9, t)
    c.set_source_rgb(*rgb(SEA)); c.rectangle(0, 1120, W, H - 1120); c.fill()
    c.set_source_rgba(1, 1, 1, 0.3)
    for i in range(9):
        y = 1160 + i * 62; ph = t * (0.6 + 0.1 * i) + i
        for k in range(3): c.rectangle((k * 420 + 140 * math.sin(ph) + i * 70 + t * 40) % (W + 200) - 100, y, 120 - i * 6, 4); c.fill()
    # pastel kayak drifting
    kx = (200 + t * 25) % (W + 300) - 150
    c.set_source_rgb(*rgb('#f07ab0')); c.save(); c.translate(kx, 1190); c.scale(90, 14); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    # pivot: a round coral-stone piling
    c.set_source_rgb(*rgb('#d9cdb8')); c.move_to(PX - 120, MUD); c.curve_to(PX - 110, PY + 60, PX - 40, PY + 12, PX, PY + 12); c.curve_to(PX + 40, PY + 12, PX + 110, PY + 60, PX + 120, MUD); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#bfb29c'))
    for (bx_, by_, rr) in ((-60, 110, 14), (30, 80, 11), (70, 150, 16), (-20, 190, 12), (10, 250, 14), (-70, 240, 10)): c.arc(PX + bx_, PY + by_, rr, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#6fb8a0'))
    for (bx_, by_, rr) in ((-90, 300, 18), (60, 290, 20)): c.arc(PX + bx_, PY + by_, rr, 0, 2 * math.pi); c.fill()

def sealion(c, x, y, side, t):
    """giant grey manatee surfacing straight up, snout at the top, nose at (x, y)"""
    c.save(); c.translate(x, y); c.rotate(side * 0.08 * math.sin(t * 6))
    L = 360; Wd = 96
    c.set_source_rgb(*rgb('#8c96a4')); c.save(); c.translate(0, L / 2 + 50); c.scale(Wd, L / 2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#a2abb8')); c.save(); c.translate(0, L / 2 + 40); c.scale(Wd * 0.6, L / 2 - 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # lighter belly
    c.set_source_rgb(*rgb('#8c96a4')); c.save(); c.translate(0, 78); c.scale(82, 76); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # head
    c.set_source_rgb(*rgb('#b4bcc8')); c.save(); c.translate(0, 44); c.scale(66, 42); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # big round snout
    c.set_source_rgb(*rgb('#4a525e'))
    for s in (-1, 1): c.save(); c.translate(s * 20, 18); c.scale(9, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()   # nostrils
    c.set_source_rgb(*rgb('#5e6672'))
    for s in (-1, 1):
        for k in range(4): c.arc(s * (22 + k * 10), 50 + (k % 2) * 10, 3, 0, 2 * math.pi); c.fill()   # whisker dots
    c.set_line_width(4); c.arc(0, 70, 12, 0.3, math.pi - 0.3); c.stroke()   # little smile
    c.set_source_rgb(*rgb('#7a8492'))
    for s in (-1, 1):   # flippers waving
        c.save(); c.translate(s * 92, 200); c.rotate(s * (0.5 + 0.2 * math.sin(t * 9 + s))); c.scale(22, 52); c.arc(0, 1, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for s in (-1, 1):
        c.set_source_rgb(0.1, 0.1, 0.12); c.arc(s * 46, 96, 9, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(s * 46 - 3, 92, 3, 0, 2 * math.pi); c.fill()
    c.restore()

def draw_hippo(c, t, fi):   # the manatee surfacing out of the canal under a plank end
    th = TH[fi]
    for bp in BUMPS:
        if 'side_f' not in bp or t < bp['t'] or t > bp['t'] + RISE + 0.9 or bp['t'] + RISE >= min(S.T_END, S.T_RES + 0.01): continue
        k = (t - bp['t']) / RISE if t < bp['t'] + RISE else 1 - (t - bp['t'] - RISE) / 0.9
        k = ease(clamp(k, 0, 1))
        d = bp['side_f'] * (HALF - 60); x = PX + d * math.cos(th)
        top = PY + d * math.sin(th) + 26
        y = lerp(1900, top - 4, k)
        sealion(c, x, y, bp['side_f'], t)
    # manatee's grey back gliding between nudges
    fx = PX + 320 * math.sin(t * 0.7)
    c.set_source_rgb(*rgb('#8c96a4')); c.save(); c.translate(fx, 1736); c.scale(80, 22); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb(SEA_D)); c.rectangle(0, 1735, W, H - 1735); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(6)
    c.move_to(0, 1738)
    for x in range(0, W + 1, 30): c.line_to(x, 1738 + 6 * math.sin(x / 40 + t * 3))
    c.stroke()
    c.set_source_rgba(1, 1, 1, 0.22)
    for i in range(4):
        for k in range(3): c.rectangle((k * 380 + i * 110 + 80 * math.sin(t + i)) % (W + 100) - 50, 1780 + i * 34, 90, 4); c.fill()

def draw_anvil(c, x, y, ang): pass

def draw_plank(c, t, f):
    th = TH[f]
    c.save(); c.translate(PX, PY); c.rotate(th)
    c.set_source_rgb(*rgb('#c09060')); rrect(c, -HALF - 20, 0, 2 * HALF + 40, 26, 8); c.fill()
    c.set_source_rgb(*rgb('#9a6e44')); c.rectangle(-HALF - 20, 18, 2 * HALF + 40, 8); c.fill()
    for s in (-1, 1): c.set_source_rgb(*rgb('#9a6e44')); rrect(c, s * (HALF + 2) - 9, -40, 18, 60, 6); c.fill()
    c.restore()

PS = Particles(9)
def render(f, c):
    t = f / FPS; fi = min(f, len(GX) - 1); shake = (0, 0)
    for bp in BUMPS:
        if 'side_f' in bp and bp['t'] + RISE <= t < bp['t'] + RISE + 0.15 and bp['t'] < S.T_RES: shake = (rng.uniform(-4, 4), rng.uniform(-4, 4))
        if 'side_f' in bp and abs(t - bp['t'] - 0.15) < 0.5 / FPS and bp['t'] + RISE < min(S.T_END, S.T_RES + 0.01): PS.spawn(PX + bp['side_f'] * (HALF - 60), 1690, 14, (0.7, 0.8, 0.9), 500, 0.6, grav=1800, r=8)
    c.save(); c.translate(*shake)
    draw_bg(c, t)
    fell = T_FAIL is not None and t >= T_FAIL
    if END.carried(t) or t >= END.T_GRAB: gx, gy = (END.carry_xy(t) if END.carried(t) else S.GRAB)
    else: gx, gy = GX[fi], GYS[fi]
    draw_hippo(c, t, fi)
    draw_plank(c, t, fi)
    for a in ANV:   # falling anvils
        if 't0' in a and a['t0'] <= t and ('tl' not in a or t < a['tl']):
            x, y, _ = anv_drop_pos(a, t); draw_anvil(c, x, y, 0)
            c.set_source_rgba(0, 0, 0, 0.18); c.save(); c.translate(x, PY + a['d'] * math.sin(TH[fi]) - 2); c.scale(AW * 0.5, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    deg = abs(math.degrees(TH[fi]))
    mood = 'happy' if (t >= S.T_END and S.OUTCOME == 'win') else ('scared' if fell or deg > 12 or any(abs(t - h) < 0.6 for h in HITS) else 'worried')
    muddy = fell and gy > MUD - R - 40
    skin = ('#ffd36b', '#ff8a1f', '#c45a00')
    draw_blob(c, t, gx, gy, mood, 0, R=R, skin=skin, dizzy=muddy and t > T_FAIL + 0.6)
    if muddy and not END.carried(t):
        c.set_source_rgba(*rgb(WATER_C), 0.9); c.save(); c.translate(gx, MUD + 20); c.scale(110, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(0.7, 0.85, 0.95, 0.5); c.set_line_width(5); c.save(); c.translate(gx, MUD + 20); c.scale(110, 30); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.stroke()
    if T_FAIL and abs(t - T_FAIL - 0.9) < 0.5 / FPS: PS.spawn(GX[fi], MUD - 20, 24, (0.6, 0.75, 0.9), 700, 0.8, grav=2200, r=10)
    PS.draw(c)
    END.draw_claw(c, t)
    c.restore()
    END.header(c, t, fi)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'maxtilt', round(max(abs(math.degrees(x)) for x in TH[int(S.T_START * FPS):e + 1]), 1), 'bumps', len(HITS), 'dur', S.DUR); sys.exit()
    run(S, render)
