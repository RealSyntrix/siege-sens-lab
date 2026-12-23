# Makes the logo files: site/favicon.svg, site/apple-touch-icon.png and site/og.png (link preview).
# Needs: pip install cairocffi, and the Barlow Condensed Bold + Barlow SemiBold fonts installed.
import os, math, cairocffi as cairo
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
BG, PANEL, LINE, INK, MUTE, RED, FILL = '#0B1117', '#111A22', '#23313D', '#E8EEF2', '#9FB0BC', '#FF5A4E', '#E8352A'
rgb = lambda h, a=1: (int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255, a)

SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 34"><rect width="34" height="34" rx="6" fill="#0B1117"/><path d="M17 3.5 28.7 10.25v13.5L17 30.5 5.3 23.75v-13.5Z" fill="none" stroke="#E8352A" stroke-width="2.6"/><circle cx="17" cy="17" r="4.6" fill="none" stroke="#E8EEF2" stroke-width="2.4"/><path d="M17 8v5M17 21v5M8 17h5M21 17h5" stroke="#E8EEF2" stroke-width="2.4"/></svg>
'''
open(os.path.join(D, 'favicon.svg'), 'w').write(SVG)

def logo(c, cx, cy, s, bg=True):
    # hex crosshair, s = size of the 34-unit box
    k = s / 34
    c.save(); c.translate(cx - s / 2, cy - s / 2); c.scale(k, k)
    if bg:
        c.set_source_rgba(*rgb(BG)); c.rectangle(0, 0, 34, 34); c.fill()
    pts = [(17, 3.5), (28.7, 10.25), (28.7, 23.75), (17, 30.5), (5.3, 23.75), (5.3, 10.25)]
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    c.set_source_rgba(*rgb(FILL)); c.set_line_width(2.6); c.set_line_join(cairo.LINE_JOIN_MITER); c.stroke()
    c.set_source_rgba(*rgb(INK)); c.set_line_width(2.4)
    c.arc(17, 17, 4.6, 0, 2 * math.pi); c.stroke()
    for a, b in [((17, 8), (17, 13)), ((17, 21), (17, 26)), ((8, 17), (13, 17)), ((21, 17), (26, 17))]:
        c.move_to(*a); c.line_to(*b); c.stroke()
    c.restore()

# apple touch icon 180x180
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 180, 180); c = cairo.Context(s)
c.set_source_rgba(*rgb(BG)); c.paint(); logo(c, 90, 90, 150, bg=False)
s.write_to_png(os.path.join(D, 'apple-touch-icon.png'))

# link preview 1200x630
W, H = 1200, 630
s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
c.set_source_rgba(*rgb(BG)); c.paint()
c.set_source_rgba(0.56, 0.64, 0.69, 0.07); c.set_line_width(1)
for x in range(0, W, 40): c.move_to(x + .5, 0); c.line_to(x + .5, H)
for y in range(0, H, 40): c.move_to(0, y + .5); c.line_to(W, y + .5)
c.stroke()
def text(t, x, y, size, color, face='Barlow Condensed', bold=True, spacing=0):
    c.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); c.set_source_rgba(*rgb(color))
    for ch in t:
        c.move_to(x, y); c.show_text(ch); x += c.text_extents(ch)[4] + spacing
    return x
logo(c, 112, 112, 72, bg=False)
text('SIEGE SENS LAB', 164, 126, 40, INK, spacing=2.5)
text('// RAINBOW SIX SIEGE AIM TOOLKIT', 80, 236, 26, RED, spacing=4)
text('FIND YOUR PERFECT', 76, 340, 104, INK)
text('SIEGE SENS', 76, 444, 104, RED)
text('Aim test  ·  Sens calculator  ·  172 pro settings  ·  Sens converter', 80, 520, 30, MUTE, face='Barlow', bold=True)
text('siegesenslab.com', 80, 578, 28, INK, face='Barlow', bold=True)
# crosshair art on the right
c.set_source_rgba(*rgb(FILL)); c.arc(1010, 330, 34, 0, 2 * math.pi); c.fill()
c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4); c.arc(1010, 330, 13, 0, 2 * math.pi); c.stroke()
c.set_source_rgba(*rgb(RED)); c.set_line_width(3); c.set_dash([8, 10])
c.move_to(860, 420); c.curve_to(900, 370, 950, 335, 990, 332); c.stroke(); c.set_dash([])
c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND)
c.move_to(842, 438); c.line_to(860, 420); c.line_to(878, 438); c.stroke()
s.write_to_png(os.path.join(D, 'og.png'))
# 96px PNG and .ico versions of the favicon (Google wants a multiple of 48px)
import io
from PIL import Image
def icon(n):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s); c.scale(n / 34, n / 34)
    c.set_source_rgba(*rgb(BG)); r = 6
    c.new_sub_path(); c.arc(34 - r, r, r, -math.pi / 2, 0); c.arc(34 - r, 34 - r, r, 0, math.pi / 2); c.arc(r, 34 - r, r, math.pi / 2, math.pi); c.arc(r, r, r, math.pi, 1.5 * math.pi); c.close_path(); c.fill()
    logo(c, 17, 17, 34, bg=False)
    b = io.BytesIO(); s.write_to_png(b); b.seek(0); return Image.open(b).convert('RGBA')
icon(96).save(os.path.join(D, 'favicon-96.png'))
icon(48).save(os.path.join(D, 'favicon.ico'), sizes=[(48, 48), (32, 32), (16, 16)])
print('wrote favicon.svg, favicon-96.png, favicon.ico, apple-touch-icon.png, og.png')
