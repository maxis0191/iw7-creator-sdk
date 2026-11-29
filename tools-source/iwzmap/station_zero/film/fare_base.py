r"""fare_base: the Fare Hall's base = station\base with the old Fare Hall room's baked omni fill lights removed (F1, 29 Nov 2026).

    python fare_base.py [--src <station base>] [--out <fare base>]

Why a patch and not a regeneration: the generator's authored input `props_g27d.json` (IWZ_TRAIN_PROPS) is lost (RESTORE.md: "lost, no copy found"), so a regeneration
is not equal to station\base (10 of 18 files differ in generator_room and platform_b, measured 29 Nov: fare\regen0). The edit itself is the one a generator edit would
make: the `lights` records of zone ticket_hall leave layout.json and `light_groups` is recounted. Nothing else of the base changes; the diff is printed.
"""
import argparse
import json
import sys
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
    # F2: the old room's trash fire (fx row of zone ticket_hall at (-100, 4440, 10)), its line in the level script's ambient FX table, the hall's placed ambient kit rows
    fx_old = lay.get('fx') or []
    fx_drop = [x for x in fx_old if x.get('zone') == 'ticket_hall']
    lay['fx'] = [x for x in fx_old if x.get('zone') != 'ticket_hall']
    placed = lay.get('fx_placed') or []
    placed_drop = [x for x in placed if str(x.get('name', '')).startswith('hall_')]
    lay['fx_placed'] = [x for x in placed if x not in placed_drop]
    pretty = raw.startswith('{' + chr(10) + ' ')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        json.dump(lay, f, indent=1 if pretty else None, separators=None if pretty else (',', ':'))
    gp = os.path.join(a.out, 'cp_iwz.gsc')
    gtxt = open(gp, encoding='utf-8', newline='').read()
    needle = 'iwz_fx( "iwz_fx_0", ( -100, 4440, 10 ), 1 );'
    lines = gtxt.split(chr(10))
    kept = [ln for ln in lines if needle not in ln]
    # F6: the old hall's placed ambient kit is also written into the level script as iwz_fx_def rows (hall_motes, hall_glitter, hall_cone: dust motes and a light cone at (-1000, 3800, 200)
    # and (-600, 3400, 300), inside the new hall): the layout rows were dropped above, these lines are the ones the game plays (the orange glow of the review frames)
    kept = [ln for ln in kept if 'iwz_fx_def( "hall_' not in ln]
    with open(gp, 'w', encoding='utf-8', newline='') as f:
        f.write(chr(10).join(kept))
    # F6: the old room's own ceiling lamps and a stray pipe are script models of ents.txt (iwz_power_fixture, models mp_dart_lightfluo[_on], pipe_metal_painted_bend_90_lrg_blue; found by
    # the whole-hall entity probe f6_world): five lamps hang at z 303 in the new hall, a pipe at (-640, 4371, 52). Their lights went with the 21 records above; the models go too.
    import re
    ep0 = os.path.join(a.out, 'ents.txt')
    et = open(ep0, encoding='utf-8', newline='').read()
    gone = []

    def drop(mo):
        b = mo.group(0)
        mm = re.search(r'497 "([^"]*)"', b)
        oo = re.search(r'543 "([^"]*)"', b)
        if mm and oo and '"script_model"' in b and (mm.group(1).startswith('mp_dart_lightfluo') or mm.group(1) == 'pipe_metal_painted_bend_90_lrg_blue'):
            try:
                x, y, z = [float(v) for v in oo.group(1).split()]
            except ValueError:
                return b
            if -1200 <= x <= 1000 and 3200 <= y <= 4600 and -50 <= z <= 400:
                gone.append('%s %g %g %g' % (mm.group(1), x, y, z))
                return ''
        return b
    et2 = re.sub(r'[{][^{}]*[}](?:' + chr(92) + 'r?' + chr(92) + 'n)?', drop, et)
    with open(ep0, 'w', encoding='utf-8', newline='') as f:
        f.write(et2)
    print(json.dumps({'hall_script_models_removed': gone}))
    # F2: D3's roll shutter as the door's own moving part: script models (the stock corrugated panels and the roll-up door's bottom bar) with targetname
    # iwz_doorshutter_<blockers>, shut in the doorway; the door-dressing watcher (iwz_door_dressing_watch) raises them with moveto when the purchase hook has flagged the door
    ep = os.path.join(a.out, 'ents.txt')
    etxt = open(ep, encoding='utf-8', newline='').read()
    nl = chr(13) + chr(10) if chr(13) in etxt else chr(10)
    shutter = []
    for xc in (-648.0, -552.0):
        for zc in (48.0, 144.0, 240.0):
            shutter.append(('me_corrugated_metal8x8_holes', (xc, 3192.0, zc), (0, 0, 0)))
    shutter.append(('arch_rollup_door_bottom_dmg', (-600.0, 3190.5, 1.5), (0, 90, 0)))
    blocks = ''
    for mdl, o, ang in shutter:
        blocks += nl.join(['{', '157 "script_model"', '822 "iwz_doorshutter_pf7_auto209"', '497 "%s"' % mdl, '543 "%g %g %g"' % o, '65 "%g %g %g"' % ang, '}']) + nl
    if not etxt.endswith(nl):
        etxt += nl
    with open(ep, 'w', encoding='utf-8', newline='') as f:
        f.write(etxt + blocks)
    gtxt = open(gp, encoding='utf-8', newline='').read()
    anchor = '    print( "[IWZ level] DOOR_DRESSING_REMOVED " + blockers + " models=" + n );'
    add = nl.join(['    // F2: the door shutter (script models iwz_doorshutter_<blockers>) rises into the wall when the door is bought',
                   '    r = 0;',
                   '    foreach ( sh in getentarray( "iwz_doorshutter_" + blockers, "targetname" ) )',
                   '    {',
                   '        sh moveto( sh.origin + ( 0, 0, 240 ), 2.5, 0.4, 0.4 );',
                   '        r++;',
                   '    }',
                   '    if ( r > 0 )',
                   '        print( "[IWZ level] DOOR_SHUTTER_RAISED " + blockers + " models=" + r );']) + nl
    assert anchor in gtxt
    gtxt = gtxt.replace(anchor + nl, anchor + nl + add, 1)
    with open(gp, 'w', encoding='utf-8', newline='') as f:
        f.write(gtxt)
    # F5: the zone-vision module (modules/visions.gsc of the SDK): written into the base's modules, listed in the layout, started by the level script after the Terminus
    sdk = os.environ.get('IWZ_SDK', '')
    sys.path.insert(0, os.path.join(sdk, 'tools-source', 'iwzmap') if sdk and os.path.isdir(os.path.join(sdk, 'tools-source')) else sdk)
    import sz_modules
    lay = json.loads(open(os.path.join(a.out, 'layout.json'), encoding='utf-8', newline='').read())
    if 'visions' not in (lay.get('modules') or []):
        lay['modules'] = list(lay.get('modules') or []) + ['visions']
        pretty2 = True
        with open(os.path.join(a.out, 'layout.json'), 'w', encoding='utf-8', newline='') as f:
            json.dump(lay, f, indent=1 if pretty else None, separators=None if pretty else (',', ':'))
    sz_modules.emit(os.path.join(a.out, 'modules'), lay.get('markers') or [], lay.get('volumes') or [], lay.get('map', 'cp_iwz'), only=['visions'])
    gtxt = open(gp, encoding='utf-8', newline='').read()
    callv = '    level thread scripts' + chr(92) + 'cp' + chr(92) + 'maps' + chr(92) + 'cp_iwz' + chr(92) + 'cp_iwz_visions::init();'
    anchor_t = 'cp_iwz_terminus::init();'
    if callv.strip() not in gtxt:
        i = gtxt.index(anchor_t)
        j = gtxt.index(chr(10), i)
        gtxt = gtxt[:j + 1] + callv + chr(10) + gtxt[j + 1:]
        with open(gp, 'w', encoding='utf-8', newline='') as f:
            f.write(gtxt)
    print(json.dumps({'visions_module': 'modules/cp_iwz_visions.gsc', 'layout_modules': lay['modules']}))
    print(json.dumps({'shutter_models': len(shutter), 'gsc': 'iwz_door_dressing_watch raises iwz_doorshutter_*'}))
    print(json.dumps({'out': a.out, 'lights_before': len(old), 'lights_after': len(keep), 'light_groups': g,
                      'fx_removed': [x['fx'].split('/')[-1] + ' ' + str(x['origin']) for x in fx_drop], 'fx_placed_removed': [x['name'] for x in placed_drop],
                      'gsc_lines_removed': len(lines) - len(kept), 'hall_fx_def_rows_left': sum(1 for ln in kept if 'iwz_fx_def( "hall_' in ln)}))


if __name__ == '__main__':
    main()
