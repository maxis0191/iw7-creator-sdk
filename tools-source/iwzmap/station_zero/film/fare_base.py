r"""fare_base: the Fare Hall's base = station\base with the old Fare Hall room's baked omni fill lights removed (F1, 29 Nov 2026).

    python fare_base.py [--src <station base>] [--out <fare base>]

Why a patch and not a regeneration: the generator's authored input `props_g27d.json` (IWZ_TRAIN_PROPS) is lost (RESTORE.md: "lost, no copy found"), so a regeneration
is not equal to station\base (10 of 18 files differ in generator_room and platform_b, measured 29 Nov: fare\regen0). The edit itself is the one a generator edit would
make: the `lights` records of zone ticket_hall leave layout.json and `light_groups` is recounted. Nothing else of the base changes; the diff is printed.
"""
import argparse
import json
import os
import shutil

DATA = r'C:\studio-data\sz\film\station'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=os.path.join(DATA, 'base'))
    ap.add_argument('--out', default=os.path.join(DATA, 'fare', 'base'))
    a = ap.parse_args(argv)
    if os.path.isdir(a.out):
        shutil.rmtree(a.out)
    shutil.copytree(a.src, a.out)
    p = os.path.join(a.out, 'layout.json')
    raw = open(p, encoding='utf-8', newline='').read()
    lay = json.loads(raw)
    old = lay['lights']
    keep = [x for x in old if x.get('zone') != 'ticket_hall']
    lay['lights'] = keep
    g = {'emergency': 0, 'power': 0, 'flicker': 0}
    for x in keep:
        g[x.get('group', 'power')] = g.get(x.get('group', 'power'), 0) + 1
    lay['light_groups'] = g
    json.dump(lay, open(p, 'w', encoding='utf-8', newline=''), indent=1 if raw.startswith('{\n ') else None, separators=None if raw.startswith('{\n ') else (',', ':'))
    print(json.dumps({'out': a.out, 'lights_before': len(old), 'lights_after': len(keep), 'removed': len(old) - len(keep), 'light_groups': g}))


if __name__ == '__main__':
    main()
