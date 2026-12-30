# ColorOS Dark for GNOME

A ColorOS-inspired dark look for GNOME: GTK and Shell theme, rounded-square icons built
from the apps you have installed, hand-drawn core and file icons, a cursor, a wallpaper,
a Ghostty colour theme and Blur my Shell settings.

Unofficial fan project, not affiliated with or endorsed by OPPO or any app vendor.
App names and logos belong to their owners.

![Wallpaper](wallpaper-preview.png)
![Cursors](cursors-preview.png)

## Requirements

Made on Fedora with GNOME 51.

- Python 3 with PyGObject, Pillow and NumPy
- `adw-gtk3-theme` (base for GTK3 apps)
- MoreWaita icon theme (source of the Discord glyph, and the icon fallback)
- The User Themes extension
- Optional: Blur my Shell, Ghostty, the Inter font

## Use

    ./coloros.py build    # generate theme, icons, cursor, wallpaper (re-run after installing apps)
    ./coloros.py apply    # switch to it
    ./coloros.py revert   # restore what you had before

`apply` replaces your `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css` and changes GNOME, Ghostty
and Blur my Shell settings. The previous values are saved first and `revert` restores them.

### Font (optional)

OPPO Sans is not included: its licence does not allow redistribution. Download it from
[OPPO's page](https://www.coloros.com/article/A00000074/), then:

    ./coloros.py font ~/Downloads/OPPO_Sans_4.0.zip

## Tweaking

- Icon shape, colours, per-app treatment: tables at the top of `build_icons.py`
- Hand-drawn app icons: `drawn/<icon-name>.svg`
- File-type and trash icons: `build_files.py`
- Shell (panel, control center, dock, notifications): `theme/gnome-shell-coloros.css`
- GTK apps: `theme/gtk4.css`, `theme/gtk3.css`
- Blur strength, see-through level and app list: top of the blur section in `coloros.py`
- Cursor shapes, colours, size (`SCALE`): `build_cursors.py`
- Wallpaper: `build_wallpaper.py`
- Terminal colours: `ghostty/ColorOS-Dark`
