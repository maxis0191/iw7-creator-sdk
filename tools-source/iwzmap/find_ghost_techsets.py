"""Donor finder for look_variant.py: the techsets that can draw a skinned model AND are translucent / blended / additive.

Reads dump roots (a zone dump or a techsets_<zone> dump: each holds `materials/**/*.json`, `techsets/*.techset.txt` and
`xmodel/*.xmb`; give all the roots of a zone). Per techset:
  - skinned: its technique list (`techsets/<t>.techset.txt`) names `_vskn` techniques (skinned prepass / velocity) -> `vskn`.
    It discriminates (262 of 558 translucent techsets of the chars58 dumps have none); the next line is the stronger evidence;
  - a skinned model draws it: a material that uses it is named by an .xmb that looks like a skinned character (>= 8 bone
    name tokens `j_...`) -> `skinnedModels` (the strongest evidence: a stock skinned model already wears this techset);
  - translucent: the techset name has a blend / add / falloff / trans / glass / distort token, and/or its materials have a
    translucent sort key (>= 13; opaque is 2, the ghost zombie is 30) with camera region 3 or 4 -> `translucent`.
Output: a ranked table (stdout) and with --json a file. The best donors have vskn > 0, skinnedModels and translucent.

usage: find_ghost_techsets.py <dump root> [<dump root> ...] [--top 25] [--json out.json] [--name-filter regex]
"""
import argparse, collections, glob, json, os, re, sys

NAME_TOKENS = re.compile(r'blend|(^|_)add(_|$)|falloff|trans(_|$)|glass|distort|alpha_?blend|ghost|fresnel')


def scan(roots):
    techsets = {}                 # name -> {'vskn': n, 'techniques': n, 'roots': set}
    for r in roots:
        for p in glob.glob(os.path.join(r, 'techsets', '*.techset.txt')):
            name = os.path.basename(p)[:-len('.techset.txt')]
            with open(p, encoding='utf-8', errors='replace') as f:
                lines = [l.split(':', 1)[1].strip() for l in f if ':' in l]
            techs = [l for l in lines if l and l != 'nullptr']
            t = techsets.setdefault(name, {'vskn': 0, 'techniques': 0, 'roots': set()})
            t['vskn'] = max(t['vskn'], sum(1 for l in techs if '_vskn' in l or 'vskn' in l.split('&')[0]))
            t['techniques'] = max(t['techniques'], len(techs))
            t['roots'].add(os.path.basename(os.path.normpath(r)))
    materials = collections.defaultdict(list)       # techset -> [(name, sortKey, cameraRegion, stateFlags)]
    for r in roots:
        base = os.path.join(r, 'materials')
        for p in glob.glob(os.path.join(base, '**', '*.json'), recursive=True):
            try:
                with open(p, encoding='utf-8') as f:
                    d = json.load(f)
            except (ValueError, OSError):
                continue
            ts = d.get('techniqueSet->name')
            if ts:
                n = os.path.relpath(p, base)[:-5].replace(os.sep, '/')
                materials[ts].append((n, d.get('sortKey'), d.get('cameraRegion'), d.get('stateFlags')))
    return techsets, materials


def skinned_models(roots, wanted):
    """techset -> models whose .xmb looks skinned (>= 8 bone tokens) and names a material that uses the techset"""
    mat_ts = {}
    for ts, ms in wanted.items():
        for m in ms:
            mat_ts.setdefault(m[0], set()).add(ts)
    out = collections.defaultdict(set)
    for r in roots:
        for p in glob.glob(os.path.join(r, 'xmodel', '*.xmb')):
            with open(p, 'rb') as f:
                data = f.read()
            if data.count(b'\x06\x01j_') < 8:
                continue
            model = os.path.basename(p)[:-4]
            for m in re.finditer(rb'\x07\x01([\x20-\x7e]+)\x00', data):
                for ts in mat_ts.get(m.group(1).decode('ascii').replace('*', '_'), ()):
                    out[ts].add(model)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('roots', nargs='+')
    ap.add_argument('--top', type=int, default=25)
    ap.add_argument('--json', default='')
    ap.add_argument('--name-filter', default='')
    a = ap.parse_args(argv)
    roots = [r for r in a.roots if os.path.isdir(r)]
    techsets, materials = scan(roots)
    skinned = skinned_models(roots, materials)
    rows, no_vskn = [], 0
    for ts, info in techsets.items():
        if ts.startswith('2d') or (a.name_filter and not re.search(a.name_filter, ts)):
            continue
        ms = materials.get(ts, [])
        tr_mats = [m for m in ms if (m[1] or 0) >= 13 and m[2] in (3, 4)]
        tr_name = bool(NAME_TOKENS.search(ts))
        if not (tr_name or tr_mats):
            continue
        if not info['vskn']:
            no_vskn += 1
            continue
        rows.append({'techset': ts, 'vskn': info['vskn'], 'translucentName': tr_name,
                     'translucentMaterials': len(tr_mats), 'materials': len(ms),
                     'sortKey/camera/state': sorted({tuple(m[1:]) for m in ms})[:4],
                     'skinnedModels': sorted(skinned.get(ts, []))[:4], 'skinnedModelCount': len(skinned.get(ts, [])),
                     'sampleMaterials': [m[0] for m in ms[:4]], 'roots': sorted(info['roots'])})
    rows.sort(key=lambda r: (-(r['skinnedModelCount'] > 0), -(r['translucentMaterials'] > 0), -r['skinnedModelCount'],
                             -r['translucentMaterials'], r['techset']))
    for r in rows[:a.top]:
        print('%s\n    vskn techniques=%d, translucent name=%s, translucent materials=%d/%d sortKey/camera/state=%s\n    skinned models (%d): %s\n    materials: %s' % (
            r['techset'], r['vskn'], r['translucentName'], r['translucentMaterials'], r['materials'], r['sortKey/camera/state'],
            r['skinnedModelCount'], ', '.join(r['skinnedModels']) or '-', ', '.join(r['sampleMaterials']) or '-'))
    print('%d candidate techsets (skinned technique list and translucent/blend), %d printed' % (len(rows), min(len(rows), a.top)))
    print('%d further translucent techsets have no _vskn technique%s' % (no_vskn, (
        '' if no_vskn > 5 else ' (almost none: `vskn` hardly discriminates, `skinned models` is the evidence)')))
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
