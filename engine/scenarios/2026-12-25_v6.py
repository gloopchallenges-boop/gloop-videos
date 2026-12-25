"""2026-12-25 v6 [STYLE] — BALANCE – TILT: the GIANT ORCA (Christmas special; reskin of 2026-12-19 v2 koi). Bright sunny
North Pole harbour on Christmas Day (snowy peaks, Santa's red workshop + pastel houses, candy-striped pole, little tree, icebergs);
a giant orca wearing a tiny Santa hat surfaces nose-first under the ends of a candy-stripe plank balanced on an ice floe. Skin santa.
Base notes follow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloop_common import *
import xmas; draw_blob = xmas.apply('santa')

SAY = 'the giant orca'
SEED = int(os.environ.get('SEED', 20))
rng = random.Random(SEED)

class S: pass
S.HOOK2 = 'THE GIANT ORCA?'; S.HOOK2_SIZE = 88; S.FAIL_WORD = 'SPLASH!'; S.FAIL_SIZE = 150
S.CARD = ['Every orca bump *TILTS* the plank', 'Will Gloop stay *DRY*?']; S.STREAK = int(os.environ.get('STREAK', 0)); S.CTA = True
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



SKY = '#9fd6f4'; SEA = '#3a9ed0'; SEA_D = '#2e8cc0'; WATER_C = SEA
clouds = [(rng.uniform(0, W), rng.uniform(470, 640), rng.uniform(0.8, 1.3)) for _ in range(4)]
_pr = random.Random(3)
PETALS = [(_pr.uniform(0, W), _pr.uniform(0, 1), _pr.uniform(3, 5), _pr.uniform(0.05, 0.09)) for _ in range(22)]
def cloud(c, x, y, s):
    c.set_source_rgb(1, 1, 1)
    for dx, dy, r in ((-60, 0, 40), (-10, -22, 52), (50, -4, 42), (90, 8, 30)): c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()
    c.rectangle(x - 60 * s, y, 150 * s, 30 * s); c.fill()
def house(c, x, y, w, h, col, roof='#f6fbff'):
    c.set_source_rgb(*rgb(col)); c.rectangle(x, y - h, w, h); c.fill()
    c.move_to(x - 12, y - h + 2); c.line_to(x + w / 2, y - h - w * 0.55); c.line_to(x + w + 12, y - h + 2); c.close_path(); c.fill()
    c.set_source_rgb(*rgb(roof)); c.move_to(x - 14, y - h + 4); c.line_to(x + w / 2, y - h - w * 0.55 - 4); c.line_to(x + w + 14, y - h + 4); c.line_to(x + w, y - h + 14); c.line_to(x + w / 2, y - h - w * 0.55 + 14); c.line_to(x, y - h + 14); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#fff2c0')); c.rectangle(x + w * 0.2, y - h * 0.62, w * 0.22, h * 0.26); c.fill(); c.rectangle(x + w * 0.58, y - h * 0.62, w * 0.22, h * 0.26); c.fill()
def draw_bg(c, t):   # sunny North Pole harbour on Christmas Day: snowy pastel hills, Santa's red workshop, candy-striped pole, tree, icebergs
    c.set_source_rgb(*rgb(SKY)); c.rectangle(0, HEAD, W, H - HEAD); c.fill()
    c.set_source_rgb(*rgb('#fff6d0')); c.arc(880, 560, 50, 0, 2 * math.pi); c.fill()
    for (x, y, s) in clouds: cloud(c, (x + t * 12 * s) % (W + 300) - 150, y, s)
    c.set_source_rgb(*rgb('#d8ecf8')); c.move_to(0, 1000); c.line_to(150, 800); c.line_to(300, 960); c.line_to(470, 760); c.line_to(640, 980); c.line_to(820, 820); c.line_to(W, 990); c.line_to(W, 1130); c.line_to(0, 1130); c.close_path(); c.fill()   # far snowy peaks
    c.set_source_rgb(*rgb('#b8d6ec')); c.move_to(470, 760); c.line_to(640, 980); c.line_to(560, 980); c.close_path(); c.fill(); c.move_to(150, 800); c.line_to(300, 960); c.line_to(220, 960); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f4f9fd')); c.rectangle(0, 1050, W, 80); c.fill()   # snowy shore
    house(c, 300, 1080, 220, 120, '#d8484e')   # Santa's workshop (long red building)
    c.set_source_rgb(*rgb('#2e8a58')); c.arc(410, 990, 18, 0, 2 * math.pi); c.set_line_width(7); c.stroke()
    house(c, 560, 1080, 90, 90, '#f2b8c8'); house(c, 670, 1080, 80, 110, '#9ad0b0'); house(c, 160, 1080, 90, 80, '#f6d08a')
    c.set_source_rgb(*rgb('#f6f6f6')); c.rectangle(850, 900, 22, 180); c.fill()   # candy-striped North Pole post
    c.set_source_rgb(*rgb('#e0384a'))
    for k in range(6): c.move_to(850, 910 + k * 30); c.line_to(872, 896 + k * 30); c.line_to(872, 910 + k * 30); c.line_to(850, 924 + k * 30); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#ffd84a')); c.arc(861, 892, 18, 0, 2 * math.pi); c.fill()
    for k, (yt, w_) in enumerate(((920, 70), (960, 100), (1000, 130))):   # little decorated tree on the shore
        c.set_source_rgb(*rgb('#2e9a58')); c.move_to(960, yt); c.line_to(960 + w_ / 2, yt + 70); c.line_to(960 - w_ / 2, yt + 70); c.close_path(); c.fill()
    for (bx, by_, bc) in ((950, 960, '#e0384a'), (975, 1010, '#ffd84a'), (940, 1040, '#4a90d0'), (985, 1050, '#e070a0')):
        c.set_source_rgb(*rgb(bc)); c.arc(bx, by_, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffd84a')); star_path(c, 960, 916, 16); c.fill()
    c.set_source_rgb(*rgb('#e070a0')); c.set_line_width(3); c.move_to(300, 975); c.curve_to(400, 1010, 480, 1010, 560, 990); c.stroke()   # bunting
    for k in range(8):
        u = (k + 0.5) / 8; x = lerp(300, 560, u); y = 975 + 30 * math.sin(math.pi * u)
        c.set_source_rgb(*rgb(('#ffd84a', '#4ab0e0', '#e070a0', '#7ad08a')[k % 4])); c.move_to(x - 10, y); c.line_to(x + 10, y); c.line_to(x, y + 20); c.close_path(); c.fill()
    c.set_source_rgb(*rgb(SEA)); c.rectangle(0, 1120, W, H - 1120); c.fill()
    for (ix, iw, ih) in ((80, 140, 60), (820, 180, 80)):   # floating icebergs
        c.set_source_rgb(*rgb('#eef8ff')); c.move_to(ix, 1170); c.line_to(ix + iw * 0.25, 1170 - ih); c.line_to(ix + iw * 0.55, 1170 - ih * 0.7); c.line_to(ix + iw * 0.75, 1170 - ih * 1.1); c.line_to(ix + iw, 1170); c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#c4e2f6')); c.move_to(ix + iw * 0.55, 1170 - ih * 0.7); c.line_to(ix + iw * 0.75, 1170 - ih * 1.1); c.line_to(ix + iw, 1170); c.line_to(ix + iw * 0.6, 1170); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.3)
    for i in range(9):
        y = 1180 + i * 60; ph = t * (0.6 + 0.1 * i) + i
        for k in range(3): c.rectangle((k * 420 + 140 * math.sin(ph) + i * 70 + t * 40) % (W + 200) - 100, y, 120 - i * 6, 4); c.fill()
    # pivot: a chunky snowy ice floe pillar
    c.set_source_rgb(*rgb('#d4ecfa')); c.move_to(PX - 120, MUD); c.curve_to(PX - 110, PY + 60, PX - 40, PY + 12, PX, PY + 12); c.curve_to(PX + 40, PY + 12, PX + 110, PY + 60, PX + 120, MUD); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#a8d2ee')); c.move_to(PX + 20, PY + 14); c.curve_to(PX + 60, PY + 30, PX + 110, PY + 80, PX + 120, MUD); c.line_to(PX + 40, MUD); c.curve_to(PX + 50, PY + 200, PX + 40, PY + 80, PX + 20, PY + 14); c.close_path(); c.fill()
    for (x, ph, r, sp) in PETALS:   # light snowflakes drifting in the sun
        y = HEAD + ((ph + t * sp) % 1) * (H - HEAD); xx = (x + 40 * math.sin(t * 1.3 + ph * 6)) % W
        c.set_source_rgba(1, 1, 1, 0.9); c.arc(xx, y, r, 0, 2 * math.pi); c.fill()

def sealion(c, x, y, side, t):
    """giant orca surfacing straight up, nose at the top, at (x, y); wears a little Santa hat"""
    c.save(); c.translate(x, y); c.rotate(side * 0.08 * math.sin(t * 6))
    L = 380; Wd = 100; black, white = rgb('#1e2430'), rgb('#f6f8fa')
    c.set_source_rgb(*black)
    for s in (-1, 1):   # pectoral fins
        c.save(); c.translate(s * 92, 190); c.rotate(s * (0.6 + 0.25 * math.sin(t * 9 + s))); c.scale(30, 64); c.arc(0, 1, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(0, L / 2 + 40); c.scale(Wd, L / 2 + 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*white)   # white chin + belly
    c.save(); c.translate(0, 210); c.scale(58, 150); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    for s in (-1, 1):   # eye patches
        c.save(); c.translate(s * 52, 86); c.rotate(s * 0.5); c.scale(26, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*black); c.set_line_width(5); c.arc(0, 120, 34, 0.4, math.pi - 0.4); c.stroke()   # smile
    for s in (-1, 1):
        c.set_source_rgb(0.05, 0.05, 0.08); c.arc(s * 34, 104, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(s * 34 - 2, 101, 2.5, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(36, 40); c.rotate(0.5)   # little Santa hat on the side of its head
    c.set_source_rgb(*rgb('#e0384a')); c.move_to(-34, 0); c.curve_to(-20, -60, 20, -76, 54, -54); c.curve_to(30, -40, 30, -20, 34, 0); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -40, -6, 80, 18, 9); c.fill(); c.arc(56, -54, 11, 0, 2 * math.pi); c.fill()
    c.restore()
    c.restore()

def draw_hippo(c, t, fi):   # the orca surfacing out of the harbour under a plank end
    th = TH[fi]
    for bp in BUMPS:
        if 'side_f' not in bp or t < bp['t'] or t > bp['t'] + RISE + 0.9 or bp['t'] + RISE >= min(S.T_END, S.T_RES + 0.01): continue
        k = (t - bp['t']) / RISE if t < bp['t'] + RISE else 1 - (t - bp['t'] - RISE) / 0.9
        k = ease(clamp(k, 0, 1))
        d = bp['side_f'] * (HALF - 60); x = PX + d * math.cos(th)
        top = PY + d * math.sin(th) + 26
        y = lerp(1900, top - 4, k)
        sealion(c, x, y, bp['side_f'], t)
    fx = PX + 320 * math.sin(t * 0.7); dr = 1 if math.cos(t * 0.7) >= 0 else -1   # tall black dorsal fin cruising between bumps
    c.set_source_rgb(*rgb('#1e2430')); c.move_to(fx - 40 * dr, 1738); c.curve_to(fx - 20 * dr, 1700, fx - 10 * dr, 1670, fx - 26 * dr, 1640); c.curve_to(fx + 20 * dr, 1680, fx + 30 * dr, 1710, fx + 50 * dr, 1738); c.close_path(); c.fill()
    c.set_source_rgb(*rgb(SEA_D)); c.rectangle(0, 1735, W, H - 1735); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(6)
    c.move_to(0, 1738)
    for x in range(0, W + 1, 30): c.line_to(x, 1738 + 6 * math.sin(x / 40 + t * 3))
    c.stroke()
    c.set_source_rgba(1, 1, 1, 0.22)
    for i in range(4):
        for k in range(3): c.rectangle((k * 380 + i * 110 + 80 * math.sin(t + i)) % (W + 100) - 50, 1780 + i * 34, 90, 4); c.fill()

def draw_anvil(c, x, y, ang): pass

def draw_plank(c, t, f):   # a painted candy-stripe plank
    th = TH[f]
    c.save(); c.translate(PX, PY); c.rotate(th)
    c.set_source_rgb(*rgb('#f6f2ec')); rrect(c, -HALF - 20, 0, 2 * HALF + 40, 26, 8); c.fill()
    c.save(); rrect(c, -HALF - 20, 0, 2 * HALF + 40, 26, 8); c.clip()
    c.set_source_rgb(*rgb('#e0384a'))
    for k in range(-HALF - 40, HALF + 40, 60): c.move_to(k, 26); c.line_to(k + 24, 0); c.line_to(k + 48, 0); c.line_to(k + 24, 26); c.close_path(); c.fill()
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.15); c.rectangle(-HALF - 20, 20, 2 * HALF + 40, 6); c.fill()
    for s in (-1, 1): c.set_source_rgb(*rgb('#b8283a')); rrect(c, s * (HALF + 2) - 9, -40, 18, 60, 6); c.fill()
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
    xmas.header_snow(c, t)

if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        e = int(S.T_RES * FPS) - 1
        print(SEED, S.OUTCOME, round(S.T_RES - S.T_START, 2), 'maxtilt', round(max(abs(math.degrees(x)) for x in TH[int(S.T_START * FPS):e + 1]), 1), 'bumps', len(HITS), 'dur', S.DUR); sys.exit()
    run(S, render)
