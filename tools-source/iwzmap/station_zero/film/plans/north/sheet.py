r"""sheet: the contact sheet of the north section's frames (worker S-N).

    python sheet.py <frames folder holding on\*.png> <out.png> [cam,cam,...]

Takes the named cameras (default: the ten north_* cameras below) in order, 4 per row, 640 x 360 each, the camera name written on each tile.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

TEN = ['north_cord_plaza', 'north_cord_entrance', 'north_cord_stair', 'north_cord_hoist', 'north_cord_tent', 'north_cord_van',
       'north_post_lobby', 'north_post_counter', 'north_post_duty', 'north_post_cell']


def main():
    d, out = sys.argv[1], sys.argv[2]
    names = sys.argv[3].split(',') if len(sys.argv) > 3 else TEN
    fs = []
    for n in names:
        hit = glob.glob(os.path.join(d, 'on', n + '.png')) or glob.glob(os.path.join(d, n + '.png'))
        if hit:
            fs.append(hit[0])
    W, H, C = 640, 360, 4
    rows = (len(fs) + C - 1) // C
    sh = Image.new('RGB', (W * C, H * rows))
    for i, f in enumerate(fs):
        im = Image.open(f).convert('RGB').resize((W, H))
        ImageDraw.Draw(im).text((6, 4), os.path.basename(f)[:-4], fill=(255, 255, 0))
        sh.paste(im, ((i % C) * W, (i // C) * H))
    sh.save(out)
    print(len(fs), 'of', len(names), out)


if __name__ == '__main__':
    main()
