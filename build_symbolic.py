#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""ColorOS-style symbolic icons: rounded, one colour, drawn on a 16x16 grid.
Everything is a filled shape (no strokes), so GTK and GNOME Shell can both recolour it."""
import math, os
import trace_symbolic

W = 1.6     # line weight

def path(d, opacity=1, evenodd=False):
    extra = (f' fill-opacity="{opacity}"' if opacity < 1 else '') + (' fill-rule="evenodd"' if evenodd else '')
    return f'<path fill="#222222"{extra} d="{d}"/>'

def circle_d(x, y, r):
    return f'M{x - r:.2f} {y:.2f}a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 {-2 * r:.2f} 0Z'

def dot(x, y, r, o=1):
    return path(circle_d(x, y, r), o)

def ring(x, y, r, w=W, o=1):
    return path(circle_d(x, y, r + w / 2) + circle_d(x, y, r - w / 2), o, True)

def line(x1, y1, x2, y2, w=W, o=1):
    a = math.atan2(y2 - y1, x2 - x1)
    h = w / 2
    px, py = -math.sin(a) * h, math.cos(a) * h
    return path(f'M{x1 + px:.2f} {y1 + py:.2f}L{x2 + px:.2f} {y2 + py:.2f}'
                f'A{h} {h} 0 0 0 {x2 - px:.2f} {y2 - py:.2f}L{x1 - px:.2f} {y1 - py:.2f}'
                f'A{h} {h} 0 0 0 {x1 + px:.2f} {y1 + py:.2f}Z', o)

def chain(*pts, w=W, o=1):
    return ''.join(line(*a, *b, w=w, o=o) for a, b in zip(pts, pts[1:]))

def box_d(x, y, w, h, r):
    r = max(0, min(r, w / 2, h / 2))
    return (f'M{x + r:.2f} {y:.2f}h{w - 2 * r:.2f}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r:.2f}a{r} {r} 0 0 1 {-r} {r}'
            f'h{-(w - 2 * r):.2f}a{r} {r} 0 0 1 {-r} {-r}v{-(h - 2 * r):.2f}a{r} {r} 0 0 1 {r} {-r}Z')

def box(x, y, w, h, r=1.5, o=1):
    return path(box_d(x, y, w, h, r), o)

def frame(x, y, w, h, r=2.5, t=W, o=1):
    return path(box_d(x, y, w, h, r) + box_d(x + t, y + t, w - 2 * t, h - 2 * t, r - t), o, True)

def shape(*pts, o=1, w=1.2):
    """A filled polygon with rounded corners."""
    d = 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'
    return path(d, o) + chain(*pts, pts[0], w=w, o=o)

def arc(cx, cy, r, a0, a1, w=W, o=1):
    """Part of a ring with round ends; angles in degrees, clockwise from 3 o'clock."""
    def at(a, rad):
        return f'{cx + rad * math.cos(math.radians(a)):.2f} {cy + rad * math.sin(math.radians(a)):.2f}'
    out, inn, h = r + w / 2, r - w / 2, w / 2
    big = int(a1 - a0 > 180)
    return path(f'M{at(a0, out)}A{out} {out} 0 {big} 1 {at(a1, out)}A{h} {h} 0 0 1 {at(a1, inn)}'
                f'A{inn} {inn} 0 {big} 0 {at(a0, inn)}A{h} {h} 0 0 1 {at(a0, out)}Z', o)

def slash():
    return line(2.2, 2.2, 13.8, 13.8)

def icons():
    """(context, name, svg body) for every icon."""
    def status(name, *parts): return ('status', name, ''.join(parts))
    def action(name, *parts): return ('actions', name, ''.join(parts))
    def place(name, *parts): return ('places', name, ''.join(parts))
    def device(name, *parts): return ('devices', name, ''.join(parts))

    # Wi-Fi: a dot and three arcs, the missing strength dimmed
    def wifi(level):
        return ''.join([dot(8, 13, 1.5, 1 if level > 0 else .35)] +
                       [arc(8, 13, r, 225, 315, 1.7, 1 if level > i else .35) for i, r in ((1, 4.2), (2, 7.4), (3, 10.6))])
    for name, level in (('excellent', 4), ('good', 3), ('ok', 2), ('weak', 1), ('none', 0)):
        yield status(f'network-wireless-signal-{name}', wifi(level))
    yield status('network-wireless', wifi(4))
    yield status('network-wireless-offline', wifi(0), slash())
    yield status('network-wireless-disabled', wifi(0), slash())
    yield status('network-wired', frame(5, 1.5, 6, 5, 1.8), chain((8, 6.5), (8, 9)), chain((3.5, 11), (3.5, 9), (12.5, 9), (12.5, 11)),
                 box(1.5, 10.5, 4, 4), box(10.5, 10.5, 4, 4))

    rune = chain((4.3, 4.8), (11.5, 11), (8, 14.3), (8, 1.7), (11.5, 5), (4.3, 11.2))
    yield status('bluetooth', rune)
    yield status('bluetooth-active', rune)
    yield status('bluetooth-disabled', chain((8, 6), (8, 1.7), (11.5, 5), (9.8, 6.5)), chain((4.3, 11.2), (8, 8.2), (8, 14.3), (10, 12.4)), slash())

    speaker = shape((1.8, 6), (4, 6), (7.4, 3), (7.4, 13), (4, 10), (1.8, 10), w=1.4)
    waves = [arc(7.4, 8, r, -42, 42, 1.5) for r in (3, 5.4, 7.8)]
    for name, n in (('high', 3), ('medium', 2), ('low', 1)):
        yield status(f'audio-volume-{name}', speaker, *waves[:n], *[arc(7.4, 8, r, -42, 42, 1.5, .35) for r in (3, 5.4, 7.8)[n:]])
    yield status('audio-volume-muted', speaker, line(10, 6, 14, 10), line(14, 6, 10, 10))
    mic = [box(5.5, 1, 5, 9, 2.5), arc(8, 7.5, 5, 0, 180, 1.5), line(8, 12.5, 8, 14.8)]
    yield ('devices', 'audio-input-microphone', ''.join(mic))
    for name in ('high', 'medium', 'low'):
        yield status(f'microphone-sensitivity-{name}', *mic)
    yield status('microphone-sensitivity-muted', *mic, slash())
    yield status('microphone-disabled', *mic, slash())

    # battery: horizontal, rounded, filled to the level
    def battery(level, charging=False):
        out = [frame(.5, 3.8, 13.6, 8.4, 2.8, 1.3), box(14.7, 6.3, 1.2, 3.4, .6)]
        if level:
            out.append(box(2.6, 5.9, max(1.2, 9.4 * level / 100), 4.2, 1, .45 if charging else 1))
        if charging:
            out.append(shape((8.6, 4.8), (4.8, 8.5), (6.9, 8.5), (6, 11.2), (9.8, 7.5), (7.7, 7.5), w=.8))
        return out
    for level in range(0, 101, 10):
        yield status(f'battery-level-{level}', *battery(level))
        yield status(f'battery-level-{level}-charging', *battery(level, True))
        yield status(f'battery-level-{level}-plugged-in', *battery(level, True))
    yield status('battery-level-100-charged', *battery(100, True))

    moon = path('M6.6 1.7A6.6 6.6 0 1 0 14.3 9.4A5.3 5.3 0 0 1 6.6 1.7Z')
    yield status('night-light', moon)
    yield status('weather-clear-night', moon)
    yield status('dark-mode', ring(8, 8, 6, 1.5), path('M8 2a6 6 0 0 1 0 12Z'))
    yield status('display-brightness', dot(8, 8, 3.2), *[line(8 + 5.3 * math.cos(a), 8 + 5.3 * math.sin(a),
                 8 + 6.8 * math.cos(a), 8 + 6.8 * math.sin(a)) for a in (i * math.pi / 4 for i in range(8))])
    plane = shape((8, 1.5), (9, 3), (9, 6), (14.5, 9.5), (14.5, 10.5), (9, 9), (9, 12.3), (10.8, 13.8), (10.8, 14.5),
                  (8, 13.7), (5.2, 14.5), (5.2, 13.8), (7, 12.3), (7, 9), (1.5, 10.5), (1.5, 9.5), (7, 6), (7, 3), w=.8)
    yield status('airplane-mode', plane)
    bell = [path('M3 11.2V7a5 5 0 0 1 10 0v4.2l1 1.1a.6.6 0 0 1-.45 1H2.45a.6.6 0 0 1-.45-1Z'),
            arc(8, 13.2, 1.3, 20, 160, 1.3)]
    yield status('preferences-system-notifications', *bell)
    yield status('notifications-disabled', *bell, slash())

    gear = (ring(8, 8, 4.1, 2.4) + ''.join(line(8 + 5 * math.cos(a), 8 + 5 * math.sin(a), 8 + 6.3 * math.cos(a),
            8 + 6.3 * math.sin(a), 2.6) for a in (i * math.pi / 4 for i in range(8))))
    yield action('system-shutdown', arc(8, 8.6, 5.6, -55, 235, 1.8), line(8, 1.6, 8, 7.4, 1.8))
    yield action('system-lock-screen', frame(2.8, 6.8, 10.4, 7.8, 2.8), arc(8, 5, 3.2, 180, 360), line(4.8, 5, 4.8, 7),
                 line(11.2, 5, 11.2, 7), dot(8, 10.7, 1.3))
    yield action('system-search', ring(6.8, 6.8, 4.6, 1.8), line(10.4, 10.4, 14, 14, 1.8))
    yield action('emblem-system', gear)
    yield ('categories', 'preferences-system', gear)
    yield action('open-menu', *[line(2.5, y, 13.5, y, 1.7) for y in (3.8, 8, 12.2)])
    yield action('view-more', *[dot(8, y, 1.5) for y in (3, 8, 13)])
    yield action('go-previous', chain((10, 3), (5, 8), (10, 13), w=1.9))
    yield action('go-next', chain((6, 3), (11, 8), (6, 13), w=1.9))
    yield action('go-up', chain((3, 10), (8, 5), (13, 10), w=1.9))
    yield action('go-down', chain((3, 6), (8, 11), (13, 6), w=1.9))
    yield action('pan-start', chain((9.5, 4.5), (6, 8), (9.5, 11.5)))
    yield action('pan-end', chain((6.5, 4.5), (10, 8), (6.5, 11.5)))
    yield action('pan-up', chain((4.5, 9.5), (8, 6), (11.5, 9.5)))
    yield action('pan-down', chain((4.5, 6.5), (8, 10), (11.5, 6.5)))
    yield action('list-add', line(8, 2.8, 8, 13.2, 1.8), line(2.8, 8, 13.2, 8, 1.8))
    yield action('list-remove', line(2.8, 8, 13.2, 8, 1.8))
    yield action('window-close', line(4.2, 4.2, 11.8, 11.8), line(11.8, 4.2, 4.2, 11.8))
    yield action('window-minimize', line(4, 8, 12, 8))
    yield action('window-maximize', frame(3, 3, 10, 10, 3))
    yield action('window-restore', frame(3, 5, 8, 8, 2.5), chain((6, 3), (13, 3), (13, 10)))
    yield action('view-grid', *[box(x, y, 5.4, 5.4, 1.8) for x in (1.8, 8.8) for y in (1.8, 8.8)])
    yield action('view-list', *[dot(2.8, y, 1.2) for y in (3.8, 8, 12.2)], *[line(6.3, y, 14, y) for y in (3.8, 8, 12.2)])
    yield action('view-refresh', arc(8, 8, 5.4, 40, 330, 1.7), shape((14, 2), (14, 6.4), (9.8, 6.2)))
    yield action('sidebar-show', frame(1.2, 2.2, 13.6, 11.6, 3.2), box(3.5, 4.5, 3, 7, 1.2))
    yield action('edit-copy', frame(5, 5, 9.5, 9.5, 2.8), chain((2.5, 10), (2.5, 2.5), (10, 2.5)))
    trash = [line(2.2, 4, 13.8, 4), chain((6, 4), (6, 2), (10, 2), (10, 4)),
             chain((3.8, 4.5), (4.5, 14), (11.5, 14), (12.2, 4.5)), line(6.6, 7, 6.6, 11, 1.3), line(9.4, 7, 9.4, 11, 1.3)]
    yield action('edit-delete', *trash)
    yield place('user-trash', *trash)
    yield action('media-playback-start', shape((4.5, 3), (13, 8), (4.5, 13), w=2))
    yield action('media-playback-pause', box(3.5, 2.5, 3.4, 11, 1.5), box(9.1, 2.5, 3.4, 11, 1.5))
    yield action('media-playback-stop', box(3, 3, 10, 10, 2.8))
    yield action('media-skip-forward', shape((3, 3.5), (10, 8), (3, 12.5), w=1.6), line(13, 3, 13, 13, 1.8))
    yield action('media-skip-backward', shape((13, 3.5), (6, 8), (13, 12.5), w=1.6), line(3, 3, 3, 13, 1.8))

    yield place('user-home', chain((1.8, 7.6), (8, 2), (14.2, 7.6), w=1.8), chain((3.6, 7.5), (3.6, 14), (12.4, 14), (12.4, 7.5)),
                box(6.4, 9.6, 3.2, 4.6, 1))
    back = path('M1 4.4a2 2 0 0 1 2-2h3l1.8 1.8H13a2 2 0 0 1 2 2v.2H1Z')
    body_d = box_d(1, 5.6, 14, 8.4, 2.2)
    yield place('folder', back, path(body_d))
    def folder(hole):
        return (back, path(body_d + hole, 1, True))
    yield place('folder-documents', *folder(box_d(5, 8.3, 6, 1.1, .5) + box_d(5, 10.6, 4, 1.1, .5)))
    yield place('folder-download', *folder('M7.3 7.4h1.4v3l1.2-1.2 1 1L8 13l-2.9-2.8 1-1 1.2 1.2Z'))
    yield place('folder-pictures', *folder('M4.5 12.3 7 8.8l1.6 2 1-1.1 2 2.6Z' + circle_d(10.6, 8.4, .9)))
    yield place('folder-music', *folder(circle_d(6.8, 11.4, 1.4) + 'M8 7.6h2.8v1.3H9.2v2.5H8Z'))
    yield place('folder-videos', *folder('M6.3 7.6 11 9.8 6.3 12Z'))

    star = [(8 + r * math.cos(a), 8.4 + r * math.sin(a)) for a, r in
            ((math.radians(-90 + 36 * i), 6.4 if i % 2 == 0 else 3) for i in range(10))]
    yield status('starred', shape(*star, w=1.3))
    yield status('non-starred', chain(*star, star[0], w=1.3))
    yield action('document-open-recent', ring(8, 8, 6, 1.7), chain((8, 4.8), (8, 8), (10.4, 9.6)))
    yield device('computer', frame(1.2, 2, 13.6, 9.6, 2.6), line(8, 11.6, 8, 13.8), line(5, 14, 11, 14))
    yield device('drive-harddisk', frame(1.5, 3, 13, 10, 3), dot(11.5, 9.8, 1.1), line(4, 9.8, 7.5, 9.8))
    yield device('camera-photo', frame(1, 3.8, 14, 10, 3), ring(8, 8.8, 2.4, 1.4), box(5.2, 2.2, 5.6, 2.4, 1))
    yield device('input-keyboard', frame(.8, 3, 14.4, 10, 2.6, 1.4), *[dot(x, 6.4, .8) for x in (4, 6.7, 9.3, 12)],
                 line(5, 9.8, 11, 9.8, 1.4))

    # the Settings sidebar
    def panel(name, *parts): return ('categories', f'org.gnome.Settings-{name}', ''.join(parts))
    person = lambda x, y, s=1: dot(x, y, 2.6 * s) + box(x - 4.4 * s, y + 3.8 * s, 8.8 * s, 4.2 * s, 2.1 * s)
    monitor = frame(1.2, 2, 13.6, 9.6, 2.6) + line(8, 11.6, 8, 13.8) + line(5, 14, 11, 14)
    globe = (ring(8, 8, 6.2, 1.5)
             + line(2, 8, 14, 8, 1.3) + arc(12.2, 8, 7.4, 140, 220, 1.3) + arc(3.8, 8, 7.4, -40, 40, 1.3))
    yield panel('about', ring(8, 8, 6.2, 1.6), line(8, 7.4, 8, 11.2, 1.8), dot(8, 4.8, 1.1))
    yield panel('accessibility', dot(8, 2.6, 1.6), chain((2.5, 5.4), (8, 6.6), (13.5, 5.4)), line(8, 6.6, 8, 9.6, 2),
                chain((8, 9.6), (5.6, 14.2)), chain((8, 9.6), (10.4, 14.2)))
    yield panel('appearance', frame(1.5, 1.5, 13, 13, 4), path('M12.6 3.4 3.4 12.6Q5 13 6 13h5a2 2 0 0 0 2-2V6q0-1-.4-2.6Z'))
    yield panel('applications', *[box(x, y, 5.4, 5.4, 1.8) for x, y in ((1.8, 1.8), (1.8, 8.8), (8.8, 8.8))], ring(11.5, 4.5, 2.2, 1.4))
    yield panel('bluetooth', rune)
    yield panel('color', path('M8 1.2C10.5 4.4 13 7.4 13 9.8a5 5 0 0 1-10 0C3 7.400 5.5 4.400 8 1.200Z'))
    yield panel('display', monitor)
    yield panel('keyboard', frame(.8, 3, 14.4, 10, 2.6, 1.4), *[dot(x, 6.4, .8) for x in (4, 6.7, 9.3, 12)],
                line(5, 9.8, 11, 9.8, 1.4))
    yield panel('mouse', frame(3.5, 1, 9, 14, 4.5), line(8, 4, 8, 6.4))
    yield panel('mobile-network', *[line(x, 13.5, x, y, 2) for x, y in ((2.6, 11), (6.2, 8.4), (9.8, 5.6), (13.4, 2.5))])
    yield panel('multitasking', frame(1.2, 3, 9, 10, 2.6), box(11.6, 4.5, 3.2, 7, 1.4))
    yield panel('network', frame(5, 1.5, 6, 5, 1.8), chain((8, 6.5), (8, 9)), chain((3.5, 11), (3.5, 9), (12.5, 9), (12.5, 11)),
                box(1.5, 10.5, 4, 4), box(10.5, 10.5, 4, 4))
    yield panel('notifications', *bell)
    yield panel('online-accounts', ring(8, 8, 6.3, 1.5), dot(8, 6.3, 2.3), path('M3.9 12.5a4.6 3.6 0 0 1 8.2 0Q10.3 14.3 8 14.3T3.900 12.500Z'))
    yield panel('power', box(6, .8, 4, 2, .8), frame(3.8, 2.2, 8.4, 13, 2.8), box(5.8, 7, 4.4, 6.2, 1))
    yield panel('printers', frame(4.2, 1.2, 7.6, 5, 1.6, 1.4), path(box_d(1, 5, 14, 7.5, 2.4) + box_d(4.5, 9, 7, 4, .8), 1, True),
                frame(4.2, 8.8, 7.6, 6.2, 1.6, 1.4))
    yield panel('privacy', path('M8 .8 14 3v4.6c0 3.8-2.500 6.200-6 7.600-3.500-1.400-6-3.800-6-7.600V3Z'
                                + circle_d(8, 6.8, 1.9) + 'M7.200 8h1.6v3.200H7.200Z', 1, True))
    yield panel('region', globe)
    yield panel('search', ring(6.8, 6.8, 4.6, 1.8), line(10.4, 10.4, 14, 14, 1.8))
    yield panel('sharing', dot(3.5, 8, 2.3), dot(12, 3.2, 2.3), dot(12, 12.8, 2.3), line(3.5, 8, 12, 3.2, 1.3), line(3.5, 8, 12, 12.8, 1.3))
    yield panel('sound', speaker, *waves[:2])
    yield panel('system', gear)
    yield panel('time', ring(8, 8, 6.2, 1.6), chain((8, 4.6), (8, 8), (10.6, 9.6)))
    yield panel('users', person(6, 5), ring(11.8, 4.6, 1.6, 1.3), arc(11.5, 12.5, 3, 270, 360, 1.5))
    yield panel('wacom', frame(1, 2.5, 14, 11, 2.8), line(6, 10.5, 11, 5.5, 2))
    yield panel('wellbeing', path('M8 14.5C3.500 11.500 1.200 8.800 1.200 6a3.600 3.600 0 0 1 6.800-1.700A3.600 3.600 0 0 1 14.800 6c0 2.800-2.300 5.500-6.800 8.500Z'))

CONTEXTS = {'status': 'Status', 'actions': 'Actions', 'places': 'Places', 'devices': 'Devices', 'categories': 'Categories',
            'mimetypes': 'MimeTypes', 'emotes': 'Emotes', 'legacy': 'Legacy'}

def build(out):
    """Write the icons under out/symbolic and return the index.theme sections for them."""
    drawn, used = set(), set()
    for context, name, body in icons():
        os.makedirs(f'{out}/symbolic/{context}', exist_ok=True)
        open(f'{out}/symbolic/{context}/{name}-symbolic.svg', 'w').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">{body}</svg>\n')
        drawn.add(name)
        used.add(context)
    print(len(drawn), 'hand-drawn symbolic icons')
    used |= trace_symbolic.build(out, drawn)
    return [(f'symbolic/{c}', [f'[symbolic/{c}]', 'Size=16', 'MinSize=8', 'MaxSize=512', f'Context={ctx}',
                               'Type=Scalable', '']) for c, ctx in CONTEXTS.items() if c in used]
