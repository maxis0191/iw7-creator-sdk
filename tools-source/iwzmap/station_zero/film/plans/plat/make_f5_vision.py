"""make_f5_vision: rewrite the expectations of f5_vision.json from zone_visions.SECTIONS (a zone with a section vision expects code 1, any other lit zone code 0).
Usage: python make_f5_vision.py [plan.json ...]   (default: the plan beside this file). The power-off probe (v_dark, -1) is never touched."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import zone_visions  # noqa: E402

PROBES = {'v_arc1': 'arcade', 'v_fare': 'ticket_hall', 'v_annex': 'fare_annex', 'v_arc2': 'arcade', 'v_fare2': 'ticket_hall'}


def section_of(zone):
    for sec in zone_visions.SECTIONS:
        if zone in [z for z, _ in sec['zones']]:
            return sec['name']
    return None


def patch(plan):
    for st in plan['steps']:
        if st.get('do') != 'expect' or not st.get('that', '').startswith('probe:'):
            continue
        probe = st['that'][6:].split('.')[0]
        if probe not in PROBES:
            continue
        zone = PROBES[probe]
        sec = section_of(zone)
        st['eq'] = 1 if sec else 0
        st['why'] = 'power on, in %s: %s' % (zone, "the section vision '%s' (zone_visions.SECTIONS)" % sec if sec else 'the lit vision (no section)')
    return plan


if __name__ == '__main__':
    for p in sys.argv[1:] or [os.path.join(HERE, 'f5_vision.json')]:
        plan = patch(json.load(open(p)))
        json.dump(plan, open(p, 'w'), indent=1)
        print('patched', p)
