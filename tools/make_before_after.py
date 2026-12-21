"""Side-by-side "before / after" sheets from two screenshot folders (UI Pass 2 phase reviews).

python -B tools/make_before_after.py --before output/ui-pass2/before/screenshots \
    --after output/ui-pass2/b1/screenshots --out docs/ui_pass2/phase-B1/before-after \
    main-menu=front-main-menu:menu-light-en_gb pause=ingame-pause-menu-female:pause-en_gb

Each NAME=BEFORE:AFTER pair becomes NAME.jpg: the two screenshots scaled to 960 px wide, side by side,
with a caption bar. --contact NAME=a,b,c,... makes a captioned grid of several --after screenshots.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / 'game/fonts/nunito/Nunito-VariableFont_wght.ttf'
BAR = 44
BG = (33, 25, 47)
INK = (251, 244, 236)


def font(size):
    try:
        return ImageFont.truetype(str(FONT), size)
    except OSError:
        return ImageFont.load_default()


def tile(path, width):
    im = Image.open(path).convert('RGB')
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def captioned(images, captions, cols, width):
    tiles = [tile(p, width) for p in images]
    th = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * width + (cols + 1) * 8, rows * (th + BAR) + (rows + 1) * 8), BG)
    draw = ImageDraw.Draw(sheet)
    f = font(22)
    for i, (t, caption) in enumerate(zip(tiles, captions)):
        x = 8 + (i % cols) * (width + 8)
        y = 8 + (i // cols) * (th + BAR + 8)
        draw.text((x + 6, y + 9), caption, fill=INK, font=f)
        sheet.paste(t, (x, y + BAR))
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--contact', action='append', default=[], help='NAME=shot,shot,... from --after')
    parser.add_argument('--cols', type=int, default=3)
    parser.add_argument('pairs', nargs='*', help='NAME=BEFORE:AFTER (screenshot names without .png)')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for pair in args.pairs:
        name, shots = pair.split('=', 1)
        before, after = shots.split(':', 1)
        sheet = captioned([args.before / (before + '.png'), args.after / (after + '.png')],
                          ['Before: ' + before, 'After: ' + after], 2, 960)
        sheet.save(args.out / (name + '.jpg'), quality=86, optimize=True)
        print('wrote', args.out / (name + '.jpg'))
    for contact in args.contact:
        name, shots = contact.split('=', 1)
        shots = shots.split(',')
        sheet = captioned([args.after / (s + '.png') for s in shots], shots, args.cols, 640)
        sheet.save(args.out / (name + '.jpg'), quality=84, optimize=True)
        print('wrote', args.out / (name + '.jpg'))


if __name__ == '__main__':
    main()
