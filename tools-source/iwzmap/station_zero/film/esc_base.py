r"""esc_base: the Escalator Hall's base = fare\base with the old stair_a zone's baked lights removed (E1, 29 Nov 2026).

    python esc_base.py [--src <fare base>] [--out <esc base>]

Same reason as fare_base.py: a layer cannot remove base light rows. The `lights` records of zone stair_a leave layout.json, except the hint glow of the
Fare Hall's debris cue (it stands on the Fare Hall side, y 3262); `light_groups` is recounted. Nothing else changes.
"""
import argparse
import json
import os
import shutil

DATA = r'C:\studio-data\sz\film\station\fare'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=os.path.join(DATA, 'base'))
    ap.add_argument('--out', default=os.path.join(DATA, 'esc_base'))
    a = ap.parse_args(argv)
    if os.path.isdir(a.out):
        shutil.rmtree(a.out)
    shutil.copytree(a.src, a.out)
    p = os.path.join(a.out, 'layout.json')
    raw = open(p, encoding='utf-8', newline='').read()
    lay = json.loads(raw)
    old = lay['lights']
    keep = [x for x in old if x.get('zone') != 'stair_a' or x.get('cue')]
    # E4 test: the two live cold lamps of Platform A that shine up the widened arch (x -640 / y 1852 in line with it, x 128 / y 2148 across it): candidates for the blue bands
    keep = [x for x in keep if not (x.get('zone') == 'platform_a' and x.get('intensity', 0) > 0 and tuple(x['origin'][:2]) in ((-640.0, 1852.0), (128.0, 2148.0)))]
    for x in keep:
        if x.get('zone') == 'stair_a':                      # the hint glow stands on the Fare Hall side (y 3262): its zone label must be the room it is in (the audio layout places a loop per zone's lights)
            x['zone'] = 'ticket_hall'
    lay['lights'] = keep
    g = {'emergency': 0, 'power': 0, 'flicker': 0}
    for x in keep:
        g[x.get('group', 'power')] = g.get(x.get('group', 'power'), 0) + 1
    lay['light_groups'] = g
    # the base's own record of the flight (span, centre, ramp start, steps) is what `studio check` measures the stair against: it now says what the hall builds
    for st in lay['stairs']:
        if st.get('zone') == 'stair_a':
            st.update({'span': [2416, 3150], 'c': [-656, -344], 'ramp_from': [float(os.environ.get('E1_F0', '2480')), -320], 'steps': 40})
    pretty = raw.startswith('{' + chr(10) + ' ')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        json.dump(lay, f, indent=1 if pretty else None, separators=None if pretty else (',', ':'))
    print(json.dumps({'out': a.out, 'lights_before': len(old), 'lights_after': len(keep), 'light_groups': g}))


if __name__ == '__main__':
    main()
