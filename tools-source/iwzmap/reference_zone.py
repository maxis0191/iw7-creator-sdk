"""Turn the zone csv of a finished SDK assembly into a REFERENCE usermap: the map's fastfile holds only the map's own assets and `<map>.base`
makes the game load the stock zone (cp_zmb) resident beside it. Called by build-blend.ps1 -Reference right before `zonetool -buildzone <map>`.

    python -I reference_zone.py <work> <map> --dumps <stock dump root> --tree <work>/zonetool/<map> --out-base <usermap>/<map>.base
                                [--emit <emit folder>] [--base cp_zmb ...] [--no-resident] [--json <report>] [--dry]

The classification is Studio's (refbuild.py, vendored from C:\\studio\\compile\\refbuild.py, one change: build_reference takes `owned` and `stock_roots`
because the SDK asset root holds a hard link of every stock file, Studio's holds only the map's own files). A row of the full csv stays in the map zone
when it is a world type, carries the map's name, is held by no base zone (custom material, image, model, script), or its file in the root is not a stock link
(one link: the build wrote it under a stock name). Every other row is a reference to the base zone. Data assets (rawfile, stringtable,
netconststrings) kept under a stock name whose content differs from the stock copy are written as `!<type> <name>` lines of the .base: the game swaps the
map's copy in over the resident stock one. The map's lightmaps get names of their own (the base zone has `*lightmap0` too).
Why a full fastfile must not sit next to a .base: the game would load the stock zone twice (443 MB cp_cathedral, grey HUD images, world as dark as the base alone).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refbuild  # noqa: E402


def base_lines(zones, resident=True):
    """resident (the form Station Zero's proven usermap uses): `techsets_<zone> resident`, then `<zone> resident`; plain: the zone names"""
    out = []
    for z in zones:
        out += ['techsets_' + z + ' resident', z + ' resident'] if resident else [z]
    return out


def planned_lightmap_renames(tree, map_name):
    """read-only twin of refbuild.rename_lightmaps: {old name: new name} of the lightmaps the compile wrote"""
    import hashlib
    tag = hashlib.sha1(map_name.encode()).hexdigest()[:6]
    ldir = os.path.join(tree, 'lightmaps')
    out = {}
    for f in sorted(os.listdir(ldir)) if os.path.isdir(ldir) else []:
        m = re.fullmatch(r'_lightmap(\d+)\.json', f)
        if m:
            out['*lightmap' + m.group(1)] = '*lm' + tag + m.group(1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('work')
    ap.add_argument('map')
    ap.add_argument('--dumps', required=True, help='stock dump root (holds cp_zmb, patch_cp_zmb, techsets_*)')
    ap.add_argument('--tree', required=True, help='the assembled asset root (<work>/zonetool/<map>)')
    ap.add_argument('--out-base', help='where <map>.base is written')
    ap.add_argument('--emit', help='the emit folder: smodels.txt (placed static models) keeps wide-LOD models in the map zone')
    ap.add_argument('--base', nargs='+', default=['cp_zmb'])
    ap.add_argument('--no-resident', action='store_true', help='plain zone names in the .base instead of `resident` lines')
    ap.add_argument('--json')
    ap.add_argument('--dry', action='store_true', help='classify only: leaves the tree alone, still rewrites <work>/zone_source/<map>.csv (use a copy of the work folder)')
    a = ap.parse_args(argv)

    csv = os.path.join(a.work, 'zone_source', a.map + '.csv')
    if a.dry:
        ren = planned_lightmap_renames(a.tree, a.map)
    else:
        ren = refbuild.rename_lightmaps(a.tree, a.map)
    if ren:
        n = refbuild.rename_csv_rows(csv, ren)
        print('lightmap assets renamed: %s (%d csv rows)' % (', '.join('%s -> %s' % kv for kv in ren.items()), n))
    owned = refbuild.owned_keys(a.tree)
    placed = set()
    if a.emit:
        sm = os.path.join(a.emit, 'smodels.txt')
        if os.path.isfile(sm):
            placed = {ln.split()[0] for ln in open(sm, errors='replace').read().splitlines() if ln.strip()}
    stock = [os.path.join(a.dumps, z) for z in ['patch_' + b for b in a.base] + list(a.base)]
    rep, bases = refbuild.build_reference(a.work, a.map, a.dumps, a.base, a.tree, [], static_models=placed, owned=owned, stock_roots=stock)
    lines = base_lines(bases, not a.no_resident) + list(rep.get('base_wins', []))
    if a.out_base and not a.dry:
        os.makedirs(os.path.dirname(os.path.abspath(a.out_base)), exist_ok=True)
        open(a.out_base, 'w', newline='\n').write('\n'.join(lines) + '\n')
    rep['base_lines'] = lines
    if rep['wide_static_models']:
        print('static models with a LOD of more than %d surfaces kept in the map zone: %s' % (refbuild.MAX_LOD_SURFS, ', '.join('%s (%d)' % kv for kv in rep['wide_static_models'].items())))
    print('base wins (stock-named data assets with other content, `!` lines): %d listed, %d equal in content, %d not comparable' % (
        len(rep['base_wins']), rep['base_wins_equal'], len(rep['base_wins_unresolved'])))
    print('reference csv: %d rows kept, %d referenced to %s (%s)' % (rep['rows_kept'], rep['rows_referenced'], '+'.join(a.base), json.dumps(rep['kept_by_reason'])))
    if a.json:
        open(a.json, 'w').write(json.dumps(rep, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
