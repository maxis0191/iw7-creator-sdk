r"""station_doc: the ONE document of the Station Zero rebuild (integrator I1, 28 Nov 2026).

    the base without Pack-a-Punch, lit first (B1; regenerated from this SDK: C:\studio-data\sz\film\station\regen.sh <base> IWZ_LIT_FIRST=1)
  + the Underpass Arcade: the shell (arcade_shell.py, L1's key lights and lit vision) and the goods of its four shops (goods_<shop>.py)
  + the Terminus (terminus.build: zone island, the machine on its post, the arrival marker, its vision variant `term` on cp_frontend)

One Map, one settings block: the shell's recipe (allbaked2: kit dumps, darkness arguments with the dark exposure -5.5) with L1's lit keys
(light_rules.LIT_VISION) as the map's lit vision, the Terminus variant added by terminus.vision. The round-19 layers of B1's document (the old
Arcade, 1,808 of its 1,867 dressing objects inside the Arcade box) are NOT carried: the new Arcade replaces them.

    set STUDIO_ROOT=C:\studio
    python station_doc.py [--out <doc>] [--base <emit>] [--look]

--look also writes <doc>_look: the same document with the lit vision = the Terminus keys, for the Terminus room's own frames only (the camera of
`live shot` is no rider, so it never gets the rider's vision; T1-TERMINUS "Changes after the first frames").
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = r'C:\studio-data\sz\film\station'
os.environ.setdefault('SZ_TERMINUS_DERIVED', os.path.join(DATA, 'art'))      # the Terminus's derived pictures (floor paper, reel, ink) of this document
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import arcade_doc  # noqa: E402
import l2_lights  # noqa: E402
import light_rules  # noqa: E402
import terminus  # noqa: E402
import fare_hall  # noqa: E402
import esc_hall  # noqa: E402
import plat_west  # noqa: E402
import plat_train  # noqa: E402
import plat_dress  # noqa: E402
import plat_items  # noqa: E402
import plat_tunnel  # noqa: E402
import barn_hall  # noqa: E402
import sump_hall  # noqa: E402
import north_post  # noqa: E402
import north_cordon  # noqa: E402
import west_breach  # noqa: E402
import west_parlour  # noqa: E402
import west_vault  # noqa: E402
import east_cabin  # noqa: E402
import east_hall  # noqa: E402
import exch_stair  # noqa: E402
import exch_hall  # noqa: E402
import boneyard_yard  # noqa: E402
import boneyard_shelter  # noqa: E402
import zone_visions  # noqa: E402
import zone_light  # noqa: E402
import post_cams  # noqa: E402
from studio import fixtures as FX  # noqa: E402

BASE = os.path.join(DATA, 'base')
OUT = os.path.join(DATA, 'doc')
NAME = 'sz_station'
DARK_EXPOSURE = '-5.5'


def _kv(arg):
    return dict(x.split('=', 1) for x in arg.split(';') if x)


def settings_report(m):
    """what the one settings block says, checked: the dark exposure, the lit keys, the Terminus variant and its alias"""
    a = m.settings['build']['darkness']['args']
    dark, lit = _kv(a[a.index('--dark') + 1]), _kv(a[a.index('--lit') + 1])
    variants = dict(v.split(':', 1) for v in a[a.index('--variants') + 1].split('|') if v)
    alias = dict(x.split('=', 1) for x in a[a.index('--alias') + 1].split(',') if x)
    out = {'dark_exposure': dark.get('tonemapExposureAdjust'),
           'lit_vision_is_light_rules': all(lit.get(k) == v for k, v in light_rules.LIT_VISION.items()),
           'term_variant': variants.get(terminus.VISION_VARIANT) == terminus.VISION_KEYS,
           'term_alias': alias.get(terminus.VISION_NAME) == terminus.VISION_VARIANT,
           'kit_models': len(m.settings['build']['kit'].get('models') or [])}
    bad = [k for k, v in out.items() if v is False] + ([] if out['dark_exposure'] == DARK_EXPOSURE else ['dark_exposure'])
    out['ok'] = not bad
    out['bad'] = bad
    return out


def _post_kit(m, base):
    """the Capsule Post models of a base emit that names a `post` dump root (sz_post_place.py overlay): listed as `post:<name>` kit models so the build links the
    hatch bodies, tube pieces and the moving parts the module spawns"""
    bp = os.path.join(base, 'build.json')
    if not os.path.isfile(bp):
        return 0
    roots = (json.load(open(bp, encoding='utf-8')).get('kit') or {}).get('dumps', {}).get('post')
    if not roots:
        return 0
    lay = json.load(open(os.path.join(base, 'layout.json'), encoding='utf-8'))
    names = [n for n in lay.get('kit_models', []) if n.startswith('iwz_post_')]
    b = dict(m.settings.get('build') or {})
    kit = dict(b.get('kit') or {})
    kit['dumps'] = dict(kit.get('dumps') or {}, post=list(roots))
    kit['models'] = list(dict.fromkeys(list(kit.get('models') or []) + ['post:' + n for n in names]))
    b['kit'] = kit
    m.settings['build'] = b
    m._rev += 1
    _post_props(m, base)
    return len(names)


def _post_props(m, base):
    """CP4: the Post's static models inside a box where a layer of the document replaces the base's props (the Fare Hall's old inside) are removed with the base's
    dressing, which hid the hall's pipe: the same rows are added as props of the document, which the replace does not touch (Studio based.py: the cut runs on the base's rows only)"""
    import studio.build as SB
    boxes = [o['box'] for o in m.objects() if o['kind'] == 'replace' and o.get('box') and 'props' in (o.get('what') or [])]
    sp = os.path.join(base, 'smodels.txt')
    if not boxes or not os.path.isfile(sp):
        return 0
    n = 0
    m.use('post_hall')
    for ln in open(sp, encoding='utf-8').read().splitlines():
        w = ln.split()
        if len(w) < 8 or not w[0].startswith('iwz_post_'):
            continue
        p = [float(v) for v in w[1:4]]
        if any(b[0] <= p[0] <= b[3] and b[1] <= p[1] <= b[4] and b[2] <= p[2] <= b[5] for b in boxes):
            SB.prop(m, w[0], p, angles=[float(v) for v in w[4:7]], layer='post_hall', id='post_hall_%d' % n)
            n += 1
    return n


def _base_cuts(m, base):
    """T0: the rooms base_compose.py removed from the base (`remove_room`, listed in <base>/cuts.json): one Studio `replace` layer per room cuts its render, collision and navigation
    from the base's geometry at emit (the base's rows and entity blocks of the room are already gone from its files)"""
    cp = os.path.join(base, 'cuts.json')
    if not os.path.isfile(cp):
        return []
    import studio.build as SB
    cuts = json.load(open(cp, encoding='utf-8'))['cuts']
    m.use('room_cuts')
    for c in cuts:
        SB.replace(m, box=c['box'], what=c['what'], layer='room_cuts', id=c['id'])
    return [c['id'] for c in cuts]


def build(base=BASE, name=NAME):
    import plat_base
    bad = plat_base.problems(base)
    if bad:
        raise SystemExit('station_doc: the base %s is not derived for Platform A (%s). Derive it first: python -B plat_base.py --src <base> --out <derived base> '
                         '(film/plans/plat/base.sh then plat_base.py, as film/plans/plat/r_final.sh does)' % (base, '; '.join(bad)))
    m, done, missing = arcade_doc.build(name=name, base=base)      # the shell's recipe is the map's settings block
    if missing:
        raise SystemExit('station_doc: goods modules missing: %s' % ', '.join(missing))
    layers = terminus.build(m)                                      # its layers and its vision variant
    l2 = l2_lights.apply(m, arcade_doc.SHELL)                           # L2: the Arcade's light design, a post-pass over light records only
    zv = zone_visions.apply(m)                                      # F5: the section visions (one table), switched per player by modules/visions.gsc
    fare = fare_hall.build(m, arcade_doc.SHELL)                      # F1: the Fare Hall (after l2_lights: its lights are its own)
    esc = esc_hall.build(m)                                          # E1: the Escalator Hall (after the Fare Hall)
    plat = plat_west.build(m)                                       # P1: Platform A (shell, columns, light, cameras)
    train = plat_train.build(m)                                     # T1: the 23:47 (car 4, inside light, the bottle, train cameras)
    dress = plat_dress.build(m)                                     # P2: Platform A's places, litter, decals and six spawners
    items = plat_items.build(m, base)                               # ITEMS: zone 8/9 gameplay contents (SMG wall buy, ceiling spawner, zero stud and clock markers, Party Car, mural 1)
    plat_tunnel.BARN = True                                          # D13 is a real door into the Car Barn (S-B)
    tunnel = plat_tunnel.build(m)                                   # the east tunnel mouth, the cess, the roller door (worker TUNNEL)
    barn = barn_hall.build(m)                                       # S-B: the Car Barn (zone 11), D13 D14 D15
    sump = sump_hall.build(m)                                       # S-B: the Sump (zone 14)
    npost = north_post.build(m)                                      # S-N: the Transit Police Post (D5), after the Fare Hall it opens onto
    ncord = north_cordon.build(m)                                    # S-N: the Cordon (D1, D2), the plaza above the Fare Hall's entrance stair and the Post's hoist stair
    wbr = west_breach.build(m)                                       # S-W: the Breach (D6), the ramp from the Fare Hall's west wall
    wpa = west_parlour.build(m)                                      # S-W: the Parlour (D10), the Capsule Post's PARLOUR hatch
    wbv = west_vault.build(m)                                        # S-W: the Bellows Vault (the lever)
    ecab = east_cabin.build(m)                                      # S-E: the Signal Cabin (D11, D12), replaces maint_corridor; the platform's east end wall is rebuilt there
    ehall = east_hall.build(m)                                      # S-E: the Converter Hall (D12, D16, power breaker), replaces generator_room
    xst = exch_stair.build(m)                                       # S-X: the Staff Stair and Dock (D17), from the Police Post's east wall down to the Exchange
    xhl = exch_hall.build(m)                                        # S-X: the Lodestar Exchange (D16, D17, the hatch), replaces control_room
    byd = boneyard_yard.build(m)                                    # S-Y: the Boneyard (D8, D9), replaces the base room service_tunnel
    shl = boneyard_shelter.build(m)                                 # S-Y: Shelter 7 (D7), west of the Arcade
    FX.use_kit(m)                                                   # one kit list: the models of both sections
    cuts = _base_cuts(m, base)                                       # T0: the rooms of the base that a section removed (base_compose.py remove_room)
    pcams = post_cams.build(m)                                        # P3: a camera per Capsule Post hatch and the lever
    post = _post_kit(m, base)                                        # CP3: the Capsule Post's models (a base that carries the post dump root)
    zl = zone_light.apply(m)                                           # Q1: the ambient room of every zone that has none, the lamps over the dark hatches (after every section: it updates their zone objects)
    light_rules.apply_zone_levels(m.settings)                         # X2: per-zone light level (Studio scales fl.lights by zone at expand); a zone is never graded by exposure alone
    light_rules.apply_bake_bounces(m.settings)                        # integ14: 4 indirect bounces through the build recipe (the base's build.json says 3; lighting.bounces would be overridden)
    m._rev += 1
    tx = os.environ.get('SZ_BAKE_TEXEL')                              # opt-in, default unset: a coarser texel for DRAFT frames while the map's lightmap atlas is full (LM1 packs it properly); named in every report that uses it
    if tx:
        b = dict(m.settings.get('build') or {})
        bk = dict(b.get('bake') or {})
        bk['texel'] = float(tx)
        b['bake'] = bk
        m.settings['build'] = b
        m._rev += 1
    # I1 (integ check OPEN_NO_SKY): the Cordon street (+192, open to the night) and any open place draw a sky: the template's own night sky (cp_zmb, no sun of its own, bake sky light 0.04); the veil stays what the recipe sets (fogMaxOpacity 0.03)
    lt = dict(m.settings.get('lighting') or {})
    lt.setdefault('sky', {'name': 'cp_zmb'})
    vis = dict(lt.get('vision') or {})
    vis.setdefault('fogMaxOpacity', 0.03)
    lt['vision'] = vis
    m.settings['lighting'] = lt
    m._rev += 1
    m.name, m.title = name, 'Station Zero: the base without Pack-a-Punch + the Underpass Arcade + the Terminus (I1)'
    return m, {'goods': done, 'terminus_layers': layers, 'l2_lights': l2, 'fare': fare, 'esc': esc, 'plat': plat, 'train': train, 'dress': dress, 'items': items, 'tunnel': tunnel, 'barn': barn, 'sump': sump, 'north_post': npost, 'north_cordon': ncord, 'west_breach': wbr, 'west_parlour': wpa, 'west_vault': wbv, 'east_cabin': ecab, 'east_hall': ehall, 'exch_stair': xst, 'exch_hall': xhl, 'boneyard': byd, 'shelter7': shl, 'zone_visions': zv, 'zone_light': zl, 'post_cams': pcams, 'post_kit': post, 'room_cuts': cuts}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--base', default=BASE)
    ap.add_argument('--look', action='store_true')
    ap.add_argument('--look-section', action='append', default=[], help='also write <doc>_<section>: the lit vision = the grade of that section (zone_visions), for its own frames')
    a = ap.parse_args(argv)
    m, rep = build(a.base)
    st = settings_report(m)
    if not st['ok']:
        raise SystemExit('station_doc: settings block wrong: %s' % st)
    os.makedirs(a.out, exist_ok=True)
    m.save(a.out)
    out = {'folder': a.out, 'base': a.base, 'summary': m.summary(), 'settings': st, **rep}
    if a.look:
        terminus.look_copy(m)
        lk = a.out.rstrip('\\/') + '_look'
        os.makedirs(lk, exist_ok=True)
        m.path = None
        m.save(lk)
        out['look'] = lk
    for sec in a.look_section:
        m2, _ = build(a.base)
        zone_visions.look_copy(m2, sec)
        lk = a.out.rstrip('/\\') + '_' + sec
        os.makedirs(lk, exist_ok=True)
        m2.save(lk)
        out['look_' + sec] = lk
    print(json.dumps(out, indent=1, default=str))


if __name__ == '__main__':
    main()
