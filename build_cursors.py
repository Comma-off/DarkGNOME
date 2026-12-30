#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""Build the ColorOS-Cursor theme: flat rounded cursors drawn as SVG, written as XCursor."""
import io, math, os, struct
import gi
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf
from PIL import Image

OUT = os.environ.get('OUT', os.path.expanduser('~/.local/share/icons/ColorOS-Cursor'))
FILL, EDGE, BLUE = '#1f2024', '#ffffff', '#4e91ff'
SIZES = [24, 32, 48, 64, 96]          # nominal
SCALE = 0.85                          # image size relative to nominal; smaller = smaller cursor

def solid(d, fill=FILL):
    """A shape with the white outline around it."""
    return (f'<path d="{d}" fill="none" stroke="{EDGE}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="{fill}" stroke="{fill}" stroke-width=".6" stroke-linejoin="round"/>')

def line(d, w=2.6, colour=FILL):
    """A rounded stroke with the white outline around it."""
    a = f'fill="none" stroke-linecap="round" stroke-linejoin="round" d="{d}"'
    return f'<path {a} stroke="{EDGE}" stroke-width="{w + 2.8}"/><path {a} stroke="{colour}" stroke-width="{w}"/>'

def rot(deg, body, c=16):
    return f'<g transform="rotate({deg} {c} {c})">{body}</g>'

ARROW = solid('M5 4 L5 24.5 L10.6 19.6 L14.2 27.6 L18.8 25.5 L15.2 17.8 L22.8 17.4 Z')
HAND = solid('M11.5 5.5 a2.3 2.3 0 0 1 4.6 0 V14 l1.2-.2 a2 2 0 0 1 3.9 .2 a2 2 0 0 1 3.6 .9 '
             'a1.9 1.9 0 0 1 3 1.6 V21 c0 4.6-3 7.5-7.6 7.5 h-2 c-2.6 0-4.300-1.200-5.800-3.400 '
             'L7.800 19.300 a2.100 2.100 0 0 1 3.300-2.600 l.4 .5 Z')
OPEN = solid('M10 9 a2 2 0 0 1 4 0 V15 V7 a2 2 0 0 1 4 0 V15 V8 a2 2 0 0 1 4 0 V16 V11 a2 2 0 0 1 4 0 '
             'V20 c0 5-3 8.500-8 8.500 c-3.500 0-5.500-1.500-7.500-4.500 L6.500 18.500 a2 2 0 0 1 3.200-2.300 l.3 .4 Z')
SHUT = solid('M10 14 a2 2 0 0 1 4 0 a2 2 0 0 1 4 0 a2 2 0 0 1 4 .5 a2 2 0 0 1 4 .5 V20 c0 5-3 8-8 8 '
             'c-4 0-8-2.500-8.500-7 c-.3-3 .500-4.500 2.500-4.500 Z')
DOUBLE = solid('M3 16 L9.5 9.5 V14 H22.5 V9.5 L29 16 L22.5 22.5 V18 H9.5 V22.5 Z')
MOVE = solid('M16 2.5 L21.500 8.500 H18 V14 H23.500 V10.500 L29.500 16 L23.500 21.500 V18 H18 V23.500 H21.500 L16 29.500 '
             'L10.500 23.500 H14 V18 H8.500 V21.500 L2.500 16 L8.500 10.500 V14 H14 V8.500 H10.500 Z')
SPLIT = (solid('M3.5 16 L9 10.5 V21.5 Z') + solid('M28.5 16 L23 10.5 V21.5 Z')
         + line('M16 6 V26') + line('M10 16 H14') + line('M18 16 H22'))

def ring(cx, cy, r, turn, w):
    c = 2 * math.pi * r
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EDGE}" stroke-width="{w + 2.4}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{FILL}" stroke-width="{w}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BLUE}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-dasharray="{c * .32} {c}" transform="rotate({turn} {cx} {cy})"/>')

def badge(glyph, colour=BLUE):
    return (f'<circle cx="23.5" cy="23.5" r="7" fill="{colour}" stroke="{EDGE}" stroke-width="1.6"/>'
            f'<g fill="none" stroke="{EDGE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>')

def lens(sign):
    return (line('M19 19 L27 27', 3.4)
            + f'<circle cx="13" cy="13" r="8.5" fill="{FILL}" stroke="{EDGE}" stroke-width="1.8"/>'
            + f'<path d="{sign}" stroke="{EDGE}" stroke-width="2.2" stroke-linecap="round"/>')

IBEAM = line('M11.5 6 C14 6 16 7 16 9 C16 7 18 6 20.5 6 M16 9 V23 M11.5 26 C14 26 16 25 16 23 C16 25 18 26 20.5 26', 2.2)
NO = (f'<circle cx="16" cy="16" r="10" fill="none" stroke="{EDGE}" stroke-width="6.4"/>'
      f'<circle cx="16" cy="16" r="10" fill="none" stroke="#f2525a" stroke-width="3.6"/>'
      + line('M9.5 9.5 L22.5 22.5', 3.4, '#f2525a'))

# name: (frames, hotspot on the 32 grid, other names that mean the same)
C = {
    'default': ([ARROW], (5, 4), 'left_ptr arrow top_left_arrow'),
    'pointer': ([HAND], (14, 5), 'hand hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106'),
    'grab': ([OPEN], (16, 15), 'openhand'),
    'grabbing': ([SHUT], (16, 17), 'closedhand dnd-move dnd-none fcf21c00b30f7e3f83fe0dfd12e71cff'),
    'text': ([IBEAM], (16, 16), 'xterm ibeam'),
    'vertical-text': ([rot(90, IBEAM)], (16, 16), ''),
    'wait': ([ring(16, 16, 9, a, 3.6) for a in range(0, 360, 15)], (16, 16), 'watch'),
    'progress': ([ARROW + ring(23.5, 23.5, 5, a, 2.8) for a in range(0, 360, 15)], (5, 4),
                 'left_ptr_watch half-busy 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599'),
    'crosshair': ([line('M16 4 V12 M16 20 V28 M4 16 H12 M20 16 H28', 2)], (16, 16), 'cross tcross'),
    'cell': ([solid('M13 5 H19 V13 H27 V19 H19 V27 H13 V19 H5 V13 H13 Z')], (16, 16), 'plus'),
    'move': ([MOVE], (16, 16), 'fleur size_all all-scroll'),
    'ew-resize': ([DOUBLE], (16, 16), 'e-resize w-resize size_hor sb_h_double_arrow h_double_arrow left_side right_side'),
    'ns-resize': ([rot(90, DOUBLE)], (16, 16), 'n-resize s-resize size_ver sb_v_double_arrow v_double_arrow top_side bottom_side'),
    'nwse-resize': ([rot(45, DOUBLE)], (16, 16), 'nw-resize se-resize size_fdiag top_left_corner bottom_right_corner bd_double_arrow'),
    'nesw-resize': ([rot(-45, DOUBLE)], (16, 16), 'ne-resize sw-resize size_bdiag top_right_corner bottom_left_corner fd_double_arrow'),
    'col-resize': ([SPLIT], (16, 16), 'split_h'),
    'row-resize': ([rot(90, SPLIT)], (16, 16), 'split_v'),
    'not-allowed': ([NO], (16, 16), 'crossed_circle forbidden circle X_cursor pirate'),
    'no-drop': ([ARROW + badge('<path d="M20.5 26.5 L26.5 20.5"/>', '#f2525a')], (5, 4), 'dnd-no-drop'),
    'help': ([ARROW + badge('<path d="M21.500 21.500 a2 2 0 1 1 2 2.200 v.8 M23.500 27.200 v.1"/>')], (5, 4),
             'question_arrow whats_this left_ptr_help'),
    'copy': ([ARROW + badge('<path d="M23.5 20.5 V26.5 M20.5 23.5 H26.5"/>', '#2bbf6a')], (5, 4), 'dnd-copy'),
    'alias': ([ARROW + badge('<path d="M21 26 L26 21 M22 21 H26 V25"/>')], (5, 4), 'link dnd-link'),
    'context-menu': ([ARROW + badge('<path d="M20.500 21 H26.500 M20.500 23.500 H26.500 M20.500 26 H26.500"/>')], (5, 4), ''),
    'zoom-in': ([lens('M9 13 H17 M13 9 V17')], (13, 13), ''),
    'zoom-out': ([lens('M9 13 H17')], (13, 13), ''),
    'color-picker': ([line('M6 26 L18 14', 3) + solid('M17 9 L20 12 L24 8 a2.800 2.800 0 0 0-4-4 L16 8 Z M15 9 L23 17')], (6, 26), ''),
    'up-arrow': ([solid('M16 3 L25 14 H19 V28 H13 V14 H7 Z')], (16, 3), 'center_ptr'),
}

def render(body, px):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 32 32">{body}</svg>'
    loader = GdkPixbuf.PixbufLoader()
    loader.write(svg.encode()); loader.close()
    ok, data = loader.get_pixbuf().save_to_bufferv('png', [], [])
    return Image.open(io.BytesIO(data)).convert('RGBA')

def xcursor(path, frames, hot):
    images = []
    for size in SIZES:
        px = round(size * SCALE)
        for body in frames:
            r, g, b, a = render(body, px).convert('RGBa').split()   # premultiplied
            raw = Image.merge('RGBA', (b, g, r, a)).tobytes()       # ARGB little-endian
            images.append((size, px, round(hot[0] * px / 32), round(hot[1] * px / 32),
                           40 if len(frames) > 1 else 0, raw))
    pos = 16 + 12 * len(images)
    toc, chunks = b'', b''
    for size, px, x, y, delay, raw in images:
        toc += struct.pack('<III', 0xfffd0002, size, pos)
        chunk = struct.pack('<9I', 36, 0xfffd0002, size, 1, px, px, x, y, delay) + raw
        chunks += chunk
        pos += len(chunk)
    open(path, 'wb').write(struct.pack('<4sIII', b'Xcur', 16, 0x10000, len(images)) + toc + chunks)

def main():
    os.makedirs(OUT + '/cursors', exist_ok=True)
    for name, (frames, hot, aliases) in C.items():
        xcursor(f'{OUT}/cursors/{name}', frames, hot)
        for alias in aliases.split():
            if not os.path.lexists(f'{OUT}/cursors/{alias}'):
                os.symlink(name, f'{OUT}/cursors/{alias}')
    open(OUT + '/index.theme', 'w').write('[Icon Theme]\nName=ColorOS-Cursor\nComment=Flat rounded cursors\n')
    print(len(C), 'cursors ->', OUT)

if __name__ == '__main__':
    main()
