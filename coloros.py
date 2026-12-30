#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""coloros.py build|apply [dark|light]  |  toggle  |  calendar  |  revert  |  font <OPPO_Sans zip path>"""
import glob, json, os, re, shutil, subprocess, sys, time, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser('~')
if sys.argv[1:] in (['toggle'], ['calendar']):      # depend on the variant loaded now
    css = f'{HOME}/.config/gtk-4.0/gtk.css'
    now_light = os.path.isfile(css) and 'ColorOS-Light' in open(css).read()
    if sys.argv[1] == 'toggle':
        sys.argv[1:] = ['apply', 'dark' if now_light else 'light']
    else:
        os.environ['COLOROS_VARIANT'] = 'light' if now_light else 'dark'
if len(sys.argv) > 2 and sys.argv[1] in ('build', 'apply'):
    os.environ['COLOROS_VARIANT'] = sys.argv[2]        # the builders read it too
from variant import LIGHT, NAME, recolour
THEME = f'{HOME}/.themes/{NAME}'
STATE = f'{HOME}/.local/state/coloros-theme'
GTK = [f'{HOME}/.config/gtk-4.0/gtk.css', f'{HOME}/.config/gtk-3.0/gtk.css']
UT = [p for p in (f'{HOME}/.local/share/gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com/schemas',
                  '/usr/share/gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com/schemas')
      if os.path.isdir(p)]
KEYS = [('org.gnome.desktop.interface', 'gtk-theme', NAME),
        ('org.gnome.desktop.interface', 'icon-theme', NAME),
        ('org.gnome.desktop.interface', 'accent-color', 'blue'),
        ('org.gnome.desktop.interface', 'color-scheme', 'prefer-light' if LIGHT else 'prefer-dark'),
        ('org.gnome.desktop.interface', 'cursor-theme', 'ColorOS-Cursor'),
        ('org.gnome.desktop.background', 'picture-uri', f'file://{HOME}/.local/share/backgrounds/{NAME}.png'),
        ('org.gnome.desktop.background', 'picture-uri-dark', f'file://{HOME}/.local/share/backgrounds/{NAME}.png'),
        ('org.gnome.desktop.background', 'picture-options', 'zoom'),
        ('org.gnome.shell.extensions.user-theme', 'name', NAME)]

FONT_DIR = f'{HOME}/.local/share/fonts/OPPOSans'   # per OPPO's licence, never redistributed

def font_family():
    files = sorted(glob.glob(f'{FONT_DIR}/*.[ot]tf'))
    if not files:
        return None
    out = subprocess.run(['fc-scan', '--format', '%{family[0]}\\n', *files], capture_output=True, text=True).stdout
    names = [n for n in out.splitlines() if n]
    return min(names, key=len) if names else None

def keys():
    family = font_family()
    if not family:
        return KEYS
    return KEYS + [('org.gnome.desktop.interface', 'font-name', f'{family} 10'),
                   ('org.gnome.desktop.interface', 'document-font-name', f'{family} 10')]

def font(path):
    if not os.path.isfile(path):
        sys.exit(f'{path} does not exist yet - download it from https://www.coloros.com/article/A00000074/ first')
    os.makedirs(FONT_DIR, exist_ok=True)
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            name = os.path.basename(info.filename)
            if name.lower().endswith(('.ttf', '.otf')) and not name.startswith('.'):
                with z.open(info) as src, open(f'{FONT_DIR}/{name}', 'wb') as dst:
                    shutil.copyfileobj(src, dst)
    subprocess.run(['fc-cache', '-f', FONT_DIR], check=True)
    if not font_family():
        sys.exit('No font files found in ' + path)
    print('installed', font_family())
    apply()

GHOSTTY = f'{HOME}/.config/ghostty/config'
THEME_LINE = re.compile(r'^theme\s*=.*$', re.M)

def ghostty_theme(line):
    """Swap the `theme =` line in Ghostty's config (None removes it); returns the old one."""
    text = open(GHOSTTY).read() if os.path.isfile(GHOSTTY) else ''
    found = THEME_LINE.search(text)
    if found:
        text = text[:found.start()] + (line or '') + text[found.end():]
    elif line:
        text = text.rstrip('\n') + '\n' + line + '\n'
    os.makedirs(os.path.dirname(GHOSTTY), exist_ok=True)
    open(GHOSTTY, 'w').write(text)
    return found.group(0) if found else None

WALLPAPER = f'{HOME}/.local/share/backgrounds/{NAME}.png'

BLUR_ID = 'blur-my-shell@aunetx'
BLUR_PATH = '/org/gnome/shell/extensions/blur-my-shell/'
# Live blur: whatever is behind (windows included) shows through, blurred.
SIDEBAR_APPS = ['org.gnome.Nautilus', 'org.gnome.Settings']     # apps whose sidebar the theme leaves clear
BLUR_RADIUS = 80            # higher = blurrier (Blur my Shell's default is 30)

DOCK_BLUR_RADIUS = 110      # the dock gets a bit more
# dock colour (red, green, blue, opacity): lighter than the dark tiles, darker than the light ones
DOCK_TINT = (0.80, 0.82, 0.86, 0.34) if LIGHT else (0.18, 0.19, 0.23, 0.40)

def pipeline(name, effects):
    return f"'{name}': {{'name': <'{name}'>, 'effects': <[{', '.join(effects)}]>}}"

def kawase(tag, radius=BLUR_RADIUS):
    return (f"<{{'type': <'dual_kawase_blur'>, 'id': <'effect_{tag}'>, "
            f"'params': <{{'unscaled_radius': <{radius}>, 'brightness': <{1.0 if LIGHT else 0.65}>}}>}}>")

OWN_PIPELINES = [
    pipeline('pipeline_coloros', [kawase('coloros')]),
    pipeline('pipeline_coloros_dock', [kawase('coloros_dock', DOCK_BLUR_RADIUS),
        "<{'type': <'color'>, 'id': <'effect_coloros_tint'>, 'params': <{'color': <" + str(DOCK_TINT) + ">}>}>"]),
]

BLUR = {
    'panel/blur': 'true', 'panel/static-blur': 'false', 'panel/override-background': 'true',
    'panel/pipeline': "'pipeline_default'",
    'dash-to-dock/blur': 'true', 'dash-to-dock/static-blur': 'false', 'dash-to-dock/override-background': 'true',
    'dash-to-dock/pipeline': "'pipeline_dock'",
    'dash-to-dock/pipeline-auto-mode': 'false',     # or it ignores our pipeline
    'overview/blur': 'true', 'overview/pipeline': "'pipeline_default'",
    'appfolder/blur': 'true', 'appfolder/pipeline': "'pipeline_default'",
    'popup/blur': 'true', 'popup/static-blur': 'false', 'popup/override-background': 'true',
    'popup/preserve-shell-theme': 'false', 'popup/pipeline': "'pipeline_default'",
    'popup/quick-settings-corner-radius': '40', 'popup/menu-corner-radius': '28',
    'popup/calendar-corner-radius': '28', 'popup/notification-corner-radius': '28',
    'popup/dialog-corner-radius': '32', 'popup/osd-corner-radius': '32',
    'lockscreen/pipeline': "'pipeline_default'",
    # sidebar blur: windows stay fully opaque, so only the parts the theme leaves clear show it
    'applications/blur': 'true', 'applications/enable-all': 'false', 'applications/static-blur': 'false',
    'applications/whitelist': str(SIDEBAR_APPS), 'applications/opacity': '255',
    'applications/dynamic-opacity': 'false', 'applications/corner-radius': '24',
    'applications/blur-menus': 'false', 'applications/pipeline': "'pipeline_default'",
    'applications/pipeline-auto-mode': 'false',
    # Blur my Shell's own tint: 0 light, 1 dark
    'popup/style-popup': '0' if LIGHT else '1', 'dash-to-dock/style-dash-to-dock': '0' if LIGHT else '1',
    'overview/style-components': '0' if LIGHT else '1', 'appfolder/style-dialogs': '0' if LIGHT else '1',
}

def dconf(*args):
    return subprocess.run(['dconf', *args], check=True, capture_output=True, text=True).stdout.strip()

def blur_installed():
    return any(os.path.isdir(f'{d}/gnome-shell/extensions/{BLUR_ID}') for d in (f'{HOME}/.local/share', '/usr/share'))

def blur_apply(prev):
    """Remember what was there, then enable and configure Blur my Shell (if installed)."""
    if not blur_installed():
        return print('Blur my Shell is not installed; skipping blur')
    saved = prev.setdefault('blur', {})
    for k in ['pipelines', *BLUR]:
        if k not in saved:
            saved[k] = dconf('read', BLUR_PATH + k)
    # our own pipelines, added next to the ones already there
    mine = ', '.join(OWN_PIPELINES)
    old = saved['pipelines']
    dconf('write', BLUR_PATH + 'pipelines', f'{old[:-1]}, {mine}}}' if old else
          '{' + pipeline('pipeline_default', [kawase('default')]) + ', ' + mine + '}')
    if 'blur_enabled' not in prev:
        prev['blur_enabled'] = BLUR_ID in gs('get', 'org.gnome.shell', 'enabled-extensions')
    for k, v in BLUR.items():
        if k.endswith('/pipeline'):
            v = "'pipeline_coloros_dock'" if k.startswith('dash-to-dock') else "'pipeline_coloros'"
        dconf('write', BLUR_PATH + k, v)
    subprocess.run(['gnome-extensions', 'enable', BLUR_ID], check=True)

def blur_revert(prev):
    if 'blur' not in prev:
        return
    for k, v in prev['blur'].items():
        dconf(*(('write', BLUR_PATH + k, v) if v else ('reset', BLUR_PATH + k)))
    if not prev['blur_enabled']:
        subprocess.run(['gnome-extensions', 'disable', BLUR_ID], check=True)

KVANTUM = f'{HOME}/.config/Kvantum/kvantum.kvconfig'

def kvantum_apply(prev):
    """Select our Kvantum theme, remembering the previous file."""
    old = open(KVANTUM).read() if os.path.isfile(KVANTUM) else None
    if 'kvantum' not in prev:
        prev['kvantum'] = old
    text = old or '[General]\n'
    if re.search(r'^theme=', text, re.M):
        text = re.sub(r'^theme=.*$', f'theme={NAME}', text, count=1, flags=re.M)
    elif '[General]' in text:
        text = text.replace('[General]', f'[General]\ntheme={NAME}', 1)
    else:
        text = f'[General]\ntheme={NAME}\n' + text
    os.makedirs(os.path.dirname(KVANTUM), exist_ok=True)
    open(KVANTUM, 'w').write(text)

def kvantum_revert(prev):
    if 'kvantum' not in prev:
        return
    if prev['kvantum'] is not None:
        open(KVANTUM, 'w').write(prev['kvantum'])
    elif os.path.isfile(KVANTUM):
        os.remove(KVANTUM)

QTCT = [f'{HOME}/.config/qt{n}ct/qt{n}ct.conf' for n in (5, 6)]
QT_FONT = re.compile(r'^general=.*$', re.M)      # [Fonts] general, not the monospace `fixed`

def qt_font_apply(prev):
    """Give Qt apps the same interface font (size and weight stay as they were)."""
    family = font_family()
    if not family:
        return
    saved = prev.setdefault('qtfont', {})
    for p in QTCT:
        if not os.path.isfile(p):
            continue
        text = open(p).read()
        found = QT_FONT.search(text)
        if not found:
            continue
        saved.setdefault(p, found.group(0))
        line = re.sub(r'^general="[^,]*,', lambda m: f'general="{family},', found.group(0))
        open(p, 'w').write(text[:found.start()] + line + text[found.end():])

def qt_font_revert(prev):
    for p, line in prev.get('qtfont', {}).items():
        if os.path.isfile(p):
            text = open(p).read()
            open(p, 'w').write(QT_FONT.sub(lambda m: line, text, count=1))

def gs(*args):
    env = dict(os.environ)
    if 'user-theme' in args[1] and UT:
        env['GSETTINGS_SCHEMA_DIR'] = UT[0]
    return subprocess.run(['gsettings', *args], env=env, check=True, capture_output=True, text=True).stdout.strip()

def build():
    for d in ('gnome-shell', 'gtk-3.0', 'gtk-4.0'):
        os.makedirs(f'{THEME}/{d}', exist_ok=True)
    base = subprocess.run(['gresource', 'extract', '/usr/share/gnome-shell/gnome-shell-theme.gresource',
                           f'/org/gnome/shell/theme/gnome-shell-{"light" if LIGHT else "dark"}.css'],
                          check=True, capture_output=True, text=True).stdout
    open(f'{THEME}/gnome-shell/gnome-shell.css', 'w').write(
        base + recolour(open(f'{HERE}/theme/gnome-shell-coloros.css').read())
        + ('\n#panel, #panel .panel-button { color: #1c1d22; }\n' if LIGHT else ''))
    for v, src in (('3', 'gtk3.css'), ('4', 'gtk4.css')):
        for f in ('gtk.css', 'gtk-dark.css'):
            open(f'{THEME}/gtk-{v}.0/{f}', 'w').write(recolour(open(f'{HERE}/theme/{src}').read()))
    os.makedirs(f'{HOME}/.config/ghostty/themes', exist_ok=True)
    shutil.copy(f'{HERE}/ghostty/{NAME}', f'{HOME}/.config/ghostty/themes/{NAME}')
    open(f'{THEME}/index.theme', 'w').write(
        f'[Desktop Entry]\nType=X-GNOME-Metatheme\nName={NAME}\n\n[X-GNOME-Metatheme]\nGtkTheme={NAME}\nIconTheme={NAME}\n')
    subprocess.run([sys.executable, f'{HERE}/build_icons.py'], check=True)
    subprocess.run([sys.executable, f'{HERE}/build_cursors.py'], check=True)
    subprocess.run([sys.executable, f'{HERE}/build_wallpaper.py'], check=True)
    subprocess.run([sys.executable, f'{HERE}/build_kvantum.py'], check=True)
    subprocess.run(['gtk-update-icon-cache', '-f', f'{HOME}/.local/share/icons/{NAME}'], capture_output=True)

FLATPAK = f'{HOME}/.local/share/flatpak/overrides/global'
FLATPAK_DIRS = ['xdg-config/gtk-3.0', 'xdg-config/gtk-4.0', '~/.themes']

def flatpak_apply(prev):
    """Let sandboxed apps read the theme (read-only, and only what they can't read yet)."""
    if not shutil.which('flatpak'):
        return
    old = open(FLATPAK).read() if os.path.isfile(FLATPAK) else None
    found = re.search(r'^filesystems=(.*)$', old or '', re.M)
    have = {g.split(':')[0] for g in found[1].split(';')} if found else set()
    missing = [f'--filesystem={d}:ro' for d in FLATPAK_DIRS if d not in have]
    if missing:
        prev.setdefault('flatpak', old)
        subprocess.run(['flatpak', 'override', '--user', *missing], check=True)

def flatpak_revert(prev):
    if 'flatpak' not in prev:
        return
    if prev['flatpak'] is not None:
        open(FLATPAK, 'w').write(prev['flatpak'])
    elif os.path.isfile(FLATPAK):
        os.remove(FLATPAK)

def restart_software():
    """GNOME Software idles in the background and keeps the old theme until restarted."""
    if subprocess.run(['pgrep', '-x', 'gnome-software'], capture_output=True).returncode:
        return
    subprocess.run(['gnome-software', '--quit'], capture_output=True)
    time.sleep(2)
    # let D-Bus start it again, so it gets the session's environment rather than ours
    subprocess.run(['gdbus', 'call', '--session', '--dest', 'org.freedesktop.DBus',
                    '--object-path', '/org/freedesktop/DBus', '--method',
                    'org.freedesktop.DBus.StartServiceByName', 'org.gnome.Software', '0'], capture_output=True)

CAL_ENTRY = f'{HOME}/.local/share/applications/org.gnome.Calendar.desktop'
CAL_ICONS = f'{HOME}/.local/share/coloros-theme'
UNITS = f'{HOME}/.config/systemd/user'
MARK = 'X-ColorOS-Calendar=true'

def calendar_update():
    """Point Calendar's launcher at an icon showing today's date."""
    mine = os.path.isfile(CAL_ENTRY) and MARK in open(CAL_ENTRY).read()
    source = CAL_ENTRY if os.path.isfile(CAL_ENTRY) else '/usr/share/applications/org.gnome.Calendar.desktop'
    if not os.path.isfile(source):
        return
    saved = f'{STATE}/previous.json'
    if os.path.isfile(saved):
        prev = json.load(open(saved))
        if not mine:
            prev.setdefault('calendar', open(CAL_ENTRY).read() if os.path.isfile(CAL_ENTRY) else None)
            json.dump(prev, open(saved, 'w'), indent=1)
    from build_icons import today_calendar
    text = open(source).read().replace(MARK + '\n', '')
    text = re.sub(r'^Icon=.*$', f'Icon={today_calendar(CAL_ICONS)}', text, count=1, flags=re.M)
    text = text.replace('[Desktop Entry]\n', f'[Desktop Entry]\n{MARK}\n', 1)
    os.makedirs(os.path.dirname(CAL_ENTRY), exist_ok=True)
    open(CAL_ENTRY, 'w').write(text)

def calendar_timer():
    """A user timer that redraws the date after midnight and at login."""
    os.makedirs(UNITS, exist_ok=True)
    open(f'{UNITS}/coloros-calendar.service', 'w').write(
        '[Unit]\nDescription=Redraw the ColorOS Calendar icon\n\n[Service]\nType=oneshot\n'
        f'ExecStart=/usr/bin/python3 -B "{HERE}/coloros.py" calendar\n')
    open(f'{UNITS}/coloros-calendar.timer', 'w').write(
        '[Unit]\nDescription=Daily ColorOS Calendar icon\n\n[Timer]\nOnCalendar=daily\n'
        'OnStartupSec=30\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n')
    subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
    subprocess.run(['systemctl', '--user', 'enable', '--now', 'coloros-calendar.timer'], check=True, capture_output=True)

def calendar_revert(prev):
    if os.path.isfile(f'{UNITS}/coloros-calendar.timer'):
        subprocess.run(['systemctl', '--user', 'disable', '--now', 'coloros-calendar.timer'], capture_output=True)
        for unit in ('timer', 'service'):
            os.remove(f'{UNITS}/coloros-calendar.{unit}')
        subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
    if 'calendar' in prev:
        if prev['calendar'] is not None:
            open(CAL_ENTRY, 'w').write(prev['calendar'])
        elif os.path.isfile(CAL_ENTRY):
            os.remove(CAL_ENTRY)

SETTINGS_SERVICE = f'{HOME}/.local/share/dbus-1/services/org.gnome.Settings.service'
SETTINGS_OVERLAY = f'{HOME}/.local/share/coloros-theme/settings'

def reload_dbus():
    subprocess.run(['gdbus', 'call', '--session', '--dest', 'org.freedesktop.DBus', '--object-path',
                    '/org/freedesktop/DBus', '--method', 'org.freedesktop.DBus.ReloadConfig'], capture_output=True)

def settings_apply(prev):
    """Give Settings, and only Settings, an extra stylesheet for its sidebar.

    Every GTK app reads the same gtk.css, so this goes in through GLib's resource overlay:
    Settings' own style.css plus ours, switched on where D-Bus starts it."""
    binary = shutil.which('gnome-control-center')
    if not binary or not blur_installed():
        return
    own = subprocess.run(['gresource', 'extract', binary, '/org/gnome/Settings/style.css'],
                         check=True, capture_output=True, text=True).stdout
    os.makedirs(SETTINGS_OVERLAY, exist_ok=True)
    open(f'{SETTINGS_OVERLAY}/style.css', 'w').write(own + '\n' + open(f'{HERE}/theme/settings.css').read())
    old = open(SETTINGS_SERVICE).read() if os.path.isfile(SETTINGS_SERVICE) else None
    if old is None or SETTINGS_OVERLAY not in old:
        prev.setdefault('settings', old)
    os.makedirs(os.path.dirname(SETTINGS_SERVICE), exist_ok=True)
    open(SETTINGS_SERVICE, 'w').write(
        '[D-BUS Service]\nName=org.gnome.Settings\n'
        f'Exec=/usr/bin/env "G_RESOURCE_OVERLAYS=/org/gnome/Settings={SETTINGS_OVERLAY}" '
        f'{binary} --gapplication-service\n')
    reload_dbus()

def settings_revert(prev):
    if 'settings' not in prev:
        return
    if prev['settings'] is not None:
        open(SETTINGS_SERVICE, 'w').write(prev['settings'])
    elif os.path.isfile(SETTINGS_SERVICE):
        os.remove(SETTINGS_SERVICE)
    reload_dbus()

def reload_dock():
    """Restart Dash to Dock (if it is on) so it redraws its icons."""
    dock = 'dash-to-dock@micxgx.gmail.com'
    on = subprocess.run(['gnome-extensions', 'list', '--enabled'], capture_output=True, text=True).stdout.split()
    if dock not in on:
        return
    time.sleep(1.5)
    subprocess.run(['gnome-extensions', 'disable', dock], check=True)
    try:
        time.sleep(0.5)
    finally:                        # never leave the dock switched off
        subprocess.run(['gnome-extensions', 'enable', dock], check=True)

LAUNCHER = f'{HOME}/.local/share/applications/coloros-toggle.desktop'

def launcher():
    """An app-grid entry that flips between light and dark."""
    os.makedirs(os.path.dirname(LAUNCHER), exist_ok=True)
    open(LAUNCHER, 'w').write('[Desktop Entry]\nType=Application\nName=ColorOS Light/Dark\n'
                              'Comment=Switch the ColorOS theme between light and dark\n'
                              f'Exec=python3 -B "{HERE}/coloros.py" toggle\n'
                              'Icon=org.gnome.Settings\nCategories=Settings;\n')

def apply():
    if not os.path.isdir(f'{HOME}/.local/share/icons/{NAME}') or not os.path.isdir(THEME):
        build()
    launcher()
    os.makedirs(STATE, exist_ok=True)
    saved = f'{STATE}/previous.json'
    if not os.path.exists(saved):          # only the first time, so revert stays correct
        prev = {'keys': [[s, k, gs('get', s, k)] for s, k, _ in keys()], 'css': {}}
        for p in GTK:
            prev['css'][p] = open(p).read() if os.path.isfile(p) else None
        json.dump(prev, open(saved, 'w'), indent=1)
    prev = json.load(open(saved))          # remember settings added by later versions too
    known = {(s, k) for s, k, _ in prev['keys']}
    prev['keys'] += [[s, k, gs('get', s, k)] for s, k, _ in keys() if (s, k) not in known]
    json.dump(prev, open(saved, 'w'), indent=1)
    old = ghostty_theme(f'theme = {NAME}')
    if 'ghostty' not in prev:
        prev['ghostty'] = old
        json.dump(prev, open(saved, 'w'), indent=1)
    kvantum_apply(prev)
    qt_font_apply(prev)
    blur_apply(prev)
    flatpak_apply(prev)
    settings_apply(prev)
    json.dump(prev, open(saved, 'w'), indent=1)
    # libadwaita ignores gtk-theme, so load the theme from the user stylesheet
    for p, v in zip(GTK, ('4', '3')):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(f'@import url("file://{THEME}/gtk-{v}.0/gtk.css"); /* {NAME} */\n')
    for s, k, v in keys():
        if k in ('name', 'cursor-theme'):
            gs('set', s, k, '')            # force a reload on re-apply
        if k == 'icon-theme':
            # reload through a real theme, with a pause, or the dock keeps old images
            gs('set', s, k, 'hicolor')
            time.sleep(1)
        gs('set', s, k, v)
    calendar_update()
    calendar_timer()
    reload_dock()
    restart_software()

def revert():
    saved = f'{STATE}/previous.json'
    prev = json.load(open(saved))
    for p, text in prev['css'].items():
        if text is None:
            os.path.exists(p) and os.remove(p)
        else:
            open(p, 'w').write(text)
    if 'ghostty' in prev:
        ghostty_theme(prev['ghostty'])
    kvantum_revert(prev)
    qt_font_revert(prev)
    blur_revert(prev)
    flatpak_revert(prev)
    settings_revert(prev)
    calendar_revert(prev)
    if os.path.isfile(LAUNCHER):
        os.remove(LAUNCHER)
    for s, k, v in prev['keys']:
        gs('set', s, k, v.strip("'"))
    restart_software()
    os.remove(saved)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'font' and len(sys.argv) == 3:
        sys.exit(font(sys.argv[2]))
    if cmd == 'calendar':
        sys.exit(calendar_update())
    if cmd not in ('build', 'apply', 'revert') or sys.argv[2:] not in ([], ['dark'], ['light']):
        sys.exit(__doc__)
    {'build': build, 'apply': apply, 'revert': revert}[cmd]()
