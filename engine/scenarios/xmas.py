"""Christmas theme helpers (2026-12-24). In a scenario, right after `from gloop_common import *`:
    import xmas; draw_blob = xmas.apply('santa')   # santa | antlers | elf | snowman | gift
Patches gloop_common.draw_blob (Gloop only = calls with the default orange skin; rival blobs untouched)
to draw the costume on top, and gives the claw machine a snow cap."""
import math, cairo
import gloop_common as G
from gloop_common import rgb, rrect

DEFAULT = ('#ffd36b', '#ff8a1f', '#c45a00')
SNOW_SKIN = ('#ffffff', '#e4ecf4', '#9fb2c6')
_orig_blob = G.draw_blob
_orig_claw = G.Ending.draw_claw

def _fill(c, h): c.set_source_rgb(*rgb(h)); c.fill()

def costume(c, t, kind, behind=False):
    """Draw in blob units (radius 86, origin = blob center)."""
    if kind == 'santa' and not behind:
        c.save(); c.translate(0, -12); c.rotate(-0.18)
        c.move_to(-70, -62); c.curve_to(-40, -150, 30, -175, 92, -128); c.curve_to(70, -110, 60, -90, 70, -62); c.close_path(); _fill(c, '#d8282e')
        c.move_to(-30, -100); c.curve_to(0, -140, 40, -150, 80, -126); c.set_line_width(5); c.set_source_rgba(0, 0, 0, 0.12); c.stroke()
        rrect(c, -82, -78, 164, 32, 16); _fill(c, '#f6f4f0')
        c.arc(96, -124, 19, 0, 2 * math.pi); _fill(c, '#f6f4f0')
        c.restore()
    elif kind == 'elf' and not behind:
        for sd in (-1, 1):   # pointy ears
            c.move_to(sd * 80, -8); c.line_to(sd * 122, -40); c.line_to(sd * 84, 18); c.close_path(); _fill(c, '#ffa040')
        c.move_to(-66, -64); c.curve_to(-30, -150, 10, -190, 44, -200); c.curve_to(36, -150, 52, -100, 66, -64); c.close_path(); _fill(c, '#2e9a48')
        rrect(c, -78, -80, 156, 28, 12); _fill(c, '#d8282e')
        c.arc(46, -204, 15, 0, 2 * math.pi); _fill(c, '#ffd84a')
        c.arc(46, -200, 4, 0, 2 * math.pi); _fill(c, '#8a6a10')
    elif kind == 'antlers':
        if behind:
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*rgb('#7a4a24')); c.set_line_width(13)
            for sd in (-1, 1):
                c.move_to(sd * 36, -70); c.curve_to(sd * 50, -130, sd * 90, -150, sd * 100, -190); c.stroke()
                c.move_to(sd * 58, -128); c.line_to(sd * 30, -168); c.stroke()
                c.move_to(sd * 84, -152); c.line_to(sd * 126, -168); c.stroke()
            for sd in (-1, 1):   # ears
                c.save(); c.translate(sd * 78, -54); c.rotate(sd * 0.9); c.scale(30, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); _fill(c, '#c45a00')
        else:
            c.arc(0, 10, 15, 0, 2 * math.pi); _fill(c, '#e8222a')
            c.arc(-5, 5, 5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    elif kind == 'snowman' and not behind:
        c.move_to(-6, 2); c.line_to(52, 14); c.line_to(-6, 20); c.close_path(); _fill(c, '#ff7a1a')   # carrot nose
        c.set_source_rgb(*rgb('#8a3a20')); c.set_line_width(2)
        for k in (12, 26, 40): c.move_to(k, 6 + k * 0.1); c.line_to(k + 2, 14 + k * 0.05); c.stroke()
        rrect(c, -78, 52, 156, 26, 13); _fill(c, '#d8282e')   # scarf
        rrect(c, 34, 60, 28, 70, 10); _fill(c, '#d8282e')
        c.set_source_rgb(*rgb('#f6f4f0'))
        for k in range(3): c.rectangle(-70 + k * 50, 52, 14, 26); c.fill()
        c.rectangle(34, 104, 28, 10); c.fill()
        rrect(c, -52, -112, 104, 56, 6); _fill(c, '#1e1c24')   # little black top hat
        rrect(c, -74, -64, 148, 16, 7); _fill(c, '#1e1c24')
        c.rectangle(-52, -78, 104, 12); _fill(c, '#c02830')
    elif kind == 'gift' and not behind:
        c.save(); c.arc(0, 0, 84, 0, 2 * math.pi); c.clip()
        c.set_source_rgba(*rgb('#2e9a48'), 0.9); c.rectangle(-82, 44, 164, 22); c.fill()   # ribbon band (below the face)
        c.restore()
        for sd in (-1, 1):   # bow on top
            c.save(); c.translate(sd * 30, -96); c.rotate(sd * 0.35); c.scale(38, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); _fill(c, '#2e9a48')
            c.save(); c.translate(sd * 30, -96); c.rotate(sd * 0.35); c.scale(18, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); _fill(c, '#1e6a30')
            c.move_to(sd * 6, -86); c.line_to(sd * 34, -48); c.line_to(sd * 18, -46); c.close_path(); _fill(c, '#2e9a48')
        c.arc(0, -90, 14, 0, 2 * math.pi); _fill(c, '#3ab05a')

def apply(kind):
    def draw_blob(c, t, x, y, mood, squash=0.0, R=86, skin=DEFAULT, sweat=True, dizzy=False, rot=0.0, gloop=None):
        if gloop is None: gloop = tuple(skin) == DEFAULT   # pass gloop=True when Gloop's skin is tinted (melt/freeze)
        if gloop:
            c.save(); c.translate(x, y); c.rotate(rot); c.scale(R / 86, R / 86); costume(c, t, kind, behind=True); c.restore()
            if kind == 'snowman': skin = SNOW_SKIN
        _orig_blob(c, t, x, y, mood, squash, R, skin, sweat, dizzy, rot)
        if gloop:
            c.save(); c.translate(x, y); c.scale(1 + squash, 1 - squash); c.rotate(rot); c.scale(R / 86, R / 86); costume(c, t, kind); c.restore()
    G.draw_blob = draw_blob
    def draw_claw(self, c, t):
        _orig_claw(self, c, t)
        p = self.claw_pos(t)
        if p is None: return
        x, y = p   # snow cap on the claw head + a tiny holly sprig
        c.set_source_rgb(*rgb('#f4f8fc')); c.move_to(x - 74, y - 30)
        for k in range(9): c.curve_to(x - 74 + k * 18.5 + 4, y - 58 - (k % 2) * 8, x - 74 + k * 18.5 + 14, y - 58, x - 74 + (k + 1) * 18.5, y - 34)
        c.line_to(x + 74, y - 26); c.line_to(x - 74, y - 26); c.close_path(); c.fill()
        for sd in (-1, 1):
            c.save(); c.translate(x + 40 + sd * 12, y - 52); c.rotate(sd * 0.5); c.scale(13, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); _fill(c, '#2e8a40')
        c.arc(x + 40, y - 50, 6, 0, 2 * math.pi); _fill(c, '#d8282e')
    G.Ending.draw_claw = draw_claw
    return draw_blob

def header_snow(c, t):
    """Light theme touch for the header: a few drifting snowflakes (call after END.header)."""
    c.set_source_rgba(1, 1, 1, 0.55)
    for k in range(16):
        sx = (k * 151 + 40 * math.sin(t * 0.8 + k)) % G.W; sy = (k * 67 + t * (24 + k % 4 * 8)) % (G.HEAD - 10) + 5
        c.arc(sx, sy, 3 + k % 3, 0, 2 * math.pi); c.fill()
