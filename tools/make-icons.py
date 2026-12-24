"""Makes every icon a college's app needs from one picture: colleges/<id>/icons/logo.png
   python3 tools/make-icons.py <id>      (needs: pip install pillow)"""
import sys, pathlib
from PIL import Image
d = pathlib.Path(__file__).resolve().parent.parent / 'colleges' / sys.argv[1] / 'icons'
logo = Image.open(d / 'logo.png').convert('RGBA')
def make(name, size, fill, bg):
    im = Image.new('RGBA', (size, size), bg)
    l = logo.copy(); k = size * fill / max(l.size); l = l.resize((max(1, round(l.width * k)), max(1, round(l.height * k))), Image.LANCZOS)
    im.alpha_composite(l, ((size - l.width) // 2, (size - l.height) // 2)); im.save(d / name, optimize=True)
W, T = (255, 255, 255, 255), (0, 0, 0, 0)
make('college-logo.png', 320, 1.0, T)
make('icon-192.png', 192, .86, W); make('icon-512.png', 512, .86, W)
make('maskable-512.png', 512, .62, W)          # Android cuts the edges off this one
make('apple-touch-icon.png', 180, .84, W); make('favicon-32.png', 32, 1.0, T)
print('icons made in', d)
