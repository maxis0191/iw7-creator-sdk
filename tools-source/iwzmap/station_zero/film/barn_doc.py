r"""barn_doc: the section-only document of the Car Barn and the Sump (worker S-B, 1 Dec 2026).

    set STUDIO_ROOT=C:\studio
    python barn_doc.py --out <doc> [--src <full station doc>] [--base <emit>] [--full]

Default (light): the layers of the east tunnel mouth (plat_tunnel*, the D13 end of it rebuilt with the Barn's door) + the Barn + the Sump on the same base and the same
settings block as the station document `--src` (a station_doc.py output: the Arcade's recipe, the darkness arguments, the kit). Every other section's layers are dropped:
the loop of this section is a few minutes shorter than the whole station's. `--full` builds the whole station document (station_doc.build) with the Barn and the Sump in it.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
DATA = r'C:\studio-data\sz\film\station'
BARN_DATA = os.path.join(DATA, 'barn')
KEEP = ('zone_visions', 'train_dress')       # train_dress: cars 5 and 6 stand in the tunnel and carry the collision of the base's car cells


def light(src, base=None, name='sz_barn'):
    from studio.doc import Map
    import plat_tunnel
    import barn_hall
    import sump_hall
    import zone_visions
    from studio import fixtures as FX
    m = Map.load(src)
    for ly in list(m.order):
        if ly not in KEEP:
            m.remove_layer(ly)
    if base:
        m.base = {'kind': 'emit', 'path': base}
    plat_tunnel.BARN = True
    m.add_layer('plat_cams')
    tun = plat_tunnel.build(m)
    barn = barn_hall.build(m)
    sump = sump_hall.build(m)
    FX.use_kit(m)
    m.path = None
    m.name, m.title = name, 'Station Zero: the Car Barn and the Sump (S-B, section only)'
    return m, {'tunnel': tun['layers'], 'barn': barn, 'sump': sump}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=os.path.join(BARN_DATA, 'doc'))
    ap.add_argument('--src', default=os.path.join(BARN_DATA, 'doc0'))
    ap.add_argument('--base', default=os.path.join(DATA, 'plat', 'base'))
    ap.add_argument('--full', action='store_true')
    a = ap.parse_args(argv)
    if a.full:
        import station_doc
        m, rep = station_doc.build(a.base, 'sz_station')
    else:
        m, rep = light(a.src, a.base)
    if os.environ.get('BARN_TEXEL'):          # draft frames only: the lightmap atlas (4096 x 4096) is full at texel 8 with the canonical map (2.83 M texels, 96 k charts): the Barn's and the Sump's charts do not fit
        m.settings.setdefault('build', {}).setdefault('bake', {})['texel'] = int(os.environ['BARN_TEXEL'])
    os.makedirs(a.out, exist_ok=True)
    m.save(a.out)
    print(json.dumps({'folder': a.out, 'summary': m.summary(), **rep}, indent=1, default=str))


if __name__ == '__main__':
    main()
