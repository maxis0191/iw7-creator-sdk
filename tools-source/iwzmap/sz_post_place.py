"""Station Zero Capsule Post (T3): everything the Post adds to the map as level geometry, in one place.

    from sz_post_place import static_rows, parked_ents, POST_KIT
    python sz_post_place.py overlay <base> <out> <post dump root>

static_rows()   the static models: 4 hatch bodies, the bellows lever plate, and the tube network (sz_post_tubes.pieces): [(model, origin, (pitch, yaw, roll))]
parked_ents()   the script_models the map keeps for the module (models it swaps or spawns at run time must be linked into the zone by a map entity):
                [(targetname, model)], parked below the map; post.gsc finds them by targetname and uses the capsule one as its first capsule
overlay         the same additions applied to an EMITTED base (a copy of it): the film base cannot be regenerated whole (its train props file and car box file are
                lost, docs of the restore kit), so the Post is laid over the emitted base: layout.json markers, smodels.txt rows, the parked entities in ents.txt,
                the module cp_iwz_post.gsc and the kit dump root of the post models in build.json. Nothing else of the base is touched (the equality is checked by
                the caller with diff).
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sz_post_tubes as T  # noqa: E402

POST_KIT = ['iwz_post_hatch_hall', 'iwz_post_hatch_old', 'iwz_post_hatch_gen', 'iwz_post_hatch_sig', 'iwz_post_hatch_door', 'iwz_post_gauge_needle', 'iwz_post_dial_pointer', 'iwz_post_lamp_green', 'iwz_post_lamp_amber',
            'iwz_post_lamp_red', 'iwz_post_capsule', 'iwz_post_tube_256', 'iwz_post_tube_elbow', 'iwz_post_tube_window_256', 'iwz_post_lever',
            'iwz_post_lever_handle']
HATCH_MODEL = {'PLAZA': 'iwz_post_hatch_hall', 'EXCHANGE': 'iwz_post_hatch_old', 'BARN': 'iwz_post_hatch_gen', 'PARLOUR': 'iwz_post_hatch_sig'}   # per hatch: its own address plates (the model names are the ring's first to fourth body: P3 kept them, the plates carry the new names)
PARKED = [('iwz_post_park_door', 'iwz_post_hatch_door'), ('iwz_post_park_needle', 'iwz_post_gauge_needle'), ('iwz_post_park_pointer', 'iwz_post_dial_pointer'), ('iwz_post_park_lamp_red', 'iwz_post_lamp_red'),
          ('iwz_post_park_lever', 'iwz_post_lever_handle'), ('iwz_post_park_capsule', 'iwz_post_capsule'), ('iwz_post_park_lamp_green', 'iwz_post_lamp_green'), ('iwz_post_park_lamp_amber', 'iwz_post_lamp_amber')]
# the egg's Kings' can (modules/egg.gsc q2_parked_can): linked only when the port root holds its xmodel, so a port without it (int4) builds as before
EGG_CAN = ('iwz_egg_park_cyan_can', 'iwz_post_cyan_can')


def egg_parked(dump_root):
    return [EGG_CAN] if os.path.isfile(os.path.join(dump_root, 'xmodel', EGG_CAN[1] + '.xmb')) else []


OLD_PARKED_MODEL = 'pipe_metal_painted_bend_90_lrg_blue'        # the stand-in capsule of T2, no longer used
KEY = {'classname': '157', 'targetname': '822', 'model': '497', 'origin': '543', 'angles': '65'}


def static_rows(air=None):
    rows = []
    for hid, zone, o, yaw in T.HATCHES:
        rows.append((HATCH_MODEL[hid], o, (0, yaw, 0)))
    rows.append(('iwz_post_lever', T.LEVER[2], (0, T.LEVER[3], 0)))
    pieces, stat, faults = T.pieces(T.TUBES, air)
    if faults:
        raise SystemExit('Capsule Post tubes: ' + '; '.join(faults))
    for model, pos, ang, tag in pieces:
        rows.append((model, pos, ang))
    return rows


def smodel_line(model, o, ang):
    return '%s %g %g %g %g %g %g 1' % (model, o[0], o[1], o[2], ang[0], ang[1], ang[2])


def parked_ents():
    return list(PARKED)


def ent_text(targetname, model):
    return '{\n157 "script_model"\n822 "%s"\n497 "%s"\n543 "0 0 -3000"\n65 "0 0 0"\n}\n' % (targetname, model)


AB_ROWS = [('iwz_post_tube_ab%d' % k, (-600 + 0, 3560 + 120 * k, 275), (0, 0, 0)) for k in range(3)]      # CP4: the three candidate tube stocks in the Fare Hall (test only, never in the shipped base)


def overlay(base, out, dump_root, module_src=None, ab=False):
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(base, out)
    # layout.json
    lp = os.path.join(out, 'layout.json')
    lay = json.load(open(lp))
    zone_of = {h[0]: h[1] for h in T.HATCHES}
    keep = [m for m in lay['markers'] if m['kind'] not in ('hatch', 'post_lever', 'post_tube')]
    lay['markers'] = T.hatch_markers() + T.marker_rows(T.TUBES, zone_of) + keep
    bad = T.check(T.TUBES, T.hatches_of(lay))
    if bad:
        raise SystemExit('Capsule Post tubes: ' + '; '.join(bad))
    extra = egg_parked(dump_root)
    lay['kit_models'] = sorted(set(lay.get('kit_models', [])) | set(POST_KIT) | {m for _, m in extra})
    rows = static_rows()
    if ab:
        lay['kit_models'] = sorted(set(lay['kit_models']) | {r[0] for r in AB_ROWS})
        rows = rows + AB_ROWS
    lay['post_static'] = {'rows': len(rows), 'models': sorted({r[0] for r in rows})}
    json.dump(lay, open(lp, 'w'), indent=1)
    # smodels.txt
    sp = os.path.join(out, 'smodels.txt')
    txt = open(sp).read()
    if not txt.endswith('\n'):
        txt += '\n'
    txt += '\n'.join(smodel_line(*r) for r in rows) + '\n'
    open(sp, 'w', newline='\n').write(txt)
    # ents.txt: the old stand-in capsule's parking entity becomes the three parked models
    ep = os.path.join(out, 'ents.txt')
    et = open(ep).read()
    old = '{\n157 "script_model"\n497 "%s"\n543 "0 0 -3000"\n65 "0 0 0"\n}\n' % OLD_PARKED_MODEL
    if old not in et:
        raise SystemExit('ents.txt: the stand-in capsule parking entity was not found')
    et = et.replace(old, ''.join(ent_text(t, m) for t, m in PARKED + extra))
    open(ep, 'w', newline='\n').write(et)
    # build.json: the post models' dump root
    bp = os.path.join(out, 'build.json')
    b = json.load(open(bp))
    kit = b['kit']
    kit['dumps']['post'] = [dump_root.replace('\\', '/')]
    if 'post' not in kit.get('placed_from', []):
        kit['placed_from'] = list(kit.get('placed_from', [])) + ['post']
    json.dump(b, open(bp, 'w'), indent=1)
    # the module
    import sz_modules
    vols = lay.get('volumes', [])
    sz_modules.emit(os.path.join(out, 'modules'), lay['markers'], vols, 'cp_iwz', only=lay.get('modules') or ['post'])   # all of the base's modules: Studio rebuilds them with the document's markers only when the base's files are what sz_modules gives
    return {'static_rows': len(rows), 'models': lay['post_static']['models'], 'parked': PARKED + extra}


if __name__ == '__main__':
    if len(sys.argv) >= 5 and sys.argv[1] == 'overlay':
        print(json.dumps(overlay(sys.argv[2], sys.argv[3], sys.argv[4], ab='--ab' in sys.argv), indent=1))
    else:
        print(__doc__)
