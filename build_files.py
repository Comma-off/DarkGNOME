# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""File-type icons (flat pages) and the background-less trash can, as SVG."""
PAGE = ('<path d="M100 76 q0-44 44-44 h156 l112 112 v292 q0 44-44 44 H144 q-44 0-44-44 Z" fill="#eef0f4"/>'
        '<path d="M300 32 l112 112 h-76 q-36 0-36-36 Z" fill="#c3c7d1"/>')
BLUE, GREEN, RED, ORANGE, YELLOW = '#2f86f6', '#1fb866', '#f03a46', '#ff8a1f', '#f5b400'
PURPLE, TEAL, GREY, DARK = '#8b4ce8', '#12a8a0', '#6b6f7b', '#2b2d34'

def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">{body}</svg>'

def line(d, colour, w=26):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def label(text, colour):
    size = 92 if len(text) < 4 else 70
    return (f'<rect x="140" y="272" width="232" height="124" rx="30" fill="{colour}"/>'
            f'<text x="256" y="{334 + size * .36}" font-family="Inter, sans-serif" font-weight="800" '
            f'font-size="{size}" text-anchor="middle" fill="#ffffff">{text}</text>')

LINES = line('M164 224 H348 M164 292 H348 M164 360 H276', GREY)
GLYPHS = {
    'plain': line('M164 224 H348 M164 292 H348 M164 360 H276', '#9297a3'),
    'document': line('M164 224 H348 M164 292 H348 M164 360 H276', BLUE),
    'sheet': (f'<rect x="156" y="220" width="200" height="180" rx="26" fill="{GREEN}"/>'
              + line('M156 280 H356 M156 340 H356 M230 280 V400', '#eef0f4', 14)),
    'slides': (f'<rect x="156" y="228" width="200" height="150" rx="26" fill="{ORANGE}"/>'
               f'<path d="M230 268 L300 303 L230 338 Z" fill="#fff"/>'),
    'image': (f'<circle cx="310" cy="244" r="30" fill="{YELLOW}"/>'
              f'<path d="M140 396 L220 276 q14-18 28 0 L330 396 Z" fill="{GREEN}"/>'
              f'<path d="M262 396 L318 318 q12-16 24 0 L380 396 Z" fill="{BLUE}"/>'),
    'audio': (line('M228 372 V238 L338 216 V344', RED, 24)
              + f'<circle cx="196" cy="372" r="38" fill="{RED}"/><circle cx="306" cy="344" r="38" fill="{RED}"/>'),
    'video': (f'<path d="M188 238 q0-30 28-16 l132 76 q22 14 0 28 l-132 76 q-28 14-28-16 Z" fill="{PURPLE}"/>'),
    'archive': (''.join(f'<rect x="{206 + (i % 2) * 34}" y="{48 + i * 38}" width="34" height="38" rx="6" fill="#b07d46"/>'
                        for i in range(7))
                + '<rect x="196" y="314" width="88" height="112" rx="28" fill="#d99a52"/>'
                  '<rect x="226" y="368" width="28" height="34" rx="12" fill="#eef0f4"/>'),
    'font': (f'<text x="256" y="394" font-family="Inter, sans-serif" font-weight="800" font-size="164" '
             f'text-anchor="middle" fill="{DARK}">Aa</text>'),
    'run': (f'<rect x="140" y="232" width="232" height="176" rx="34" fill="{DARK}"/>'
            + line('M180 282 L222 320 L180 358', '#fff', 22) + line('M250 362 H322', '#2ee57b', 22)),
    'disc': (f'<circle cx="256" cy="312" r="106" fill="#b9bfcc"/><circle cx="256" cy="312" r="36" fill="#eef0f4"/>'
             f'<circle cx="256" cy="312" r="16" fill="{GREY}"/>'),
    'code': line('M206 252 L150 312 L206 372 M306 252 L362 312 L306 372 M278 232 L234 392', TEAL, 30),
}

# drawing: freedesktop names that use it
TYPES = {
    ('plain',): 'text-x-generic text-plain application-x-generic unknown text-x-log text-x-readme',
    ('document',): 'x-office-document application-msword application-rtf application-vnd.oasis.opendocument.text '
                   'application-vnd.openxmlformats-officedocument.wordprocessingml.document',
    ('sheet',): 'x-office-spreadsheet text-csv application-vnd.ms-excel application-vnd.oasis.opendocument.spreadsheet '
                'application-vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    ('slides',): 'x-office-presentation application-vnd.ms-powerpoint application-vnd.oasis.opendocument.presentation '
                 'application-vnd.openxmlformats-officedocument.presentationml.presentation',
    ('image',): 'image-x-generic image-png image-jpeg image-gif image-webp image-svg+xml image-bmp image-tiff image-avif',
    ('audio',): 'audio-x-generic audio-mpeg audio-flac audio-ogg audio-mp4 audio-x-wav',
    ('video',): 'video-x-generic video-mp4 video-x-matroska video-webm video-quicktime video-x-msvideo',
    ('archive',): 'package-x-generic application-zip application-x-tar application-x-compressed-tar '
                  'application-x-xz-compressed-tar application-x-zstd-compressed-tar application-gzip '
                  'application-x-7z-compressed application-vnd.rar application-x-rar application-x-rpm '
                  'application-vnd.debian.binary-package application-java-archive',
    ('font',): 'font-x-generic font-ttf font-otf font-woff font-woff2 application-x-font-ttf',
    ('run',): 'application-x-executable application-x-shellscript text-x-script application-x-sharedlib '
              'application-x-ms-dos-executable application-x-msdownload application-vnd.appimage',
    ('disc',): 'application-x-cd-image application-x-iso9660-image application-x-raw-disk-image',
    ('code',): 'text-x-source text-x-csrc text-x-c++src text-x-chdr text-x-java text-x-rust text-x-go',
    ('label', 'PDF', RED): 'application-pdf',
    ('label', 'PY', BLUE): 'text-x-python text-x-python3',
    ('label', 'JS', YELLOW): 'application-javascript text-javascript',
    ('label', 'TS', BLUE): 'application-typescript',
    ('label', '{ }', ORANGE): 'application-json',
    ('label', 'HTML', ORANGE): 'text-html',
    ('label', 'CSS', PURPLE): 'text-css',
    ('label', 'XML', TEAL): 'application-xml text-xml',
    ('label', 'MD', DARK): 'text-markdown text-x-markdown',
}

def file_icons():
    """Yields (svg, [names])."""
    for spec, names in TYPES.items():
        body = label(*spec[1:]) if spec[0] == 'label' else GLYPHS[spec[0]]
        yield svg(PAGE + body), names.split()

def trash(full):
    papers = ('<rect x="150" y="34" width="118" height="140" rx="18" fill="#4aa8ff" transform="rotate(-16 209 104)"/>'
              '<rect x="244" y="44" width="118" height="140" rx="18" fill="#eef0f4" transform="rotate(14 303 114)"/>') if full else ''
    lid = ('' if full else line('M186 98 V80 q0-32 32-32 h76 q32 0 32 32 v18', '#d5d8df', 34))
    return svg(papers + lid
               + '<path d="M82 152 H430 L398 440 q-5 46-52 46 H166 q-47 0-52-46 Z" fill="#e4e6ec"/>'
               + '<rect x="50" y="98" width="412" height="62" rx="31" fill="#ffffff"/>'
               + line('M190 232 L200 402 M256 232 V402 M322 232 L312 402', '#8b8f99', 30))
