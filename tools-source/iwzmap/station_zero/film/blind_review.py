"""Blind frame review: build a shuffled review set, then score the reviewers' answers by origin.

build: python blind_review.py build <review_dir> <key_dir> --brief <BRIEF.md> --seed N  ORIGIN=SRC [ORIGIN=SRC ...]
  ORIGIN=SRC#N takes N frames of the set (picked with the seed). SRC is a folder of PNG frames (every *.png), a single PNG, or prev:<key.json>:<origin> (the frames of that origin in an
  earlier review, taken from that review's own frames folder, so anchors stay byte-identical across rounds).
  Writes <review_dir>/frames/frame_NN.png and <review_dir>/BRIEF.md (with the frame count), and the key to <key_dir>/key.json,
  outside the reviewers' folder.
score: python blind_review.py score <review_dir> <key_dir>
  Reads <review_dir>/reviewer_*.json and prints, per origin: frames, mean of the five scores, mean per axis, share shipped,
  and the weakest-thing lines of the origin given as --detail.
"""
import argparse
import glob
import json
import os
import random
import re
import shutil
import statistics

AXES = ('sense_of_place', 'readability', 'density', 'lighting', 'materials')


def sources(spec):
    origin, src = spec.split('=', 1)
    if src.startswith('prev:'):
        key_path, want = src[5:].rsplit(':', 1)      # the path itself holds a drive colon: split on the last one
        key = json.load(open(key_path))
        # the review folder of a key <film>/control/r2/<name>_key/key.json is <film>/<name>
        name = os.path.basename(os.path.dirname(key_path))[:-len('_key')]
        film = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(key_path))))
        rdir = os.path.join(film, name, 'frames')
        return origin, [(os.path.join(rdir, f), v['source']) for f, v in sorted(key.items()) if v['origin'] == want]
    if os.path.isdir(src):
        return origin, [(p, p) for p in sorted(glob.glob(os.path.join(src, '*.png')))]
    return origin, [(src, src)]


def build(a):
    items = []
    for spec in a.sets:
        take = None
        if re.search(r'#\d+$', spec):                  # ORIGIN=SRC#N: N frames of that set, picked with the seed
            spec, take = spec.rsplit('#', 1)
        origin, lst = sources(spec)
        if take:
            lst = sorted(random.Random(a.seed).sample(lst, min(int(take), len(lst))))
        if not lst:
            raise SystemExit('no frames for %s' % spec)
        items += [(origin, p, s) for p, s in lst]
    random.Random(a.seed).shuffle(items)
    fdir = os.path.join(a.review_dir, 'frames')
    if os.path.exists(fdir) and os.listdir(fdir):
        raise SystemExit('%s is not empty' % fdir)
    os.makedirs(fdir, exist_ok=True)
    os.makedirs(a.key_dir, exist_ok=True)
    key = {}
    for i, (origin, path, src) in enumerate(items, 1):
        name = 'frame_%02d.png' % i
        shutil.copyfile(path, os.path.join(fdir, name))
        key[name] = {'origin': origin, 'source': src}
    with open(os.path.join(a.key_dir, 'key.json'), 'w') as f:
        json.dump(key, f, indent=1)
    brief = open(a.brief, encoding='utf-8').read()
    brief = re.sub(r'\b\d+ frames\b', '%d frames' % len(items), brief)
    brief = re.sub(r'frame_01\.png\s*\nto frame_\d+\.png|frame_01\.png to frame_\d+\.png', 'frame_01.png to frame_%02d.png' % len(items), brief)
    brief = re.sub(r'`[^`]*\\frames`', lambda m: '`%s`' % os.path.abspath(fdir).replace('/', '\\'), brief)
    brief = re.sub(r'Every one of the \d+ frames', 'Every one of the %d frames' % len(items), brief)
    with open(os.path.join(a.review_dir, 'BRIEF.md'), 'w', encoding='utf-8') as f:
        f.write(brief)
    print(json.dumps({'frames': len(items), 'origins': {o: sum(1 for x in items if x[0] == o) for o in sorted({x[0] for x in items})}}))


def score(a):
    key = json.load(open(os.path.join(a.key_dir, 'key.json')))
    per = {}
    for rf in sorted(glob.glob(os.path.join(a.review_dir, 'reviewer_*.json'))):
        frames = json.load(open(rf, encoding='utf-8'))['frames']
        missing = sorted(set(key) - set(frames))
        if missing:
            print('%s misses %d frames' % (os.path.basename(rf), len(missing)))
        for name, r in frames.items():
            if name not in key:
                continue
            per.setdefault(key[name]['origin'], []).append((os.path.basename(rf), name, r))
    out = {}
    for origin, rows in sorted(per.items()):
        axes = {ax: round(statistics.mean(r[ax] for _, _, r in rows), 2) for ax in AXES}
        out[origin] = {'answers': len(rows), 'mean': round(statistics.mean(axes.values()), 2), 'axes': axes,
                       'shipped': round(sum(1 for _, _, r in rows if str(r.get('shipped')).lower() == 'yes') / len(rows), 2)}
    print(json.dumps(out, indent=1))
    for origin in a.detail or []:
        print('--- weakest, %s' % origin)
        for rv, name, r in sorted(per.get(origin, []), key=lambda x: (key[x[1]]['source'], x[0])):
            print('%s %s %.1f %s' % (os.path.basename(key[name]['source']), rv, statistics.mean(r[ax] for ax in AXES), r.get('weakest')))


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest='cmd', required=True)
    b = sp.add_parser('build')
    b.add_argument('review_dir')
    b.add_argument('key_dir')
    b.add_argument('--brief', required=True)
    b.add_argument('--seed', type=int, default=12)
    b.add_argument('sets', nargs='+')
    s = sp.add_parser('score')
    s.add_argument('review_dir')
    s.add_argument('key_dir')
    s.add_argument('--detail', nargs='*')
    a = p.parse_args()
    build(a) if a.cmd == 'build' else score(a)


if __name__ == '__main__':
    main()
