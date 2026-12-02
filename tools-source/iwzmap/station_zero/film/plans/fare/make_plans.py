"""Fare Hall chase plans, one spawner place per plan (2 Dec 2026, integration pass 2).

Why one plan per place: in one plan with the waves on, the second to fourth chase of a run lose their zombies: they stand still at the
spawner for about 4 s and are gone (SP_GONE, speed 0), whichever place comes in which order (measured: booth_w, booth_e, annex_floor,
vent_e1 -> 2/2, 0/2, 0/2, 0/2; booth_e first -> 2/2, 2/2, 0/2, 0/2; annex first -> 2/2, 0/2, 0/2, 2/2). The same place alone, on a hall start, reaches
2 of 2 every time (z_vent_e1, z_booth_w alone and after a 60 s wait). That is the stock wave machinery removing zombies it did not spawn
for its own round, not the map; a place judged alone is judged on the map's own navigation. Usage: python make_plans.py <out_dir> <i1_fare_a.json> <i1_fare_b.json>
"""
import json, os, sys

out, fa, fb = sys.argv[1:4]
names = []
for src in (fa, fb):
    d = json.load(open(src))
    st = d['steps']
    first = next(i for i, s in enumerate(st) if s['do'] == 'spawn')
    walk = [s for s in st[:first]]
    group = {}
    for s in st[first:]:
        if s['do'] in ('spawn', 'chase'):
            group.setdefault(s['tag'], []).append(s)
    short = [{'do': 'waves', 'on': True}, {'do': 'money', 'value': 30000}, {'do': 'tp', 'at': [-100, 3880, 1], 'yaw': 180}, {'do': 'wait', 's': 1},
             {'do': 'tp', 'at': [-100, 3800, 1], 'yaw': 180, 'snap': True}]
    for i, (tag, steps) in enumerate(group.items()):
        # the first place of a plan keeps the plan's own walk of the hall's rooms
        name = '%s_%s' % (d['name'], tag[2:])
        head = walk if i == 0 else short
        exp = [{'do': 'expect', 'that': 'chase:%s.reached' % tag, 'why': 'zombies from %s reach the player in the Fare Hall' % tag, 'eq': 2}]
        p = dict(d, name=name, steps=head + steps + exp,
                 about=d['about'].split(' (2 Dec')[0] + ' One spawner place: ' + tag + ' (one plan per place: see make_plans.py).')
        json.dump(p, open(os.path.join(out, name + '.json'), 'w'))
        names.append(name)
print(' '.join(names))
