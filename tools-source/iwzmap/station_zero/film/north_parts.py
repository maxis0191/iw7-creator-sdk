r"""north_parts: the stock models of the Transit Police Post and the Cordon, with their measured bounds (worker S-N, 1 Dec 2026).

    python north_parts.py            # reads `store facts model <name>` for every name of NAMES that parts_north.json lacks, writes parts_north.json

`parts_north.json` is {model: {mins, maxs, size}} (the model's own axes, inches), the same shape as parts_fare.json; north_common.place() centres a footprint with it.
Names are cp_disco first (the donor kit), then cp_town (the CDC tents, the only decon tents), cp_zmb and cp_rave where cp_disco has no such model.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'parts_north.json')

NAMES = """
veh_civ_lnd_70s_taxi veh_civ_lnd_70s_taxi_destroyed veh_civ_lnd_70s_police_sedan cp_disco_van cp_disco_vehicle_delivery_truck veh_civ_lnd_70s_bus
cp_disco_street_barricade cp_disco_street_barricade_light barrier_pedestrian_01 cp_disco_subway_construction_barrier_01 traffic_cone_sml_01 com_trafficcone01
p7_planter_concrete_box_128x32 p7_planter_concrete_box_64x32 p7_planter_concrete_box_32x32 dns_sandbag01_singlebent_iw6 dns_sandbag01_singleflat_iw6
cp_disco_chainlink_fence p7_spl_entrance_fence_chainlink_gate_01_left ls_fence_pole_01 decor_park_fence_01 cp_disco_park_fence_01 cp_disco_park_fence_02
cp_town_cdc_tent_01_01 cp_town_cdc_tent_03_02 cp_town_cdc_tent_03_03 cp_town_cdc_tarp_02 cp_town_cdc_warning_panel cp_town_cdc_bed_restraint
ctl_light_spotlight_generator_on zom_machinery_generator_portable_01 me_streetlightdual cp_town_streetlight cp_disco_street_mailbox_01 cp_disco_fire_hydrant_01
cp_disco_street_news_vending_01 street_telephone_booth_old_iw6 cp_disco_street_telephone_booth cp_disco_bus_bench barrier_handrail_rounded_aluminum_24
street_trashcan_metal_old_iw6_havok fac_trash_bin com_trashbin_sml dumpster_ng_closed me_construction_dumpster_close com_trashbag2_black com_trashbag2_green
p7_candle_01 p7_candle_02 p7_candle_sml p7_candle_tall decor_church_candle_stand_01 iw7_foliage_flower_bouquet_jar_01 p7_foliage_flower_bouquet_jar_dead
foliage_flower_potted_01 dub_flower_vase_set_02 toy_teddy_bear_sitting_01 newspaper_stack_fn_01 newspaper_single_fn_01
sign_clock_04 cp_disco_decor_clock_02 decor_wall_clock_02 com_barrel_white_rust com_barrel_tan_rust com_barrel_black_dirt_havok com_barrel_fire
ammo_crate_01_dust crate_wood_closed_iw6 p7_crate_wood_01_short com_pallet_2 com_pallet_stack com_wooden_pallet cable_spool_pmars_01 cargo_cage_64x96x48
p7_debris_plywood_4x8_cracked_white debris_concrete_rubble_sm_11 com_asphalt_rubble_debris_01 cp_disco_trash_pile_02 flat_tarp_01 rolled_tarp
decor_titan_flapping_tarp_02 plastic_tarp_cover_torn_blue_03 dontentersign barricade_construction_sign_old_iw6 det_traffic_cone_01
lockers_tall01_2x1_iw6 lockers_tall01_1x1_open_iw6 cp_disco_subway_lockers_02 cp_disco_subway_locker_door_02 dns_locker_set_01
furniture_filing_cabinet com_filecabinetblackclosed com_filecabinetblackopen tool_cabinet_02_sw_dyn lab_desk_02 fixture_greece_wood_shelf_01
com_restaurantstainlessteelshelf_01 com_restaurantstainlessteelshelf_02 p7_shelf_industrial_gray_48 p7_shelf_metal_single_small_01 furniture_rack_forms_iw6
cp_disco_restaurant_chair_lod0 street_bench_long_iw6 cp_disco_worn_subway_bench lag_portable_radio hjk_clipboard_wpaper zombies_clipboard_wpaper
cp_disco_microphone cp_rave_bunk_bed_01 ch_crate64x64 container_cardboard_chinese_bunch_a p7_box_cardboard_a_closed p7_box_cardboard_b_closed p7_box_cardboard_c_closed
p7_box_cardboard_d_closed p7_box_cardboard_a_open01 com_copypaper_box light_interior_ceiling_spotlight_01_on light_interior_hanging_ceiling_lamp_01_on
cp_disco_fluorescent_light_on me_lightfluohang_on me_lightfluohang_damaged me_lightfluohang light_interior_fixture_caged_02_on
cup_paper_open_iw6 com_debris_paper_iw6_01 com_debris_paper_iw6_02 office_paper_piece01_iw6 afr_paper_memo_static food_trash_cigarettes
food_trash_can_soda_01 misc_luxury_bag_01 misc_luxury_bag_02 misc_duffelbag_02 p7_debris_clothing_pants_01 p7_debris_clothing_tshirts_01
cp_disco_birthday_flyer misc_magazine_rack_01 cp_disco_storefront_security_gate window_blinds_police_02a
cp_disco_street_lamp_cobra_head_light_01_on equipment_moving_dolly_01 com_wheelbarrow p7_pottery_terracotta_d_bright_red
""".split()


def facts(name):
    env = dict(os.environ, STUDIO_ROOT=os.environ.get('STUDIO_ROOT', r'C:\studio'))
    r = subprocess.run([sys.executable, '-m', 'store', 'facts', 'model', name, '--json'], cwd=env['STUDIO_ROOT'], env=env, capture_output=True, text=True, timeout=120)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        return None
    b = d.get('bounds')
    if not d.get('ok') or not b:
        return None
    return {'mins': [round(v, 2) for v in b['mins']], 'maxs': [round(v, 2) for v in b['maxs']], 'size': [round(v, 2) for v in d['size']], 'zone': d.get('zone')}


def main(extra=()):
    have = json.load(open(OUT, encoding='utf-8')) if os.path.isfile(OUT) else {}
    missing = []
    for n in list(NAMES) + list(extra):
        if n in have:
            continue
        f = facts(n)
        if f is None:
            missing.append(n)
        else:
            have[n] = f
    json.dump(have, open(OUT, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    print(json.dumps({'models': len(have), 'missing': missing}))


if __name__ == '__main__':
    main(sys.argv[1:])
