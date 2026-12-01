r"""zone_visions: the ONE table of section visions (F5, 29 Nov 2026): zone -> vision. A section adds a row here; nothing else changes.

A section vision is a darkness variant (the lit keys of light_rules.LIT_VISION with the section's overrides) written under a spare stock vision name (the document's
settings.build.darkness.args --variants / --alias: custom vision names do not apply in game, darkness NOTES dk4 / dk6) and a marker row `zone_vision` in each zone that uses it.
modules/visions.gsc (opt-in module: the base lists it, fare_base.py adds it) reads the rows and sets the vision per player with a 1 s blend when his zone changes. The dark
vision (power off) is never touched: the module does nothing while level.vision_set_override is set.

Spare stock names in use: cp_frontend = the Terminus (terminus.py), cp_zmb_int_triton_main / _ride, cp_zmb_ghost_path = calibration variants of the recipe. Taken here: cp_zmb_alien.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import light_rules  # noqa: E402
from studio import build as B  # noqa: E402

# name: the variant, stock: the spare stock vision name it is written under, keys: overrides of LIT_VISION, zones: [(zone, a point inside it)]
SECTIONS = [
    {'name': 'fare', 'stock': 'cp_zmb_alien',
     'keys': {'fogMaxOpacity': '0.5', 'fogDensity': '1000', 'fogStartDist': '60', 'fogColorIntensity': '0.2', 'tonemapAutoExposureAdjust': '-1.35'},      # F4's i3
     'zones': [('ticket_hall', (-100.0, 3880.0, 1.0)), ('fare_annex', (700.0, 3900.0, 1.0)), ('stair_a', (-600.0, 3100.0, 1.0)), ('esc_east', (-300.0, 3100.0, 1.0))]},
    # R2 (30 Nov): Platform A: cp_disco's green-teal cast in the shadows (fog colour), less fog so the blacks come down (stock p5 0.07 against our 0.12), exposure a little lower
    {'name': 'plat', 'stock': 'cp_zmb_ghost_path',
     'keys': {'fogColor': '0.45 0.68 0.66', 'fogColorIntensity': '0.22', 'fogMaxOpacity': '0.4', 'tonemapAutoExposureAdjust': '-1.45'},
     'zones': [('platform_a', (-500.0, 1900.0, -300.0))]},
]


def _dark_args(m):
    return m.settings.setdefault('build', {}).setdefault('darkness', {}).setdefault('args', [])


def variant_keys(sec):
    kv = dict(light_rules.LIT_VISION)
    kv.update(sec['keys'])
    return ';'.join('%s=%s' % (k, v) for k, v in kv.items())


def _put(a, flag, sep, item, key):
    if flag not in a:
        a.extend([flag, item])
        return
    i = a.index(flag) + 1
    a[i] = sep.join([p for p in a[i].split(sep) if p and not key(p)] + [item])


def apply(m):
    """the variants and aliases in the document's settings and the zone markers in a layer `zone_visions`; returns the section names"""
    a = _dark_args(m)
    m.add_layer('zone_visions')
    m.use('zone_visions')
    done = []
    for sec in SECTIONS:
        _put(a, '--variants', '|', '%s:%s' % (sec['name'], variant_keys(sec)), lambda p, n=sec['name']: p.split(':', 1)[0] == n)
        _put(a, '--alias', ',', '%s=%s' % (sec['stock'], sec['name']), lambda p, s=sec['stock']: p.split('=', 1)[0] == s)
        for zone, at in sec['zones']:
            B.marker(m, 'zone_vision', at, name=sec['stock'], id='zone_vision_%s_%s' % (sec['name'], zone))
        done.append(sec['name'])
    return done


def look_copy(m, name):
    """a copy of the document for one section's own frames: the camera of `live shot` is no rider (the visions module switches the grade per player), so the lit
    vision itself takes the section's keys, as the Fare Hall's frames were shot (F1 `on_fare`) and the Terminus's (terminus.look_copy). Comparing a section's frames
    with another's needs both under their own grade"""
    sec = [x for x in SECTIONS if x['name'] == name]
    if not sec:
        raise SystemExit('zone_visions.look_copy: no section %r (have %s)' % (name, ', '.join(x['name'] for x in SECTIONS)))
    a = _dark_args(m)
    a[a.index('--lit') + 1] = variant_keys(sec[0])
    m.name = m.name + '_' + name
