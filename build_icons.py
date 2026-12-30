#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""Build the ColorOS-Dark icon theme from each installed app's own icon.
Re-run after installing apps. Tweak the tables below and re-run to change looks."""
import configparser, datetime, glob, io, os, re
import numpy as np
import gi
gi.require_version('Gtk', '4.0'); gi.require_version('GdkPixbuf', '2.0')
from gi.repository import Gtk, GdkPixbuf
from PIL import Image, ImageChops, ImageDraw, ImageOps, ImageEnhance, ImageFilter
from build_files import file_icons, trash
import build_symbolic
from variant import LIGHT, NAME

HOME = os.path.expanduser('~')
OUT = os.environ.get('OUT', f'{HOME}/.local/share/icons/{NAME}')
S = 512                      # master size
SIZES = [16, 24, 32, 48, 64, 96, 128, 256, 512]

# --- look ---------------------------------------------------------------
BG_COLOUR = (231, 234, 241) if LIGHT else (17, 18, 22)
FLAT_COLOURS = 8             # colours kept in an app's own artwork
KEEP_GRADIENTS = {'a'}       # Antigravity's hard-edged rainbow bands
CORNER = 0.24                # corner radius as a share of the tile; 0.5 = circle
MARGIN = 0.005               # transparent padding around the tile
GLYPH = 0.70                 # source icon size relative to the tile

# --- per-app treatment --------------------------------------------------
# Solid tiles with a light logo: keep only the logo, paint it in the brand colour.
EXTRACT = {
    'claude-desktop': ((232, 137, 104), (210, 108, 76)),
    'org.telegram.desktop': ((55, 190, 240), (28, 140, 210)),
    'viber': ((155, 130, 255), (115, 96, 242)),
    'mawgram': ((225, 200, 205), (185, 160, 166)),
    'io.github.tasks.Tasks': ((90, 180, 255), (30, 115, 230)),
}
# Artwork that should fill the whole squircle (scale > 1 crops its own border).
FULL = {'antigravity-ide': 1.0, 'pcvalley': 1.12, 'sung': 1.1, 'kvantum': 1.08,
        'steam_icon_1501430': 1.0, 'steam_icon_4150720': 1.0}
# Per-app glyph size overrides.
SCALE = {'btop': 0.64, 'filezilla': 0.64}
# Discord's logo (dark background) for Discord-family clients.
DISCORD_NAMES = ['org.equicord.equibop', 'equibop', 'dev.vencord.Vesktop', 'vesktop',
                 'discord', 'com.discordapp.Discord', 'discord-canary', 'discord-ptb']
# Our own drawings in drawn/<icon-name>.svg replace the app's artwork.
DRAWN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drawn')
DISCORD_SRC = '/usr/share/icons/MoreWaita/symbolic/apps/discord-symbolic.svg'
ALIASES = {'vscode': ['code', 'com.visualstudio.code'], 'firefox': ['org.mozilla.firefox'],
           'org.telegram.desktop': ['telegram', 'telegram-desktop'],
           'steam': ['com.valvesoftware.Steam']}

def rounded_square():
    big = Image.new('L', (S * 4, S * 4))
    m = S * 4 * MARGIN
    ImageDraw.Draw(big).rounded_rectangle([m, m, S * 4 - m, S * 4 - m], (S * 4 - 2 * m) * CORNER, fill=255)
    return big.resize((S, S), Image.LANCZOS)
MASK = rounded_square()

def vgrad(top, bottom, size=S):
    t = np.linspace(0, 1, size)[:, None, None]
    col = np.array(top) * (1 - t) + np.array(bottom) * t
    return Image.fromarray(np.repeat(col, size, 1).astype(np.uint8)).convert('RGBA')

BG = Image.new('RGBA', (S, S), BG_COLOUR + (255,))
BG.putalpha(MASK)

# Light variant: these apps get a coloured tile with a white logo instead of the pale one.
# name: (tile colour, colour in our drawing that turns white, or None)
LIGHT_TILES = {
    'org.gnome.Settings': ((134, 140, 154), None),
    'org.gnome.Snapshot': ((112, 118, 132), None),
    'org.gnome.Calculator': ((74, 78, 90), None),
    'org.gnome.clocks': ((43, 45, 52), None),
    'org.gnome.Weather': ((52, 150, 245), None),
    'com.mitchellh.ghostty': ((55, 84, 224), None),
    'steam': ((27, 56, 104), '#2f8ef0'),
    'filezilla': ((240, 58, 70), '#f03a46'),
}
DISCORD_TILE = (88, 101, 242)
# drawings that fill the tile: black paper with white ink, the reverse in light mode
PAPER = {'org.gnome.Calendar', 'org.gnome.TextEditor'}
OUTLINE = 100                 # strength of the dark edge on light icons, of 255

def tile_bg(colour):
    im = Image.new('RGBA', (S, S), colour + (255,))
    im.putalpha(MASK)
    return im

def outlined(im):
    """Light variant only: a slight dark edge around the icon's own shape."""
    if not LIGHT:
        return im
    alpha = im.getchannel('A')
    k = max(im.size) / S
    solid = alpha.point(lambda v: 255 if v > 128 else 0)
    padded = ImageOps.expand(solid, 8, 0)                     # so edges at the border count too
    inner = padded.filter(ImageFilter.MinFilter(2 * max(1, round(7 * k)) + 1))
    ring = ImageChops.subtract(padded, inner).crop((8, 8, 8 + im.width, 8 + im.height))
    edge = Image.new('RGBA', im.size, (30, 36, 58, 0))
    edge.putalpha(ImageChops.multiply(ring, alpha).point(lambda v: v * OUTLINE // 255))
    out = Image.alpha_composite(im, edge)
    out.putalpha(alpha)
    return out

def on_tile(glyph, colour):
    out = Image.alpha_composite(tile_bg(colour), shadowed(glyph))
    out.putalpha(MASK)
    return out

def white(glyph):
    out = Image.new('RGBA', glyph.size, (255, 255, 255, 255))
    out.putalpha(glyph.getchannel('A'))
    return out

def load(path, size=1024):
    pb = GdkPixbuf.Pixbuf.new_from_file_at_size(path, size, size)
    ok, data = pb.save_to_bufferv('png', [], [])
    return Image.open(io.BytesIO(data)).convert('RGBA')

def fit(im, box):
    box_px = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
    if box_px: im = im.crop(box_px)
    k = box / max(im.size)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)

def centred(layer):
    c = Image.new('RGBA', (S, S))
    c.paste(layer, ((S - layer.width) // 2, (S - layer.height) // 2), layer)
    return c

# --- cartoon colours ----------------------------------------------------
SATURATION = 1.68            # 1 = the original colours
BRIGHTNESS = 1.09

def vivid(im):
    alpha = im.getchannel('A')
    rgb = ImageEnhance.Color(im.convert('RGB')).enhance(SATURATION)
    out = ImageEnhance.Brightness(rgb).enhance(BRIGHTNESS).convert('RGBA')
    out.putalpha(alpha)
    return out

def shadowed(glyph):
    """Light variant only: a soft shadow so white shapes stay visible."""
    if not LIGHT:
        return glyph
    soft = Image.new('RGBA', glyph.size, (30, 40, 70, 0))
    soft.putalpha(glyph.getchannel('A').point(lambda v: v * 80 // 255))
    under = Image.new('RGBA', glyph.size)
    under.paste(soft, (0, 7))
    return Image.alpha_composite(under.filter(ImageFilter.GaussianBlur(11)), glyph)

def compose(glyph):
    out = Image.alpha_composite(BG, shadowed(vivid(glyph)))
    out.putalpha(MASK)
    return out

def flat_svg(path):
    """A drawing with every gradient replaced by the average of its colours."""
    svg = open(path).read()
    today = datetime.date.today()               # for the Calendar icon
    svg = svg.replace('{weekday}', today.strftime('%a').upper()).replace('{day}', str(today.day))
    bg, inked = BG_COLOUR, None
    tile = LIGHT and LIGHT_TILES.get(os.path.basename(path)[:-4])
    if tile:
        bg, inked = tile
    if LIGHT and os.path.basename(path)[:-4] in PAPER:
        svg = svg.replace('#ffffff', '#17181c').replace('#101114', '#fbfbfd')
    if inked:                                   # this colour turns white on its tile
        svg = svg.replace(inked, '#ffffff')
    svg = svg.replace('#26282e', '#%02x%02x%02x' % bg)          # cut-outs match the tile
    for gid, body in re.findall(r'<linearGradient id="([^"]+)"[^>]*>(.*?)</linearGradient>', svg, re.S):
        stops = re.findall(r'stop-color="#([0-9a-fA-F]{6})"', body)
        if gid in KEEP_GRADIENTS or not stops:
            continue
        mean = [sum(int(c[i:i + 2], 16) for c in stops) // len(stops) for i in (0, 2, 4)]
        svg = svg.replace(f'url(#{gid})', '#%02x%02x%02x' % tuple(mean))
    return svg

def load_svg(svg, size=S):
    loader = GdkPixbuf.PixbufLoader()
    loader.set_size(size, size)
    loader.write(svg.encode()); loader.close()
    ok, data = loader.get_pixbuf().save_to_bufferv('png', [], [])
    return Image.open(io.BytesIO(data)).convert('RGBA')

def flatten(im):
    """Collapse the shading in an app's own artwork into a few solid colours."""
    alpha = im.getchannel('A')
    px = np.array(im)
    solid = px[px[..., 3] > 200][:, :3]
    if not len(solid):
        return im
    sample = Image.fromarray(solid[::max(1, len(solid) // 60000)][None])
    pal = sample.quantize(FLAT_COLOURS, Image.Quantize.MEDIANCUT, kmeans=4)
    out = im.convert('RGB').filter(ImageFilter.MedianFilter(9)).quantize(
        palette=pal, dither=Image.Dither.NONE).convert('RGBA')
    out.putalpha(alpha)
    return out

def extract_light(im, colours):
    a = np.array(im, float)
    white = np.clip((a[..., :3].min(2) - 150) / 70, 0, 1) * a[..., 3]
    m = Image.fromarray(white.astype(np.uint8))
    box = m.point(lambda v: 255 if v > 128 else 0).getbbox()
    m = m.crop(box)
    mid = tuple((a + b) // 2 for a, b in zip(*colours))
    g = vgrad(mid, mid, size=max(m.size)).crop((0, 0, *m.size))
    g.putalpha(m)
    return g

def render(name, path):
    drawn = f'{DRAWN}/{name}.svg'
    if os.path.exists(drawn):
        art = load_svg(flat_svg(drawn))
        if LIGHT and name in LIGHT_TILES:
            return on_tile(vivid(art), LIGHT_TILES[name][0])
        return compose(art)
    im = load(path)
    if name in FULL:
        k = int(S * (1 - 2 * MARGIN) * FULL[name])
        side = min(im.size)
        im = im.crop(((im.width - side) // 2, (im.height - side) // 2,
                      (im.width + side) // 2, (im.height + side) // 2)).resize((k, k), Image.LANCZOS)
        out = Image.alpha_composite(BG, centred(vivid(im)))
        out.putalpha(MASK)
        return out
    tile = S * (1 - 2 * MARGIN)
    if name in EXTRACT:
        if LIGHT:
            top, bottom = EXTRACT[name]
            glyph = white(fit(extract_light(im, EXTRACT[name]), int(tile * 0.66)))
            return on_tile(centred(glyph), tuple((a + b) // 2 for a, b in zip(top, bottom)))
        return compose(centred(fit(extract_light(im, EXTRACT[name]), int(tile * 0.66))))
    return compose(centred(fit(flatten(im), int(tile * SCALE.get(name, GLYPH)))))

def discord():
    im = load(DISCORD_SRC)
    g = Image.new('RGBA', (1024, 1024), (88, 101, 242, 255))
    g.putalpha(im.getchannel('A'))
    if LIGHT:
        return on_tile(centred(fit(white(g), int(S * 0.68))), DISCORD_TILE)
    return compose(centred(fit(g, int(S * 0.68))))

def app_sources():
    dirs = ['/usr/share/applications', HOME + '/.local/share/applications',
            '/var/lib/flatpak/exports/share/applications',
            HOME + '/.local/share/flatpak/exports/share/applications']
    theme = Gtk.IconTheme()
    theme.set_theme_name('hicolor')   # the app's original artwork, not the current theme
    theme.set_search_path([HOME + '/.local/share/icons', '/var/lib/flatpak/exports/share/icons',
                           HOME + '/.local/share/flatpak/exports/share/icons',
                           '/usr/share/icons', '/usr/share/pixmaps'])
    # fallback for names no app ships itself (Qt/KDE settings tools)
    others = []
    for t in ('breeze', 'Papirus', 'Adwaita'):
        other = Gtk.IconTheme(); other.set_theme_name(t)
        other.set_search_path(['/usr/share/icons'])
        others.append(other)
    found = {}
    for d in dirs:
        for f in glob.glob(d + '/*.desktop'):
            c = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                c.read(f); e = c['Desktop Entry']
            except (configparser.Error, KeyError, UnicodeError):
                continue
            n = e.get('Icon')
            if not n or n.startswith('/') or e.get('NoDisplay') == 'true':
                continue
            for t in [theme] + others:
                i = t.lookup_icon(n, None, 512, 1, Gtk.TextDirection.NONE, 0)
                p = i.get_file() and i.get_file().get_path()
                if p and 'image-missing' not in p and '-symbolic' not in p:
                    found[n] = p
                    break
    return found

def save(im, context, name):
    im = outlined(im)
    for s in SIZES:
        d = f'{OUT}/{s}x{s}/{context}'
        os.makedirs(d, exist_ok=True)
        im.resize((s, s), Image.LANCZOS).save(f'{d}/{name}.png')

def today_calendar(folder):
    """Today's Calendar icon as one file; the date is in its name so GNOME notices the change."""
    os.makedirs(folder, exist_ok=True)
    path = f'{folder}/calendar-{datetime.date.today():%Y%m%d}-{NAME}.png'
    outlined(render('org.gnome.Calendar', None)).save(path)
    for old in glob.glob(f'{folder}/calendar-*.png'):
        if old != path:
            os.remove(old)
    return path

# --- folders ------------------------------------------------------------
FOLDERS = {'folder': None, 'folder-documents': 'folder-documents-symbolic',
           'folder-download': 'folder-download-symbolic', 'folder-music': 'folder-music-symbolic',
           'folder-pictures': 'folder-pictures-symbolic', 'folder-videos': 'folder-videos-symbolic',
           'folder-publicshare': 'folder-publicshare-symbolic',
           'folder-templates': 'folder-templates-symbolic', 'folder-remote': 'network-server-symbolic',
           'user-home': 'user-home-symbolic', 'user-desktop': 'user-desktop-symbolic'}

def folder(emblem):
    def shape(boxes):
        m = Image.new('L', (S * 2, S * 2)); d = ImageDraw.Draw(m)
        for box, r in boxes:
            d.rounded_rectangle([v * 2 for v in box], r * 2, fill=255)
        return m.resize((S, S), Image.LANCZOS)
    out = Image.new('RGBA', (S, S))
    for mask, col in ((shape([((16, 48, 250, 200), 46), ((16, 100, 496, 440), 60)]), (46, 100, 210)),
                      (shape([((16, 140, 496, 468), 66)]), (78, 145, 255))):
        layer = Image.new('RGBA', (S, S), col + (255,)); layer.putalpha(mask)
        out = Image.alpha_composite(out, layer)
    if emblem:
        p = f'/usr/share/icons/Adwaita/symbolic/places/{emblem}.svg'
        if not os.path.exists(p):
            hits = glob.glob(f'/usr/share/icons/Adwaita/symbolic/*/{emblem}.svg')
            p = hits[0] if hits else None
        if p:
            a = load(p, 512).getchannel('A')
            white = Image.new('RGBA', a.size, (255, 255, 255, 0))
            white.putalpha(a.point(lambda v: int(v * .92)))
            white = fit(white, 180)
            out.alpha_composite(white, ((S - white.width) // 2, 304 - white.height // 2))
    return out

def main():
    apps = app_sources()
    for name, path in sorted(apps.items()):
        if name in DISCORD_NAMES:
            continue
        try:
            im = render(name, path)
        except Exception as e:
            print('skipped', name, e); continue
        for n in [name] + ALIASES.get(name, []):
            save(im, 'apps', n)
    d = discord()
    for n in DISCORD_NAMES:
        save(d, 'apps', n)
    for n, emblem in FOLDERS.items():
        save(shadowed(vivid(folder(emblem))), 'places', n)
    for n, full in (('user-trash', False), ('user-trash-full', True)):
        save(shadowed(vivid(load_svg(trash(full)))), 'places', n)
    for drawing, names in file_icons():
        im = shadowed(vivid(load_svg(drawing)))
        for n in names:
            save(im, 'mimetypes', n)

    symbolic = build_symbolic.build(OUT)
    dirs = [f'{s}x{s}/{c}' for s in SIZES for c in ('apps', 'places', 'mimetypes')] + [d for d, _ in symbolic]
    text = ['[Icon Theme]', f'Name={NAME}', 'Comment=ColorOS-style rounded-square icons',
            'Inherits=MoreWaita,Adwaita,hicolor', 'Directories=' + ','.join(dirs), '']
    for s in SIZES:
        for c, ctx in (('apps', 'Applications'), ('places', 'Places'), ('mimetypes', 'MimeTypes')):
            text += [f'[{s}x{s}/{c}]', f'Size={s}', f'Context={ctx}', 'Type=Threshold', '']
    for _, section in symbolic:
        text += section
    open(OUT + '/index.theme', 'w').write('\n'.join(text))
    print(len(apps), 'app icons ->', OUT)

if __name__ == '__main__':
    main()
