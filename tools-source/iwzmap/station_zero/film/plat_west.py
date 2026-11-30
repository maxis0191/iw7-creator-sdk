r"""plat_west: Platform A West (bible zone 4, x -2400..0, y 1200..2400, deck z -320, track pit z -384) and the train (worker P0, 30 Nov 2026).

    called by station_doc.build after esc_hall.build:  plat_west.build(m)

P0: the layer and the ten look cameras only (no geometry, no lights). Camera convention: yaw 0 = +x, 90 = +y, 180 = -x, 270 = -y; pitch positive looks DOWN;
eye z = floor + 62 (deck -320 -> -258, track pit -384 -> -322).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402

REPORT = {}
CAMS = [('plat_arch', (-500.0, 2470.0, -258.0), 270.0, 6.0),          # from the Escalator Hall foot, through the widened arch, onto the platform
        ('plat_west_long', (-120.0, 2200.0, -258.0), 180.0, 3.0),     # the deck to the west end
        ('plat_east_long', (-2280.0, 1980.0, -258.0), 0.0, 3.0),      # the deck to the east, the train beyond
        ('plat_cab', (-160.0, 1700.0, -258.0), 15.0, 4.0),            # car 1's cab end
        ('plat_edge', (-600.0, 1640.0, -258.0), 190.0, 8.0),          # the edge line with the pit on the left
        ('plat_pit', (-1900.0, 1440.0, -322.0), 0.0, -2.0),           # standing in the track pit looking east to car 1
        ('plat_wall_n', (-1400.0, 1800.0, -258.0), 80.0, 0.0),        # the north wall (wall buy at (-1250, 2384))
        ('plat_perk', (-1900.0, 2120.0, -258.0), 90.0, 2.0),          # the perk machine at (-1900, 2382)
        ('plat_tunnel_w', (-1700.0, 1700.0, -258.0), 190.0, 4.0),     # the west end and the tunnel mouth
        ('plat_across', (-1000.0, 2300.0, -258.0), 270.0, 4.0)]       # across the pit to the far wall (y 1200)


def cameras(m):
    m.use('plat_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in CAMS]


def build(m, A=None):
    m.add_layer('plat_cams')
    cameras(m)
    return {'layers': ['plat_cams'], 'report': REPORT}
