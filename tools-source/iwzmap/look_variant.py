"""Look variants: a renamed copy of a stock skinned xmodel whose materials are clones of a stock donor material, as the
source of a mod zone.

Example: an ethereal blue Mephistopheles (`zmb_mephistopheles` of cp_final -> `paris_meph_spirit`) that wears the
translucent shader of the stock ghost zombie (`mopw/zmb_zombie_ghost_body`) with his own colour image and a tint.

What is written (the layout of char_pack.py, `zone_source/<zone>.csv` + `zonetool/<zone>/...`, which
`Build-ParisMod.ps1 -CharacterPack <folder>` takes; with `--into <pack>` the rows join an existing pack):
  - `xmodel/<new>.xmb`: the source .xmb with the model-name string token (`06 01 <name> 00`) and every material asset
    token (`07 01 <folder>/<material> 00`) renamed (`<folder>/<prefix><material>`); each token must exist exactly once,
    or nothing is written. The source's xsurface files are linked unchanged: surfaces hold no material name (the .xsb
    holds its own name only), the material list lives in the .xmb;
  - `materials/<folder>/<prefix><material>.json`: the donor material (techset, state, sort key, flags, constants, texture
    slots) with the source model's images in the slots chosen by the spec (see "Texture slots"), and the tint in the
    donor's tint constant;
  - `techsets/state/<techset>/...` and `techsets/constantbuffer/<techset>/...`: the donor's files under the new name
    (the .cbt is the compiled constant buffer: it holds the constant values, so the tint is patched there too);
  - image headers (`images/<img>.iw7Image`: the pixels stream from the base game's imagefile*.pak, never embedded),
    physics assets and techsets: kit_import.py does them (techsets embedded from the techsets dumps unless a shared zone
    defines them: a reference row).

Texture slots: a slot is a texture entry of the donor material, named by its `typeHash` (the first and last character of
the image role: colour `c..p` 2695565377, normal `n..p` 1507003663, emissive `e..p` 878789447, `s..p` 2771134132, detail
`d..p` 3948059469). The colour map is found by that hash, never by `semantic` (it is 14 on lit model materials, 2 or 0 on
others). Default: colour <- the source's colour image, every other slot keeps the donor's image (header-copied; it was
authored for the donor's UV layout: the report lists each such slot as `donor` and flags it). Spec `slots` changes a
slot: `"normal": "source"` (the source's image of the same typeHash), `"emissive": "colour"` (the source's colour image),
`"s": "$white"` or any image name (a header the dumps have, or an engine `$` image), `"x": "donor"`.

Spec (JSON): {"variants": [{"name": "paris_meph_spirit", "zone": "cp_final", "model": "zmb_mephistopheles",
  "donor": {"zone": "cp_final", "material": "mopw/zmb_zombie_ghost_body"}, "prefix": "paris_spirit_",
  "tint": [0.35, 0.75, 1.6, 0.55], "tintConstant": "colorTint", "constants": {"emissivePara": [0.4, 0, 0, 0]},
  "slots": {"normal": "source"}, "keep": ["mopw/<a material left as stock>"],
  "donors": {"mopw/<a source material>": {"zone": "..", "material": ".."}}, "fields": {"sortKey": 30}}]}
  Constant names are cut to 12 characters in the dumps (`emissivePara`); `fields` overrides top-level json fields the
  donor has.

usage: look_variant.py <out pack dir> --spec looks_paris.json --dump <zone>=<dump root>[;<techsets dump>;<patch dump>] ...
       [--zone mod] [--into] [--runtime-dir <stock dumps with techsets_*/<zone>.csv>] [--report f.json] [--dry-run]
       --into: <out> is an existing pack (zone_source/<zone>.csv): rows and files are added, an earlier run of the same
       variant is replaced. --dry-run: nothing is written but the report.
Exit 1 when a token, material, state file or image is missing or an image would embed pixels (report: `missing`).
"""
import argparse, copy, io, json, os, re, shutil, struct, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_import  # noqa: E402
import char_pack  # noqa: E402

COLOUR = 2695565377
SLOT_NAMES = {'colour': COLOUR, 'color': COLOUR, 'normal': 1507003663, 'emissive': 878789447, 's': 2771134132,
              'detail': 3948059469}
STATE_EXTS = ('.stateinfo', '.statebits', '.statebitsmap')
CB_EXTS = ('.cbi', '.cbt')


class Refused(Exception):
    pass


# ------------------------------------------------------------------ the .xmb
def patch_xmb(data, model, new_model, matmap):
    """(patched bytes, tokens). The model name is the string token `06 01 <name> 00` (the first string of every xmodel
    dump, equal to its file name; some models also hold `07 01 <own name> 00`, another asset: left alone); a material is
    the asset token `07 01 <name> 00` (later uses are offset tokens: no byte position is stored, so the length may change).
    Each token must exist exactly once."""
    tokens = []
    tok = b'\x06\x01' + model.encode() + b'\x00'
    if data.count(tok) != 1:
        raise Refused('model name token of %s: %d times in the .xmb (1 expected)' % (model, data.count(tok)))
    data = data.replace(tok, b'\x06\x01' + new_model.encode() + b'\x00')
    tokens.append({'kind': 'model', 'from': model, 'to': new_model})
    for old, new in matmap.items():
        t = b'\x07\x01' + old.encode() + b'\x00'
        if data.count(t) != 1:
            raise Refused('material token %s of %s: %d times in the .xmb (1 expected)' % (old, model, data.count(t)))
        data = data.replace(t, b'\x07\x01' + new.encode() + b'\x00')
        tokens.append({'kind': 'material', 'from': old, 'to': new})
    return data, tokens


def unpatch_xmb(data, model, new_model, matmap):
    """the inverse of patch_xmb (the self-test: only the renamed tokens differ)"""
    data = data.replace(b'\x06\x01' + new_model.encode() + b'\x00', b'\x06\x01' + model.encode() + b'\x00')
    for old, new in matmap.items():
        data = data.replace(b'\x07\x01' + new.encode() + b'\x00', b'\x07\x01' + old.encode() + b'\x00')
    return data


def material_tokens(data, resolves):
    """names of the asset tokens `07 01 <name> 00` of the .xmb that resolve to a material of the dump (in file order);
    and the ones that look like material paths (`m..../name`) but resolve to none (a typo of the stock model)"""
    seen, unresolved = [], []
    for m in re.finditer(rb'\x07\x01([\x20-\x7e]+)\x00', data):
        n = m.group(1).decode('ascii')
        if resolves(n):
            if n not in seen:
                seen.append(n)
        elif re.match(r'^m\w*/', n) and n not in unresolved:
            unresolved.append(n)
    return seen, unresolved


# ------------------------------------------------------------------ the compiled constant buffer
def cbt_blobs(cbt):
    """(offset, length) of the float4-array blobs of a .cbt: the file is a tagged stream, `08 01 <u32 length> <bytes>`"""
    out, i = [], 0
    while i + 6 <= len(cbt):
        if cbt[i] == 8 and cbt[i + 1] == 1:
            n = struct.unpack_from('<I', cbt, i + 2)[0]
            if n and n % 16 == 0 and i + 6 + n <= len(cbt):
                out.append((i + 6, n))
                i += 6 + n
                continue
        i += 1
    return out


def cbt_find(cbt, literal):
    """offsets of the float4 `literal` at the 16-byte slots of the blobs of the .cbt"""
    pat = struct.pack('<4f', *literal)
    return [off + k for off, n in cbt_blobs(cbt) for k in range(0, n, 16) if cbt[off + k:off + k + 16] == pat]


def cbt_patch(cbt, old, new):
    """(patched .cbt, offsets patched)"""
    hits = cbt_find(cbt, old)
    b = bytearray(cbt)
    for o in hits:
        b[o:o + 16] = struct.pack('<4f', *new)
    return bytes(b), hits


# ------------------------------------------------------------------ the material
def f32(v):
    return struct.unpack('<f', struct.pack('<f', v))[0]


def lit32(lit):
    """a constant's float4 literal rounded to float32 (as the .cbt holds it); None when it is not a float4"""
    try:
        return [f32(x) for x in lit] if len(lit) == 4 else None
    except (TypeError, struct.error):
        return None


def clone_material(donor_md, src_md, slots, constants, fields, report):
    """the donor material json with the texture slots and constants of the spec; `report` gets the slot origins"""
    md = copy.deepcopy(donor_md)
    src_by_hash = {}
    for t in src_md.get('textureTable') or []:
        src_by_hash.setdefault(t['typeHash'], t)
    if COLOUR not in {t['typeHash'] for t in md.get('textureTable') or []}:
        raise Refused('the donor has no colour map slot (typeHash %d)' % COLOUR)
    for t in md['textureTable']:
        h = t['typeHash']
        want = None
        for key, val in slots.items():
            kh = SLOT_NAMES.get(key.lower())
            if kh is None:
                m = re.fullmatch(r'sem(\d+)', key)
                if m and int(m.group(1)) == t['semantic']:
                    want = val
                elif key.isdigit() and int(key) == h:
                    want = val
            elif kh == h:
                want = val
        if want is None:
            want = 'source' if h == COLOUR else 'donor'
        old = t['image']
        if want == 'donor':
            origin = 'donor'
        elif want in ('source', 'colour'):
            s = src_by_hash.get(COLOUR if want == 'colour' else h)
            if not s:
                if h == COLOUR or want == 'colour':
                    raise Refused('the source material has no colour image (typeHash %d)' % COLOUR)
                origin = 'donor (the source has no image of this typeHash)'
            else:
                t['image'] = s['image']
                origin = 'source colour' if want == 'colour' else 'source'
        else:
            t['image'] = want
            origin = 'named'
        report['slots'].append({'semantic': t['semantic'], 'typeHash': h, 'donorImage': old, 'image': t['image'],
                                'origin': origin,
                                'uvRisk': origin.startswith('donor') and not t['image'].startswith('$')})
    table = {c['name']: c for c in md.get('constantTable') or []}
    for name, lit in constants.items():
        if name not in table:
            raise Refused('the donor has no constant %s (it has: %s)' % (name, ', '.join(table) or 'none'))
        if len(lit) != 4:
            raise Refused('constant %s: a float4 is needed' % name)
        table[name]['literal'] = [float(x) for x in lit]
    for k, v in fields.items():
        if k not in md or isinstance(md[k], (list, dict)):
            raise Refused('field %s: the donor has no such scalar field' % k)
        md[k] = v
    return md


# ------------------------------------------------------------------ the run
def parse_dump_args(items):
    dumps = {}
    for d in items:
        z, roots = d.split('=', 1)
        dumps.setdefault(z, []).extend(r for r in roots.split(';') if r)
    return dumps


def category(rel):
    if rel.startswith('xmodel/'):
        return 'xmodel'
    if rel.startswith('xsurface/'):
        return 'xsurface'
    if rel.startswith('images/'):
        return 'imageHeaders'
    if rel.startswith('materials/') or rel.startswith('techsets/state/') or rel.startswith('techsets/constantbuffer/'):
        return 'materialFiles'
    if rel.startswith('techsets/'):
        return 'techsets'
    return 'physics'


def run(a):
    dumps = parse_dump_args(a.dump)
    with open(a.spec, encoding='utf-8') as f:
        spec = json.load(f)
    variants = spec['variants']
    if not variants:
        raise Refused('the spec has no variant')
    names = [v['name'] for v in variants]
    if len(set(names)) != len(names):
        raise Refused('variant names must differ')

    out = os.path.abspath(a.out)
    csvp = os.path.join(out, 'zone_source', a.zone + '.csv')
    if a.into:
        if not os.path.isfile(csvp):
            raise Refused('--into: not a pack (no %s)' % csvp)
    elif os.path.exists(csvp):
        raise Refused('not a fresh pack folder (use --into to add to it): ' + out)
    if not a.dry_run:
        os.makedirs(out, exist_ok=True)
    parent = os.path.dirname(out)
    os.makedirs(parent, exist_ok=True)
    work = tempfile.mkdtemp(prefix='lookvariant-work-', dir=parent) if a.dry_run else out
    staging = tempfile.mkdtemp(prefix='lookvariant-stg-', dir=parent)      # beside the pack: same volume, so files link
    try:
        return _run(a, dumps, variants, out, work, staging, csvp)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
        if a.dry_run:
            shutil.rmtree(work, ignore_errors=True)


def _run(a, dumps, variants, out, work, staging, csvp):
    def roots_of(zone):
        if not dumps.get(zone):
            raise Refused('no --dump for zone %s' % zone)
        return dumps[zone]

    def find(roots, rel):
        for r in roots:
            p = os.path.join(r, rel)
            if os.path.isfile(p):
                return p
        return None

    extra = [os.path.join(a.runtime_dir, z) for z in char_pack.EXTRA_SOURCE_ZONES
             if os.path.isdir(os.path.join(a.runtime_dir, z))]
    runtime = []
    for z in char_pack.SHARED_ZONES:
        p = os.path.join(a.runtime_dir, z, z + '.csv')
        if os.path.isfile(p):
            runtime += ['--runtime-csv', p]
    if not runtime:
        raise Refused('no shared zone csv under ' + a.runtime_dir)

    rep = {'variants': [], 'missing': [], 'unproven': [], 'dryRun': bool(a.dry_run)}
    all_roots, gen_dest, gen_rows = [], [], []

    def add_roots(rs):
        for r in rs:
            if r not in all_roots:
                all_roots.append(r)

    os.makedirs(os.path.join(staging, 'xmodel'), exist_ok=True)
    for v in variants:
        name, zone, model = v['name'], v['zone'], v['model']
        prefix = v.get('prefix') or ('%s_' % name)
        if not re.fullmatch(r'[a-z0-9_]+', name) or not re.fullmatch(r'[a-z0-9_]*', prefix):
            raise Refused('names are lower case letters, digits and underscore: %s / %s' % (name, prefix))
        src_roots = roots_of(zone)
        add_roots(src_roots)
        xm = find(src_roots, 'xmodel/%s.xmb' % model)
        if not xm:
            raise Refused('xmodel %s not in the %s dump' % (model, zone))
        data = open(xm, 'rb').read()

        def src_material(n):
            return find(src_roots, 'materials/%s.json' % n.replace('*', '_'))
        tokens, unresolved = material_tokens(data, lambda n: src_material(n) is not None)
        keep = set(v.get('keep') or [])
        todo = [m for m in tokens if m not in keep]
        if not todo:
            raise Refused('%s: no material to replace in %s' % (name, model))
        matmap = {}
        for m in todo:
            folder, _, base = m.rpartition('/')
            matmap[m] = (folder + '/' if folder else '') + prefix + base
        new_data, toks = patch_xmb(data, model, name, matmap)

        vrep = {'name': name, 'zone': zone, 'model': model, 'prefix': prefix, 'tokens': toks, 'keptMaterials': sorted(keep),
                'unresolvedMaterialTokens': unresolved, 'materials': []}
        if unresolved:
            vrep.setdefault('notes', []).append('material tokens of the source model that resolve to no material (as in the '
                                                'stock model; left as they are): ' + ', '.join(unresolved))
        with open(os.path.join(staging, 'xmodel', name + '.xmb'), 'wb') as f:
            f.write(new_data)
        xdir = os.path.dirname(xm)
        for fn in sorted(os.listdir(xdir)):
            if fn.startswith(model + '_lod') and fn.endswith('.hkx'):
                kit_import.link_or_copy(os.path.join(xdir, fn), os.path.join(staging, 'xmodel', name + fn[len(model):]))
                vrep.setdefault('renamedHkx', []).append(fn)
        gen_dest.append('xmodel/%s.xmb' % name)
        gen_rows.append('xmodel,' + name)

        dflt = v['donor']
        for m in todo:
            dn = (v.get('donors') or {}).get(m) or dflt
            d_roots = roots_of(dn['zone'])
            add_roots(d_roots)
            dmat = dn['material']
            dj = find(d_roots, 'materials/%s.json' % dmat.replace('*', '_'))
            if not dj:
                raise Refused('donor material %s not in the %s dump' % (dmat, dn['zone']))
            dmd = json.load(open(dj, encoding='utf-8'))
            smd = json.load(open(src_material(m), encoding='utf-8'))
            tint_name = v.get('tintConstant', 'colorTint')
            consts = dict(v.get('constants') or {})
            if v.get('tint') is not None:
                consts.setdefault(tint_name, v['tint'])
            mrep = {'from': m, 'to': matmap[m], 'donor': '%s:%s' % (dn['zone'], dmat), 'donorTechset': dmd.get('techniqueSet->name'),
                    'slots': [], 'constantsAvailable': [c['name'] for c in dmd.get('constantTable') or []]}
            md = clone_material(dmd, smd, v.get('slots') or {}, consts, v.get('fields') or {}, mrep)
            used = {t['typeHash'] for t in md['textureTable']}
            mrep['sourceImagesUnused'] = [t['image'] for t in smd.get('textureTable') or []
                                          if t['image'] not in {x['image'] for x in md['textureTable']}]
            fname = matmap[m].replace('*', '_')
            dfname = dmat.replace('*', '_')
            dest = os.path.join(staging, 'materials', *(fname + '.json').split('/'))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(md, f, indent=1)
            gen_dest.append('materials/%s.json' % fname)
            tech = dmd.get('techniqueSet->name') or ''
            mrep['constantsSet'] = {k: [float(x) for x in l] for k, l in consts.items()}
            mrep['cbt'] = {}
            if tech:
                for sub, exts, need in (('state', STATE_EXTS, ('.statebits', '.statebitsmap')),
                                        ('constantbuffer', CB_EXTS, ('.cbi', '.cbt') if dmd.get('constantTable') else ())):
                    for ext in exts:
                        sp = find(d_roots, 'techsets/%s/%s/%s%s' % (sub, tech, dfname, ext))
                        if not sp:
                            if ext in need:
                                rep['missing'].append('%s %s/%s%s (donor %s)' % (sub, tech, dfname, ext, dmat))
                            continue
                        dp = os.path.join(staging, 'techsets', sub, tech, *(fname + ext).split('/'))
                        os.makedirs(os.path.dirname(dp), exist_ok=True)
                        blob = open(sp, 'rb').read()
                        if ext == '.cbt':
                            tab = {c['name']: c['literal'] for c in dmd.get('constantTable') or []}
                            for cname, new in consts.items():
                                old = lit32(tab[cname])
                                n_same = sum(1 for k2, l2 in tab.items() if lit32(l2) == old)
                                hits = cbt_find(blob, old)
                                if n_same > 1:
                                    mrep['cbt'][cname] = 'not patched: the donor holds the same float4 in %d constants' % n_same
                                elif not hits:
                                    mrep['cbt'][cname] = 'not in the .cbt (json only)'
                                else:
                                    blob, hits = cbt_patch(blob, old, [f32(x) for x in new])
                                    mrep['cbt'][cname] = 'patched at %s' % hits
                        with open(dp, 'wb') as f:
                            f.write(blob)
                        gen_dest.append('techsets/%s/%s/%s%s' % (sub, tech, fname, ext))
            vrep['materials'].append(mrep)
        rep['variants'].append(vrep)

    # kit_import: surfaces, physics, image headers, techsets, rows
    for r in rep['variants']:
        for mrep in r['materials']:
            for sl in mrep['slots']:
                img = sl['image']
                if img.startswith('$'):
                    continue
                zr = [staging] + all_roots
                if find(zr, 'images/%s.iw7Image' % img):
                    continue
                if find(zr, 'images/%s.dds' % img):
                    rep['missing'].append('image %s exists only as .dds: its pixels would be embedded (refused)' % img)
    if rep['missing']:
        return finish(a, rep, out, work, None)

    # the zone source csv kit_import fills: a fresh pack's require rows, or --into the pack's rows without the earlier
    # rows of these variants
    if a.into:
        with open(csvp) as f:
            base_lines = [l for l in f.read().splitlines() if l not in gen_rows]
    else:
        base_lines = ['require,%s' % z for z in char_pack.SHARED_TECHSET_ZONES]
    zdir = os.path.join(work, 'zonetool', a.zone)

    def kit(workdir, dry):
        """kit_import on one synthetic zone: the staging root first, then the source and donor dumps, then the stock
        dumps for physics. Returns (exit code, its report)"""
        os.makedirs(os.path.join(workdir, 'zone_source'), exist_ok=True)
        with open(os.path.join(workdir, 'zone_source', a.zone + '.csv'), 'w', newline='\n') as f:
            f.write('\n'.join(base_lines) + '\n')
        krep = os.path.join(workdir, 'lookvariants-kit-report.json')
        args = [workdir, a.zone, '--models', ','.join(r['name'] for r in rep['variants']), '--share-runtime',
                '--drop-procedural-bones', '--report', krep] + runtime + [
                '--dump', 'lookvariants=' + ';'.join([staging] + all_roots + extra)]
        if dry:
            args.append('--dry-run')
        buf, old = io.StringIO(), sys.stdout
        sys.stdout = buf
        try:
            code = kit_import.main(args)
        finally:
            sys.stdout = old
        with open(krep, encoding='utf-8') as f:
            report = json.load(f)
        os.remove(krep)
        report['summary'] = buf.getvalue().strip()
        return code, report

    # a dry run first, on a scratch folder: every refusal (a missing file, a .dds that would embed pixels) comes before
    # a file of the pack is written, linked or deleted
    scratch = tempfile.mkdtemp(prefix='lookvariant-dry-', dir=os.path.dirname(out))
    try:
        rc, kr = kit(scratch, True)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if kr['images'].get('embedded'):
        rep['missing'].append('%d image(s) would embed pixels (.dds): refused' % kr['images']['embedded'])
    rep['missing'] += kr.get('missing') or []
    if rep['missing']:
        return finish(a, rep, out, work, rc)
    if not a.dry_run:
        if a.into:                               # a re-run replaces the files of these variants
            for rel in gen_dest:
                pth = os.path.join(zdir, *rel.split('/'))
                if os.path.exists(pth):
                    os.remove(pth)
        os.makedirs(zdir, exist_ok=True)
        rc, kr = kit(work, False)
        rep['missing'] += kr.get('missing') or []
    rep['kitImport'] = {k: kr.get(k) for k in ('missing', 'rows', 'refRows', 'require', 'techsets', 'images', 'materials', 'linked')}
    rep['kitImport']['summary'] = kr['summary']
    for r in rep['variants']:
        mod = kr['models'].get(r['name'], {})
        r['kit'] = {k: mod.get(k) for k in ('surfaces', 'physics', 'shared', 'droppedProceduralBones', 'droppedScriptable', 'status')}
    sizes = {}
    files = []
    for rel, n in kr['plan']:
        c = category(rel)
        sizes[c] = sizes.get(c, 0) + n
        files.append({'file': rel, 'bytes': n, 'category': c})
    rep['files'] = files
    rep['sizes'] = dict(sorted(sizes.items()))
    rep['zoneSourceBytes'] = sum(sizes.values())
    rep['unproven'] = [
        'nothing here was built or run in game: the donor shader on the source model\'s vertex layout, the tint effect and the '
        'look itself are unproven until a ZoneTool build and an in-game frame',
        'slots that keep a donor image (origin donor) sample the donor\'s UV layout, not the source model\'s',
    ]
    if any(not m['cbt'] or all('patched' not in str(x) for x in m['cbt'].values()) for r in rep['variants'] for m in r['materials']):
        rep['unproven'].append('a tint constant is not in the donor .cbt (json only): the effect is unproven')
    dn_prefix = {m['donorTechset'].split('_')[0] for r in rep['variants'] for m in r['materials'] if m['donorTechset']}
    rep['donorTechsetFamilies'] = sorted(dn_prefix)
    return finish(a, rep, out, work, rc)


def finish(a, rep, out, work, rc):
    path = a.report or (os.path.join(out, 'lookvariants-report.json') if not a.dry_run else '')
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(rep, f, indent=1)
    bad = bool(rep['missing']) or bool(rc)
    if 'sizes' in rep:
        print('look variants: %d variant(s), %d materials, zone source %.2f MB %s%s%s' % (
            len(rep['variants']), sum(len(v['materials']) for v in rep['variants']), rep['zoneSourceBytes'] / 1e6,
            json.dumps(rep['sizes']), ' (dry run)' if a.dry_run else '', ('; MISSING: %s' % rep['missing'][:8]) if bad else ''))
    else:
        print('look variants: refused: %s' % rep['missing'][:8])
    if a.dry_run and not path:
        print(json.dumps({k: rep[k] for k in ('sizes', 'zoneSourceBytes') if k in rep}))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out')
    ap.add_argument('--spec', required=True)
    ap.add_argument('--dump', action='append', default=[], help='<zone>=<dump root>[;<techsets dump root>][;<patch zone dump root>]')
    ap.add_argument('--zone', default='mod')
    ap.add_argument('--into', action='store_true')
    ap.add_argument('--runtime-dir', default=os.environ.get('IWZ_TEMPLATE_DUMP') or os.path.join(
        os.environ.get('IWZ_RUNTIME') or os.path.join(os.path.expanduser('~'), 'Documents', 'IW7-Runtime'), 'iwz-map-ref-a', 'dump'))
    ap.add_argument('--report', default='')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args(argv)
    try:
        return run(a)
    except Refused as e:
        print('look_variant: refused: %s' % e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
