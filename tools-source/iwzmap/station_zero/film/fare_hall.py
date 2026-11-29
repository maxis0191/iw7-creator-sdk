r"""fare_hall: the Fare Hall (bible zone 2) as architecture, joinery, dressing and light (worker F1, 29 Nov 2026; docs F1-FARE-HALL.md). SPIKE."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402

X0, X1, Y0, Y1, H = -1200.0, 1000.0, 3200.0, 4600.0, 320.0
WT = 16.0
XW, XE, YS, YN = X0, X1 - WT, Y0, Y1 - WT


def build(m, A=None):
    for ly in ('fare_shell', 'fare_gameplay'):
        m.add_layer(ly)
    m.use('fare_shell')
    # what of the old room goes: its inside (floor, ceiling, props, trim), the east wall, the north wall with the street stub and its stair
    B.replace(m, box=[-1199.0, 3201.0, -20.0, 399.0, 4399.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_inside')
    B.replace(m, box=[397.0, 3190.0, -20.0, 420.0, 4410.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_east_wall')
    B.replace(m, box=[-1201.0, 4397.0, -20.0, 401.0, 4420.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_north_wall')
    B.replace(m, box=[-370.0, 4398.0, -20.0, 170.0, 4606.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_street')
    m.use('fare_shell')
    mat = 'w/stone_marble_tile_checker_01'
    B.floor(m, [X0, Y0, X1, Y1], 0.0, mat, mode='both', id='fare_floor')
    B.ceiling(m, [X0, Y0, X1, Y1], H, 'w/plaster_wall_04_grey_dark_02', id='fare_slab')
    B.wall(m, [XE, YS, 0.0, X1, Y1, H], 'w/dt_tile_ceramic_white', axis='y', id='fare_wall_east')
    B.wall(m, [400.0, Y0 - WT, 0.0, X1, Y0, H], 'w/dt_tile_ceramic_white', axis='x', id='fare_wall_south_annex')
    B.wall(m, [X0, YN, 0.0, X1, Y1, H], 'w/dt_tile_ceramic_white', axis='x', id='fare_wall_north')
    m.use("fare_gameplay")
    B.zone(m, 'fare_annex', [400.0, Y0, -16.0, X1, Y1, H + 14.0])
    B.link(m, 'ticket_hall', 'fare_annex')
    B.spawner(m, (700.0, 3700.0, 0.0), 180.0, id='fare_spawn_east_1')
    return {'layers': ['fare_shell', 'fare_gameplay']}
