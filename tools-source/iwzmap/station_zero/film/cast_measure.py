r"""cast_measure: the colour cast of frames in numbers (Q1, 2 Dec 2026): mean RGB of the frame, of its lit pixels, and the share of PURPLE pixels.

    python cast_measure.py <png or folder> [...]            one line per frame

purple pixel: R and B both above G by more than 8 of 255 and B within 25 % of R (a lilac or magenta cast; a warm or a grey pixel is never counted), lit = luminance over 0.12.
`mag` = mean of (R + B) / 2 - G over the lit pixels (a warm cast is negative, a magenta cast positive); `b/r` the blue over red of the lit pixels' mean.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image


def measure(path):
    a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    lit = y > 0.12
    n = max(int(lit.sum()), 1)
    purple = (r - g > 8) & (b - g > 8) & (np.abs(b - r) < 0.25 * np.maximum(r, 1))
    m = a[lit].mean(0) if lit.any() else a.reshape(-1, 3).mean(0)
    return {'mean': [round(float(v), 1) for v in a.reshape(-1, 3).mean(0)], 'lit_share': round(float(lit.mean()), 3),
            'lit_mean': [round(float(v), 1) for v in m], 'b_r': round(float(m[2] / max(m[0], 1)), 3),
            'mag': round(float(((r + b) / 2 - g)[lit].mean()) if lit.any() else 0.0, 2), 'purple': round(float(purple.sum() / n), 4)}


def main(args):
    for arg in args:
        files = sorted(glob.glob(os.path.join(arg, '**', '*.png'), recursive=True)) if os.path.isdir(arg) else [arg]
        for f in files:
            d = measure(f)
            print('%-44s mean %s lit %.2f litmean %s b/r %.2f mag %+.1f purple %.3f' % (os.path.relpath(f, arg) if os.path.isdir(arg) else os.path.basename(f), d['mean'], d['lit_share'], d['lit_mean'], d['b_r'], d['mag'], d['purple']))


if __name__ == '__main__':
    main(sys.argv[1:])
