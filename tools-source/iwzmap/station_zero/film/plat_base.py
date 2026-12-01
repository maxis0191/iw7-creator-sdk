r"""plat_base: Platform A's base = plat\post_base with the old platform room's baked lights and power fixtures removed (P1, 30 Nov 2026).

    python plat_base.py [--src <plat>\post_base] [--out <plat>\base_p1]

Same reason as fare_base.py: a layer cannot remove base light rows. Edits (layout.json, ents.txt), all inside zone platform_a (box x -2400..2400, y 1200..2400):
  (a) `lights` rows of zone platform_a leave, EXCEPT the train's interior rows (x 197.5..1800.5, y 1421..1555), the trash fire omni (-2400, 1400, -340) and every row with a
      `cue` (the hint glows); `light_groups` is recounted;
  (b) the `mp_dart_lightfluo` power fixtures of the zone leave: `power_fixtures` rows, `models` rows (targetname iwz_power_fixture) and their script_model blocks of ents.txt;
  (c) the Third Rail fuse box moves with the new column: the base column was 48 wide (south face y 1976), the new shaft is 32 wide (face y 1984), so the `quest` row, the
      `models` row and both ents.txt blocks move +8 in y (the back of the box stays on the face).
  (d) ITEMS (30 Nov 2026, bible zones 8 and 9): Racin' Stripes (perk_machine_run) and Bon Voyages (perk_machine_voyage) swap places (Racin' Stripes on Platform A West at the
      north wall, Bon Voyages in the generator room until the Parlour exists); Tuff 'Nuff moves from x 1100 to x 1500 on the north wall, beside car 3; the Third Rail trap volume ends at the
      train's west end (x 197.5) in layout.json and in the level script; the module zero_stud (modules/zero_stud.gsc) is added to the base's modules.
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
# ITEMS: perk machines. The stock machines are the scriptables perk_machine_<name>_sign of scriptables.txt, the interaction struct is the layout `interactions` row + the ents.txt
# block; Bon Voyages has a body model (`models` row + ents.txt block). `view_*`: the lab's "interact" viewpoint 110 in front of the machine (layout `views`).
PERK_MOVES = {
    'perk_machine_run': {'old': (2630.0, 2900.0, -320.0), 'new': (-1900.0, 2382.0, -320.0), 'yaw': 270.0, 'zone': None, 'scriptable': 'perk_machine_racin_stripes_sign',
                         'view_old': [2740, 2900, -320, 180.0, 28.6], 'view_new': [-1900, 2272, -320, 90.0, 28.6]},
    'perk_machine_voyage': {'old': (-1900.0, 2382.0, -320.0), 'new': (2630.0, 2900.0, -320.0), 'yaw': 0.0, 'zone': 'generator_room', 'scriptable': None,
                            'view_old': [-1900, 2272, -320, 90.0, 28.6], 'view_new': [2740, 2900, -320, 180.0, 28.6]},
    'perk_machine_tough': {'old': (1100.0, 2370.0, -320.0), 'new': (1500.0, 2370.0, -320.0), 'yaw': 270.0, 'zone': None, 'scriptable': 'perk_machine_tuff_nuff_sign',
                           'view_old': [1100, 2260, -320, 90, 28.6], 'view_new': [1500, 2260, -320, 90, 28.6]},
}
TRAP_X1 = 197.5                          # the Third Rail volume ends at the train's west end (car 1's west face)
MODULES = ('zero_stud',)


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


def _same(a, b, tol=1.0):
    return all(abs(float(a[i]) - float(b[i])) <= tol for i in range(3))


def items_layout(lay):
    """ITEMS: the perk swap and Tuff 'Nuff's move in layout.json (interactions, hint-glow lights, body models, views) and the trap volume's end. -> report rows"""
    rep = {'perks': {}, 'trap_volume': None}
    views = []
    for kind, mv in PERK_MOVES.items():
        r = {'old': list(mv['old']), 'new': list(mv['new']), 'yaw': mv['yaw'], 'interactions': 0, 'lights': 0, 'models': 0, 'views': 0}
        for it in lay['interactions']:
            if it.get('kind') == kind and _same(it['origin'], mv['old']):
                it['origin'] = [mv['new'][0], mv['new'][1], mv['new'][2]]
                it['yaw'] = mv['yaw']
                if mv['zone'] and it.get('zone'):
                    it['zone'] = mv['zone']
                r['interactions'] += 1
        for x in lay['lights']:
            if x.get('cue') == kind and _same((x['origin'][0], x['origin'][1], mv['old'][2]), mv['old']):
                x['origin'] = [mv['new'][0], mv['new'][1], x['origin'][2]]
                if mv['zone']:
                    x['zone'] = mv['zone']
                r['lights'] += 1
        for x in lay['models']:
            if x.get('targetname') == 'iwz_perk_body' and x.get('model') == kind.replace('perk_machine_', 'iwz_perk_machine_') and _same(x['origin'], mv['old']):
                x['origin'] = [mv['new'][0], mv['new'][1], mv['new'][2]]
                x['yaw'] = mv['yaw']
                r['models'] += 1
        for key in ('interact', 'fp'):                                 # decided on the untouched rows first (two machines swap places: a moved row must not match the other's old view)
            for v in (lay.get('views') or {}).get(key) or []:
                if len(v) >= 5 and [float(c) for c in v[:5]] == [float(c) for c in mv['view_old']]:
                    views.append((v, mv['view_new']))
                    r['views'] += 1
        rep['perks'][kind] = r
        if r['interactions'] != 1 or r['lights'] != 1:
            raise SystemExit('plat_base: %s not found consistently in layout.json (interactions %d, lights %d): the base is not the expected one' % (kind, r['interactions'], r['lights']))
    for v, new in views:
        v[:5] = new
    q = lay['quest'].get('trap_third_rail_volume')
    if q:
        rep['trap_volume'] = {'old': list(q['box'])}
        q['box'] = [q['box'][0], q['box'][1], q['box'][2], TRAP_X1, q['box'][4], q['box'][5]]
        rep['trap_volume']['new'] = list(q['box'])
    return rep


def items_files(out):
    """ITEMS: ents.txt blocks of the moved perks, scriptables.txt rows, the trap volume in the level script. -> report"""
    rep = {'ents_blocks': 0, 'scriptables': [], 'gsc_trap_max': None}
    ep = os.path.join(out, 'ents.txt')
    et = open(ep, encoding='utf-8', newline='').read()

    def blk(mo):
        b = mo.group(0)
        nm = re.search(r'638 "([^"]*)"', b)
        oo = re.search(r'543 "([^"]*)"', b)
        mv = PERK_MOVES.get(nm.group(1)) if nm else None
        if not mv or not oo:
            return b
        o = [float(v) for v in oo.group(1).split()]
        if not _same(o, mv['old']):
            return b
        b = b.replace('543 "%s"' % oo.group(1), '543 "%g %g %g"' % mv['new'])
        b = re.sub(r'65 "[^"]*"', '65 "0 %g 0"' % mv['yaw'], b)
        rep['ents_blocks'] += 1
        return b
    et2 = re.sub(r'[{][^{}]*[}]', blk, et)
    with open(ep, 'w', encoding='utf-8', newline='') as f:
        f.write(et2)
    sp = os.path.join(out, 'scriptables.txt')
    raw = open(sp, encoding='utf-8', newline='').read()
    rows = raw.split(chr(10))
    for i, ln in enumerate(rows):
        w = ln.split()
        for mv in PERK_MOVES.values():
            if mv['scriptable'] and len(w) == 6 and w[0] == mv['scriptable'] and _same([float(v) for v in w[2:5]], mv['old']):
                rows[i] = '%s %s %g %g %g %g' % (w[0], w[1], mv['new'][0], mv['new'][1], mv['new'][2], mv['yaw'])
                rep['scriptables'].append(rows[i])
    with open(sp, 'w', encoding='utf-8', newline='') as f:
        f.write(chr(10).join(rows))
    gp = os.path.join(out, 'cp_iwz.gsc')
    g = open(gp, encoding='utf-8', newline='').read()
    old = 'level.iwz_trap_max = ( 2600, 1600, -350 );'
    if old not in g:
        raise SystemExit('plat_base: the trap volume line of the level script is not as expected: %s' % old)
    new = 'level.iwz_trap_max = ( %g, 1600, -350 );' % TRAP_X1
    with open(gp, 'w', encoding='utf-8', newline='') as f:
        f.write(g.replace(old, new, 1))
    rep['gsc_trap_max'] = new
    return rep


def items_modules(out):
    """ITEMS: the game-script modules of this package (modules/<name>.gsc, opt-in) written into the base, listed in layout.json, started by the level script after the zone
    visions: the document's markers fill their tables when Studio rebuilds modules/ (studio/basegame.py). -> report"""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    import sz_modules
    lp = os.path.join(out, 'layout.json')
    raw = open(lp, encoding='utf-8', newline='').read()
    lay = json.loads(raw)
    for n in MODULES:
        if n not in (lay.get('modules') or []):
            lay['modules'] = list(lay.get('modules') or []) + [n]
    pretty = raw.startswith('{' + chr(10) + ' ')
    with open(lp, 'w', encoding='utf-8', newline='') as f:
        json.dump(lay, f, indent=1 if pretty else None, separators=None if pretty else (',', ':'))
    done = sz_modules.emit(os.path.join(out, 'modules'), lay.get('markers') or [], lay.get('volumes') or [], lay.get('map', 'cp_iwz'), only=list(MODULES))
    gp = os.path.join(out, 'cp_iwz.gsc')
    g = open(gp, encoding='utf-8', newline='').read()
    nl = chr(13) + chr(10) if chr(13) in g else chr(10)
    anchor = 'cp_iwz_visions::init();'
    for n in MODULES:
        call = '    level thread scripts' + chr(92) + 'cp' + chr(92) + 'maps' + chr(92) + 'cp_iwz' + chr(92) + 'cp_iwz_%s::init();' % n
        if call.strip() in g:
            continue
        i = g.index(anchor)
        j = g.index(chr(10), i)
        g = g[:j + 1] + call + nl + g[j + 1:]
    with open(gp, 'w', encoding='utf-8', newline='') as f:
        f.write(g)
    return {'modules': done, 'layout_modules': lay['modules']}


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
    rep['items'] = items_layout(lay)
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
    rep['items_files'] = items_files(a.out)
    rep['items_modules'] = items_modules(a.out)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
