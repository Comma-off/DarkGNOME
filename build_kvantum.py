#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""ColorOS-Dark for Kvantum (Qt apps): flat, rounded, blue accent. All artwork is generated here."""
import os
from variant import LIGHT, NAME

OUT = os.environ.get('OUT', os.path.expanduser(f'~/.config/Kvantum/{NAME}'))

WINDOW, BASE, CARD, RAISED, HOVER, PRESS = '#111215', '#15161a', '#202126', '#2c2e35', '#383a43', '#444650'
POPUP, LINE, ACCENT, ACCENT_HI, ACCENT_LO = '#25262c', '#33353d', '#3d7eff', '#5590ff', '#2f66d6'
TEXT, DIM, NONE = '#eef0f4', '#8b8f99', None
ALT_BASE, SHADE, ARROW, BAR, BAR_HOT = '#1a1b20', '#08090b', '#c5c8d0', '#4b4e58', '#6b6f7b'
if LIGHT:
    WINDOW, BASE, CARD, RAISED, HOVER, PRESS = '#f4f5f8', '#ffffff', '#ffffff', '#e4e6ec', '#d9dce4', '#cbcfd9'
    POPUP, LINE, TEXT, DIM = '#ffffff', '#d5d8df', '#1c1d22', '#7a7e89'
    ALT_BASE, SHADE, ARROW, BAR, BAR_HOT = '#f6f7fa', '#9da1ac', '#4a4d57', '#b9bdc8', '#9a9ea8'

STATES = ('normal', 'focused', 'pressed', 'toggled')

# element: (corner radius or 0 for a plain fill, colour for normal, focused, pressed, toggled)
FRAMED = {
    'button':          (9, RAISED, HOVER, PRESS, ACCENT),
    'tbutton':         (9, NONE, HOVER, PRESS, RAISED),
    'lineedit':        (9, CARD, CARD, CARD, CARD),
    'common':          (9, NONE, NONE, NONE, NONE),
    'group':           (12, CARD, CARD, CARD, CARD),
    'focus':           (9, NONE, NONE, NONE, NONE),
    'tab':             (9, NONE, RAISED, PRESS, RAISED),
    'tabframe':        (12, CARD, CARD, CARD, CARD),
    'itemview':        (7, NONE, RAISED, ACCENT_LO, ACCENT),
    'header':          (0, CARD, RAISED, HOVER, RAISED),
    'menu':            (12, POPUP, POPUP, POPUP, POPUP),
    'menuitem':        (8, NONE, ACCENT, ACCENT, ACCENT),
    'menubaritem':     (7, NONE, ACCENT, ACCENT, ACCENT),
    'tooltip':         (8, POPUP, POPUP, POPUP, POPUP),
    'slider':          (3, LINE, LINE, LINE, ACCENT),
    'progress':        (4, LINE, LINE, LINE, LINE),
    'progress-pattern': (4, ACCENT, ACCENT, ACCENT, ACCENT),
    'scrollbarslider': (4, BAR, BAR_HOT, ACCENT, ACCENT),
    'scrollbargroove': (0, NONE, NONE, NONE, NONE),
    'toolbar':         (0, NONE, NONE, NONE, NONE),
    'menubar':         (0, NONE, NONE, NONE, NONE),
    'dock':            (0, NONE, NONE, NONE, NONE),
    'splitter':        (0, NONE, ACCENT_LO, ACCENT, ACCENT),
}

parts, cursor = [], [0, 0]

def place(w, h):
    """Every SVG object needs its own spot; Kvantum only looks at ids and bounding boxes."""
    if cursor[0] + w > 900:
        cursor[0], cursor[1] = 0, cursor[1] + 60
    x, y = cursor
    cursor[0] += w + 8
    return x, y

def obj(name, w, h, body):
    x, y = place(w, h)
    # the clear rectangle fixes the bounding box at exactly w x h
    parts.append(f'<g id="{name}" transform="translate({x},{y})">'
                 f'<rect width="{w}" height="{h}" fill="#000000" fill-opacity="0"/>{body}</g>')

def fill(d, colour, opacity=1):
    return f'<path d="{d}" fill="{colour}" fill-opacity="{opacity}"/>' if colour else ''

def framed(name, state, r, colour, border=None):
    """Nine pieces: an interior, four edges and four rounded corners."""
    key = f'{name}-{state}'
    obj(key, 24, 24, fill('M0 0H24V24H0Z', colour))
    s = r or 2
    corners = {'topleft': f'M0 {s}A{s} {s} 0 0 1 {s} 0V{s}Z', 'topright': f'M0 0A{s} {s} 0 0 1 {s} {s}H0Z',
               'bottomright': f'M{s} 0A{s} {s} 0 0 1 0 {s}V0Z', 'bottomleft': f'M{s} {s}A{s} {s} 0 0 1 0 0H{s}Z'}
    edges = {'top': (24, s), 'bottom': (24, s), 'left': (s, 24), 'right': (s, 24)}
    lines = {'top': 'M0 0H24V1.2H0Z', 'bottom': f'M0 {s - 1.2}H24V{s}H0Z',
             'left': 'M0 0H1.2V24H0Z', 'right': f'M{s - 1.2} 0H{s}V24H{s - 1.2}Z'}
    for side, (w, h) in edges.items():
        obj(f'{key}-{side}', w, h, fill(f'M0 0H{w}V{h}H0Z', colour) + (fill(lines[side], border) if border else ''))
    for side, d in corners.items():
        body = fill(d if r else f'M0 0H{s}V{s}H0Z', colour)
        if border and r:
            n, t = s - 1.2, 1.2      # a filled ring: a stroke would enlarge the bounding box
            ring = {'topleft': f'M0 {s}A{s} {s} 0 0 1 {s} 0V{t}A{n} {n} 0 0 0 {t} {s}Z',
                    'topright': f'M0 0A{s} {s} 0 0 1 {s} {s}H{n}A{n} {n} 0 0 0 0 {t}Z',
                    'bottomright': f'M{s} 0A{s} {s} 0 0 1 0 {s}V{n}A{n} {n} 0 0 0 {n} 0Z',
                    'bottomleft': f'M{s} {s}A{s} {s} 0 0 1 0 0H{t}A{n} {n} 0 0 0 {s} {n}Z'}[side]
            body += fill(ring, border)
        obj(f'{key}-{side}', s, s, body)

def stroke(d, colour, w=2):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def indicators():
    for state in STATES:
        hot = state != 'normal'
        edge = ACCENT_HI if hot else DIM
        on = ACCENT_HI if hot else ACCENT
        box = f'<rect x="1" y="1" width="14" height="14" rx="4.5" fill="{CARD}" stroke="{edge}" stroke-width="1.6"/>'
        full = f'<rect width="16" height="16" rx="5" fill="{on}"/>'
        obj(f'checkbox-{state}', 16, 16, box)
        obj(f'checkbox-checked-{state}', 16, 16, full + stroke('M4 8.3L6.8 11L12 5.3', '#ffffff'))
        obj(f'checkbox-tristate-{state}', 16, 16, full + stroke('M4.5 8H11.5', '#ffffff'))
        ring = f'<circle cx="8" cy="8" r="7" fill="{CARD}" stroke="{edge}" stroke-width="1.6"/>'
        dot = f'<circle cx="8" cy="8" r="8" fill="{on}"/><circle cx="8" cy="8" r="3.2" fill="#ffffff"/>'
        obj(f'radio-{state}', 16, 16, ring)
        obj(f'radio-checked-{state}', 16, 16, dot)
        ink = ACCENT_HI if state == 'pressed' else TEXT if hot else ARROW
        for way, d in (('down', 'M2 4L6 8L10 4'), ('up', 'M2 8L6 4L10 8'),
                       ('left', 'M8 2L4 6L8 10'), ('right', 'M4 2L8 6L4 10')):
            obj(f'arrow-{way}-{state}', 12, 12, stroke(d, ink, 1.7))
        obj(f'tree-plus-{state}', 12, 12, stroke('M4 2L8 6L4 10', ink, 1.7))
        obj(f'tree-minus-{state}', 12, 12, stroke('M2 4L6 8L10 4', ink, 1.7))
        knob = {'normal': '#eef0f4', 'focused': '#ffffff', 'pressed': '#cfe0ff', 'toggled': '#ffffff'}[state]
        obj(f'slidercursor-{state}', 22, 22, f'<circle cx="11" cy="11" r="9.5" fill="{knob}" stroke="{LINE}" stroke-width="1"/>'
            f'<circle cx="11" cy="11" r="4" fill="{ACCENT}"/>')
        obj(f'resize-grip-{state}', 12, 12, stroke('M3 11L11 3M7 11L11 7', DIM, 1.5))
        obj(f'splitter-grip-{state}', 4, 24, f'<rect x="1" y="4" width="2" height="16" rx="1" fill="{DIM}"/>')
    obj('menuitem-separator', 24, 3, f'<rect y="1" width="24" height="1" fill="{LINE}"/>')
    obj('header-separator', 3, 24, f'<rect x="1" y="4" width="1" height="16" fill="{LINE}"/>')
    obj('toolbar-separator', 5, 24, f'<rect x="2" y="3" width="1" height="18" fill="{LINE}"/>')
    obj('toolbar-handle', 8, 24, stroke('M3 6V18', DIM, 1.5))

def section(name, **keys):
    return f'[{name}]\n' + ''.join(f'{k.replace("__", ".")}={v}\n' for k, v in keys.items()) + '\n'

def frame(element, size, interior=None):
    return dict(frame='true', frame__element=element, frame__top=size, frame__bottom=size,
                frame__left=size, frame__right=size, interior='true', interior__element=interior or element)

def config():
    r = {name: spec[0] or 2 for name, spec in FRAMED.items()}
    colours = dict(text__normal__color=TEXT, text__focus__color=TEXT, text__press__color=TEXT,
                   text__toggle__color='#ffffff', text__shadow='false')
    margins = dict(text__margin=1, text__margin__top=1, text__margin__bottom=1, text__margin__left=2,
                   text__margin__right=2, text__iconspacing=6)
    out = section('%General', author='comma', comment='ColorOS-inspired flat theme', composite='true',
                  translucent_windows='false', blurring='false', popup_blurring='true', menu_shadow_depth=0,
                  tooltip_shadow_depth=0, scroll_width=8, scroll_arrows='false', scroll_min_extent=48,
                  transient_scrollbar='true', transient_groove='false', slider_width=6, slider_handle_width=20,
                  slider_handle_length=20, check_size=16, progressbar_thickness=8, spread_menuitems='false',
                  spread_progressbar='true', toolbutton_style=1, combo_menu='true', hide_combo_checkboxes='true',
                  left_tabs='false', joined_inactive_tabs='false', animate_states='true', tree_branch_line='false',
                  layout_spacing=6, layout_margin=8, merge_menubar_with_toolbar='true', scrollbar_in_view='true',
                  small_icon_size=16, large_icon_size=32, button_icon_size=16, toolbar_icon_size=22)
    out += section('GeneralColors', window__color=WINDOW, inactive__window__color=WINDOW, base__color=BASE,
                   inactive__base__color=BASE, alt__base__color=ALT_BASE, button__color=RAISED, light__color=PRESS,
                   mid__light__color=HOVER, dark__color=SHADE, mid__color=LINE, highlight__color=ACCENT,
                   inactive__highlight__color=ACCENT_LO, text__color=TEXT, window__text__color=TEXT,
                   button__text__color=TEXT, disabled__text__color='#6b6f7b', tooltip__text__color=TEXT,
                   highlight__text__color='#ffffff', link__color='#7aa7ff', link__visited__color='#b79cff',
                   progress__indicator__text__color='#ffffff')
    out += section('Hacks', respect_darkness='true' if not LIGHT else 'false', transparent_dolphin_view='false', iconless_pushbutton='false',
                   transparent_ktitle_label='true', normal_default_pushbutton='false')
    out += section('PanelButtonCommand', **frame('button', r['button']), indicator__element='arrow',
                   indicator__size=12, **colours, **margins)
    out += section('PanelButtonTool', inherits='PanelButtonCommand')
    out += section('ToolbarButton', inherits='PanelButtonCommand', frame__element='tbutton', interior__element='tbutton',
                   text__toggle__color=TEXT)
    out += section('DropDownButton', inherits='PanelButtonCommand')
    out += section('ComboBox', inherits='PanelButtonCommand')
    out += section('IndicatorSpinBox', inherits='PanelButtonCommand', indicator__size=10)
    out += section('RadioButton', inherits='PanelButtonCommand', frame='false', interior__element='radio')
    out += section('CheckBox', inherits='PanelButtonCommand', frame='false', interior__element='checkbox')
    out += section('LineEdit', inherits='PanelButtonCommand', **frame('lineedit', r['lineedit']))
    out += section('GenericFrame', inherits='PanelButtonCommand', **{**frame('common', r['common']), 'interior': 'false'})
    out += section('Focus', inherits='PanelButtonCommand', **frame('focus', r['focus']))
    out += section('GroupBox', inherits='GenericFrame', **frame('group', r['group']))
    out += section('Tab', inherits='PanelButtonCommand', **frame('tab', r['tab']), text__toggle__color=TEXT)
    out += section('TabFrame', inherits='PanelButtonCommand', **frame('tabframe', r['tabframe']))
    out += section('ToolboxTab', inherits='PanelButtonCommand')
    out += section('TreeExpander', inherits='PanelButtonCommand', indicator__element='tree', indicator__size=12)
    out += section('IndicatorArrow', indicator__element='arrow', indicator__size=12)
    out += section('ItemView', inherits='PanelButtonCommand', **frame('itemview', r['itemview']))
    out += section('HeaderSection', inherits='PanelButtonCommand', **frame('header', r['header']))
    out += section('Toolbar', inherits='PanelButtonCommand', frame='false', interior='false')
    out += section('MenuBar', inherits='PanelButtonCommand', frame='false', interior='false')
    on_accent = dict(text__focus__color='#ffffff', text__press__color='#ffffff')
    out += section('MenuBarItem', inherits='PanelButtonCommand', **frame('menubaritem', r['menubaritem']), **on_accent)
    out += section('Menu', inherits='PanelButtonCommand', **frame('menu', r['menu']))
    out += section('MenuItem', inherits='PanelButtonCommand', **frame('menuitem', r['menuitem']),
                   indicator__element='arrow', **on_accent)
    out += section('ToolTip', inherits='PanelButtonCommand', **frame('tooltip', r['tooltip']))
    out += section('Slider', inherits='PanelButtonCommand', **frame('slider', r['slider']))
    out += section('SliderCursor', inherits='PanelButtonCommand', frame='false', interior__element='slidercursor')
    out += section('Progressbar', inherits='PanelButtonCommand', **frame('progress', r['progress']),
                   text__bold='true')
    out += section('ProgressbarContents', inherits='PanelButtonCommand',
                   **frame('progress-pattern', r['progress-pattern']))
    out += section('Scrollbar', inherits='PanelButtonCommand', indicator__size=10)
    out += section('ScrollbarSlider', inherits='PanelButtonCommand',
                   **frame('scrollbarslider', r['scrollbarslider']))
    out += section('ScrollbarGroove', inherits='PanelButtonCommand', frame='false', interior='false')
    out += section('Splitter', inherits='PanelButtonCommand', **frame('splitter', r['splitter']),
                   indicator__element='splitter-grip', indicator__size=24)
    out += section('SizeGrip', indicator__element='resize-grip', indicator__size=12)
    out += section('Dock', inherits='PanelButtonCommand', frame='false', interior='false')
    out += section('DockTitle', inherits='PanelButtonCommand', frame='false', interior='false', text__bold='true')
    out += section('TitleBar', inherits='PanelButtonCommand', frame='false', interior='false', text__bold='true')
    out += section('Window', interior='false')
    return out

def main():
    for name, (r, *colours) in FRAMED.items():
        for state, colour in zip(STATES, colours):
            border = None
            if name == 'lineedit':
                border = LINE if state == 'normal' else ACCENT
            elif name in ('menu', 'tooltip', 'common', 'tabframe'):
                border = LINE
            elif name == 'focus':
                border = ACCENT
            framed(name, state, r, colour, border)
    indicators()
    os.makedirs(OUT, exist_ok=True)
    open(f'{OUT}/{NAME}.svg', 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{cursor[1] + 60}">\n' + '\n'.join(parts) + '\n</svg>\n')
    open(f'{OUT}/{NAME}.kvconfig', 'w').write(config())
    print('kvantum ->', OUT)

if __name__ == '__main__':
    main()
