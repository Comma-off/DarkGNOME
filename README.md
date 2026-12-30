# ColorOS Dark for GNOME

A ColorOS-inspired dark look for GNOME: GTK and Shell theme, rounded-square icons built
from the apps you have installed, hand-drawn core and file icons, a cursor, a wallpaper,
Ghostty and Kvantum themes, and Blur my Shell settings.

Unofficial fan project, not affiliated with or endorsed by OPPO or any app vendor.
App names and logos belong to their owners.

![Wallpaper](wallpaper-preview.png)
![Cursors](cursors-preview.png)
![Qt apps with the Kvantum theme](kvantum-preview.png)

## Requirements

Made on Fedora with GNOME 51.

- Python 3 with PyGObject, Pillow and NumPy
- `adw-gtk3-theme` (base for GTK3 apps)
- MoreWaita icon theme (source of the Discord glyph, and the icon fallback)
- The User Themes extension
- Optional: Blur my Shell, Ghostty, the Inter font
- For Qt apps: Kvantum, selected as the Qt style (for example in qt5ct / qt6ct)

## Use

    ./coloros.py build    # generate theme, icons, cursor, wallpaper (re-run after installing apps)
    ./coloros.py apply    # switch to it (dark)
    ./coloros.py apply light    # the light variant
    ./coloros.py toggle   # flip light/dark (also the "ColorOS Light/Dark" app)
    ./coloros.py revert   # restore what you had before

`apply` replaces your `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css` and changes GNOME, Ghostty,
Kvantum, qt5ct/qt6ct (font) and Blur my Shell settings. Flatpak apps get read-only access to the theme folders, and GNOME Software is restarted so it picks the theme up. A systemd user timer (`coloros-calendar`) redraws the Calendar icon with today's date. The previous values are saved first and `revert` restores them.

### Font (optional)

OPPO Sans is not included: its licence does not allow redistribution. Download it from
[OPPO's page](https://www.coloros.com/article/A00000074/), then:

    ./coloros.py font ~/Downloads/OPPO_Sans_4.0.zip

## Tweaking

- Icon shape, colours, per-app treatment: tables at the top of `build_icons.py`
- Colour vividness: `SATURATION` and `BRIGHTNESS` in `build_icons.py`
- Hand-drawn app icons: `drawn/<icon-name>.svg`
- File-type and trash icons: `build_files.py`
- Symbolic (status bar, toolbar and sidebar) icons: hand-drawn in `build_symbolic.py`; all others are rounded and re-traced by `trace_symbolic.py` (needs `potrace`)
- Shell (panel, control center, dock, notifications): `theme/gnome-shell-coloros.css`
- GTK apps: `theme/gtk4.css`, `theme/gtk3.css`
- Blur strength and dock colour: top of the blur section in `coloros.py`
- Sidebar see-through level: end of `theme/gtk4.css` (Files) and `theme/settings.css` (Settings)
- Cursor shapes, colours, size (`SCALE`): `build_cursors.py`
- Wallpaper: `build_wallpaper.py`
- Terminal colours: `ghostty/ColorOS-Dark`
- Qt widgets: `build_kvantum.py`

## License

Copyright (C) 2026 comma. Licensed under the GNU General Public License, version 2 or (at your option) any later
version; see [LICENSE](LICENSE). This covers the code and artwork in this repository, not other
companies' names, logos or fonts.
