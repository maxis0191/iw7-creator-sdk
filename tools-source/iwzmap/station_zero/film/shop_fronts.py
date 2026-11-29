r"""shop_fronts: the K1 4.2 pieces of the shopfronts and the hall's foreground, from stock models (worker AC2, 28 Nov 2026).

  housing   the roll-shutter housing of each opening: `roll_up_door_top_02` (262 long, scaled to the opening; Copy Stop's 618 take two)
  pull      the stock door handle `cnd_handle_door_u` on each face of a door leaf
  neon      the OPEN sign `neon_open_sign_on_02` in Needle Drop's window (emissive, no light: L2 owns the lights)
  benches   `cp_disco_bus_bench` (a slatted bench with cast ends) in place of the 192-long worn slab
  buy_board the pegboard display `bike_shop_board_display_02` behind the two wall-buy outlines (the engine draws the outline; it read as cyan on a blank board)
Every model is static. A is the arcade_shell module.
"""
import shop_dress as D
from studio import build as B

HOUSING = 'roll_up_door_top_02'
PULL = 'cnd_handle_door_u'
PULL_SCALE = 0.35          # R5: the model is 15.7 deep and 17 tall (a push bar of a double door); a 12 inch pull on a 138 high leaf is half of that


def housing(A, m):
    n = 0
    for nm, (x0, x1) in A.UNITS.items():
        a0, a1 = x0 + 16.0, x1 - 16.0
        pieces = 2 if (a1 - a0) > 400.0 else 1
        w = (a1 - a0) / pieces
        s = (w + 12.0) / 262.0          # R5: 6 longer at each end, the black end plates of the model sit inside the pier (and inside the next piece), not in the shop's view
        for k in range(pieces):
            cx = a0 + w * (k + 0.5)
            D.put(m, HOUSING, cx, A.Y1 + 14.0 + 23.0 * s, A.HOUSING[1] - 33.0 * s + 0.5, yaw=270.0, scale=round(s, 4), id='housing_%s_%d' % (nm, k))
            n += 1
    return n


def pull(m, tag, x, y):
    """a door handle on each face of the leaf standing along y at x (stiles 3 thick)"""
    s = PULL_SCALE
    B.prop(m, PULL, (round(x + 1.5 + 2.885 * s, 2), round(y + 2.1 * s, 2), 62.0), yaw=0.0, scale=s, layer='fronts', id='%s_pull_e' % tag)
    B.prop(m, PULL, (round(x - 1.5 - 2.885 * s, 2), round(y - 2.1 * s, 2), 62.0), yaw=180.0, scale=s, layer='fronts', id='%s_pull_w' % tag)


def neon(A, m):
    D.put(m, 'neon_open_sign_on_02', -2740.0, 4313.0, 88.0, yaw=270.0, scale=0.9, id='nd_open_neon', emissive={'color': [1.0, 0.32, 0.2], 'strength': 1.6})


def island_bench(A, m, x, y, id):
    for k, dx in enumerate((-38.0, 38.0)):
        D.put(m, 'cp_disco_bus_bench', x + dx, y, 0.0, yaw=90.0, id='%s_%d' % (id, k), clip='auto', layer='hall')


def wall_bench(A, m, x, id):
    for k, dx in enumerate((-38.0, 38.0)):
        D.put(m, 'cp_disco_bus_bench', x + dx, A.YS + 14.5, 0.0, yaw=270.0, id='%s_%d' % (id, k), clip='auto', layer='south')


def plaque(A, m, id, axis, plane, along, z0, w=84.0, h=52.0, away=1.0, chalk=None):
    """R5: the mounting of a wall buy, built, not a stock pegboard slab (every reviewer read the grey slats with the engine's cyan outline as a placeholder).
    A black felt panel in a brass frame: the engine's outline hangs on the felt, as on a gun shop's wall.
    axis 'y': the panel stands in the plane y = plane and shows its face to -y (away = -1: to +y); axis 'x': a wall at x = plane, the panel shows to +x (away = +1) or -x.
    `along` is the middle along the wall, z0 the bottom."""
    FELT, BRASS = A.MAT['rubber'], 'w/metal_painted_scratched_yellow'
    u0, u1 = along - w / 2.0, along + w / 2.0
    z1 = z0 + h
    f = 3.0                                                          # frame width
    d_back, d_rim = 1.2, 2.4                                         # back of the felt, front of the frame, measured from the plane toward the room
    sg = away
    def bx_(tag, a0, a1, d0, d1, c0, c1, mat):
        lo, hi = sorted((plane + sg * d0, plane + sg * d1))
        box = [a0, lo, c0, a1, hi, c1] if axis == 'y' else [lo, a0, c0, hi, a1, c1]
        A.rbox(m, '%s_%s' % (id, tag), box, mat)
    bx_('felt', u0 + f, u1 - f, 0.0, d_back, z0 + f, z1 - f, FELT)
    bx_('fr_t', u0, u1, 0.0, d_rim, z1 - f, z1, BRASS)
    bx_('fr_b', u0, u1, 0.0, d_rim, z0, z0 + f, BRASS)
    bx_('fr_l', u0, u0 + f, 0.0, d_rim, z0 + f, z1 - f, BRASS)
    bx_('fr_r', u1 - f, u1, 0.0, d_rim, z0 + f, z1 - f, BRASS)
    if chalk:
        # R6: the engine draws a thin cyan outline of the weapon over the board (stock script, a glow no map file can recolour; every reviewer read it as a placeholder).
        # A chalk silhouette of the weapon class is printed on the felt under it (art/chalk_outlines.py), so the outline reads as the highlight of a drawn mount, not a bare line.
        at = [along, plane - sg * 1.8, (z0 + z1) / 2.0] if axis == 'y' else [plane - sg * 1.8, along, (z0 + z1) / 2.0]
        nrm = (0.0, sg, 0.0) if axis == 'y' else (sg, 0.0, 0.0)
        A.picture(m, '%s_chalk' % id, 'wallbuy_chalk_%s.png' % chalk, at, nrm, (w - 2 * f - 2.0, (w - 2 * f - 2.0) / 2.0))


def buy_boards(A, m):
    plaque(A, m, 'hk_buy_board', 'y', 4301.0, -1490.0, 44.0, away=-1.0, chalk='rifle')
    x0, _ = A.UNITS['hole_nine']
    plaque(A, m, 'h9_buy_board', 'x', x0 + 16.0, 4437.0, 40.0, away=+1.0, chalk='smg')
