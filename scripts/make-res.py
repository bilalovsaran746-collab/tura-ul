# Иконки, заставка и значок уведомлений для Android из icon.svg (нужен rsvg-convert и Pillow).
import os, re, subprocess, tempfile
from PIL import Image
RES = 'android/app/src/main/res'
svg = open('icon.svg', encoding='utf-8').read()
defs = svg[svg.index('<defs>'):svg.index('</defs>') + 7]
body = svg[svg.index('</defs>') + 7:svg.index('</svg>')].replace('<rect width="512" height="512" fill="url(#bg)"/>', '')
i = body.index('<g fill="none" stroke="#e8b85e"')
core, band = body[:i], body[i:]
W = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
BG = '<rect width="512" height="512" fill="url(#bg)"/>'
variants = {
  'legacy': f'{W}{defs}<clipPath id="r"><rect width="512" height="512" rx="96"/></clipPath><g clip-path="url(#r)">{BG}{core}{band}</g></svg>',
  'round': f'{W}{defs}<clipPath id="c"><circle cx="256" cy="256" r="256"/></clipPath><g clip-path="url(#c)">{BG}<g transform="translate(256 256) scale(0.92) translate(-256 -256)">{core}</g></g></svg>',
  'fg': f'{W}{defs}<g transform="translate(256 256) scale(0.86) translate(-256 -256)">{core}</g></svg>',
  'bg': f'{W}{defs}{BG}</svg>',
  'splash': f'{W}{defs}<clipPath id="r"><rect width="512" height="512" rx="110"/></clipPath><g clip-path="url(#r)">{BG}{core}{band}</g></svg>',
}
pet = ''.join(f'<path d="M256 256 C226 214 232 160 256 134 C280 160 286 214 256 256Z" transform="rotate({k*360/7:.2f} 256 256)"/>' for k in range(7))
variants['stat'] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="96 96 320 320"><g fill="#fff">{pet}</g><circle cx="256" cy="256" r="14" fill="#fff"/></svg>'
tmp = tempfile.mkdtemp()
for k, v in variants.items():
    open(f'{tmp}/{k}.svg', 'w', encoding='utf-8').write(v)
def render(k, size, rel):
    path = os.path.join(RES, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['rsvg-convert', '-w', str(size), '-h', str(size), f'{tmp}/{k}.svg', '-o', path], check=True)
L = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
F = {'mdpi': 108, 'hdpi': 162, 'xhdpi': 216, 'xxhdpi': 324, 'xxxhdpi': 432}
S = {'mdpi': 24, 'hdpi': 36, 'xhdpi': 48, 'xxhdpi': 72, 'xxxhdpi': 96}
for d in L:
    render('legacy', L[d], f'mipmap-{d}/ic_launcher.png')
    render('round', L[d], f'mipmap-{d}/ic_launcher_round.png')
    render('fg', F[d], f'mipmap-{d}/ic_launcher_foreground.png')
    render('bg', F[d], f'mipmap-{d}/ic_launcher_background.png')
    render('stat', S[d], f'drawable-{d}/ic_stat_tura.png')
xml = '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@mipmap/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n'
os.makedirs(f'{RES}/mipmap-anydpi-v26', exist_ok=True)
for n in ('ic_launcher', 'ic_launcher_round'):
    open(f'{RES}/mipmap-anydpi-v26/{n}.xml', 'w').write(xml)
open(f'{RES}/values/ic_launcher_background.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#0C1424</color>\n</resources>\n')
subprocess.run(['rsvg-convert', '-w', '620', '-h', '620', f'{tmp}/splash.svg', '-o', f'{tmp}/splash.png'], check=True)
icon = Image.open(f'{tmp}/splash.png').convert('RGBA')
sizes = {'drawable': (480, 320), 'drawable-land-hdpi': (800, 480), 'drawable-land-mdpi': (480, 320), 'drawable-land-xhdpi': (1280, 720), 'drawable-land-xxhdpi': (1600, 960), 'drawable-land-xxxhdpi': (1920, 1280), 'drawable-port-hdpi': (480, 800), 'drawable-port-mdpi': (320, 480), 'drawable-port-xhdpi': (720, 1280), 'drawable-port-xxhdpi': (960, 1600), 'drawable-port-xxxhdpi': (1280, 1920)}
for d, (w, h) in sizes.items():
    s = int(min(w, h) * 0.32)
    im = Image.new('RGBA', (w, h), (12, 20, 36, 255))
    ic = icon.resize((s, s), Image.LANCZOS)
    im.alpha_composite(ic, ((w - s) // 2, (h - s) // 2))
    p = os.path.join(RES, d, 'splash.png'); os.makedirs(os.path.dirname(p), exist_ok=True)
    im.convert('RGB').save(p, optimize=True)
print('ресурсы Android готовы')
