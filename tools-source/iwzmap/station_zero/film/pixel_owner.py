r"""pixel_owner: which surfaces and materials own a box of a frame (worker R5, 29 Nov 2026). A table `box -> record -> material -> share` from Studio's pick rays.

    python pixel_owner.py <doc folder> <frame.png> x0,y0,x1,y1 [x0,y0,x1,y1 ...] [--grid 14] [--out table.json]
A box with no hit says so. By pixel, not by name: the record that draws a pixel is the one to fix."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import doc as D  # noqa: E402
from studio import pick as P  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('doc')
    ap.add_argument('shot')
    ap.add_argument('boxes', nargs='+')
    ap.add_argument('--grid', type=int, default=14)
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    m = D.Map.load(a.doc)
    W = P.World(m, base=True, props=True, refine=True)
    rows = []
    for b in a.boxes:
        r = P.pick(m, a.shot, box=[float(v) for v in b.split(',')], grid=a.grid, world=W)
        for h in r.get('histogram', [])[:6]:
            rows.append({'box': b, 'share': h['share'], 'record': h['id'], 'material': h.get('material') or h.get('model'), 'layer': h.get('layer')})
            print('%-18s %5.2f  %-52s %-40s %s' % (b, h['share'], h['id'], h.get('material') or h.get('model'), h.get('layer')))
    if a.out:
        json.dump(rows, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
