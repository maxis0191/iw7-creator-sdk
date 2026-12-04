"""Reference build of a zombies map (studio gate G1): the map's fastfile carries only its own assets.

Built in by `python -m compile.build --reference` (build_reference below); the command line is the stand-alone form used on a finished assembly:
usage: python refbuild.py <work> <map> --dumps <stock dump root> [--base cp_zmb ...] [--out-base <file>] [--owned-from <asset root>]
                          [--strict-common] [--json <report>] [--dry]

<work>/zone_source/<map>.csv is the csv the assemble step wrote (build-blend.ps1, after `assemble.py ... sz2_assemble.py`, the perk
steps and the `require` rows, right before `zonetool -buildzone <map>`). The first time, it is kept as <map>.full.csv; a second run starts
from that copy again, so the step is repeatable. It writes

  zone_source/<map>.csv        the reference csv: `ignore,<map>_base`, the require rows, then the rows the map owns
  zone_source/<map>_base.csv   every asset of the base zones (and their patch zones) as `type,name`: ZoneTool's ignore set
  <out-base>                   usermaps/<map>/<map>.base: the zones the game loads right before the map zone, one a line

Why `<map>_base.csv` is flat: ZoneTool's `ignore,<zone>` (zonetool.cpp parse_csv_file_ignore) reads only two-field rows; a `type,,name` row
is skipped there. Every name of the set is written as a reference (`,name`) when the map zone is built, also when a kept asset pulls it in.

A row of the full csv stays in the map zone when
  - it is a world type, or its name holds the map's name (the map's own world, tables, level script);
  - no base zone holds it (a custom material, a perk module, a kit model, an asset of another stock zone);
  - a file of it in the asset root is not a stock file: the build edited or wrote it (--owned-from <work>/zonetool/<map>: a file with one
    link is the map's own; the perk bit table of the patch zone is one that the build edits under its stock name).
Everything else is a reference to the base zone. A name that the base zone itself only references (it lives in common_cp or global_cp)
counts as held: the game loads those zones with every cp map. --strict-common keeps those rows in full instead.
"""
import argparse
import collections
import hashlib
import json
import os
import sys

WORLD = {'com_map', 'navmesh', 'fx_map', 'gfx_map', 'map_ents', 'glass_map', 'aipaths', 'col_map', 'gfx_map_trzone',
         'streaminginfo', 'impactfx', 'soundbank', 'netconststrings', 'localize', 'gfxlightmap'}
DIRECTIVES = ('require', 'include', 'ignore', 'addpath', 'addpaths', 'reference', 'iterate')


def read_rows(path):
    """(type, name, is_reference) of every asset row of a zone csv."""
    out = []
    for ln in open(path, errors='replace'):
        q = ln.strip().split(',')
        if not q or not q[0] or q[0].startswith(('//', '#')) or q[0] in DIRECTIVES:
            continue
        if len(q) == 2 and q[1]:
            out.append((q[0], q[1], False))
        elif len(q) == 3 and not q[1] and q[2]:
            out.append((q[0], q[2], True))
    return out


def dump_csv(dumps, zone):
    p = os.path.join(dumps, zone, zone + '.csv')
    return p if os.path.isfile(p) else None


def index_dumps(dumps):
    """(type, name) -> zones that hold it in full (every dump csv of the stock dump root)."""
    held = collections.defaultdict(list)
    for zone in sorted(os.listdir(dumps)):
        p = dump_csv(dumps, zone)
        if not p:
            continue
        for t, n, ref in read_rows(p):
            if not ref:
                held[(t, n)].append(zone)
    return held


def keys_of(rel):
    parts = rel.replace('\\', '/').lower().split('/')
    out = set()
    for i in range(len(parts)):
        tail = '/'.join(parts[i:])
        out.add(tail)
        out.add(os.path.splitext(tail)[0])
    return out


def owned_from_list(path):
    """The build's own list of written files (one relative path a line): no walk of the asset root."""
    keys, n = set(), 0
    for ln in open(path, errors='replace'):
        ln = ln.strip()
        if ln and not ln.startswith('.'):
            keys |= keys_of(ln)
            n += 1
    return keys, n


def owned_keys(root):
    """Names of files in the asset root that are not stock links (one link: written or rewritten by the build)."""
    keys = set()
    n = 0
    for base, _, files in os.walk(root):
        for f in files:
            p = os.path.join(base, f)
            try:
                if os.stat(p).st_nlink != 1:
                    continue
            except OSError:
                continue
            rel = os.path.relpath(p, root).replace('\\', '/').lower()
            if rel.startswith('.'):
                continue
            n += 1
            parts = rel.split('/')
            for i in range(len(parts)):
                tail = '/'.join(parts[i:])
                keys.add(tail)
                keys.add(os.path.splitext(tail)[0])
    return keys, n


# The renderer's static model pass (FUN_140DCE680 builds, FUN_140DEBDB0 draws) names a surface of a model by a 16-bit stream value:
# (byte offset of the model's record in a 16 KB per-frame buffer) * 4 + the surface's index in the LOD. The index has 4 bits. A LOD with
# more than 16 surfaces runs into the next record's value: the draw pass reads a table entry that is not a pointer and takes an access
# violation at 0x140DEBF06 (measured: the Arcade's `zmb_souvenir_station_on`, one LOD of 36 surfaces, 3 instances; without it 1,365 other
# instances run, with only it the client dies 20 s after launch). The same model runs when its xmodel row is written into the map's own zone
# instead of being a reference to cp_zmb, so a reference build keeps those rows in the map zone.
MAX_LOD_SURFS = 16


def xmodel_lod_surfs(dumps, zones, name):
    """per-LOD surface counts of a stock xmodel, read from its dump (`xmodel/<name>.xmb`: a 6 byte record header, then the XModel struct, whose
    six XModelLodInfo (0x40 bytes each, `numsurfs` at +4) start at +0xE0); None when no dump of the zones holds the model"""
    for z in zones:
        p = os.path.join(dumps, z, 'xmodel', name + '.xmb')
        if not os.path.isfile(p):
            continue
        with open(p, 'rb') as f:
            b = f.read(6 + 0xE0 + 6 * 0x40)
        if len(b) < 6 + 0xE0 + 6 * 0x40:
            return None
        return [int.from_bytes(b[6 + 0xE0 + i * 0x40 + 4:6 + 0xE0 + i * 0x40 + 6], 'little') for i in range(6)]
    return None


def wide_models(dumps, zones, names):
    """the xmodels among `names` that have a LOD of more than MAX_LOD_SURFS surfaces: {name: max surfaces of a LOD}"""
    out = {}
    for n in sorted(set(names)):
        lods = xmodel_lod_surfs(dumps, zones, n)
        if lods and max(lods) > MAX_LOD_SURFS:
            out[n] = max(lods)
    return out


def classify(full_lines, map_name, base_full, base_ref, owned, strict_common, patch_full=frozenset(), patch_zone=False, patch_rows=None, keep=frozenset()):
    """patch_zone: the game loads patch_<base> with the base zone, so a row of that patch zone is a reference unless the build edited it;
    an edited one goes to the map's own patch zone (`patch_<map>`, the engine looks for it by name) and is appended to the list `patch_rows`"""
    kept, refd = [], []
    patch_rows = [] if patch_rows is None else patch_rows
    reasons = collections.Counter()
    out = []
    for ln in full_lines:
        q = ln.strip().split(',')
        if not ln.strip() or q[0].startswith(('//', '#')) or q[0] in DIRECTIVES:
            out.append(ln)
            continue
        if len(q) != 2:                                   # type,,name: already a reference row
            out.append(ln)
            continue
        t, n = q
        why = None
        if os.environ.get('IWZ_REF_DROP') and n in os.environ['IWZ_REF_DROP'].split(';'):
            refd.append((t, n, 'dropped'))                # an experiment switch: the row leaves the map zone (what does the game hold under that name?)
            continue
        if (t, n) in keep and (t, n) in base_full:
            why = 'wide static model'                     # see MAX_LOD_SURFS: the row stays in the map zone, a copy of the stock asset
        elif os.environ.get('IWZ_REF_KEEP') and n in os.environ['IWZ_REF_KEEP'].split(';') and (t, n) in base_full:
            why = 'kept by switch'                        # an experiment switch: the same for any row name
        elif t in WORLD:
            why = 'world type'
        elif map_name in n:
            why = 'map name'
        elif (t, n) in patch_full and patch_zone:
            if owned is not None and (n.lower() in owned or n.lower().replace('*', '_') in owned):
                patch_rows.append(ln)                     # edited under a stock name: the map's patch zone, loaded after patch_<base>
                refd.append((t, n, 'patch edit'))
                continue
            refd.append((t, n, 'patch'))
            continue
        elif (t, n) in patch_full:
            why = 'patch zone'
        elif owned is not None and (n.lower() in owned or n.lower().replace('*', '_') in owned):
            why = 'edited by the build'
        elif (t, n) in base_full:
            why = None
        elif (t, n) in base_ref and not strict_common:
            why = None
        else:
            why = 'not in the base zone'
        if why:
            reasons[why] += 1
            kept.append((t, n, why))
            out.append(ln)
        else:
            refd.append((t, n, 'full' if (t, n) in base_full else 'common'))
    return out, kept, refd, reasons


def owned_all(root):
    """Keys of every file of an own-files-only asset root (reference mode: nothing in it is a stock link)."""
    keys, n = set(), 0
    for base, _, files in os.walk(root):
        for f in files:
            rel = os.path.relpath(os.path.join(base, f), root).replace(os.sep, '/')
            if rel.startswith('.'):
                continue
            keys |= keys_of(rel)
            n += 1
    return keys, n


def rename_lightmaps(tree, map_name):
    """Give the map's own lightmap assets names that belong to the map. The compiler writes `*lightmap<N>` (gfxlightmap) with the images
    `*lightmap<N>_primary|secondary|secondunorm`, the names of the stock map's lightmaps; the game loads the base zone first and takes the asset of
    the same NAME from it, so a reference build showed the stock map's lightmap pixels under the map's coordinates (measured 23 Nov: the chart wall
    lit with another map's colours, mean difference 60 of 255 against the full build). The names get a tag of the map's name, of the SAME length
    (`*lm<6 hex>N`), so the one place that holds the name in the world file (`maps/cp/<map>.d3dbsp.gfxmap`, a byte string) is patched in place.
    Files: images/_lightmapN_*.iw7Image, lightmaps/_lightmapN.json (and the names inside). Idempotent. Returns {old name: new name}."""
    import hashlib
    import re
    tag = hashlib.sha1(map_name.encode()).hexdigest()[:6]
    done = {}
    idir, ldir = os.path.join(tree, 'images'), os.path.join(tree, 'lightmaps')
    if not os.path.isdir(ldir):
        return done
    for f in sorted(os.listdir(ldir)):
        m = re.fullmatch(r'_lightmap(\d+)\.json', f)
        if not m:
            continue
        n = m.group(1)
        old, new = '*lightmap' + n, '*lm' + tag + n
        j = json.load(open(os.path.join(ldir, f)))
        j['textures'] = [t.replace(old, new) for t in j.get('textures', [])]
        out = os.path.join(ldir, '_lm' + tag + n + '.json')
        if os.path.exists(out):
            os.remove(out)
        json.dump(j, open(out, 'w'), indent=4)
        os.remove(os.path.join(ldir, f))
        for im in os.listdir(idir) if os.path.isdir(idir) else []:
            if im.startswith('_lightmap%s_' % n):
                dst = os.path.join(idir, im.replace('_lightmap' + n, '_lm' + tag + n, 1))
                if os.path.exists(dst):
                    os.remove(dst)
                os.rename(os.path.join(idir, im), dst)
        done[old] = new
    for f in sorted(os.listdir(ldir)):                # renamed by an earlier build and not compiled again since: the same names again
        m = re.fullmatch(r'_lm' + tag + r'(\d+)\.json', f)
        if m:
            done.setdefault('*lightmap' + m.group(1), '*lm' + tag + m.group(1))
    gfx = os.path.join(tree, 'maps', 'cp', map_name + '.d3dbsp.gfxmap')
    if done and os.path.isfile(gfx):
        data = open(gfx, 'rb').read()
        for old, new in done.items():
            assert len(old) == len(new)
            data = data.replace(old.encode() + b'\x00', new.encode() + b'\x00')
        if any(o.encode() + b'\x00' in open(gfx, 'rb').read() for o in done):
            tmp = gfx + '.tmp'
            open(tmp, 'wb').write(data)
            os.replace(tmp, gfx)        # a new file: the compile's output is hard linked into the dump, which keeps its own copy
    return done


def own_techset_closure(tree, dumps):
    """A techset the map's own zone holds (a model of another zone brought one that the base zone has not: `kit_import.py`, `fx_import.py`) is parsed
    by ZoneTool with every technique and vertex declaration it names. In a full build those files are in the asset root: the stock ones as links, and the
    SDK scripts skip a file that is "already there". In a reference build the root holds only the map's own files and the scripts see the stock file
    through the overlay, so it is not linked, and the zone step stopped with `technique "position_only&null.87e59efe545d41df.tech" is missing`
    (24 Nov 2026, Station Zero's cp_disco models; the file lies in the dump of `techsets_cp_zmb`, an `addpath` row of the csv, and ZoneTool still did
    not find it: its lookup through `addpath` was not followed further). Here every such file missing in the root is copied from the first dump that
    has it. -> {'techsets': n, 'copied': n, 'missing': [names no dump has]}"""
    import re
    import shutil
    tdir = os.path.join(tree, 'techsets')
    rep = {'techsets': 0, 'copied': 0, 'missing': []}
    if not os.path.isdir(tdir):
        return rep
    strings = lambda p: {m.decode('ascii') for m in re.findall(rb'[ -~]{3,}', open(p, 'rb').read())}
    bad = set(':*?"<>|' + chr(92))

    def bring(rel):
        dst = os.path.join(tree, rel)
        if os.path.isfile(dst):
            return dst
        for d in dumps:
            src = os.path.join(d, rel)
            if os.path.isfile(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
                rep['copied'] += 1
                return dst
        return None

    for f in sorted(os.listdir(tdir)):
        if not f.endswith('.techset'):
            continue
        rep['techsets'] += 1
        for t in sorted(strings(os.path.join(tdir, f))):
            if set(t) & bad or not t.endswith('.tech'):
                continue
            tq = bring(os.path.join('techsets', t + '.technique'))
            if not tq:
                rep['missing'].append(t)
                continue
            for x in sorted(strings(tq)):
                if not (set(x) & bad):
                    bring(os.path.join('techsets', x + '.vertexdecl'))
    return rep


def rename_csv_rows(csv_path, renames):
    """the zone csv rows of the renamed assets (`gfxlightmap,*lightmap0`, `image,*lightmap0_primary` ...)"""
    if not renames:
        return 0
    lines = open(csv_path, errors='replace').read().splitlines()
    n = 0
    for i, ln in enumerate(lines):
        q = ln.split(',')
        for old, new in renames.items():
            if len(q) == 2 and q[0] in ('gfxlightmap', 'image') and (q[1] == old or q[1].startswith(old + '_')):
                lines[i] = '%s,%s' % (q[0], new + q[1][len(old):])
                n += 1
    open(csv_path, 'w', newline='\n').write('\n'.join(lines) + '\n')
    return n



# F9 (components 7f83bd7, usermap_base::parse_wins): a `.base` line `!<type> <name>` makes the client swap in the map's CONTENT of a data asset that carries a stock name.
WIN_TYPES = ('rawfile', 'stringtable', 'netconststrings')


def win_path(t, n):
    """the file of a data asset in an asset root (a ZoneTool dump or the build's own tree)"""
    return 'netconststrings/%s.json' % n if t == 'netconststrings' else n


def content_sha(path):
    """sha256 of a text asset with line ends normalised (a dump written on one side and a tree written on the other differ in CRLF only)"""
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read().replace(bytes([13, 10]), bytes([10]))).hexdigest()


def base_wins(tree, stock_roots, kept, held):
    """The `!<type> <name>` lines of a reference build: every row of type rawfile, stringtable or netconststrings that the map zone carries (kept) under a name that a
    base zone also holds (held: the (type, name) set of the base and its patch zone) AND whose content differs from the stock copy. Content = sha256 of the file in
    the build's own tree against the file in the first stock root (the dumps, patch zone first) that has it. A row with no file on one side cannot be compared:
    it is returned in `unresolved` and NOT listed (a listed asset is swapped in the running game, so an unproven one stays out).
    -> (lines, {'equal': n, 'unresolved': [rows]})"""
    wins, equal, unresolved = [], 0, []
    for t, n, _why in kept:
        if t not in WIN_TYPES or (t, n) not in held:
            continue
        rel = win_path(t, n)
        mine = os.path.join(tree, *rel.split('/'))
        theirs = next((q for q in (os.path.join(r, *rel.split('/')) for r in stock_roots) if os.path.isfile(q)), None)
        if not os.path.isfile(mine) or theirs is None:
            unresolved.append('%s,%s (%s)' % (t, n, 'no file in the build' if theirs else 'no stock file'))
        elif content_sha(mine) == content_sha(theirs):
            equal += 1
        else:
            wins.append('!%s %s' % (t, n))
    return sorted(wins), {'equal': equal, 'unresolved': sorted(unresolved)}


def build_reference(work, map_name, dumps, base_zones, root, addpath, extra_base=(), patch_zone=False, static_models=(), owned=None, stock_roots=None):
    """Rewrite <work>/zone_source/<map>.csv (the full csv, require rows included) into the reference csv; write <map>_base.csv (the ignore set).
    The full csv is kept as <map>.full.csv. Returns the report (counts by reason and type) and the content of the .base file."""
    zs = os.path.join(work, 'zone_source')
    src = os.path.join(zs, map_name + '.csv')
    full = os.path.join(zs, map_name + '.full.csv')
    lines = open(src, errors='replace').read().splitlines()
    open(full, 'w', newline='\n').write('\n'.join(lines) + '\n')
    # The game loads the base zones only: a patch zone (patch_cp_zmb) cannot be a base zone (measured 23 Nov: the server hangs loading it
    # that way), and without it the map would run on the unpatched assets (332 rows of cp_zmb are overridden by the patch, among them 66
    # script files and the 5 animclasses of the zombies; zombies on the reference build behaved differently). Its assets stay in the map
    # zone, as in the full build, and are taken out of the ignore set so that they are written.
    ignore_zones = list(base_zones) + list(extra_base)
    base_full, base_ref, patch_full = set(), set(), set()
    for z in ignore_zones:
        p = dump_csv(dumps, z)
        if p:
            for t, n, ref in read_rows(p):
                (base_ref if ref else base_full).add((t, n))
    for z in base_zones:
        p = dump_csv(dumps, 'patch_' + z)
        if p:
            for t, n, ref in read_rows(p):
                if not ref:
                    patch_full.add((t, n))
    base_ref -= base_full
    if patch_zone:
        base_full |= patch_full           # the game loads patch_<base> with the base zone: its assets are held, not written
        base_ref -= patch_full
    else:
        base_full -= patch_full
        base_ref -= patch_full
    if not (base_full or base_ref):
        raise SystemExit('no dump csv for %s in %s' % (ignore_zones, dumps))
    # SDK (build-blend.ps1): the asset root holds a hard link of every stock file, so `owned` is passed in (owned_keys: files with one link) and the
    # stock dumps for the `!` comparison come in `stock_roots`; Studio's own-files-only root passes neither
    if owned is None:
        owned, n_owned = owned_all(root)
    else:
        owned, n_owned = owned
    held_all = base_full | base_ref | patch_full       # before the edited rows leave the ignore set below
    prow = []
    wide = wide_models(dumps, ignore_zones, static_models)
    out, kept, refd, reasons = classify(lines, map_name, base_full, base_ref, owned, False, patch_full, patch_zone, prow, {('xmodel', n) for n in wide})
    edited = {tuple(l.strip().split(',')) for l in prow}
    base_full -= edited                   # written in the map's patch zone (its csv ignores this set)
    # a row kept because the build wrote it under a stock name (the bake's lightmap images, an edited table) must not be in the ignore set either:
    # ZoneTool writes every name of that set as a reference, so the game would load the stock asset (measured 23 Nov: the chart lit by the stock lightmap)
    own = {(t, n) for t, n, why in kept if why in ('edited by the build', 'kept by switch', 'wide static model')}
    base_full -= own
    base_ref -= own
    head = [l for l in out[:1] if l.lstrip().startswith('//')]
    body = out[len(head):]
    ref_csv = head + ['ignore,%s_base' % map_name] + ['addpath,' + d for d in addpath] + body
    base_rows = sorted(base_full | base_ref)
    base_csv = ['// %s_base: every asset of %s (flat, ZoneTool ignore set)' % (map_name, ' + '.join(ignore_zones))] + ['%s,%s' % r for r in base_rows]
    w = lambda p, rows: open(p, 'w', newline='\n').write('\n'.join(rows) + '\n')
    w(src, ref_csv)
    w(os.path.join(zs, map_name + '_base.csv'), base_csv)
    pz = os.path.join(zs, 'patch_%s.csv' % map_name)
    if patch_zone and prow:
        # the map's patch zone: the assets the build edited under a stock name (the engine queues `patch_<map>` after the map's techsets zone)
        w(pz, ['// patch_%s: edited copies of assets of the stock patch zone' % map_name, 'ignore,%s_base' % map_name, 'addpath,' + root] + ['addpath,' + d for d in addpath] + prow)
    elif os.path.exists(pz):
        os.remove(pz)
    wins, wins_info = base_wins(root, list(stock_roots if stock_roots is not None else addpath), kept + [r for r in refd if r[2] == 'patch edit'], held_all)       # the map's patch zone is swapped like the map zone
    report = {'base_wins': wins, 'base_wins_equal': wins_info['equal'], 'base_wins_unresolved': wins_info['unresolved'],
              'patch_rows': len(prow), 'patch_zone': bool(patch_zone and prow), 'patch_edited': sorted(r.strip() for r in prow),
              'wide_static_models': wide, 'rows_kept': len(kept), 'rows_referenced': len(refd), 'kept_by_reason': dict(reasons), 'own_files': n_owned,
              'kept_by_type': dict(collections.Counter(k[0] for k in kept).most_common()),
              'kept_edited_or_unlisted': sorted('%s,%s' % (k[0], k[1]) for k in kept if k[2] in ('edited by the build', 'not in the base zone'))}
    return report, list(extra_base) + list(base_zones)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('work')
    ap.add_argument('map')
    ap.add_argument('--dumps', required=True)
    ap.add_argument('--base', nargs='+', default=['cp_zmb'])
    ap.add_argument('--extra-base', nargs='*', default=[], help='more zones the game loads before the map zone (listed in .base, ignored in the build)')
    ap.add_argument('--out-base')
    ap.add_argument('--owned-from', help='asset root to walk for files with one link (slow on a root with stock links; fine on an own-files-only root)')
    ap.add_argument('--owned-list', help='file with the relative paths the build wrote, one a line (no walk)')
    ap.add_argument('--addpath', nargs='*', default=[], help='stock dump dirs ZoneTool searches for files the own-files-only root lacks (csv addpath rows, in this order)')
    ap.add_argument('--no-require', action='store_true', help='drop the require rows')
    ap.add_argument('--strict-common', action='store_true')
    ap.add_argument('--json')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    zs = os.path.join(a.work, 'zone_source')
    src = os.path.join(zs, a.map + '.csv')
    full = os.path.join(zs, a.map + '.full.csv')
    if os.path.isfile(src) and any(l.startswith('ignore,') for l in open(src, errors='replace').read().splitlines()[:4]) and os.path.isfile(full):
        pass                                            # the csv is a reference csv of an earlier run: start from the full copy
    elif os.path.isfile(src):
        if not a.dry:
            os.replace(src, full)
        else:
            full = src
    if not os.path.isfile(full):
        sys.exit('no csv: %s' % src)

    base_zones = list(a.base)
    ignore_zones = []
    for z in base_zones:
        ignore_zones += [z, 'patch_' + z]
    ignore_zones += a.extra_base
    base_full, base_ref, missing = set(), set(), []
    for z in ignore_zones:
        p = dump_csv(a.dumps, z)
        if not p:
            missing.append(z)
            continue
        for t, n, ref in read_rows(p):
            (base_ref if ref else base_full).add((t, n))
    base_ref -= base_full
    if not (base_full or base_ref):
        sys.exit('no dump csv for %s in %s' % (ignore_zones, a.dumps))

    owned = None
    n_owned = 0
    if a.owned_list:
        owned, n_owned = owned_from_list(a.owned_list)
    elif a.owned_from:
        owned, n_owned = owned_keys(a.owned_from)

    lines = open(full, errors='replace').read().splitlines()
    out, kept, refd, reasons = classify(lines, a.map, base_full, base_ref, owned, a.strict_common)

    # the reference csv: the header comment, `ignore`, then the rest in the old order
    head = [l for l in out[:1] if l.lstrip().startswith('//')]
    body = out[len(head):]
    if a.no_require:
        body = [l for l in body if not l.startswith('require,')]
    ref_csv = head + ['ignore,%s_base' % a.map] + ['addpath,' + d for d in a.addpath] + body
    base_rows = sorted(base_full | base_ref)
    base_csv = ['// %s_base: every asset of %s (flat, ZoneTool ignore set)' % (a.map, ' + '.join(ignore_zones))] + ['%s,%s' % r for r in base_rows]

    # rows that no base zone holds: which stock zone has them
    held = index_dumps(a.dumps)
    src_count = collections.Counter()
    for t, n, why in kept:
        if why == 'not in the base zone':
            zs_ = held.get((t, n))
            src_count[zs_[0] if zs_ else '(no stock zone: custom)'] += 1

    report = {
        'map': a.map, 'base_zones': base_zones, 'ignore_zones': ignore_zones, 'missing_dumps': missing,
        'rows_full_csv': sum(1 for l in lines if l.strip() and not l.lstrip().startswith(('//', '#')) and l.split(',')[0] not in DIRECTIVES),
        'rows_kept': len(kept), 'rows_referenced': len(refd),
        'kept_by_reason': dict(reasons),
        'referenced_held_in_full_by_base': sum(1 for r in refd if r[2] == 'full'),
        'referenced_held_by_common_zones': sum(1 for r in refd if r[2] == 'common'),
        'kept_not_in_base_by_stock_zone': dict(src_count.most_common()),
        'owned_files': n_owned, 'base_rows': len(base_rows),
        'kept_by_type': dict(collections.Counter(k[0] for k in kept).most_common()),
        'referenced_by_type': dict(collections.Counter(r[0] for r in refd).most_common()),
    }
    print(json.dumps(report, indent=1))
    if a.dry:
        return
    w = lambda p, rows: open(p, 'w', newline='\n').write('\n'.join(rows) + '\n')
    w(src, ref_csv)
    w(os.path.join(zs, a.map + '_base.csv'), base_csv)
    if a.out_base:
        os.makedirs(os.path.dirname(os.path.abspath(a.out_base)), exist_ok=True)
        w(a.out_base, a.extra_base + base_zones if a.extra_base else base_zones)
    if a.json:
        open(a.json, 'w').write(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
