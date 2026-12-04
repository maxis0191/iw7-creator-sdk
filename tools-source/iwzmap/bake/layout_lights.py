"""Baker light list (lights.json) from a generator layout.json (the level generator's `lights` list).

usage: layout_lights.py <source dir> <out lights.json> [--power 3.0] [--radius-scale 2.5] [--texel 8]
                        [--ambient 0.02] [--emissive 1.5]

<source dir> has layout.json (lights: [{origin, type omni|spot, color, radius, intensity, fixture, dir?}], and an optional
"lighting" block, see build_config), world.bin (material names) and smodels.txt (static props: baked shadows). The layout radius is the runtime/light-grid falloff radius; the bake uses a longer
physical falloff (radius * radius-scale) and intensity * power in the baker's units (E = I * (100 / d)^2 * cos).
Albedo per material is guessed from the material name (override with an "albedo" block merged from --extra).
Lamp materials (*lamp*, *light*_on) are emissive with the colour of the nearest layout light of that fixture.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lmbake

ALBEDO_RULES = [            # first match wins (name regex, linear albedo)
    (r'black|dark|rubber|com_black', 0.06),
    (r'white|cream|ceiling|plaster|ceramic', 0.62),
    (r'chrome|silver|steel|brushed', 0.45),
    (r'glass', 0.2),
    (r'red', 0.25),
    (r'yellow', 0.45),
    (r'green|blue', 0.3),
    (r'wood|plank', 0.3),
    (r'brick', 0.38),
    (r'concrete|stone|tile|marble|floor', 0.4),
    (r'metal|ibeam|grate|corrugated|door', 0.32),
    (r'sign|poster|map|decal|stain|dec$', 0.45),
]
TINT = {'red': (1.0, 0.45, 0.4), 'green': (0.75, 1.0, 0.8), 'blue': (0.75, 0.85, 1.0), 'yellow': (1.0, 0.9, 0.55),
        'cream': (1.0, 0.95, 0.85), 'wood': (1.0, 0.8, 0.6)}


def albedo_for(name):
    n = name.lower()
    a = 0.45
    for rx, v in ALBEDO_RULES:
        if re.search(rx, n):
            a = v; break
    tint = (1.0, 1.0, 1.0)
    for k, t in TINT.items():
        if k in n:
            tint = t; break
    return [round(a * c, 3) for c in tint]


def _rgb(v, default=None):
    if v is None:
        return default
    if isinstance(v, (int, float)):
        return [float(v)] * 3
    return [float(c) for c in v[:3]]


NON_OCCLUDING_SORT = (7, 34)      # the template world's decal and translucent sort key bands (cp_zmb header: decal 7..17, trans 18..34), R2-PARITY section 14


def draw_class_inputs(src):
    """what the emit says about surfaces that draw but must not block light, and about shadow casters that draw nothing:
    -> (non_occluding material names, shadow caster triangles, report). `draw_classes.txt` (`<material>`, a tab, `<sortKey>`, written by Studio) lists the materials of
    the decal and translucent bands; `shadow_occluders.json` ({'triangles': [[[x, y, z] x 3] ...]}) holds the triangles of stock caulk_shadow (not in world.bin)."""
    names, tris, rep = [], [], {}
    p = os.path.join(src, 'draw_classes.txt')
    if os.path.isfile(p):
        for ln in open(p, encoding='utf-8'):
            ln = ln.split('#')[0].strip()
            if not ln:
                continue
            m, _, k = ln.partition('	')
            if k.strip().isdigit() and NON_OCCLUDING_SORT[0] <= int(k) <= NON_OCCLUDING_SORT[1]:
                names.append(m)
        rep['non_occluding_materials'] = len(names)
    p = os.path.join(src, 'shadow_occluders.json')
    if os.path.isfile(p):
        tris = json.load(open(p, encoding='utf-8')).get('triangles') or []
        rep['shadow_occluder_triangles'] = len(tris)
    return sorted(set(names)), tris, rep


def build_config(src, power=3.0, radius_scale=2.5, texel=8.0, ambient=0.02, emissive=1.5, dump_roots=(), extra=None, prop_shadows=None, bounces_default=None):
    """-> (lights.json dict, report) of an emit folder (layout.json lights and `lighting` block, world.bin, smodels.txt).

    layout.json "lighting" (all optional; what a map author sets in the document, see docs/IWZ-EMIT-CONTRACT.md):
      prop_shadows        true (default) | false     static models block light in the bake (bake/occluders.py)
      prop_shadow_max_extent  200                      boxes larger than this (units) are not occluders
      albedo              {world material path: [r, g, b]} (linear diffuse reflectance)
      texel               world units per lightmap texel
      authored_charts     true when world.bin carries the Blender source UV marker
      ambient             number | [r,g,b] | {color [r,g,b], level, ao_radius}   fill light (default grey 0.02, blue x 1.1)
      bounces             indirect bounces (written only when set here, or by `bounces_default` / --default-bounces; else lmbake's own default 2)
      sky                 [r,g,b] radiance of the sky seen by escaping rays (default 0: interiors)
      sun                 {dir [x,y,z], color [r,g,b]} baked sun visibility
      emissive            {material: {color [r,g,b], strength s} | [r,g,b,s]}   the material emits color x strength (radiance)
      emissive_props      [{model, origin [x,y,z], angles [p,y,r], scale, color, strength}]   a static model that emits (its bounds box)
    prop_shadows (argument) overrides the layout when not None.
    """
    lay = json.load(open(os.path.join(src, 'layout.json')))
    st = lay.get('lighting') or {}
    w = lmbake.read_world(os.path.join(src, 'world.bin'))
    lights, fixture_col = [], {}
    runtime_only = bounce_only = 0
    for l in lay.get('lights', []):
        if l.get('runtime') and l.get('bake') is False:       # a pure runtime light (lights.txt, the engine's dynamic light): not in the lightmap
            runtime_only += 1
            continue
        col = [float(c) for c in l.get('color', [1, 1, 1])]
        mx = max(col) or 1.0
        col = [c / mx for c in col]
        fixture_col.setdefault(l.get('fixture', ''), col)
        rec = {'type': 'spot' if l.get('type') == 'spot' else 'point', 'origin': [float(c) for c in l['origin']],
               'color': col, 'intensity': float(l.get('intensity', 1.0)) * mx * power,
               'radius': float(l.get('radius', 384)) * radius_scale, 'size': 6.0, 'room': l.get('zone', '')}
        if rec['type'] == 'spot':
            rec.update({'dir': l.get('dir', [0, 0, -1]), 'inner': l.get('inner', 25), 'outer': l.get('outer', 60)})
        if l.get('runtime') and l.get('bake') == 'bounce':     # a runtime light with its bounce baked: lmbake keeps its direct light out of the lightmap
            rec['direct'] = False
            bounce_only += 1
        lights.append(rec)
    albedo, emi = {}, {}
    for m in w['materials']:
        albedo[m] = albedo_for(m)
        ml = m.lower()
        if 'lamp' in ml or ml.endswith('light_02_on') or ml.endswith('_on'):
            key = next((f for f in fixture_col if f and f.split('_')[-1] in ml), None)
            col = fixture_col.get(key, [1.0, 0.95, 0.85])
            emi[m] = [round(c * emissive, 3) for c in col]
    rep = {'runtime_only_lights_not_baked': runtime_only, 'runtime_lights_bounce_baked': bounce_only}
    doc_emi = st.get('emissive') or {}
    unknown = []
    for m, v in doc_emi.items():                       # the document wins over the name rule
        if isinstance(v, dict):
            col, k = _rgb(v.get('color'), [1.0, 1.0, 1.0]), float(v.get('strength', 1.0))
        else:
            col, k = _rgb(v), (float(v[3]) if len(v) > 3 else 1.0)
        if m not in albedo:
            unknown.append(m); continue
        emi[m] = [round(c * k, 4) for c in col]
    rep['emissive_materials_from_document'] = len(doc_emi) - len(unknown)
    rep['emissive_materials_unknown'] = unknown
    amb = st.get('ambient', None)
    if amb is None:
        acol, ao = [ambient, ambient, ambient * 1.1], 96
    elif isinstance(amb, dict):
        base = _rgb(amb.get('color'), [1.0, 1.0, 1.0])
        lvl = float(amb.get('level', 1.0 if amb.get('color') else ambient))
        acol, ao = [c * lvl for c in base], float(amb.get('ao_radius', 96))
    else:
        acol, ao = _rgb(amb), 96
    cfg = {'texel': texel, 'probe_cell': 128, 'albedo': albedo, 'default_albedo': [0.45, 0.45, 0.45], 'emissive': emi,
           'sky': _rgb(st.get('sky'), [0, 0, 0]), 'ambient': {'color': [round(c, 5) for c in acol], 'ao_radius': ao},
           'lights': lights}
    if st.get('authored_charts'):
        cfg['authored_charts'] = True
    if st.get('bounces') is not None or bounces_default is not None:
        cfg['bounces'] = int(st['bounces'] if st.get('bounces') is not None else bounces_default)
    if st.get('albedo'):
        cfg['albedo'].update({m: _rgb(v) for m, v in st['albedo'].items() if m in albedo})
    if st.get('texel') is not None:
        cfg['texel'] = float(st['texel'])
    if st.get('sun'):
        cfg['sun'] = st['sun']
    boxes = []
    use_shadows = st.get('prop_shadows', True) if prop_shadows is None else prop_shadows
    roots = list(dump_roots) + [src]
    if use_shadows and os.path.isfile(os.path.join(src, 'smodels.txt')):
        import occluders
        boxes, orep = occluders.occluders(src, roots, [l['origin'] for l in lights], max_extent=float(st.get('prop_shadow_max_extent', 200.0)),
                                          skip=[occluders.placement_key(e['model'], e['origin']) for e in (st.get('emissive_props') or [])])
        rep['prop_shadows'] = orep
    eprops = st.get('emissive_props') or []
    if eprops:
        import occluders
        bounds, unk = occluders.model_bounds([e['model'] for e in eprops], src, roots)
        n_ok = 0
        for e in eprops:
            b = bounds.get(e['model'])
            if not b:
                continue
            col, k = _rgb(e.get('color'), [1.0, 1.0, 1.0]), float(e.get('strength', 1.0))
            cs = occluders.oriented_corners(e['origin'], e.get('angles', [0, 0, 0]), float(e.get('scale', 1.0)), b[0], b[1])
            boxes.append({'model': e['model'], 'emissive': [round(c * k, 4) for c in col], 'corners': [[round(v, 3) for v in c] for c in cs]})
            n_ok += 1
        rep['emissive_props'] = {'declared': len(eprops), 'baked': n_ok, 'unknown_models': unk}
    if boxes:
        cfg['occluders'] = boxes
    nonocc, shadow_tris, drep = draw_class_inputs(src)
    nonocc = [m for m in nonocc if m in albedo]
    if nonocc:
        cfg['non_occluding'] = nonocc
    if shadow_tris:
        cfg['occluder_tris'] = shadow_tris
    rep['draw_classes'] = drep
    if extra:
        ex = json.load(open(extra)) if isinstance(extra, str) else extra
        for k, v in ex.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict): cfg[k].update(v)
            else: cfg[k] = v
    rep['summary'] = {'lights': len(lights), 'materials': len(albedo), 'emissive': len(emi), 'occluders': len(boxes), 'bounces': cfg.get('bounces'),
                      'ambient': cfg['ambient']['color'], 'sky': cfg['sky']}
    return cfg, rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--power', type=float, default=3.0); ap.add_argument('--radius-scale', type=float, default=2.5)
    ap.add_argument('--texel', type=float, default=8); ap.add_argument('--ambient', type=float, default=0.02)
    ap.add_argument('--emissive', type=float, default=1.5)
    ap.add_argument('--extra', help='json merged over the result (albedo/emissive/sun/sky overrides)')
    ap.add_argument('--dump', action='append', default=[], help='a dump root holding <zone>/xmodel/<name>.xmb (model bounds for prop shadows); repeatable')
    ap.add_argument('--no-prop-shadows', action='store_true', help='no baked prop shadows whatever layout.json says')
    ap.add_argument('--default-bounces', type=int, help='bounces written to lights.json when the document does not set them (build-blend: 3)')
    a = ap.parse_args()
    # prop shadows need model bounds: only the roots named here (or the emit's own xmodel folder / smodel_bounds.json) are searched, so a build route that
    # passes no --dump (build-g, darkness) bakes exactly as before
    cfg, rep = build_config(a.src, a.power, a.radius_scale, a.texel, a.ambient, a.emissive, list(a.dump), a.extra, False if a.no_prop_shadows else None, a.default_bounces)
    json.dump(cfg, open(a.out, 'w'), indent=1)
    s = rep['summary']
    print('%d lights, %d materials (%d emissive), %d occluder boxes, bounces %s -> %s' % (s['lights'], s['materials'], s['emissive'], s['occluders'], s['bounces'] if s['bounces'] is not None else 'baker default', a.out))
    for k in ('prop_shadows', 'emissive_props'):
        if k in rep:
            print('  %s: %s' % (k, json.dumps({kk: (len(vv) if isinstance(vv, list) else vv) for kk, vv in rep[k].items()})))
    if rep.get('emissive_materials_unknown'):
        print('  emissive materials not in the world: %s' % ', '.join(rep['emissive_materials_unknown']))


if __name__ == '__main__':
    main()
