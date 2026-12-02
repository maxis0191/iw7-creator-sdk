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
ROOMS = {}

# hatch -> (fixture kind, lateral offset along the plate (left of the facing direction), height over the hatch origin, kelvin or None, intensity factor, radius factor)
HATCH_LAMPS = {
    # the Exchange's own lamp (exch_hall, ex_led_hatch: wall_led, 70 to the side, 110 up, 2800 K, emergency group) is the pattern; PLAZA, BARN and PARLOUR sat at about 0.02 luminance (P3 frames)
    'PLAZA': ('wall_led', 72.0, 110.0, 2800, 1.0, 1.0),
    'BARN': ('wall_led', 72.0, 110.0, 2800, 1.0, 1.0),
    'PARLOUR': ('wall_led', 72.0, 110.0, 2800, 1.0, 1.0),
}

REPORT = {}


def rooms(m):
    done = {}
    for zone, probe in ROOMS.items():
        zid = 'zone_' + zone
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
