"""Stock IW7 model materials for the Capsule Post models (CP2b). All of them are defined by the template zone cp_zmb
(<template dump>/materials/<name>.json), so the zone already carries their images and techsets.

CANDIDATES: per role, the names compared in the swatch room (swatch_doc.py). FINAL: the pick per role, by the frame."""
import os


CANDIDATES = {
    'brass': ['mopw/zombies_spaceland_metal_gold', 'mopw/metal_chrome_trim_03_gold', 'mopw/plaster_wall_trim_gold', 'mopw/metal_bare_brass_ribbed_01'],
    'copper': ['mo/metal_bare_copper_ribbed_01', 'mopw/metal_bare_copper_ribbed_01', 'mopw/metal_bare_steel_trim_01', 'mo/cp_rave_projector_metal'],
    'iron': ['mopw/metal_bare_steel_trim_01', 'mopw/metal_tech_details_01_steel', 'mo/metal_painted_10', 'mo/metal_painted_01_black'],
    'yellow': ['mopw/fac_crane_metal_yellow', 'mopw/metal_wall_01_yellow', 'mo/fac_crane_metal_yellow', 'mo/metal_painted_indistrial_beam_yellow'],
    'leather': ['mo/zmb_theater_chair_cloth', 'mo/zmb_theater_chair', 'mo/park_turn_style_red', 'mopw/t7_cloth_leather_black'],
    'glass': ['mo/glass_clear_generic_01', 'mo/glass_clear_rough_model_no_imp', 'mo/light_interior_ceiling_spotlight_01_glass', 'mo/mtl_popcorn_machine_iw6_glass'],
}

RT = os.path.join(os.path.expanduser('~'), 'Documents', 'IW7-Runtime')
# where a stock material's definition lives, in search order: the template zone, then the zones a kit import can bring
MATERIAL_ROOTS = {
    'cp_zmb': os.path.join(RT, 'iwz-map-ref-a', 'dump', 'techsets_cp_zmb', 'materials'),
    'cp_disco': os.path.join(RT, 'iwz-stage2', 'kitimport', 'ztwork', 'dump', 'techsets_cp_disco', 'materials'),
    'cp_final': os.path.join(RT, 'iwz-stage2', 'kitimport', 'ztwork', 'dump', 'techsets_cp_final', 'materials'),
}
ZONE_DUMPS = {z: [os.path.join(RT, 'iwz-stage2', 'kitimport', 'ztwork', 'dump', z), os.path.join(RT, 'iwz-stage2', 'kitimport', 'ztwork', 'dump', 'techsets_' + z)]
              for z in ('cp_disco', 'cp_final')}


def zone_of(stock):
    for z, root in MATERIAL_ROOTS.items():
        if os.path.exists(os.path.join(root, stock + '.json')):
            return z
    return None


# authored stand-in material -> stock material (filled after the A/B frame); glass is always swapped
FINAL = {
    # picked by the swatch frames (models2/sw_*.png): stock brass and copper read black in a room without reflection probes, so those two stay own and clean;
    # no stock red leather tiles (the red ones are chair atlases), so the pad is a plain red
    'iwz_post_iron': 'mo/metal_painted_01_black', 'iwz_post_inside': 'mo/metal_painted_01_black', 'iwz_post_lever_metal': 'mo/metal_painted_10',
    'iwz_post_yellow': 'mo/metal_painted_indistrial_beam_yellow',
    'iwz_post_pipe': 'mo/pipe_metal_painted_gray',      # CP4: the tubes' iron read black against the dark ceilings; A/B in the hall (AB_PIPE)
    'iwz_post_zz_glass': 'mo/glass_clear_rough_model_no_imp',
}

# CP4 hall A/B of the tube iron (iwz_post_sw_iron0..2 on iwz_post_tube_ab0..2)
AB_PIPE = {'iwz_post_sw_iron0': 'mo/pipe_metal_painted_gray', 'iwz_post_sw_iron1': 'mo/metal_painted_dark_blue', 'iwz_post_sw_iron2': 'mo/pipe_metal_painted_red'}
