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

# W5 (3 Dec): locked exposure (X1). The lit vision is tonemapAuto 0 / tonemapExposureAdjust -2.0 (light_rules), so a section sets tonemapExposureAdjust, not the
# inert auto adjust. Each section keeps its old offset against the old auto base -1.5: fixed = -2.0 + (old - (-1.5)) = old - 0.5.
# fare -1.35 -> -1.85, plat -1.45 -> -1.95, works -1.35 -> -1.85, barn -1.25 -> -1.75, neon -1.35 -> -1.85, fire -1.45 -> -1.95 (gas, off: -1.3 -> -1.8).
# name: the variant, stock: the spare stock vision name it is written under, keys: overrides of LIT_VISION, zones: [(zone, a point inside it)]
SECTIONS = [
    {'name': 'fare', 'stock': 'cp_zmb_alien',
     'keys': {'fogMaxOpacity': '0.5', 'fogDensity': '1000', 'fogStartDist': '60', 'fogColorIntensity': '0.2', 'tonemapExposureAdjust': '-1.85'},      # F4's i3
     'zones': [('ticket_hall', (-100.0, 3880.0, 1.0)), ('fare_annex', (700.0, 3900.0, 1.0)), ('stair_a', (-600.0, 3100.0, 1.0)), ('esc_east', (-300.0, 3100.0, 1.0))]},
    # R2 (30 Nov): Platform A: cp_disco's green-teal cast in the shadows (fog colour), less fog so the blacks come down (stock p5 0.07 against our 0.12), exposure a little lower
    {'name': 'plat', 'stock': 'cp_zmb_ghost_path',
     'keys': {'fogColor': '0.45 0.68 0.66', 'fogColorIntensity': '0.22', 'fogMaxOpacity': '0.4', 'tonemapExposureAdjust': '-1.95'},
     'zones': [('platform_a', (-500.0, 1900.0, -300.0))]},
    # Q1 (2 Dec): the rest of the map. Four more spare stock names (cp_zmb_int_triton_main / _ride were the fxa / fxb calibration aliases, not used by the map; cp_zmb_bw and
    # cp_zmb_afterlife are not named by any stock script of the dump). Same exposure family as `fare` and `plat` (-1.3 to -1.45, fog 0.4 to 0.5): only the hue of the
    # fog (the shadow colour), its reach and the CLUT differ per family. The family of a zone is its role in 02-WORLD.md section 8.
    {'name': 'works', 'stock': 'cp_zmb_int_triton_main',                  # cold works light: tubes on a relay floor, a police post, a signal cabin, a converter hall, a pump chamber
     'keys': {'fogColor': '0.52 0.62 0.62', 'fogColorIntensity': '0.22', 'fogMaxOpacity': '0.45', 'fogDensity': '1000', 'fogStartDist': '60', 'tonemapExposureAdjust': '-1.85'},
     'zones': [('exchange', (3600.0, 3600.0, -300.0)), ('staff_stair', (2600.0, 3850.0, -100.0)), ('police_post', (1600.0, 4100.0, 50.0)), ('signal_cabin', (2700.0, 2050.0, -300.0)),
               ('converter_hall', (3600.0, 2700.0, -300.0)), ('sump', (4100.0, 200.0, -400.0)),
               ('breach', (-1700.0, 3200.0, -100.0))]},      # G2 (3 Dec): the Breach (cold work light) leaves the default lit vision
    {'name': 'barn', 'stock': 'cp_zmb_int_triton_ride',                   # sodium bays over an oily floor
     'keys': {'fogColor': '0.80 0.62 0.38', 'fogColorIntensity': '0.22', 'fogMaxOpacity': '0.45', 'fogDensity': '1000', 'fogStartDist': '60', 'tonemapExposureAdjust': '-1.75'},
     'zones': [('car_barn', (4400.0, 1500.0, -300.0)), ('vault', (-4400.0, 3000.0, -350.0)),
               ('parlour', (-3000.0, 3000.0, -350.0)), ('shelter7', (-3400.0, 4200.0, -50.0))]},       # LP-shelter7 (3 Dec): a 1961 bunker, warm strips and the warden's lamp: the barn family (not fire, whose fog is orange; not works, whose cold fog made the fill blue)     # G2 (3 Dec): the Parlour (gilt gas, warm) leaves the default lit vision       # P1 (3 Dec): the Vault joins the warm thin-fog grade (it had the default lit vision: fog 0.65 / density 30 + exposure -1.5 = a sepia veil)
    # G2 (3 Dec): the Arcade (sodium + neon) had the default lit vision (fog 0.65 / density 30). It takes its own thin-fog grade on the last unused stock name: `cp_zmb_int_basement`
    # (named by no script of the dump; only cp_zmb.csv and the cp_zmb ents mention it). `last_stand_cp_zmb` and `cp_zmb` are the game's own and stay untouched, so no further spare name exists:
    # the Breach and the Parlour share the nearest family (works / barn, fog 0.45) instead of a name of their own.
    {'name': 'neon', 'stock': 'cp_zmb_int_basement',
     'keys': {'fogColor': '0.72 0.56 0.50', 'fogColorIntensity': '0.22', 'fogMaxOpacity': '0.35', 'fogDensity': '1000', 'fogStartDist': '60', 'tonemapExposureAdjust': '-1.85'},
     'zones': [('arcade', (-2300.0, 4100.0, 50.0))]},
    # 'gas' (Parlour, Vault, Breach) is OFF: it aliased cp_zmb_bw, which stock weapon passives use (T1-TERMINUS.md), and the live session died twice right after it was set (Q1, 2 Dec).
    # Those zones keep the station's grade until a free stock vision name is proven.
    # {'name': 'gas', 'stock': 'cp_zmb_bw',                                 # Victorian gas: the Parlour, the Vault, the Breach
    #  'keys': {'fogColor': '0.78 0.58 0.32', 'fogColorIntensity': '0.22', 'fogMaxOpacity': '0.5', 'fogDensity': '1000', 'fogStartDist': '60', 'tonemapExposureAdjust': '-1.8'},
    #  'zones': [('parlour', (-3000.0, 3000.0, -350.0)), ('vault', (-4400.0, 3000.0, -350.0)), ('breach', (-1700.0, 3200.0, -100.0))]},
    {'name': 'fire', 'stock': 'cp_zmb_afterlife',                        # the Boneyard's barrel fire, Shelter 7's bulbs, the Cordon's sodium floods
     'keys': {'fogColor': '0.75 0.50 0.30', 'fogColorIntensity': '0.2', 'fogMaxOpacity': '0.5', 'fogDensity': '1000', 'fogStartDist': '60', 'tonemapExposureAdjust': '-1.95'},
     'zones': [('boneyard', (-3100.0, 1900.0, -300.0)), ('cordon', (400.0, 5200.0, 50.0))]},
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
    own = m.settings.setdefault('light_rules', {}).setdefault('own_grade', [])
    if 'terminus' not in own:
        own.append('terminus')                  # its vision is set by modules/terminus.gsc (the `term` variant), not by a zone_vision marker: `studio check` DEFAULT_GRADE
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
