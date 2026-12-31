"""New Year's Eve theme helpers (2026-12-31). In a scenario, right after `from gloop_common import *`:
    import newyear as ny; draw_blob = ny.apply('party')   # party | glasses | gold | confetti | tophat
Patches gloop_common.draw_blob (Gloop only = calls with the default orange skin; rival blobs untouched)
to draw the costume on top, and gives the claw machine a tiny party hat + streamers.
ny.header_confetti(c, t) adds drifting confetti to the header (call after END.header)."""
import math, cairo, random
import gloop_common as G
from gloop_common import rgb, rrect

YEAR = '2027'
DEFAULT = ('#ffd36b', '#ff8a1f', '#c45a00')
GOLD_SKIN = ('#fff0a0', '#f2b21c', '#a8760a')
CONF = ('#ff5a8a', '#4ac0ff', '#ffd84a', '#7ae070', '#b07aff', '#ffffff')
_orig_blob = G.draw_blob
_orig_claw = G.Ending.draw_claw
_r = random.Random(7)
FLECKS = [(_r.uniform(-75, 75), _r.uniform(-75, 75), _r.uniform(0, 3.14), CONF[k % 6]) for k in range(26)]

def _fill(c, h): c.set_source_rgb(*rgb(h)); c.fill()

def party_hat(c, cols=('#ff5a8a', '#ffd84a'), tilt=-0.2, scale=1.0):
    c.save(); c.translate(0, -70); c.rotate(tilt); c.scale(scale, scale)
    c.move_to(-50, 0); c.line_to(0, -130); c.line_to(50, 0); c.close_path(); c.save(); c.clip()
    c.set_source_rgb(*rgb(cols[0])); c.paint()
    c.set_source_rgb(*rgb(cols[1]))
    for k in range(-3, 4):
        c.move_to(-60 + k * 34, 10); c.line_to(-40 + k * 34, 10); c.line_to(20 + k * 34, -140); c.line_to(0 + k * 34, -140); c.close_path(); c.fill()
    c.restore()
    for k in range(7):   # fringe pom-pom
        a = -math.pi / 2 + (k - 3) * 0.5
        c.move_to(0, -130); c.line_to(math.cos(a) * 26, -130 + math.sin(a) * 26)
    c.set_source_rgb(*rgb('#ffffff')); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.arc(0, -130, 10, 0, 2 * math.pi); _fill(c, '#ffffff')
    rrect(c, -54, -8, 108, 14, 7); _fill(c, '#fff4c0')
    c.restore()

def costume(c, t, kind, behind=False, mood='worried'):
    """Draw in blob units (radius 86, origin = blob center)."""
    if behind: return
    if kind == 'party':
        party_hat(c)
    elif kind == 'gold':
        c.save(); c.arc(0, 0, 84, 0, 2 * math.pi); c.clip()   # glitter sparkles on the skin
        for k, (fx, fy, ph, col) in enumerate(FLECKS):
            tw = 0.5 + 0.5 * math.sin(t * 6 + ph * 3)
            if abs(fx) < 50 and -40 < fy < 50: continue   # keep the face clean
            c.set_source_rgba(1, 1, 0.9, 0.35 + 0.55 * tw); G.star_path(c, fx, fy, 4 + 4 * tw); c.fill()
        c.restore()
        party_hat(c, ('#1e1c28', '#f2c230'), tilt=0.18, scale=0.9)
    elif kind == 'confetti':
        c.save(); c.arc(0, 0, 84, 0, 2 * math.pi); c.clip()
        for k, (fx, fy, ph, col) in enumerate(FLECKS):
            if abs(fx) < 50 and -40 < fy < 50: continue
            c.save(); c.translate(fx, fy); c.rotate(ph); c.rectangle(-6, -3, 12, 6); c.restore(); _fill(c, col)
        c.restore()
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)   # streamer curl over the top
        for k, col in enumerate(('#4ac0ff', '#ff5a8a')):
            c.move_to(-70 + k * 30, -70); c.curve_to(-40 + k * 30, -130, 10 + k * 30, -70, 30 + k * 30, -120)
            c.curve_to(40 + k * 30, -140, 70 + k * 20, -110, 60 + k * 20, -90); c.set_source_rgb(*rgb(col)); c.stroke()
    elif kind == 'glasses':
        party_hat(c, ('#4ac0ff', '#ffffff'), tilt=0.22, scale=0.75)
        c.set_source_rgb(*rgb('#f2c230')); c.set_line_width(6)
        for ex in (-28, 28):
            c.arc(ex, -10, 26, 0, 2 * math.pi); c.stroke()
        c.move_to(-4, -14); c.curve_to(-2, -22, 2, -22, 4, -14); c.stroke()
        c.move_to(-54, -14); c.line_to(-82, -22); c.stroke(); c.move_to(54, -14); c.line_to(82, -22); c.stroke()
        c.set_source_rgba(0.6, 0.85, 1, 0.18)
        for ex in (-28, 28): c.arc(ex, -10, 23, 0, 2 * math.pi); c.fill()
        G.text_at(c, YEAR, 0, -52, 34, rgb('#ffe070'), lw=5)
    elif kind == 'tophat':
        c.save(); c.translate(0, -66); c.rotate(-0.12)
        rrect(c, -46, -86, 92, 82, 6); _fill(c, '#16141c')
        rrect(c, -70, -12, 140, 16, 7); _fill(c, '#16141c')
        c.rectangle(-46, -30, 92, 16); _fill(c, '#f2c230')
        G.text_at(c, YEAR, 0, -50, 26, rgb('#f2c230'), lw=0)
        c.restore()
        for sd in (-1, 1):   # gold bow tie under the mouth
            c.move_to(0, 64); c.line_to(sd * 34, 48); c.line_to(sd * 34, 80); c.close_path(); _fill(c, '#f2c230')
        c.arc(0, 64, 9, 0, 2 * math.pi); _fill(c, '#c8960e')

def apply(kind):
    def draw_blob(c, t, x, y, mood, squash=0.0, R=86, skin=DEFAULT, sweat=True, dizzy=False, rot=0.0, gloop=None):
        if gloop is None: gloop = tuple(skin) == DEFAULT
        if gloop and kind == 'gold' and tuple(skin) == DEFAULT: skin = GOLD_SKIN
        _orig_blob(c, t, x, y, mood, squash, R, skin, sweat, dizzy, rot)
        if gloop:
            c.save(); c.translate(x, y); c.scale(1 + squash, 1 - squash); c.rotate(rot); c.scale(R / 86, R / 86); costume(c, t, kind, mood=mood); c.restore()
    G.draw_blob = draw_blob
    def draw_claw(self, c, t):
        _orig_claw(self, c, t)
        p = self.claw_pos(t)
        if p is None: return
        x, y = p
        c.save(); c.translate(x - 30, y - 40); c.rotate(-0.25)   # tiny party hat on the claw head
        c.move_to(-26, 0); c.line_to(0, -64); c.line_to(26, 0); c.close_path(); _fill(c, '#ff5a8a')
        c.move_to(-14, -26); c.line_to(14, -26); c.set_source_rgb(*rgb('#ffd84a')); c.set_line_width(6); c.stroke()
        c.arc(0, -66, 8, 0, 2 * math.pi); _fill(c, '#ffd84a'); c.restore()
        c.set_line_width(5)   # two streamers trailing from the cable
        for k, col in enumerate(('#4ac0ff', '#ffd84a')):
            c.move_to(x + 50, y - 34)
            for j in range(1, 6): c.line_to(x + 50 + j * 14, y - 34 + j * 16 + 8 * math.sin(t * 9 + j + k * 2))
            c.set_source_rgb(*rgb(col)); c.stroke()
    G.Ending.draw_claw = draw_claw
    return draw_blob

def header_confetti(c, t):
    """Light theme touch for the header: drifting confetti flecks (call after END.header)."""
    for k in range(18):
        sx = (k * 151 + 30 * math.sin(t * 1.1 + k)) % G.W; sy = (k * 67 + t * (30 + k % 4 * 10)) % (G.HEAD - 16) + 6
        c.save(); c.translate(sx, sy); c.rotate(t * 3 + k); c.rectangle(-6, -3, 12, 6); c.restore()
        c.set_source_rgba(*rgb(CONF[k % 5]), 0.7); c.fill()

def confetti_air(c, t, n=30, y0=None, y1=None, alpha=0.6, seed=3):
    """Slow falling confetti in the scene (background layer)."""
    r = random.Random(seed); y0 = G.HEAD if y0 is None else y0; y1 = G.H if y1 is None else y1
    for k in range(n):
        bx = r.uniform(0, G.W); sp = r.uniform(40, 90); ph = r.uniform(0, 100)
        sx = bx + 24 * math.sin(t * 1.3 + ph); sy = y0 + (ph * 37 + t * sp) % (y1 - y0)
        c.save(); c.translate(sx, sy); c.rotate(t * 2 + ph); c.scale(1, abs(math.sin(t * 3 + ph)) + 0.2); c.rectangle(-7, -4, 14, 8); c.restore()
        c.set_source_rgba(*rgb(CONF[k % 5]), alpha); c.fill()

def firework(c, t, x, y, t0, period=2.6, col='#ffd84a', r=110):
    """Flat, simple firework burst cycling every `period` s (night skies)."""
    k = ((t - t0) % period) / period
    if k > 0.6: return
    rr = r * math.sqrt(k / 0.6); a = 1 - k / 0.6
    c.set_source_rgba(*rgb(col), 0.85 * a); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(12):
        an = j / 12 * 2 * math.pi
        c.move_to(x + math.cos(an) * rr * 0.55, y + math.sin(an) * rr * 0.55); c.line_to(x + math.cos(an) * rr, y + math.sin(an) * rr + 10 * k); c.stroke()
