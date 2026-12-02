r"""barn_parts_fetch: the bounds of the stock models the Car Barn and the Sump place, from `store facts model` (one call a model, cached in barn_parts.json beside this file).

    python barn_parts_fetch.py            # fetch what barn_parts.json does not hold yet
Run with STUDIO_ROOT=C:\studio. `bounds` are the model's own box (origin as the model has it); barn_hall.place uses mins/maxs to stand a model on a surface.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'barn_parts.json')
WANT = """ind_railing_01_128 ind_railing_01_64 grate_catwalk_metal_02 floor_grate_catwalk_metal p7_ladder_metal_secured_128 sdf_interior_ladder_01_96 sdf_interior_ladder_01_144
ladder_metal_leaning machinery_oxygen_generator_pipe_valve_01 machinery_oxygen_generator_pipe_valve_02_bare pipe_set_pmars_valve ind_pipe_metal_hp_12_valve_01 greece_pipes_02
sov_electrical_pipes_01 com_gas_pipes02 machinery_oxygen_generator_pipe_64_bare machinery_oxygen_generator_pipe_elbow_01_bare machinery_reciever_tank_pipe_topper_01
processing_facility_tank_02 tank_nitrogen_01_white propane_tank_rusty_iw6 misc_industrial_scaffolding_01 zmb_scaffolding_frame_01 zmb_scaffolding_frame_02 zmb_scaffolding_frame_03
zmb_scaffolding_frame_04 p7_scaffold_metal_01_128x128a_blue p7_scaffold_metal_01_64x128a_blue p7_scaffold_metal_01_crossbeam_128x128a equipment_industrial_c12_support_chain
chains_horizontal_01_yellow fxanim_gp_chain_med_hook_mod p7_chain_metal_str_64_hook cp_town_gas_pump machinery_generator_portable_01 com_electrical_transformer
utility_transformer_small01 electrical_control_panel_01 fac_sort_machine_fuse_box_set_01 mp_dart_workbench_01 p7_cai_work_table_metal_01_white p7_cai_work_table_metal_03_red lab_desk_02
p7_machine_welding_small equipment_industrial_power_drill_01_zerog equipment_oil_barrel_military_01_blue_dustable ind_light_led_worklight_on
light_interior_ceiling_industrial_lamp_01_mounted_on light_interior_hanging_ceiling_lamp_01_on p7_shelf_industrial_gray_48 com_restaurantstainlessteelshelf_01 tool_cabinet_02_iw6
veh_parts_large_toolbox equipment_industrial_toolbox_01 machinery_wall_mounted_gauge_01 zmb_mining_cart hanging_wires_01_multicolored cable_carriage_01 sdf_cable_wire_bundle_128_red_01
cable_tray_wires_straight cable_tray_wires_90_2 equipment_industrial_cable_guard_01 metal_grating_panels_damage_02 ship_interior_floor_grating_01_64_half duct_metal_rectangle_straight_128
panel_metal_02_32x176_vent com_barrel_fire com_barrel_black_dirt_havok wine_barrel_fn_01 p7_barrel_vintage_wood container_plastic_holding_tank_01 me_rooftop_tank_01
com_wheelbarrow com_stepladder_large clt_ladder_construction_01 street_telephone_booth_old_iw6 equipment_wall_mounted_phone_01_yellow sign_clock_04 decor_wall_clock_02
industrial_conduit_metal_1_straight_128 industrial_conduit_metal_1_straight_64 beacon_hose_straight_128_gray iw7_foliage_flower_bouquet_jar_01 ls_biohazard_sheet_01
p7_light_hurricane_lamp cp_disco_subway_station_power_door cp_disco_subway_traffic_light_red cp_disco_2nd_subway_gate_bars_01 cp_disco_subway_construction_barrier_01 barrier_pedestrian_01
cp_disco_street_barricade com_pallet_stack p7_crate_wood_01_tall p7_crate_wood_01_short crate_wood_closed_iw6 milk_crate_red_iw6 com_folding_table furniture_filing_cabinet com_filecabinetblackclosed
p7_picture_frame_large_01 p7_sink_kitchen_stainless_modern_01_clean misc_paint_brush_01 sign_wet_floor p7_caution_metal_sign_rusty rope_hanging rope_pile_iw6 chair_folding""".split()


def main():
    have = json.load(open(OUT)) if os.path.isfile(OUT) else {}
    env = dict(os.environ, STUDIO_ROOT=os.environ.get('STUDIO_ROOT', r'C:\studio'))
    for n in WANT:
        if n in have and 'error' not in have[n]:
            continue
        r = subprocess.run([sys.executable, '-m', 'store', 'facts', 'model', n, '--json'], cwd=env['STUDIO_ROOT'], env=env, capture_output=True, text=True)
        try:
            j = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            have[n] = {'error': (r.stdout + r.stderr)[-200:]}
            continue
        if not j.get('ok'):
            have[n] = {'error': str(j)[:200]}
            continue
        b = j['bounds']
        have[n] = {'mins': b['mins'], 'maxs': b['maxs'], 'size': j['size'], 'zones': j.get('zones', [])[:4], 'tris': j.get('tris')}
        json.dump(have, open(OUT, 'w'), indent=0, sort_keys=True)
    json.dump(have, open(OUT, 'w'), indent=0, sort_keys=True)
    print(len(have), 'models,', sum(1 for v in have.values() if 'error' in v), 'errors')


if __name__ == '__main__':
    main()
