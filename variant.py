# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""Which variant is being built or applied (COLOROS_VARIANT=dark|light), and the light colours."""
import os, re

LIGHT = os.environ.get('COLOROS_VARIANT') == 'light'
NAME = 'ColorOS-Light' if LIGHT else 'ColorOS-Dark'

# dark colour in theme/*.css -> its light counterpart
CSS_HEX = {
    # shell
    '#373941': '#e4e6ec', '#42444d': '#d9dce4', '#41434c': '#d6d9e1', '#4b4d57': '#cbcfd9',
    '#e9ebf0': '#3d7eff', '#303138': '#ffffff', '#3a3b43': '#eceef3', '#25262c': '#f6f7fa',
    # GTK
    '#111215': '#f4f5f8', '#15161a': '#ffffff', '#eef0f4': '#1c1d22', '#1a1b20': '#eceef3',
    '#16171b': '#f0f1f5', '#202126': '#ffffff', '#222328': '#ffffff', '#2a2b31': '#ffffff',
    '#7aa7ff': '#1f5fd6',
}
CSS_RGB = {'10, 11, 13': '246, 247, 250', '30, 31, 36': '246, 247, 250',
           '44, 45, 52': '255, 255, 255', '28, 29, 34': '222, 225, 233'}

def recolour(css):
    """The theme stylesheet as it is for dark, translated for light."""
    if not LIGHT:
        return css
    css = re.sub(r'#[0-9a-fA-F]{6}', lambda m: CSS_HEX.get(m[0].lower(), m[0]), css)

    def rgba(m):
        rgb, alpha = m[1], m[2]
        if rgb == '255, 255, 255':                     # white veils become dark veils
            return f'rgba(0, 0, 0, {float(alpha) * .6:.2f})'
        return f'rgba({CSS_RGB.get(rgb, rgb)}, {alpha})'
    css = re.sub(r'rgba\((\d+, \d+, \d+), ([\d.]+)\)', rgba, css)
    return css.replace('adw-gtk3-dark', 'adw-gtk3')
