"""Make web sizes for every home photo on skyrundenver.com.

Usage: python3 tools/make_photos.py <source_dir> [name ...]   (names limit the run to those outputs)

<source_dir> holds the originals (kept out of this public repo, in Drive). Each entry below maps an
output name to a source file. Every photo gets the shared grade (tools/grade.py), a 3:2 crop, and
WebP files at 800 and 1440 pixels wide (plus 2400 for the hero once a large original is in hand).
Rule: nothing that appears on gostayready.com (a whole home is out if any frame of it does).
SkyRun Denver homes are the only photos allowed where the site says "homes we manage" (the Homes carousel).
Cabin Door Media portfolio photos (cabindoor.com/work, approved by Matt Dec 10, 2026) are allowed only in
slots that make no management claim: heroes, bands, section photos, detail strips. Checked Dec 10 against
gostayready.com by feature match and by eye; Conejos, Hayward, W 35th, and Lafayette are on it and excluded.
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
try:
    import pillow_avif  # noqa: F401  (AVIF sources from the shortlist)
except ImportError:
    pass
sys.path.insert(0, str(Path(__file__).parent))
from grade import grade

OUT = Path(__file__).resolve().parent.parent / 'assets/img/homes'
# output name: (source file, horizontal focus 0..1, vertical focus 0..1)
SOURCES = {
    'rooftop-skyline':    ('hero-king-rooftop.jpg', .5, .5),  # King St, hero. 3600px original from SkyRun Denver's Track photos
    'living-kitchen':     ('ogden-int.bin', .5, .5),          # Ogden
    'townhome-exterior':  ('ogden-ext.bin', .5, .5),          # Ogden
    'backyard-hot-tub':   ('bannock-ext-avif.bin', .5, .5),   # Bannock
    'patio-firepit':      ('bannock-ext-patio.jpg', .5, .5),  # Bannock
    'brick-living':       ('west34-int.bin', .5, .5),         # West 34th
    'brick-reading-nook': ('brick-reading-nook-1440.webp', .5, .5),  # West 34th (crop made in PR 6)
    'living-lounge':      ('west45-int.bin', .5, .5),         # West 45th
    'madison-kitchen':    ('192smadison-8.jpg', .5, .5),      # 192 S Madison (Cabin Door Media)
    'madison-bedroom':    ('192smadison-24.jpg', .5, .5),
    'madison-dining':     ('192smadison-5.jpg', .5, .5),
    'madison-primary':    ('192smadison-22.jpg', .5, .5),
    'madison-bath':       ('192smadison-28.jpg', .5, .5),
    'madison-courtyard':  ('192smadison-18.jpg', .5, .5),
    # Cabin Door Media portfolio (non-claiming slots only; source dir: the cabindoor-*.webp downloads)
    'cd-slane-great-room':  ('cabindoor-s-lane-interior-spaces-20.webp', .5, .5),
    'cd-slane-kitchen':     ('cabindoor-s-lane-interior-spaces-24.webp', .5, .5),
    'cd-slane-dining':      ('cabindoor-s-lane-interior-spaces-28.webp', .5, .5),
    'cd-slane-bath':        ('cabindoor-s-lane-master-7.webp', .5, .5),
    'cd-kstultz-kitchen':   ('cabindoor-kendrick-stultz-12.webp', .5, .5),
    'cd-cali-kitchen':      ('cabindoor-cali-18.webp', .5, .5),
    'cd-w39-bedroom':       ('cabindoor-w-39th-4.webp', .5, .5),
    'cd-w39-kitchen':       ('cabindoor-w-39th-22.webp', .5, .5),
    'cd-w39-living':        ('cabindoor-w-39th-28.webp', .5, .5),
    'cd-w39-backyard':      ('cabindoor-w-39th-43.webp', .5, .6),
    'cd-ames-living':       ('cabindoor-ames-duplex-18.webp', .5, .5),
    'cd-clarkson-entry':    ('cabindoor-clarkson-13.webp', .5, .5),
    'cd-speer-aerial':      ('cabindoor-speer-aerial-3.webp', .5, .5, 'twilight'),
}

def crop32(im, fx, fy):
    w, h = im.size
    if w / h > 1.5:
        nw = round(h * 1.5); x = round((w - nw) * fx); return im.crop((x, 0, x + nw, h))
    nh = round(w / 1.5); y = round((h - nh) * fy); return im.crop((0, y, w, y + nh))

def main(src, only=()):
    src = Path(src)
    for name, (f, fx, fy, *mode) in SOURCES.items():
        if only and name not in only:
            continue
        p = src / f
        if not p.exists():
            print(f'skip {name}: {f} not in {src}'); continue
        im = crop32(Image.open(p).convert('RGB'), fx, fy)
        if mode == ['twilight']:
            # Twilight keeps its own color: the daylight grade would neutralize the sunset. Light sharpening only.
            im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
        else:
            im = grade(im)
        sizes = [w for w in ((800, 1440, 2400) if (name == 'rooftop-skyline' or name.startswith('cd-')) else (800, 1440)) if w <= max(im.width, 1440)]
        for w in sizes:
            out = im.resize((w, round(w / 1.5)), Image.LANCZOS)
            out.save(OUT / f'{name}-{w}.webp', 'WEBP', quality=82, method=6)
        print(f'{name}: {im.width}px source, sizes {sizes}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
