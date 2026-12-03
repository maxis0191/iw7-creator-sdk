r"""arcade_look_doc: the Underpass Arcade's lean look document (LP-arcade, 3 Dec 2026).

The whole-map document (station_doc.build, one base) with every layer removed but the Arcade's (shell, fronts, hall, lights, goods, AC2 dressing, cameras), the vision table, the
base's cuts and the neighbours' bare shells (they occlude light), after zone_light has run. Frames of the Arcade need only these, so the look copy bakes and syncs faster than the map.

    STUDIO_ROOT=C:\studio python arcade_look_doc.py --lean --out <doc folder> [--base <emit>]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import station_doc  # noqa: E402

BASE = r'C:\studio-data\sz\film\station\integ9\base'
LOOK_KEEP = ('arcade_door', 'shell', 'ceiling', 'fronts', 'south', 'hall', 'hall_dress', 'lights', 'gameplay', 'cameras', 'goods_needle_drop', 'goods_copy_stop', 'goods_hole_nine',
             'goods_heel_key', 'shops_ac2', 'zone_visions', 'room_cuts', 'post_hall', 'zone_light', 'fare_shell', 'fare_joinery', 'esc_shell', 'esc_flight')


def lean(m):
    drop = [n for n in m.order if n not in LOOK_KEEP]
    for n in drop:
        m.remove_layer(n)
    have = {o.get('name') for o in m.objects() if o.get('kind') == 'zone'}
    for o in list(m.objects()):
        zs = list(o.get('zones') or []) + ([o['zone']] if o.get('zone') else [])
        if o.get('kind') == 'door' and any(z not in have for z in zs):
            m.remove(o['id'])
        elif o.get('kind') == 'spawner':
            m.remove(o['id'])
    # the lean copy has no `power` light (they belong to the dropped zones), so there is no bank and the dark vision never releases at power on (TOOL-FAULTS A2): the dark vision is the lit one,
    # as in arcade_litview.py. The zone vision of the Arcade still grades it on top.
    a = m.settings['build']['darkness']['args']
    a[a.index('--dark') + 1] = a[a.index('--lit') + 1].replace('tonemapAdaptSpeed=0.3', 'tonemapAdaptSpeed=1')
    m.name = m.name + '_arcade'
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
