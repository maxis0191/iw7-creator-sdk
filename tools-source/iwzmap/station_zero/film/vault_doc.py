r"""vault_doc: the Bellows Vault's lean look document (V1, 2 Dec 2026).

The whole-map document (station_doc.build, one base) with every layer removed but the Vault's (bv_*), the base's cuts and the vision table, after zone_light has run (the Vault's
ambient room stays). Frames of the Vault need only the room, so the look copy bakes and syncs in a fraction of the whole map's time (T2/T3/T4 did the same for the Terminus).

    STUDIO_ROOT=C:\studio python vault_doc.py --out <doc folder> [--base <emit>] [--whole <doc folder for the whole-map document>]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import station_doc  # noqa: E402

BASE = r'C:\studio-data\sz\film\station\integ6\st\base'
KEEP_EXACT = ('room_cuts', 'zone_visions')


def lean(m):
    drop = [n for n in m.order if not (n.startswith('bv_') or n in KEEP_EXACT)]
    for n in drop:
        m.remove_layer(n)
    from studio import build as B      # the base's player start lies in the Cordon's zone (the Cordon's layers are dropped): the zone alone, no door
    m.use('bv_gameplay')
    B.zone(m, 'cordon', [-1400, 4600, -16, 2200, 5800, 892], layer='bv_gameplay', id='zone_cordon')
    m.update('zone_vault', island=True)        # lean copy only: no door joins the Vault to the start's zone any more, so it is its own navigation island
    m.name = m.name + '_vault'
    return len(drop)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', required=True)
    ap.add_argument('--base', default=BASE)
    ap.add_argument('--whole', help='also write the whole-map document here')
    a = ap.parse_args(argv)
    m, rep = station_doc.build(a.base)
    if a.whole:
        os.makedirs(a.whole, exist_ok=True)
        m.save(a.whole)
        print('whole', a.whole)
        m, rep = station_doc.build(a.base)
    n = lean(m)
    os.makedirs(a.out, exist_ok=True)
    m.save(a.out)
    print(a.out, 'dropped', n, 'layers; kept', len(m.order))


if __name__ == '__main__':
    main()
