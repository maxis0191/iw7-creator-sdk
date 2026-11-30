"""Contact sheet of proof frames: python -B sheet.py <out.png> <cols> <frame.png> [...]  (each tile labelled with its file stem)."""
import os
import sys

from PIL import Image, ImageDraw


def main():
    out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    tw = 640
    tiles = []
    for f in files:
        im = Image.open(f).convert('RGB')
        th = int(im.height * tw / im.width)
        tiles.append((os.path.splitext(os.path.basename(f))[0], im.resize((tw, th), Image.Resampling.LANCZOS)))
    th = max(t[1].height for t in tiles)
    rows = -(-len(tiles) // cols)
    sh = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    d = ImageDraw.Draw(sh)
    for i, (name, im) in enumerate(tiles):
        x, y = (i % cols) * tw, (i // cols) * th
        sh.paste(im, (x, y))
        d.text((x + 6, y + 4), name, fill=(255, 255, 0))
    sh.save(out)
    print(out, sh.size)


if __name__ == '__main__':
    main()
