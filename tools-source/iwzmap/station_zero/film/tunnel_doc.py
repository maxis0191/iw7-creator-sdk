r"""tunnel_doc: the east tunnel's lean look document (LP-tunnel_e, 3 Dec 2026).

The whole-map document (station_doc.build, one base) with every layer removed but Platform A's (plat_*), the train's (train_*, party_car), the tunnel's, the Car Barn shell behind the
roller door, the base's cuts and the vision table, after zone_light has run. Frames of the tunnel need only these, so the look copy bakes and syncs in a fraction of the whole map's time.

    STUDIO_ROOT=C:\studio python tunnel_doc.py --lean --out <doc folder> [--base <emit>]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import station_doc  # noqa: E402

BASE = r'C:\studio-data\sz\film\station\integ9\base'
LOOK_KEEP = ('arcade_door', 'shell', 'ceiling', 'fronts', 'south', 'hall', 'gameplay', 'cameras', 'zone_visions', 'barn_shell', 'barn_pits', 'barn_lights', 'room_cuts', 'post_hall',
             'party_car', 'train_dress', 'train_lights')


def keep(n):
    return n.startswith('plat_') or n in LOOK_KEEP


def lean(m):
    drop = [n for n in m.order if not keep(n)]
    for n in drop:
        m.remove_layer(n)
    have = {o.get('name') for o in m.objects() if o.get('kind') == 'zone'}
    for o in list(m.objects()):
        zs = list(o.get('zones') or []) + ([o['zone']] if o.get('zone') else [])
        if o.get('kind') == 'door' and any(z not in have for z in zs):
            m.remove(o['id'])
    for o in list(m.objects()):
        if o.get('kind') == 'spawner':
            m.remove(o['id'])
    m.name = m.name + '_tunnel'
    return len(drop)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', required=True)
    ap.add_argument('--base', default=BASE)
    ap.add_argument('--lean', action='store_true')
    a = ap.parse_args(argv)
    m, rep = station_doc.build(a.base)
    n = lean(m) if a.lean else 0
    os.makedirs(a.out, exist_ok=True)
    m.save(a.out)
    print(a.out, 'dropped', n, 'layers; kept', len(m.order))


if __name__ == '__main__':
    main()
