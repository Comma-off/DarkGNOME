#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""Give every other symbolic icon on this system the rounded look: render the original, soften its
corners, make it a touch bolder and trace it back to a vector with potrace.

The results are derived from the installed themes, so they are built locally and not shipped."""
import glob, hashlib, io, os, re, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
import gi
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import Gio, GdkPixbuf
from PIL import Image, ImageFilter

S = 512
SOFTEN = 9          # corner rounding, in pixels of a 512 render (32 px = one grid unit)
BOLD = 108          # edge threshold of 255; below 128 makes shapes slightly heavier
CACHE = os.path.expanduser(f'~/.cache/coloros-theme/symbolic-{SOFTEN}-{BOLD}')
THEMES = ['/usr/share/icons/Adwaita', '/usr/share/icons/MoreWaita', '/usr/share/icons/hicolor']
# icons that programs carry inside themselves
BUNDLES = ['/usr/bin/gnome-control-center', '/usr/bin/nautilus', '/usr/share/gnome-shell/gnome-shell-icons.gresource',
           '/usr/lib64/libadwaita-1.so.0', '/usr/lib64/libgtk-4.so.1']

def app_logo(name):
    """Brand marks are left exactly as their owners drew them."""
    return re.match(r'(org|com|io|net|dev|app)\.', name) is not None and not name.startswith('org.gnome.Settings')

def sources():
    """name -> (context, svg bytes); the first place that has a name wins."""
    found = {}
    def add(path, name, data):
        if not name.endswith(('-symbolic', '-symbolic-rtl')) or name in found or app_logo(name):
            return
        folder = os.path.basename(os.path.dirname(path))
        # coloured parts carry meaning (warnings, errors); those stay as they are
        if folder == 'apps' and not name.startswith('org.gnome.Settings') or re.search(rb'class="[^"]*(warning|error|success|accent)', data):
            return
        found[name] = (folder if folder in ('actions', 'status', 'places', 'devices', 'categories', 'mimetypes',
                                            'emotes', 'legacy') else 'actions', data)
    for theme in THEMES:
        for path in sorted(glob.glob(f'{theme}/**/*.svg', recursive=True)):
            add(path, os.path.basename(path)[:-4], open(path, 'rb').read())
    for bundle in filter(os.path.exists, BUNDLES):
        for path in subprocess.run(['gresource', 'list', bundle], capture_output=True, text=True).stdout.split():
            if path.endswith('.svg') and '-symbolic' in path:
                data = subprocess.run(['gresource', 'extract', bundle, path], capture_output=True).stdout
                add(path, os.path.basename(path)[:-4], data)
    return found

def render(data):
    loader = GdkPixbuf.PixbufLoader()
    loader.connect('size-prepared', lambda l, w, h: l.set_size(*(round(v * S / max(w, h)) for v in (w, h))))
    loader.write(data); loader.close()
    ok, png = loader.get_pixbuf().save_to_bufferv('png', [], [])
    return Image.open(io.BytesIO(png)).convert('RGBA')

def outline(mask):
    """Black-and-white mask -> the <g> potrace draws for it, or ''."""
    if not mask.getbbox():
        return ''
    pbm = io.BytesIO()
    mask.point(lambda v: 0 if v else 255).convert('1').save(pbm, 'PPM')
    svg = subprocess.run(['potrace', '-s', '-t', '20', '-O', '0.4', '-o', '-', '-'],
                         input=pbm.getvalue(), capture_output=True, check=True).stdout.decode()
    group = re.search(r'<g transform="([^"]+)".*?>(.*?)</g>', svg, re.S)
    return f'<g transform="{group[1]}">{group[2]}</g>' if group else ''

def trace(data):
    im = render(data)
    side = max(im.size)
    alpha = Image.new('L', (side + 64, side + 64))
    alpha.paste(im.getchannel('A'), (32, 32))
    peak = alpha.getextrema()[1]
    if not peak:
        return None
    body = ''
    # symbolic icons dim parts with opacity: trace the dim and the solid parts separately
    for low, opacity in ((peak * .12, .35), (peak * .7, 1)):
        hard = alpha.point(lambda v: 255 if v > low else 0)
        soft = hard.filter(ImageFilter.GaussianBlur(SOFTEN)).point(lambda v: 255 if v > BOLD else 0)
        if opacity < 1 and not alpha.point(lambda v: 255 if low < v <= peak * .7 else 0).filter(ImageFilter.MinFilter(9)).getbbox():
            continue                                    # nothing is dimmed, only soft edges
        attr = f' fill-opacity="{opacity}"' if opacity < 1 else ''
        body += outline(soft).replace('<path ', f'<path fill="#222222"{attr} ')
    if not body:
        return None
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="32 32 {side} {side}">{body}</svg>\n')

def one(item):
    name, (context, data) = item
    cached = f'{CACHE}/{hashlib.sha1(data).hexdigest()}.svg'
    if not os.path.isfile(cached):
        try:
            svg = trace(data)
        except Exception as e:
            print('not traced', name, e); return None
        if not svg:
            return None
        open(cached, 'w').write(svg)
    return name, context, cached

def build(out, drawn):
    """Trace everything not in `drawn` into out/symbolic; returns the contexts used."""
    if not shutil.which('potrace'):
        print('potrace is not installed; other symbolic icons keep their original look')
        return set()
    os.makedirs(CACHE, exist_ok=True)
    todo = [(n[:-len('-symbolic')] if n.endswith('-symbolic') else n, v) for n, v in sources().items()]
    todo = [(n, v) for n, v in todo if n not in drawn]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        done = [r for r in pool.map(one, todo) if r]
    for name, context, cached in done:
        os.makedirs(f'{out}/symbolic/{context}', exist_ok=True)
        file = name if name.endswith('-symbolic-rtl') else f'{name}-symbolic'
        shutil.copyfile(cached, f'{out}/symbolic/{context}/{file}.svg')
    print(len(done), 'traced symbolic icons')
    return {context for _, context, _ in done}
