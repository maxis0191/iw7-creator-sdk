"""post_cams: one look camera in front of each Capsule Post hatch and one at the Bellows lever (P3, 2 Dec 2026), for the frames of docs/station-zero/redesign/P3-POST.md.
Called by station_doc.build last; positions come from sz_post_tubes.HATCHES / LEVER (110 in front of the plate, eye 62 over the floor, looking back at it)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import sz_post_tubes as T  # noqa: E402


def build(m):
    m.add_layer('post_cams')
    names = []
    rows = [(h[0], h[1], h[2], h[3], 110.0) for h in T.HATCHES] + [('lever', T.LEVER[1], T.LEVER[2], T.LEVER[3], 150.0)]
    for hid, zone, o, yaw, out in rows:
        y = math.radians(yaw)
        f, left = (math.cos(y), math.sin(y)), (-math.sin(y), math.cos(y))
        lat = 16.0 if hid != 'lever' else 0.0                       # the plate is -36..+68 to the left of the origin: aim at its middle
        eye = (round(o[0] + f[0] * out + left[0] * lat, 1), round(o[1] + f[1] * out + left[1] * lat, 1), o[2] + 62.0)
        name = 'post_' + hid.lower()
        B.camera(m, name, eye, (yaw + 180.0) % 360.0, pitch=2.0, layer='post_cams', id=name)
        names.append(name)
    return names
