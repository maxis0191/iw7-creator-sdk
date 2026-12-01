r"""exch_common: helpers of the Exchange section (worker S-X, 2 Dec 2026): materials, the Neon copy (exch_copy.json) and the stock parts' bounds (parts_exch.json, parts_east.json) added to
the north_common table. The two modules (exch_stair, exch_hall) each own a north_common.Kit. Coordinates in inches, x east, y north, z up, yaw 0 = +x.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
import north_common as NC  # noqa: E402

for _f in sorted(glob.glob(os.path.join(HERE, 'parts_*.json'))):
    NC.PARTS.update({k: v for k, v in json.load(open(_f, encoding='utf-8')).items() if k not in NC.PARTS})

MAT = dict(W.MAT)
MAT.update({'stair': 'w/concrete_trim_stairs_01_light', 'dado': 'w/plaster_wall_04_green_light', 'cream': 'w/metal_panel_painted_01_white', 'tile_f': 'w/concrete_tiles_01',
            'paper': 'w/metal_panel_painted_01_white', 'greenbar': 'w/iw7_drywall_painted_green_01', 'glass': 'w/glass_clear_generic_01', 'relay': 'w/metal_painted_01_black',
            'bakelite': 'w/rubber_trim_black', 'wire': 'w/sdf_cable_wires_01'})

_COPY = None


def copy_get(key, default):
    """the Neon copy (exch_copy.json), else the canon placeholder"""
    global _COPY
    if _COPY is None:
        try:
            _COPY = json.load(open(os.path.join(HERE, 'exch_copy.json'), encoding='utf-8'))
        except (OSError, ValueError):
            _COPY = {}
    v = _COPY.get(key)
    return v if isinstance(v, str) and v else default
