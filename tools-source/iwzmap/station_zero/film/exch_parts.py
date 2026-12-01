r"""exch_parts: the stock models of the Lodestar Exchange and the Staff Stair and Dock with their measured bounds (worker S-X, 2 Dec 2026): reads `store facts model <name>` for every name of NAMES
that no parts file has, writes parts_exch.json (same shape as parts_north.json, plus the zone the model comes from).

    python exch_parts.py [extra names...]
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import north_parts as NP  # noqa: E402

OUT = os.path.join(HERE, 'parts_exch.json')
NAMES = """
computer_server_rack_02 beacon_server_rack surveillance_rack_server server_console_monitor_03 server_console_keyboard_03 server_console_sitting_01
equipment_computer_console_01 equipment_computer_console_02 com_pc_monitor_a zmb_tv_crt_01 cp_disco_tv_crt cp_town_tape_recorder equipment_mounted_reel_01
sov_desk_phone_01 equipment_wall_mounted_phone_01 equipment_wall_mounted_phone_01_white electrical_control_panel_01 electrical_control_panel_02 fus_control_console_desk_01
machinery_control_kiosk cp_town_film_reel_case cp_disco_film_reel_case cp_rave_projector_reel electrical_control_box_01 electrical_control_box_04
""".split()


def main(extra=()):
    have = json.load(open(OUT, encoding='utf-8')) if os.path.isfile(OUT) else {}
    known = set()
    for f in glob.glob(os.path.join(HERE, 'parts_*.json')):
        if os.path.abspath(f) != os.path.abspath(OUT):
            known |= set(json.load(open(f, encoding='utf-8')))
    missing = []
    for n in list(NAMES) + list(extra):
        if n in have or n in known:
            continue
        f = NP.facts(n)
        if f is None:
            missing.append(n)
        else:
            have[n] = f
    json.dump(have, open(OUT, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    print(json.dumps({'models': len(have), 'missing': missing}))
    for n, f in sorted(have.items()):
        print(n, f['size'], f.get('zone'))


if __name__ == '__main__':
    main(sys.argv[1:])
