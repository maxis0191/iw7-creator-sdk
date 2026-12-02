r"""zone_light: the whole-map lighting pass of worker Q1 (2 Dec 2026): what a zone's lighting needs that no section module owns.

    called by station_doc.build last:  zone_light.apply(m)

1. ROOMS: the ambient room colour (`probe` [r, g, b, up]) of the zones that carry none. A zone without one takes Studio's default (0.9, 0.9, 0.95, 0.6): a near white,
   slightly cold ambient that the light grid hands to every prop of the zone, so the relay racks, the desks and the stairs read as flat cold plastic in a warm room.
   The rows set here are post-passes on the zone objects (`m.update`): no geometry, no spawner, no section module is touched. The rooms of the BASE (ticket_hall,
   stair_a, platform_a) are lighting.txt rows, set by edits/light.json (`set_lighting_room`).
2. HATCH_LAMPS: a fixture lamp above each Capsule Post hatch that sat in the dark (P3 frames of 2 Dec: PLAZA, BARN and PARLOUR at about 0.02 luminance): the stock fixture
   (python -m studio.fixtures) on the wall over the plate, the plate's top 107 over the floor, so the lamp is seen and the plate takes its light.
Zone vision (the grade) is the other half of the pass: zone_visions.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import sz_post_tubes as T  # noqa: E402

# zone -> (r, g, b, up). Neutral to warm in the families of 02-WORLD.md section 8; no zone gets a blue or a magenta ambient (the purple of the Exchange frames).
# Measured 2 Dec 2026 (Q1, one zone, three rooms: Studio's default 0.9 0.9 0.95, a warm 0.72 0.62 0.45, a grey 0.62): the Exchange's purple is NOT the ambient room (the purple share of the
# aisle frames is the same to three digits under all three, light_s 309 s of re-lighting each: the room colour only reaches the props). The rooms below are the zones' roles
# (02-WORLD.md section 8), set on purpose instead of by the default; every one near the brightness of the default so no prop goes darker than it is.
ROOMS = {
    'arcade': (0.90, 0.90, 0.95, 0.6),           # as the tuned Arcade has it (round 8 anchor): the default, now written down
    'fare_annex': (0.80, 0.78, 0.66, 0.6),       # a booth annex of the Fare Hall: the warm half of esc_east, not the hall's cool 1.0 1.04 1.12
    'police_post': (0.74, 0.78, 0.82, 0.6),      # cold tubes
    'signal_cabin': (0.66, 0.76, 0.66, 0.55),    # the green-shaded desk lamp
    'converter_hall': (0.70, 0.58, 0.88, 0.6),   # the rectifiers' violet key is the bible's (02-WORLD.md section 8): the one zone where violet is wanted
    'exchange': (0.76, 0.78, 0.74, 0.6),         # cold tubes, low: a neutral
    'staff_stair': (0.74, 0.72, 0.66, 0.6),
    'breach': (0.80, 0.70, 0.54, 0.6),           # work lamps
    'parlour': (0.86, 0.72, 0.50, 0.6),          # gas chandeliers, gold
    'vault': (0.70, 0.62, 0.48, 0.55),           # the Lodestar yellow beacons
    'terminus': (0.88, 0.89, 0.84, 0.6),         # flat office fluorescent
}

# hatch -> (fixture kind, lateral offset along the plate (left of the facing direction), height over the hatch origin, kelvin or None, intensity factor, radius factor)
HATCH_LAMPS = {
    # the Exchange's own lamp (exch_hall, ex_led_hatch: wall_led, 70 to the side, 110 up, 2800 K, emergency group) is the pattern; PLAZA, BARN and PARLOUR sat at about 0.02 luminance (P3 frames)
    'PLAZA': ('wall_led', 72.0, 110.0, 2800, 1.0, 1.0),
    'BARN': ('wall_led', 72.0, 110.0, 2800, 1.0, 1.0),
    'PARLOUR': ('wall_led', 72.0, 110.0, 2800, 1.0, 1.0),
}

# The Exchange's purple: NOT fixed (Q1, 2 Dec 2026). Measured on the same four cameras in one session each (purple pixel share of ex_aisle_a / ex_cross / ex_perk / ex_super):
#   as built 0.43 / 0.64 / 0.20 / 0.21; ambient room default / warm / grey: identical to three digits; the Converter Hall's three violet lights (east_hall `conv_arc_*`) deleted: 0 / 0 / 0 / 0;
#   those lights engine-only (bake False, runtime True), in a fresh whole-map bake: still 0.43 / 0.52 / 0.19; with shadows=True: 0.43 / 0.52 / 0.19; trim steel swapped to
#   w/metal_painted_grey_03 (`ex_trim_metal_painted_04`): 0.36 / 0.53 / 0.19. Open: which part of the arc lights reaches the rack steel (light_1/2 radius 520 sit 560+ units from the Exchange).
REPORT = {}


def rooms(m):
    done = {}
    for zone, probe in ROOMS.items():
        zid = 'terminus_zone' if zone == 'terminus' else 'zone_' + zone
        if zid not in m:
            continue
        m.update(zid, probe=[float(v) for v in probe])
        done[zone] = list(probe)
    REPORT['rooms'] = done


def hatch_lamps(m):
    out = {}
    if not HATCH_LAMPS:
        REPORT['hatch_lamps'] = out
        return
    m.add_layer('zone_light')
    for hid, zone, o, yaw in [(h[0], h[1], h[2], h[3]) for h in T.HATCHES]:
        spec = HATCH_LAMPS.get(hid)
        if not spec:
            continue
        kind, lat, up, kelvin, k_int, k_rad = spec
        y = math.radians(yaw)
        left = (-math.sin(y), math.cos(y))
        at = (round(o[0] + left[0] * lat, 1), round(o[1] + left[1] * lat, 1), o[2] + up)
        kw = {}
        if kelvin:
            kw['kelvin'] = kelvin
        ids = B.fixture(m, kind, at, yaw, intensity=k_int, radius=k_rad, group='emergency', bake='baked', zone=zone, layer='zone_light', id='hatchlamp_' + hid.lower(), **kw)
        out[hid] = {'kind': kind, 'at': at, 'facing': yaw, 'ids': list(ids)}
    REPORT['hatch_lamps'] = out


def apply(m):
    rooms(m)
    hatch_lamps(m)
    return REPORT
