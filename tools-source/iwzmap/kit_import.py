"""Import stock IW7 xmodels from other zones (cp_disco, cp_final, ...) into an assembled usermap zone.

Run after assemble.py / sz2_assemble.py and before `-buildzone`. For each model it links (hardlinks, never modifies)
from per-zone dumps into zonetool/<map>/:
  xmodel/<name>.xmb (+ its <name>_lod*.hkx physics LOD data), the xsurface files, physicsasset / physicsfxshape files,
  and for every material the zone does not already carry: materials/<m>.json, its techset state and constant buffer
  files (techsets/state/<techset>/<m>.*, techsets/constantbuffer/<techset>/<m>.*) and the image headers
  (images/<img>.iw7Image; the pixels stay in the base game's imagefile*.pak and stream from there), or for ported /
  authored models (x64-zt-extensions tools-source/asset-bridge/env-model) images/<img>.dds whose pixels are embedded.
It then adds `xmodel,<name>` rows before the world rows of zone_source/<map>.csv (ZoneTool pulls materials, surfaces,
images and techsets as dependencies).

Techsets: a material's techset that the template zone csv already names is shared (provided at runtime). Another one
is embedded from disk: techsets/<t>.techset, its techsets/<technique>.technique files, vertex declarations
(techsets/<decl>.vertexdecl) and shader bytecode (techsets/{vs,ps,hs,ds}/<hash>.cso) from a dump of techsets_<zone>
(`zonetool -dumpzone techsets_<zone>`). A shader (or techset) that a runtime techset zone already defines
(--runtime-csv: dump csvs of the zones the template map loads, e.g. techsets_cp_zmb.csv, techsets_global_core_mp.csv)
gets a `<type>,,<name>` reference row instead of a second copy. Loading techsets_cp_disco + techsets_cp_final with
`require` next to the template's nine techset zones hung ZoneTool (2026-11-07), so `require` is only the fallback for a
techset with no dump (--allow-require).

Dumps: one root per source zone made by the kit-import ZoneTool (x64-zt codex/iwzmap-kit-import):
  zonetool -dumpzonetypes <zone> xmodel,xmodelsurfs,material,image,physicsasset,physicsfxshape
That command now also writes the zone's materials (a map zone only references them; their definitions are in
techsets_<zone>, which it loads first).

A material, image or techset already present in the zone csv (full or `,name` reference) is shared: the template map's
zones provide it at runtime and nothing is linked for it.

usage: kit_import.py <work dir> <map> --dump <zone>=<dump root>[;<root>...] [--dump ...] (--models a,b,c | --materials zone:w/m,... | --kit kit_final.json
       [--tier core] [--zones cp_disco,cp_final]) [--runtime-csv <csv> ...] [--allow-require] [--report report.json]
       [--dry-run]
       dump roots of a zone: the -dumpzonetypes dump of <zone> and the -dumpzone dump of techsets_<zone>
A zone csv with no world rows (`com_map,`) gets the rows at its end: the same import fills a mod zone (char_pack.py).
Exit 1 when a model, surface, material, state file or image is missing (nothing is written to the csv then).
"""
import argparse, json, os, re, shutil, sys

WORLD_FIRST = 'com_map,'
HEX16 = re.compile(r'^[0-9a-f]{16}$')
BADPATH = set(':*?"<>|\\')                     # strings of the .xmb that cannot be asset file names


def _tail_ok(data, j):
    """True when data[j:] (just after a model's last asset token, its proceduralBones) is exactly: aim-assist bone
    strings, then the three trailing arrays (unknown03: 1-byte entries, unknownVec3: 12-byte vectors, unknown04 null).
    No OFFSET token can then refer to a later entry, so an asset token before it can be dropped safely."""
    m = re.compile(rb'(\x06\x01[^\x00]*\x00)*', re.S).match(data, j)
    j = m.end()
    for size in (1, 12):
        m = re.compile(rb'\x08(\x00|\x01(....))', re.S).match(data, j)
        if not m:
            return False
        j = m.end() + (size * int.from_bytes(m.group(2), 'little') if m.group(2) else 0)
    return data[j:] == b'\x08\x00'


def drop_scriptable(data, name):
    """XModel dump (.xmb) with its scriptableMoverDef token `07 01 <name> 00` replaced by the null token `07 00`.
    After it: the proceduralBones asset token, then the tail of _tail_ok. Returns None when the layout differs."""
    tok = b'\x07\x01' + name.encode() + b'\x00'
    i = data.rfind(tok)
    if i < 0:
        return None
    m = re.compile(rb'\x07(\x00|\x01[^\x00]*\x00)', re.S).match(data, i + len(tok))
    if not m or not _tail_ok(data, m.end()):
        return None
    return data[:i] + b'\x07\x00' + data[i + len(tok):]


def drop_procedural_bones(data, name):
    """XModel dump with its proceduralBones token (the last asset token) replaced by the null token `07 00`: the
    model then has no procedural bone constraints (twist helpers). None when the layout differs."""
    tok = b'\x07\x01' + name.encode() + b'\x00'
    i = data.rfind(tok)
    if i < 0 or not _tail_ok(data, i + len(tok)):
        return None
    return data[:i] + b'\x07\x00' + data[i + len(tok):]


def strings_of(path, minlen=3):
    data = open(path, 'rb').read()
    return [m.decode('ascii') for m in re.findall(rb'[\x20-\x7e]{%d,}' % minlen, data)]


def link_or_copy(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        with open(src, 'rb') as i, open(dst, 'wb') as o:
            o.write(i.read())


def stage_xmodels(src, names, dumps, find):
    """The map compiler reads a static model that the template map does not carry from <source>/xmodel (x64-zt
    iwzmap read_smodels). Links each model's .xmb and its _lod*.hkx physics data there. Exit 1 when one is missing."""
    out = os.path.join(src, 'xmodel')
    os.makedirs(out, exist_ok=True)
    missing, staged = [], []
    for n in names:
        zone, name = n.split(':', 1) if ':' in n else (None, n)
        zones = [zone] if zone else list(dumps)
        xm = next((p for z in zones for p in [find(z, os.path.join('xmodel', name + '.xmb'))] if p), None)
        if not xm:
            missing.append(name); continue
        files = [xm] + [os.path.join(os.path.dirname(xm), f) for f in sorted(os.listdir(os.path.dirname(xm)))
                        if f.startswith(name + '_lod') and f.endswith('.hkx')]
        for f in files:
            link_or_copy(f, os.path.join(out, os.path.basename(f)))
        staged.append(name)
    print('kit_import: staged %d xmodel(s) for the compiler in %s%s' % (len(staged), out,
          ('; missing: ' + ', '.join(missing)) if missing else ''))
    return 1 if missing else 0



def expand_argfiles(argv):
    """`--argfile F` -> the arguments held by F (a JSON list of strings), in place. The command line of a process is 32,767 characters on
    Windows (WinError 206): a list that grows with the document (kit models, materials, key inputs) goes in a file. Plain arguments still work."""
    out, i = [], 0
    while i < len(argv):
        if argv[i] == '--argfile' and i + 1 < len(argv):
            import json
            with open(argv[i + 1], encoding='utf-8') as f:
                got = json.load(f)
            if not isinstance(got, list) or not all(isinstance(x, str) for x in got):
                raise SystemExit('--argfile %s: a JSON list of strings is needed' % argv[i + 1])
            out += expand_argfiles(got)
            i += 2
        else:
            out.append(argv[i])
            i += 1
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('work'); ap.add_argument('map')
    ap.add_argument('--dump', action='append', default=[], help='<zone>=<dump root of that zone>')
    ap.add_argument('--models', default='')
    ap.add_argument('--materials', default='', help='<zone>:<w/material>,...: stock WORLD materials of a zone dump, brought without a model: the material, its '
                    'technique state and constant buffer files, its technique set (embedded when the map has none) and its image headers, and a `material,<name>` row before '
                    'the world rows (a map surface names them)')
    ap.add_argument('--kit', default='')
    ap.add_argument('--tier', default='')
    ap.add_argument('--zones', default='')
    ap.add_argument('--report', default='')
    ap.add_argument('--runtime-csv', action='append', default=[], help='dump csv of a zone loaded at runtime (shared techsets/shaders)')
    ap.add_argument('--allow-require', action='store_true', help='techset without a dump: require,techsets_<zone> (ZoneTool loads it)')
    ap.add_argument('--share-runtime', action='store_true',
                    help='a material, physics asset or procedural bone set that a --runtime-csv zone defines gets a '
                         '`<type>,,<name>` reference row instead of a copy (a mod zone: the shared zones every map loads)')
    ap.add_argument('--drop-procedural-bones', action='store_true',
                    help='every procedural bone set of a model is dropped from a patched copy of the .xmb (ZoneTool '
                         'handles procedural bones, even as a reference, only in enemy packs; the model then has no '
                         'twist-helper constraints)')
    ap.add_argument('--keep-scriptable', action='store_true', help='keep the scriptable mover of the models (needs its dump and dependencies)')
    ap.add_argument('--material-map', action='append', default=[],
                    help='old=new: rename a material of the kit models (the subway train window glass to a translucent '
                         'glass of the same zone dump); also read from IWZ_KIT_MATERIAL_MAP (old=new;old=new)')
    ap.add_argument('--argfile', action='append', default=[], help='JSON list of strings: more arguments, in place (the command line limit of Windows)')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--stage-xmodels', default='', metavar='SRC',
                    help='only link the --models .xmb (+ _lod*.hkx) files into SRC/xmodel, for the map compiler to read '
                         'kit models placed as static models (smodels.txt); work and map are not used')
    a = ap.parse_args(expand_argfiles(sys.argv[1:] if argv is None else argv))

    dumps = {}                                  # zone -> [dump roots], searched in order
    for d in a.dump:
        z, roots = d.split('=', 1)
        dumps.setdefault(z, []).extend(r for r in roots.split(';') if r)

    def find(zone, rel):
        for r in dumps.get(zone or '', []):
            p = os.path.join(r, rel)
            if os.path.isfile(p):
                return p
        return None

    if a.stage_xmodels:
        return stage_xmodels(a.stage_xmodels, [n for n in a.models.split(',') if n], dumps, find)

    listing = {}

    def find_all(zone, sub, stem):
        """files <sub>/<stem> and <sub>/<stem>.<ext> of the first root that has any"""
        for r in dumps.get(zone or '', []):
            d = os.path.join(r, sub, os.path.dirname(stem))
            if d not in listing:
                try:
                    listing[d] = os.listdir(d) if os.path.isdir(d) else []
                except OSError:                 # a string with a blank or trailing-space part is no folder (a model's stray string); P1 3 Dec 2026
                    listing[d] = []
            b = os.path.basename(stem)
            hit = [f for f in listing[d] if f == b or f.startswith(b + '.')]
            if hit:
                return [(os.path.join(d, f), os.path.join(sub, os.path.dirname(stem), f)) for f in hit]
        return []

    dst =os.path.join(a.work, 'zonetool', a.map)
    csvp = os.path.join(a.work, 'zone_source', a.map + '.csv')
    lines = open(csvp).read().splitlines()
    have = {}                                   # (type, name) -> 'full' | 'ref'
    for ln in lines:
        q = ln.split(',')
        if len(q) == 2 and q[1]:
            have.setdefault((q[0], q[1]), 'full')
        elif len(q) == 3 and q[1] == '' and q[2]:
            have.setdefault((q[0], q[2]), 'ref')

    runtime = set()                             # (type, name) defined by a zone loaded at runtime
    for c in a.runtime_csv:
        for ln in open(c, errors='replace'):
            q = ln.strip().split(',')
            if len(q) == 2 and q[1]:
                runtime.add((q[0], q[1]))
            elif len(q) == 3 and not q[1] and q[2]:
                # a reference row of a runtime zone (techset,,2d): a zone loaded before it defines the asset (the code
                # zones, not dumped), so it is loaded at runtime too
                runtime.add((q[0], q[2]))
    ref_rows = []
    zone_types = {}                             # zone -> {name: {types}} from the dump csv of each of its roots

    def types_of(zone, n):
        if zone not in zone_types:
            zone_types[zone] = {}
            for r in dumps.get(zone or '', []):
                c = os.path.join(r, os.path.basename(os.path.normpath(r)) + '.csv')
                if os.path.isfile(c):
                    with open(c, errors='replace') as f:
                        for ln in f:
                            q = ln.strip().split(',')
                            if len(q) == 2 and q[1]:
                                zone_types[zone].setdefault(q[1], set()).add(q[0])
                            elif len(q) == 3 and not q[1] and q[2]:
                                zone_types[zone].setdefault(q[2], set()).add(',' + q[0])   # only referenced
        return zone_types[zone].get(n, set())

    def ref(t, n):
        if (t, n) not in have:
            have[(t, n)] = 'ref'; ref_rows.append('%s,,%s' % (t, n))

    SHADERS = (('vs', 'vertexshader'), ('ps', 'pixelshader'), ('hs', 'hullshader'), ('ds', 'domainshader'))

    def embed_techset(zone, tech):
        """link techset + techniques + vertex decls + shaders from the techsets dump; False when not on disk"""
        tp = find(zone, os.path.join('techsets', tech + '.techset'))
        if not tp:
            return False
        add(tp, os.path.join('techsets', tech + '.techset'))
        info = {'zone': zone, 'techniques': 0, 'shaders': 0, 'sharedShaders': 0, 'decls': 0}
        for t in sorted(set(strings_of(tp))):      # sorted: a set of strings has another order in every process, and the order decides the order of the zone rows
            tq = find(zone, os.path.join('techsets', t + '.technique')) if not set(t) & BADPATH else None
            if not tq:
                continue
            add(tq, os.path.join('techsets', t + '.technique')); info['techniques'] += 1
            for x in sorted(set(strings_of(tq))):
                if set(x) & BADPATH:
                    continue
                vd = find(zone, os.path.join('techsets', x + '.vertexdecl'))
                if vd:
                    add(vd, os.path.join('techsets', x + '.vertexdecl')); info['decls'] += 1
                if not HEX16.match(x):
                    continue
                for ab, ty in SHADERS:
                    if (ty, x) in runtime or (ty, x) in have:
                        ref(ty, x); info['sharedShaders'] += 1; break
                    sp = find(zone, os.path.join('techsets', ab, x + '.cso'))
                    if sp:
                        add(sp, os.path.join('techsets', ab, x + '.cso')); info['shaders'] += 1; break
                else:
                    # in a runtime zone without a dump csv (techsets_common): ZoneTool takes the loaded copy
                    info.setdefault('unresolvedShaders', []).append(x)
        rep['techsets']['embedded'][tech] = info
        return True

    # model list: name -> zone
    models = {}
    if a.kit:
        zones = set(z for z in a.zones.split(',') if z)
        for m in json.load(open(a.kit))['models']:
            z = m.get('source') or m.get('zone')
            if (not zones or z in zones) and (not a.tier or m.get('tier') == a.tier):
                models[m['name']] = z
    for n in [n for n in a.models.split(',') if n]:
        if ':' in n:
            z, n = n.split(':', 1); models[n] = z
        elif n not in models:
            hit = [z for z in dumps if find(z, os.path.join('xmodel', n + '.xmb'))]
            models[n] = hit[0] if hit else None

    plan = []                                   # (src, dst) links
    writes = []                                 # (bytes, dst) patched copies
    missing, rows, req_zones = [], [], set()
    rep = {'models': {}, 'materials': {'new': [], 'shared': []}, 'images': {'new': 0, 'shared': 0, 'bytes': 0},
           'techsets': {'embedded': {}, 'required': {}, 'shared': []}, 'linkedBytes': 0, 'surfaceBytes': 0}
    seen_mat, seen_img = set(), set()

    def add(src, rel):
        plan.append((src, os.path.join(dst, rel)))

    def bring_material(zone, mat):
        """the material's own file, its technique state and constant buffer files, its technique set (shared, referenced or embedded) and its image
        headers into the plan; a material the csv or a runtime zone holds is shared"""
        if mat in seen_mat:
            return
        seen_mat.add(mat)
        if ('material', mat) in have:
            rep['materials']['shared'].append(mat)
            if mat.startswith('*'):
                rep['materials'].setdefault('starShared', []).append(mat)   # `*` materials are map-local: the template's `*name` may be another material
            return
        if a.share_runtime and ('material', mat) in runtime:
            ref('material', mat); rep['materials']['shared'].append(mat)
            if mat.startswith('*'):
                rep['materials'].setdefault('starShared', []).append(mat)
            return
        fname = mat.replace('*', '_')                # ZoneTool clean_name: a `*` material's files are named with `_`; the asset reference keeps `*`
        mj = find(zone, os.path.join('materials', fname + '.json'))
        md = json.load(open(mj))
        add(mj, os.path.join('materials', fname + '.json'))
        rep['materials']['new'].append(mat)
        tech = md.get('techniqueSet->name') or ''
        if tech:
            for sub, exts, need in (('state', ('.stateinfo', '.statebits', '.statebitsmap'), ('.statebits', '.statebitsmap')),
                                    ('constantbuffer', ('.cbi', '.cbt'), ())):
                for ext in exts:
                    p = find(zone, os.path.join('techsets', sub, tech, fname + ext))
                    if p:
                        add(p, os.path.join('techsets', sub, tech, fname + ext))
                    elif ext in need or (sub == 'constantbuffer' and md.get('constantTable')):
                        missing.append('%s %s/%s%s' % (sub, tech, fname, ext))
            if ('techset', tech) in have or ('techset', tech) in runtime:
                ref('techset', tech)
                if tech not in rep['techsets']['shared']:
                    rep['techsets']['shared'].append(tech)
            elif tech not in rep['techsets']['embedded'] and tech not in rep['techsets']['required']:
                if not embed_techset(zone, tech):
                    if a.allow_require:
                        rep['techsets']['required'][tech] = zone; req_zones.add(zone)
                    else:
                        missing.append('techset:%s (no techsets_%s dump)' % (tech, zone))
        for t in md.get('textureTable', []):
            img = t.get('image')
            if not img or img in seen_img:
                continue
            seen_img.add(img)
            if ('image', img) in have:
                rep['images']['shared'] += 1; continue
            if img.startswith('$'):               # an engine image ($identitynormalmap...): always loaded
                ref('image', img); rep['images']['shared'] += 1; continue
            ip = find(zone, os.path.join('images', img + '.iw7Image'))
            if ip:
                add(ip, os.path.join('images', img + '.iw7Image'))
            else:
                # ported / authored models (x64-zt-extensions env-model): the pixels are embedded from a .dds
                ip = find(zone, os.path.join('images', img + '.dds'))
                if not ip and a.share_runtime and ',image' in types_of(zone, img) and 'image' not in types_of(zone, img):
                    # the source zones themselves only reference it (no dump defines it): referenced the same way
                    ref('image', img); rep['images'].setdefault('referencedOnly', []).append(img); continue
                if not ip:
                    missing.append('image:' + img); continue
                add(ip, os.path.join('images', img + '.dds'))
                rep['images']['embedded'] = rep['images'].get('embedded', 0) + 1
            rep['images']['new'] += 1; rep['images']['bytes'] += os.path.getsize(ip)

    for name, zone in sorted(models.items()):
        if not dumps.get(zone or ''):
            missing.append('zone dump for %s (%s)' % (name, zone)); continue
        if ('xmodel', name) in have:
            rep['models'][name] = {'zone': zone, 'status': 'already in zone (%s)' % have[('xmodel', name)]}
            continue
        xm = find(zone, os.path.join('xmodel', name + '.xmb'))
        if not xm:
            missing.append('xmodel:' + name); continue
        info = {'zone': zone, 'surfaces': [], 'materials': [], 'physics': []}
        xdir = os.path.dirname(xm)
        for f in os.listdir(xdir):
            if f.startswith(name + '_lod') and f.endswith('.hkx'):
                add(os.path.join(xdir, f), os.path.join('xmodel', f))
        strs = set(strings_of(xm))
        xdata = open(xm, 'rb').read()
        # material renames (asset tokens `07 01 <name> 00`; later uses are OFFSET tokens to the same entry)
        remapped = False
        for mm in list(a.material_map) + [m_ for m_ in os.environ.get('IWZ_KIT_MATERIAL_MAP', '').split(';') if m_]:
            o_, n_ = mm.split('=', 1)
            tok_o = b'\x07\x01' + o_.encode() + b'\x00'
            if tok_o in xdata:
                xdata = xdata.replace(tok_o, b'\x07\x01' + n_.encode() + b'\x00')
                strs.discard(o_); strs.add(n_); remapped = True
                info.setdefault('materialMap', []).append(mm)
        # scriptable mover (animated stock props such as the subway train): a static kit prop does not need it; it
        # would pull the scriptable's animations, FX and sounds. Dropped from a patched copy of the .xmb.
        known = set()
        for s in strs:
            if find(zone, os.path.join('materials', s + '.json')) or find(zone, os.path.join('xsurface', s + '.xsb')):
                known.add(s)
        shared_here = set()
        for s in sorted(strs - known - {name}):
            if b'\x07\x01' + s.encode() + b'\x00' not in xdata or set(s) & BADPATH:
                continue
            # Procedural bones first: ZoneTool (x64-zt zone.cpp) registers that asset type only in enemy packs
            # (zones paris_enemy_*), so in any other zone even a `proceduralbones,,<name>` reference row is dropped
            # without a word and the model is written with none (measured 11 Nov 2026: loader readback of the pack).
            # The drop says so in the .xmb and in the report instead.
            if a.drop_procedural_bones and ('proceduralbones' in types_of(zone, s) or ('proceduralbones', s) in runtime):
                patched = drop_procedural_bones(xdata, s)
                if patched is None:
                    missing.append('procedural bones %s of %s (layout not understood)' % (s, name)); continue
                xdata = patched; info['droppedProceduralBones'] = s; continue
            if a.share_runtime:
                t = next((t for t in ('physicsasset', 'physicsfxshape', 'proceduralbones') if (t, s) in runtime), None)
                if t:
                    ref(t, s); shared_here.add(s); info.setdefault('shared', []).append('%s,%s' % (t, s)); continue
            if find_all(zone, 'physicsasset', s) or find_all(zone, 'physicsfxshape', s) or find_all(zone, 'proceduralbones', s):
                continue
            if a.keep_scriptable:
                for pp, rel in find_all(zone, 'scriptable', s):
                    add(pp, rel); info.setdefault('scriptable', []).append(rel.replace(os.sep, '/'))
                if not find_all(zone, 'scriptable', s):
                    missing.append('scriptable %s of %s' % (s, name))
                continue
            patched = drop_scriptable(xdata, s)
            if patched is None:
                missing.append('asset %s of %s (not a droppable scriptable mover)' % (s, name)); continue
            xdata = patched; info['droppedScriptable'] = s
        if xdata is not None and (info.get('droppedScriptable') or info.get('droppedProceduralBones') or remapped):
            writes.append((xdata, os.path.join(dst, 'xmodel', name + '.xmb')))
        else:
            add(xm, os.path.join('xmodel', name + '.xmb'))
        for s in sorted(strs):
            xs = find(zone, os.path.join('xsurface', s + '.xsb'))
            if xs:
                add(xs, os.path.join('xsurface', s + '.xsb')); info['surfaces'].append(s)
                rep['surfaceBytes'] += os.path.getsize(xs)
            for sub in ('physicsasset', 'physicsfxshape', 'proceduralbones'):
                for pp, rel in (find_all(zone, sub, s) if s and not set(s) & BADPATH and s not in shared_here else []):
                    add(pp, rel); info['physics'].append(rel.replace(os.sep, '/'))
            if find(zone, os.path.join('materials', s.replace('*', '_') + '.json')):
                info['materials'].append(s)
        if not info['surfaces']:
            missing.append('xsurface:' + name)
        for mat in info['materials']:
            bring_material(zone, mat)
        rep['models'][name] = info
        rows.append('xmodel,' + name)

    for spec in sorted(x for x in a.materials.split(',') if x):
        z, _, mname = spec.partition(':')
        if not mname:
            missing.append('material spec %r (want <zone>:<name>)' % spec); continue
        if not dumps.get(z):
            missing.append('zone dump for %s (%s)' % (mname, z)); continue
        if not find(z, os.path.join('materials', mname.replace('*', '_') + '.json')):
            missing.append('material:%s (%s)' % (mname, z)); continue
        before = len(rep['materials']['new'])
        bring_material(z, mname)
        if len(rep['materials']['new']) > before:
            rows.append('material,' + mname)

    # every file the import puts into the zone folder (relative path, bytes), also in a dry run: the size of the zone source
    seen_dst = {}
    for src, d in plan:
        seen_dst.setdefault(d, os.path.getsize(src) if os.path.exists(src) else 0)
    for data, d in writes:
        seen_dst[d] = len(data)
    rep['plan'] = [[os.path.relpath(d, dst).replace(os.sep, '/'), n] for d, n in sorted(seen_dst.items())]
    rep['missing'] = missing
    rep['rows'] = rows
    rep['refRows'] = ref_rows
    rep['require'] = ['techsets_' + z for z in sorted(req_zones)]
    linked = 0
    if not missing and not a.dry_run:
        for src, d in plan:
            if os.path.exists(d):
                continue                       # stock file of the same name already there: keep it
            os.makedirs(os.path.dirname(d), exist_ok=True)
            try:
                os.link(src, d)
            except OSError:                    # another volume: a copy (the pack is still correct, only bigger on disk)
                shutil.copyfile(src, d)
            linked += 1
            rep['linkedBytes'] += os.path.getsize(src)
        for data, d in writes:
            if os.path.exists(d):
                os.remove(d)                   # a hardlink from an earlier run: never write through it
            os.makedirs(os.path.dirname(d), exist_ok=True)
            open(d, 'wb').write(data); linked += 1
        req = [r for r in ('require,' + z for z in rep['require']) if r not in lines]
        last_req = max([i for i, l in enumerate(lines) if l.startswith('require,')], default=0)
        lines[last_req + 1:last_req + 1] = req
        # a map: before its world rows; a zone with no world (a mod zone): at the end
        at = next((i for i, l in enumerate(lines) if l.startswith(WORLD_FIRST)), len(lines))
        lines[at:at] = [r for r in ref_rows + rows if r not in lines]
        open(csvp, 'w', newline='\n').write('\n'.join(lines) + '\n')
    rep['linked'] = linked
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    print('kit import: %d models, %d new materials (%d shared), %d new image headers (%d shared), '
          '%d techsets embedded %s, %d shared, surfaces %.1f MB, linked %d files; missing %s'
          % (len(rows), len(rep['materials']['new']), len(rep['materials']['shared']), rep['images']['new'],
             rep['images']['shared'], len(rep['techsets']['embedded']), rep['require'], len(rep['techsets']['shared']),
             rep['surfaceBytes'] / 1e6, linked, missing[:12]))
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
