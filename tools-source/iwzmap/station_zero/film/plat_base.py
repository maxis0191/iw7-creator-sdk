r"""plat_base: Platform A's base = plat\post_base with the old platform room's baked lights and power fixtures removed (P1, 30 Nov 2026).

    python plat_base.py [--src <plat>\post_base] [--out <plat>\base_p1]

Same reason as fare_base.py: a layer cannot remove base light rows. Edits (layout.json, ents.txt), all inside zone platform_a (box x -2400..2400, y 1200..2400):
  (a) `lights` rows of zone platform_a leave, EXCEPT the train's interior rows (x 197.5..1800.5, y 1421..1555), the trash fire omni (-2400, 1400, -340) and every row with a
      `cue` (the hint glows); `light_groups` is recounted;
  (b) the `mp_dart_lightfluo` power fixtures of the zone leave: `power_fixtures` rows, `models` rows (targetname iwz_power_fixture) and their script_model blocks of ents.txt;
  (c) the Third Rail fuse box moves with the new column: the base column was 48 wide (south face y 1976), the new shaft is 32 wide (face y 1984), so the `quest` row, the
      `models` row and both ents.txt blocks move +8 in y (the back of the box stays on the face).
A JSON report is printed. Pure and re-runnable (the output folder is rebuilt from the source).
"""
import argparse
import sys
import json
import os
import re
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:/studio'))
DATA = r'C:\studio-data\sz\film\station\plat'
BOX = (-2400.0, 1200.0, -400.0, 2400.0, 2400.0, 16.0)
CAR = (197.5, 1800.5, 1421.0, 1555.0)
FIRE = (-2400.0, 1400.0, -340.0)
FUSE_DY = 8.0


def _in(o, b=BOX):
    return b[0] <= o[0] <= b[3] and b[1] <= o[1] <= b[4] and b[2] <= o[2] <= b[5]


def problems(base):
    """what a base folder lacks that this module gives it (station_doc refuses such a base: a document of Platform A over an underived base gets the old platform
    lamps under the new ones, the blue cars beside a silver car 4 and the fuse box off its column). [] = derived"""
    out = []
    try:
        sm = open(os.path.join(base, 'smodels.txt'), encoding='utf-8').read()
        if re.search(r'(?m)^iwz_t7e_subway_car_a\s', sm):
            out.append('smodels.txt still places the blue car iwz_t7e_subway_car_a')
        bj = json.load(open(os.path.join(base, 'build.json'), encoding='utf-8'))
        roots = [str(r).replace('\\', '/') for r in ((bj.get('kit') or {}).get('dumps') or {}).get('train') or []]
        if not any(r.rstrip('/').endswith('silver_v1') for r in roots):
            out.append('build.json: the train dump roots lack silver_v1')
        lay = json.load(open(os.path.join(base, 'layout.json'), encoding='utf-8'))
        pf = [x for x in lay.get('power_fixtures') or [] if _in(x.get('origin') or [1e9, 1e9, 1e9])]
        if pf:
            out.append('layout.json: %d power fixtures of the old platform remain' % len(pf))
    except (OSError, ValueError) as e:
        out.append('unreadable base: %s' % e)
    return out


def _car(o):
    return CAR[0] <= o[0] <= CAR[1] and CAR[2] <= o[1] <= CAR[3]


def _keep_light(x):
    if x.get('zone') != 'platform_a':
        return True
    o = x['origin']
    return _car(o) or x.get('cue') or (abs(o[0] - FIRE[0]) < 1 and abs(o[1] - FIRE[1]) < 1 and abs(o[2] - FIRE[2]) < 1)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=os.path.join(DATA, 'post_base'))
    ap.add_argument('--out', default=os.path.join(DATA, 'base_p1'))
    a = ap.parse_args(argv)
    if os.path.isdir(a.out):
        shutil.rmtree(a.out)
    shutil.copytree(a.src, a.out)
    rep = {'out': a.out}
    p = os.path.join(a.out, 'layout.json')
    raw = open(p, encoding='utf-8', newline='').read()
    lay = json.loads(raw)
    old = lay['lights']
    keep = [x for x in old if _keep_light(x)]
    for x in keep:                                   # a kept row that stands outside the platform box takes the zone it is in (the audio layout places a loop per zone's lights and refuses one outside its zone)
        if x.get('zone') == 'platform_a' and not _in(x['origin']):
            for zn, zv in (lay.get('zones') or {}).items():
                b = zv.get('box')
                if zn != 'platform_a' and b and _in(x['origin'], b):
                    x['zone'] = zn
                    break
    lay['lights'] = keep
    g = {'emergency': 0, 'power': 0, 'flicker': 0}
    for x in keep:
        g[x.get('group', 'power')] = g.get(x.get('group', 'power'), 0) + 1
    lay['light_groups'] = g
    # the platform's ambient room colour: the generator's cool blue (0.80, 0.98, 1.10) tinted every surface that only the ambient reaches (the pit floor under the
    # deck's lip read as a blue strip in plat_edge, with no cool lamp reaching it: P1b's light survey); a near-neutral grey with a trace of the station's green
    amb = [0.86, 0.90, 0.88]
    zp = (lay.get('zones') or {}).get('platform_a')
    if zp and zp.get('probe'):
        zp['probe'] = amb + list(zp['probe'][3:])
    lp = os.path.join(a.out, 'lighting.txt')
    if os.path.isfile(lp):
        rows = open(lp, encoding='utf-8', newline='').read().split('\n')
        for i, r in enumerate(rows):
            w = r.split()
            if len(w) == 11 and w[0] == 'room' and [float(v) for v in w[1:7]] == [-2464.0, 1136.0, -464.0, 2464.0, 2464.0, 80.0]:
                rows[i] = ' '.join(w[:7] + ['%.3f' % v for v in amb] + w[10:])
                rep['ambient_room'] = rows[i]
        open(lp, 'w', encoding='utf-8', newline='').write('\n'.join(rows))
    zone_after = [x for x in keep if x.get('zone') == 'platform_a']
    rep['lights'] = {'before': len(old), 'after': len(keep), 'platform_a_before': sum(1 for x in old if x.get('zone') == 'platform_a'), 'platform_a_after': len(zone_after),
                     'platform_a_kept': [[x['origin'], x.get('cue') or x.get('train') or 'fire'] for x in zone_after], 'relabelled': [[x['origin'], x['zone']] for x in keep if x.get('cue') and x.get('zone') != 'platform_a'], 'light_groups': g}
    pf0 = lay.get('power_fixtures') or []
    lay['power_fixtures'] = [x for x in pf0 if not (x.get('zone') == 'platform_a' and _in(x['origin']))]
    md0 = lay.get('models') or []
    gone = [x for x in md0 if x.get('targetname') == 'iwz_power_fixture' and _in(x['origin'])]
    lay['models'] = [x for x in md0 if x not in gone]
    fb = {'quest': None, 'model': None}
    q = lay['quest'].get('trap_third_rail_fusebox')
    if q:
        fb['quest'] = list(q['origin'])
        q['origin'] = [q['origin'][0], q['origin'][1] + FUSE_DY, q['origin'][2]]
        fb['quest_to'] = q['origin']
    for x in lay['models']:
        if x.get('targetname') == 'iwz_trap_third_rail_fusebox_model':
            fb['model'] = list(x['origin'])
            x['origin'] = [x['origin'][0], x['origin'][1] + FUSE_DY, x['origin'][2]]
            fb['model_to'] = x['origin']
    rep['power_fixtures_dropped'] = {'rows': len(pf0) - len(lay['power_fixtures']), 'models': len(gone), 'origins': [x['origin'] for x in gone]}
    rep['fuse_box'] = fb
    # P1b: the three cars become the silver model (plat_train.base_rows): layout rows, smodels.txt lines, build.json's train dump roots
    import plat_train
    sp = os.path.join(a.out, 'smodels.txt')
    sraw = open(sp, encoding='utf-8', newline='').read()
    nl = chr(13) + chr(10) if chr(13) in sraw else chr(10)
    bp = os.path.join(a.out, 'build.json')
    braw = open(bp, encoding='utf-8', newline='').read()
    lay, slines, bj, trep = plat_train.base_rows(lay, sraw.split(nl), json.loads(braw))
    with open(sp, 'w', encoding='utf-8', newline='') as f:
        f.write(nl.join(slines))
    with open(bp, 'w', encoding='utf-8', newline='') as f:
        json.dump(bj, f, indent=1 if braw.startswith('{' + chr(10) + ' ') else None, separators=None if braw.startswith('{' + chr(10) + ' ') else (',', ':'))
    rep['train_base_rows'] = trep
    # the train's navigation cells (aisles, door bays, regions): plat_train.base_nav lays them on the lattice as the generator did for car 1; navgraph.bin is rewritten from them
    pp = os.path.join(a.out, 'plan.json')
    plan, nrep = plat_train.base_nav(json.load(open(pp, encoding='utf-8')))
    import mapgen
    cells = {(c[0], c[1]): c[2] for c in plan['cells']}
    corners = {(c[0], c[1]): tuple(c[2]) for c in plan['cell_corners']}
    with open(os.path.join(a.out, 'navgraph.bin'), 'wb') as f:
        f.write(mapgen.nav_graph(cells, 32, None, corners)[0])
    with open(pp, 'w', encoding='utf-8') as f:
        json.dump(plan, f)
    rep['train_nav_cells'] = nrep
    pretty = raw.startswith('{' + chr(10) + ' ')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        json.dump(lay, f, indent=1 if pretty else None, separators=None if pretty else (',', ':'))
    # ents.txt: the fixture script_models and the fuse box's two blocks
    ep = os.path.join(a.out, 'ents.txt')
    et = open(ep, encoding='utf-8', newline='').read()
    dropped, moved = [], []

    def blk(mo):
        b = mo.group(0)
        oo = re.search(r'543 "([^"]*)"', b)
        if not oo:
            return b
        try:
            o = [float(v) for v in oo.group(1).split()]
        except ValueError:
            return b
        if '822 "iwz_power_fixture"' in b and '"script_model"' in b and _in(o):
            dropped.append(oo.group(1))
            return ''
        if ('822 "iwz_trap_third_rail_fusebox"' in b or '822 "iwz_trap_third_rail_fusebox_model"' in b) and abs(o[1] - 1975.0) < 0.01:
            moved.append(oo.group(1))
            return b.replace('543 "%s"' % oo.group(1), '543 "%g %g %g"' % (o[0], o[1] + FUSE_DY, o[2]))
        return b
    et2 = re.sub(r'[{][^{}]*[}](?:' + chr(13) + '?' + chr(10) + ')?', blk, et)
    with open(ep, 'w', encoding='utf-8', newline='') as f:
        f.write(et2)
    rep['ents'] = {'fixture_blocks_dropped': len(dropped), 'fuse_blocks_moved': len(moved)}
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
