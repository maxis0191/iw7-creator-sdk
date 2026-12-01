r"""east_parts: the stock models of the Signal Cabin and the Converter Hall with their measured bounds (worker S-E, 2 Dec 2026): reads `store facts model <name>` for every name of NAMES that no
parts file has, writes parts_east.json (same shape as parts_north.json).

    python east_parts.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import north_parts as NP  # noqa: E402

OUT = os.path.join(HERE, 'parts_east.json')
NAMES = """
com_electrical_transformer electric_insulator_01 cable_spool_pmars_01 equipment_portable_stove_01 electrical_control_box_03 equipment_old_computer emergency_shutoff_sm_panel_01
wall_mounted_pipes_01 fac_sort_machine_fuse_box_set_01 clk_emergency_light com_filecabinetblackclosed furniture_filing_cabinet lab_desk_02 cp_disco_restaurant_chair_lod0
com_barrel_tan_rust com_barrel_black_dirt_havok equipment_oxygen_tank_01 misc_wall_mounted_fan_01 ladder01_large_closed mp_dart_workbench_01 zom_machinery_generator_portable_01
ammo_crate_01_dust ch_crate64x64 cargo_cage_64x96x48 com_pallet_2 fac_trash_bin lag_portable_radio hjk_clipboard_wpaper com_debris_paper_iw6_01 com_debris_paper_iw6_02
office_paper_piece01_iw6 afr_paper_memo_static cup_paper_open_iw6 p7_box_cardboard_a_closed p7_box_cardboard_c_closed me_lightfluohang_on me_lightfluohang_damaged
cp_disco_worn_subway_bench street_bench_long_iw6 sign_clock_04 cp_disco_decor_clock_02 decor_wall_clock_02 light_interior_fixture_caged_02_on light_interior_hanging_ceiling_lamp_01_on
com_trashbag2_black p7_shelf_industrial_gray_48 tool_cabinet_02_sw_dyn furniture_rack_forms_iw6 lockers_tall01_2x1_iw6 com_wheelbarrow equipment_moving_dolly_01 dontentersign
""".split()


def main():
    have = json.load(open(OUT, encoding='utf-8')) if os.path.isfile(OUT) else {}
    known = set()
    for f in ('parts_final.json', 'parts_fare.json', 'parts_north.json'):
        p = os.path.join(HERE, f)
        if os.path.isfile(p):
            known |= set(json.load(open(p, encoding='utf-8')))
    missing = []
    for n in NAMES:
        if n in have or n in known:
            continue
        f = NP.facts(n)
        if f is None:
            missing.append(n)
        else:
            have[n] = f
    json.dump(have, open(OUT, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    print(json.dumps({'models': len(have), 'missing': missing}))


if __name__ == '__main__':
    main()
