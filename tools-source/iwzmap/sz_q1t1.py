"""Station Zero Q1 (the road to Pack-a-Punch) and T1 (the Capsule Post): the map's headless test plans and their report.

  sz_q1t1.py plans <src> <out>          gamelab plans (library szq of iw7-paris-server ops/gamelab/lib), headless:
      <map>_q1_steps        power, the four clocks, the road (a wrong lever, then the three lit ones), the Conductor (leaves
                            at a round end, comes back), the Handle, the cab, the teleport, Pack-a-Punch at the Terminus,
                            the return and the cooldown, solo, in order; every refusal before its step
      <map>_q1_order_coop   out of order (clocks 4..1, levers in reverse), two to four players: the burst size, the Handle
                            carrier going down and leaving, a downed player and zombies inside car 1 at departure, a player
                            left outside (the spawn pause holds off)
      <map>_q1_late_round   waves on from round 20: every player at the Terminus for 40 s, the spawn pause read back
      <map>_t1_routes       the four hatches unsealed, all 12 routes on BLOW, the lever, all 12 on DRAW (24 rides)
      <map>_t1_rules        every refusal, the dial (tap and hold of Use), capsules, rest, changeover, inspection,
                            blowback, a player standing on the hatch, two riders on the last capsule, a rider who leaves
  sz_q1t1.py report <run> [<run> ...]   every T1 ride sample (position and zone each 0.25 s), the Q1 and T1 events and
                            the script errors of the runs, as one JSON summary (T2: path length, sampled length, top speed and zones flown of each ride; exit 1 if a ride took more than 0.4 s off its 5, 9 or 13 s)
"""
import argparse, glob, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # its sibling modules (sz_post_tubes) under `python -I`, which drops the script folder

RING = ['PLAZA', 'EXCHANGE', 'BARN', 'PARLOUR']        # the 19-zone map; a layout with other hatch ids (Station Zero g27) replaces it in Lay
DEFAULT_RING = list(RING)
PRICE = {1: 250, 2: 400, 3: 550}
RIDE_S = {1: 5, 2: 9, 3: 13}            # the ride of 1, 2, 3 ring segments, seconds (03-TRANSPORT.md; the black-out of version 1 was 2.5, 4.5, 6.5)
T1_CONDITIONS = {'preset': 'quiet'}     # zombies off: the Capsule Post plans spawn the zombies they need (blowback) themselves
T1_RULES_CONDITIONS = {'preset': 'ignored', 'damage': 'on'}   # a bot must go down to be refused ("downed"), so damage on; zombies ignore (not off): under "off" the lab removes the zombies the blowback case spawns itself (2 Dec 2026: removed=38, hatchz near=0, 36/39; with ignore 39/39)


def segs(a, b, d):
    ia, ib = RING.index(a), RING.index(b)
    return (ib - ia) % 4 if d == 'BLOW' else (ia - ib) % 4


def head(money=500000):
    return [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'doors'}, {'do': 'money', 'value': money}]


def exp(that, op, v, why):
    return {'do': 'expect', 'that': that, op: v, 'why': why}


def plan(mapname, name, about, steps, libs=('szq',), conditions=None):
    pl = {'schema': 'iw7.gamelab-plan/1', 'name': '%s_%s' % (mapname, name), 'map': mapname, 'about': about,
          'libraries': list(libs), 'steps': steps}
    if conditions:      # the test conditions the lab now requires in the plan (zombies off: the plan spawns its own)
        pl['conditions'] = conditions
    return pl


class Lay:
    def __init__(self, src):
        self.lay = json.load(open(os.path.join(src, 'layout.json')))
        self.map = self.lay.get('map', 'cp_iwz')
        self.m = {}
        for m in self.lay['markers']:
            self.m.setdefault(m['kind'], []).append(m)
        its = self.lay['interactions']
        self.gen = next(i for i in its if i['kind'] == 'generator')['origin']
        self.pap = next((i['origin'] for i in its if i['kind'] == 'weapon_upgrade'), None)    # None on the film base (Pack-a-Punch moved to the Terminus module)
        self.hatch = {m['id']: m for m in self.m.get('hatch', [])}
        ids = [m['id'] for m in self.m.get('hatch', [])]
        if len(ids) == 4 and not all(r in ids for r in DEFAULT_RING):    # the hatch markers, in order, are the ring (post.gsc does the same)
            RING[:] = ids

    def at(self, kind, id_=None):
        for m in self.m.get(kind, []):
            if id_ is None or m['id'] == id_:
                return [round(c, 1) for c in m['origin']]
        raise KeyError(kind, id_)


def q1_power(L):
    return [{'do': 'use', 'name': 'power', 'kind': 'generator', 'near': L.gen, 's': 6}]


def q1_steps(L):
    car = L.at('quest_cab')
    clocks = [m for m in L.m['quest_clock']]
    s = head() + [{'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, {'do': 'take', 'give': 'iw7_g18_zm'},
                  {'do': 'call', 'fn': 'szq_state', 'args': ['q_start'], 's': 1}]
    e = [exp('probe:q_start.q1', 'eq', 1, 'the quest module runs on this map'), exp('probe:q_start.nclocks', 'eq', 4, 'four clocks are placed'),
         exp('probe:q_start.nlevers', 'eq', 8, 'eight levers are placed'), exp('probe:q_start.power', 'eq', 0, 'the power is off at the start'),
         exp('probe:q_start.tp', 'eq', 'idle', 'the teleport waits')]
    # refusals before power
    s += [{'do': 'use', 'name': 'clock_nopower', 'ent': 'iwz_q1_' + clocks[0]['id'], 'near': clocks[0]['origin'], 's': 1},
          {'do': 'use', 'name': 'cab_nohandle', 'ent': 'iwz_q1_cab', 'near': car, 's': 1},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_nopower'], 's': 1}]
    e += [exp('probe:q_nopower.clocks', 'eq', 0, 'a clock does not wind before the power'),
          exp('probe:q_nopower.armed', 'eq', 0, 'the cab needs the Handle')]
    s += q1_power(L)
    # a lever before the clocks; a tap (not a hold) on a clock
    s += [{'do': 'call', 'fn': 'szq_lever', 'args': [1, 0], 's': 2},
          {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '0'},
          {'do': 'use', 'name': 'clock_tap', 'ent': 'iwz_q1_' + clocks[0]['id'], 'near': clocks[0]['origin'], 's': 1},
          {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_early'], 's': 1}]
    e += [exp('probe:q_early.power', 'eq', 1, 'the power is on'), exp('probe:q_early.pulled', 'eq', 0, 'the levers are locked until the clocks are wound'),
          exp('probe:q_early.clocks', 'eq', 0, 'a tap does not wind a clock (hold Use 3 s)')]
    for k, c in enumerate(clocks):
        s += [{'do': 'use', 'name': 'clock_%d' % (k + 1), 'ent': 'iwz_q1_' + c['id'], 'near': c['origin'], 's': 3},
              {'do': 'call', 'fn': 'szq_state', 'args': ['q_clock%d' % (k + 1)], 's': 1}]
        e.append(exp('probe:q_clock%d.clocks' % (k + 1), 'eq', k + 1, 'clock %s (%s) is wound' % (c['id'], c['zone'])))
    e += [exp('probe:q_clock4.bursts', 'eq', 4, 'each clock raises a burst'), exp('probe:q_clock4.burstmade', 'ge', 12, 'the bursts spawned zombies (4 solo each)')]
    s += [{'do': 'call', 'fn': 'szq_kill_all', 's': 1},
          {'do': 'call', 'fn': 'szq_lever', 'args': [0, 0], 's': 2},
          {'do': 'call', 'fn': 'szq_lever', 'args': [1, 0], 's': 2},
          {'do': 'call', 'fn': 'szq_lever', 'args': [1, 1], 's': 2},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_two'], 's': 1},
          {'do': 'call', 'fn': 'szq_lever', 'args': [0, 1], 's': 2},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_sprung'], 's': 1},
          {'do': 'call', 'fn': 'szq_lever', 'args': [1, 0], 's': 2},
          {'do': 'call', 'fn': 'szq_lever', 'args': [1, 1], 's': 2},
          {'do': 'call', 'fn': 'szq_lever', 'args': [1, 2], 's': 2},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_road'], 's': 1}]
    e += [exp('probe:q_two.pulled', 'eq', 2, 'two lit levers lock over'), exp('probe:q_two.wrong', 'eq', 1, 'the first wrong lever counted'),
          exp('probe:q_sprung.pulled', 'eq', 0, 'a wrong lever springs every pulled lever back'), exp('probe:q_sprung.wrong', 'eq', 2, 'second wrong lever'),
          exp('probe:q_road.road', 'eq', 1, 'the three lit levers set the road'), exp('probe:q_road.bursts', 'eq', 6, 'each wrong lever drops 4 zombies (a burst)')]
    # the Conductor: comes within 20 s, leaves at a round end, comes back at the next start
    s += [{'do': 'wait', 's': 9}, {'do': 'call', 'fn': 'szq_state', 'args': ['q_cond'], 's': 1},
          {'do': 'call', 'fn': 'szq_round_end', 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['q_left'], 's': 1},
          {'do': 'call', 'fn': 'szq_round_start', 's': 1}, {'do': 'wait', 's': 4}, {'do': 'call', 'fn': 'szq_state', 'args': ['q_back'], 's': 1},
          {'do': 'call', 'fn': 'szq_kill_conductor', 's': 3}, {'do': 'call', 'fn': 'szq_state', 'args': ['q_dead'], 's': 1}]
    e += [exp('probe:q_cond.conductor', 'eq', 'walking', 'the Conductor steps out after the road is set'),
          exp('probe:q_cond.chealth', 'gt', 300, 'he has three times a zombie\'s health'),
          exp('probe:q_left.conductor', 'eq', 'left', 'he leaves when the round ends'), exp('probe:q_left.handle', 'eq', 'none', 'nothing dropped when he leaves'),
          exp('probe:q_back.conductor', 'eq', 'walking', 'he comes back at the next round'), exp('probe:q_back.cspawns', 'eq', 2, 'second appearance'),
          exp('probe:q_dead.conductor', 'eq', 'dead', 'killed'), exp('probe:q_dead.handle', 'eq', 'dropped', 'he drops the Dead-Man\'s Handle')]
    s += [{'do': 'use', 'name': 'handle', 'ent': 'iwz_q1_handle', 'near': car, 's': 1},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_carry'], 's': 1},
          {'do': 'use', 'name': 'cab_fit', 'ent': 'iwz_q1_cab', 'near': car, 's': 2},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_armed'], 's': 1},
          {'do': 'use', 'name': 'cab_go', 'ent': 'iwz_q1_cab', 'near': car, 's': 1},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['away', 12], 's': 12},
          {'do': 'use', 'name': 'pap', 'kind': 'weapon_upgrade', 'near': L.pap, 's': 6, 'again': True},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_terminus'], 's': 1},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['cooldown', 45], 's': 45},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_back_car'], 's': 1},
          {'do': 'use', 'name': 'cab_cooldown', 'ent': 'iwz_q1_cab', 'near': car, 's': 1},
          {'do': 'call', 'fn': 'szq_state', 'args': ['q_end'], 's': 1}]
    e += [exp('probe:q_carry.handle', 'eq', 'carried', 'the Handle is taken'), exp('probe:q_armed.armed', 'eq', 1, 'the Handle fitted in the cab arms the teleport'),
          exp('probe:tp_away.got', 'eq', 'away', 'boarding 4 s then the crossing'), exp('probe:tp_away.volume', 'eq', 'terminus', 'the player stands in the Terminus'),
          exp('probe:tp_away.paused', 'eq', 1, 'every player at the Terminus: the round\'s spawning pauses'),
          exp('use:pap.spent', 'gt', 0, 'Pack-a-Punch at the Terminus takes points'),
          exp('probe:q_terminus.travellers', 'eq', 1, 'one traveller'),
          exp('probe:tp_cooldown.got', 'eq', 'cooldown', 'the 40 s stay ends'), exp('probe:q_back_car.volume', 'eq', 'platform_east', 'back in car 1 on Platform A'),
          exp('probe:q_back_car.returned', 'eq', 1, 'the traveller came back'), exp('probe:q_back_car.paused', 'eq', 0, 'the spawning runs again'),
          exp('probe:q_end.tp', 'eq', 'cooldown', 'not in service for 150 s'), exp('probe:q_end.visits', 'eq', 1, 'one visit')]
    return plan(L.map, 'q1_steps', 'Q1 in order, solo: refusals, power, four clocks, the road with wrong levers, the Conductor (round end and return), the Handle, the cab, the Terminus and Pack-a-Punch, the return (headless).', s + e)


def q1_order_coop(L):
    car = L.at('quest_cab')
    clocks = list(reversed(L.m['quest_clock']))
    inside = [car[0] + 120, car[1], car[2]]
    outside = [car[0] + 200, car[1] + 160, car[2]]
    s = head() + [{'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, {'do': 'call', 'fn': 'szq_bots', 'args': [1], 's': 8}]
    s += q1_power(L)
    s += [{'do': 'call', 'fn': 'szq_lever', 'args': [1, 2], 's': 2}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_locked'], 's': 1}]
    e = [exp('probe:c_locked.pulled', 'eq', 0, 'the road before the clocks is refused')]
    for k, c in enumerate(clocks):
        s += [{'do': 'use', 'name': 'oclock_%d' % k, 'ent': 'iwz_q1_' + c['id'], 'near': c['origin'], 's': 3}]
        if k == 0:
            s += [{'do': 'wait', 's': 6}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_burst2'], 's': 1}]
    s += [{'do': 'call', 'fn': 'szq_kill_all', 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_clocks'], 's': 1}]
    e += [exp('probe:c_burst2.burstmade', 'eq', 6, 'two players: a clock raises 6 zombies'),
          exp('probe:c_clocks.clocks', 'eq', 4, 'the clocks wind in any order')]
    s += [{'do': 'call', 'fn': 'szq_lever', 'args': [1, 2], 's': 2}, {'do': 'call', 'fn': 'szq_lever', 'args': [1, 1], 's': 2},
          {'do': 'call', 'fn': 'szq_lever', 'args': [1, 0], 's': 2}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_road'], 's': 1},
          {'do': 'call', 'fn': 'szq_bots', 'args': [2], 's': 12}]
    e += [exp('probe:c_road.road', 'eq', 1, 'the lit levers in any order set the road'), exp('probe:bots.players', 'eq', 4, 'four players after two more joined')]
    # the Handle: bot 0 takes it and goes down (dropped), bot 1 takes it and leaves (dropped), then the tested player
    s += [{'do': 'wait', 's': 6}, {'do': 'call', 'fn': 'szq_kill_conductor', 's': 3},
          {'do': 'call', 'fn': 'szq_bot_use', 'args': [0, 'iwz_q1_handle'], 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_bot_carry'], 's': 1},
          {'do': 'call', 'fn': 'szq_bot_down', 'args': [0], 's': 6}, {'do': 'wait', 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_down_drop'], 's': 1},
          {'do': 'call', 'fn': 'szq_bot_use', 'args': [1, 'iwz_q1_handle'], 's': 1},
          {'do': 'call', 'fn': 'szq_bot_kick', 'args': [1], 's': 2}, {'do': 'wait', 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_left_drop'], 's': 1},
          {'do': 'use', 'name': 'c_handle', 'ent': 'iwz_q1_handle', 'near': car, 's': 1},
          {'do': 'use', 'name': 'c_fit', 'ent': 'iwz_q1_cab', 'near': car, 's': 2}]
    e += [exp('probe:c_bot_carry.handle', 'eq', 'carried', 'a second player takes the Handle'),
          exp('probe:down_0.downed', 'eq', 1, 'the carrier is down'), exp('probe:c_down_drop.handle', 'eq', 'dropped', 'a downed carrier drops the Handle'),
          exp('probe:kick_1.players', 'eq', 3, 'the carrier left'), exp('probe:c_left_drop.handle', 'eq', 'dropped', 'a carrier who leaves drops the Handle')]
    # departure: the downed bot 0 inside car 1 travels, bot 2 stays outside on its feet, two zombies inside car 1 are put out
    s += [{'do': 'call', 'fn': 'szq_bot_to', 'args': [0, inside], 's': 1}, {'do': 'call', 'fn': 'szq_bot_to', 'args': [2, outside], 's': 1},
          {'do': 'spawn', 'tag': 'car', 'at': [car[0] + 300, car[1], car[2]], 'count': 2, 'place': True},
          {'do': 'use', 'name': 'c_go', 'ent': 'iwz_q1_cab', 'near': car, 's': 1},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['away', 12], 's': 12}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_away'], 's': 1},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['cooldown', 45], 's': 45}, {'do': 'call', 'fn': 'szq_state', 'args': ['c_back'], 's': 1}]
    e += [exp('probe:c_away.travellers', 'eq', 2, 'the player at the cab and the downed player inside car 1 travel'),
          exp('probe:c_away.pushedout', 'ge', 1, 'zombies inside car 1 are put out on the platform'),
          exp('probe:c_away.paused', 'eq', 0, 'a player on his feet outside: the round goes on'),
          exp('probe:c_away.volume', 'eq', 'terminus', 'the tested player is at the Terminus'),
          exp('probe:c_back.returned', 'ge', 2, 'both came back'), exp('probe:c_back.volume', 'eq', 'platform_east', 'back in car 1')]
    return plan(L.map, 'q1_order_coop', 'Q1 out of order with two to four players: refusals, clocks 4..1, levers in reverse, the burst size, the Handle carrier down and leaving, departure with a downed player inside and zombies in car 1, a player left outside (headless).', s + e)


def q1_late_round(L):
    car = L.at('quest_cab')
    clocks = L.m['quest_clock']
    s = [{'do': 'ignore', 'on': True}, {'do': 'doors'}, {'do': 'money', 'value': 500000}, {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'},
         {'do': 'waves', 'on': False}]
    s += q1_power(L)
    for k, c in enumerate(clocks):
        s.append({'do': 'use', 'name': 'lclock_%d' % k, 'ent': 'iwz_q1_' + c['id'], 'near': c['origin'], 's': 2})
    s += [{'do': 'call', 'fn': 'szq_kill_all', 's': 1}] + [{'do': 'call', 'fn': 'szq_lever', 'args': [1, k], 's': 2} for k in range(3)]
    s += [{'do': 'wait', 's': 6}, {'do': 'call', 'fn': 'szq_kill_conductor', 's': 3},
          {'do': 'use', 'name': 'l_handle', 'ent': 'iwz_q1_handle', 'near': car, 's': 1},
          {'do': 'use', 'name': 'l_fit', 'ent': 'iwz_q1_cab', 'near': car, 's': 2},
          {'do': 'call', 'fn': 'szq_set_wave', 'args': [19], 's': 1}, {'do': 'rounds', 'name': 'r20', 'to': 20, 's': 150}, {'do': 'waves', 'on': True}, {'do': 'wait', 's': 15},
          {'do': 'call', 'fn': 'szq_state', 'args': ['l_before'], 's': 1},
          {'do': 'use', 'name': 'l_go', 'ent': 'iwz_q1_cab', 'near': car, 's': 1},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['away', 12], 's': 12}, {'do': 'call', 'fn': 'szq_state', 'args': ['l_away0'], 's': 1},
          {'do': 'wait', 's': 30}, {'do': 'call', 'fn': 'szq_state', 'args': ['l_away30'], 's': 1},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['cooldown', 20], 's': 20}, {'do': 'wait', 's': 10},
          {'do': 'call', 'fn': 'szq_state', 'args': ['l_after'], 's': 1}, {'do': 'waves', 'on': False}]
    e = [exp('probe:set_wave.wave', 'eq', 19, 'the next round is 20'), exp('probe:l_before.wave', 'ge', 20, 'round 20 runs'),
         exp('probe:l_away0.volume', 'eq', 'terminus', 'the only player is at the Terminus'),
         exp('probe:l_away0.paused', 'eq', 1, 'the round\'s spawning pauses'),
         exp('probe:l_away30.alive', 'le', '@probe:l_away0.alive', 'no zombie spawns while everyone is away'),
         exp('probe:l_after.paused', 'eq', 0, 'the spawning resumes'), exp('probe:l_after.volume', 'eq', 'platform_east', 'back in car 1')]
    return plan(L.map, 'q1_late_round', 'Q1: the whole team at the Terminus for 40 s in round 20 with waves on: the spawn pause and the zombies alive read back (headless).', s + e)


def t1_routes(L):
    s = head() + [{'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, {'do': 'call', 'fn': 'szq_state', 'args': ['t_start'], 's': 1}]
    e = [exp('probe:t_start.t1', 'eq', 1, 'the Capsule Post module runs'), exp('probe:t_start.dir', 'eq', 'BLOW', 'the Bellows starts on BLOW')]
    s += q1_power(L)
    for h in RING:
        m = L.hatch[h]
        s.append({'do': 'use', 'name': 'unseal_' + h.lower(), 'ent': 'iwz_t1_hatch_' + h.lower(), 'near': m['origin'], 's': 1})
        e.append(exp('use:unseal_%s.spent' % h.lower(), 'eq', 750, 'unsealing %s costs 750' % h))
    s.append({'do': 'call', 'fn': 'szq_state', 'args': ['t_open'], 's': 1})
    e.append(exp('probe:t_open.unsealed', 'eq', 4, 'all four hatches unsealed'))
    zone = {h: L.hatch[h]['zone'] for h in RING}
    for d in ('BLOW', 'DRAW'):
        if d == 'DRAW':
            lv = L.at('post_lever')
            s += [{'do': 'use', 'name': 'lever', 'ent': 'iwz_t1_lever', 'near': lv, 's': 1}, {'do': 'call', 'fn': 'szq_wait_changeover', 's': 14}]
            e.append(exp('probe:changeover_done.dir', 'eq', 'DRAW', 'the lever swaps BLOW for DRAW after 12 s'))
        for a in RING:
            for b in RING:
                if a == b:
                    continue
                n = ('r_%s_%s_%s' % (d, a, b)).lower()[:40]
                sg = segs(a, b, d)
                s += [{'do': 'call', 'fn': 'szq_rest_clear', 'args': [1], 's': 0}, {'do': 'call', 'fn': 'szpost_ride', 'args': [n, a, b], 's': RIDE_S[sg] + 2}]
                e += [exp('probe:%s.arrived' % n, 'eq', 1, '%s %s to %s arrives' % (d, a, b)),
                      exp('probe:%s.ms' % n, 'ge', RIDE_S[sg] * 1000 - 100, 'the ride takes %d s (not less)' % RIDE_S[sg]),
                      exp('probe:%s.ms' % n, 'le', RIDE_S[sg] * 1000 + 400, 'the ride takes %d s (not more)' % RIDE_S[sg]),
                      exp('probe:%s.fly' % n, 'ge', RIDE_S[sg] * 1000 - 100, 'the capsule flew %d s' % RIDE_S[sg]),
                      exp('probe:%s.fly' % n, 'le', RIDE_S[sg] * 1000 + 300, 'the capsule flew %d s' % RIDE_S[sg]),
                      exp('probe:%s.spent' % n, 'eq', PRICE[sg], '%d segment(s): %d points' % (sg, PRICE[sg])),
                      exp('probe:%s.lsegs' % n, 'eq', sg, 'ring distance on %s' % d),
                      exp('probe:%s.volume' % n, 'eq', zone[b], 'the rider stands in %s' % zone[b]),
                      exp('probe:%s.hdist' % n, 'le', 80, 'at the %s hatch' % b)]
    return plan(L.map, 't1_routes', 'T1: the four hatches unsealed, all 12 routes on BLOW, the Bellows lever, all 12 routes on DRAW; rider position and zone sampled every 0.25 s (headless).', s + e, libs=('szq', 'szpost'), conditions=T1_CONDITIONS)


def t2_zones(L):
    """(T2) the zone and cull facts of the visible ride: 4 zombies placed in the source room, the rider flies, the spawn volumes and the zombies
    alive are read before, during and at arrival (szpost_zone_ride). Four rides: one to a zone nobody visited, one home, one to a second unvisited zone, a 3 segment ride"""
    ring = RING
    pairs = [(ring[2], ring[3]), (ring[3], ring[0]), (ring[0], ring[1]), (ring[1], ring[0])]    # BARN>PARLOUR, PARLOUR>PLAZA, PLAZA>EXCHANGE, EXCHANGE>PLAZA (3 segments on BLOW)
    # no `doors` step: it opens every zone, and the question is what the ride does to a zone nobody has visited
    s = [{'do': 'ignore', 'on': True}, {'do': 'money', 'value': 500000}, {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'},
         {'do': 'call', 'fn': 'szq_state', 'args': ['t_start'], 's': 1}]
    s += q1_power(L)
    for h in ring:                                                  # unsealed without a visit: the zones of the destinations stay unvisited
        s.append({'do': 'call', 'fn': 'szpost_unseal', 'args': [h], 's': 0})
    e = [exp('probe:t_start.t1', 'eq', 1, 'the Capsule Post module runs')]
    s += [{'do': 'tp', 'at': L.hatch[ring[2]]['origin'], 'snap': True}, {'do': 'wait', 's': 2},
          {'do': 'spawn', 'tag': 'zc0', 'at': [round(L.hatch[ring[2]]['origin'][0] + math.cos(math.radians(L.hatch[ring[2]]['yaw'] or 0)) * 290, 1), round(L.hatch[ring[2]]['origin'][1] + math.sin(math.radians(L.hatch[ring[2]]['yaw'] or 0)) * 290, 1), L.hatch[ring[2]]['origin'][2]], 'count': 4}, {'do': 'wait', 's': 2},
          {'do': 'call', 'fn': 'szpost_stay', 'args': ['z0_control', ring[2], RIDE_S[1] + 2], 's': RIDE_S[1] + 3}, {'do': 'kill', 'tag': 'zc0'}]
    for k, (a, b) in enumerate(pairs):
        m = L.hatch[a]
        yaw = math.radians(m['yaw'] or 0)
        o = m['origin']
        at = [round(o[0] + math.cos(yaw) * 290, 1), round(o[1] + math.sin(yaw) * 290, 1), o[2]]
        n = 'z%d_%s_%s' % (k + 1, a.lower(), b.lower())
        sg = segs(a, b, 'BLOW')
        s += [{'do': 'call', 'fn': 'szq_rest_clear', 'args': [1], 's': 0},
              {'do': 'tp', 'at': [round(o[0] + math.cos(yaw) * 40, 1), round(o[1] + math.sin(yaw) * 40, 1), o[2]], 'snap': True}, {'do': 'wait', 's': 1},
              {'do': 'spawn', 'tag': 'zc%d' % (k + 1), 'at': at, 'count': 4},
              {'do': 'wait', 's': 2},
              {'do': 'call', 'fn': 'szpost_zone_ride', 'args': [n, a, b], 's': RIDE_S[sg] + 2},
              {'do': 'kill', 'tag': 'zc%d' % (k + 1)}]
        e += [exp('probe:%s.arrived' % n, 'eq', 1, '%s to %s arrives' % (a, b)), exp('probe:%s.set' % n, 'ge', 4, 'four zombies live in the source room')]
    return plan(L.map, 't2_zones', 'T2: four rides with 4 zombies placed in the source room; the active spawn volumes and the zombies alive before, during and at arrival (headless).', s + e,
                libs=('szq', 'szpost'), conditions=T1_CONDITIONS)


def t2_frames(L):
    """(T2) a client plan: power on, the first two hatches of the ring unsealed, one ride from the first to the second (5 s); frames at 0.3 s (gun on), 0.5 s, 25, 50, 75 % of the
    ride and 0.5 s after the arrival (gun on); the time and the position of each frame are printed"""
    a, b = RING[0], RING[1]
    o = L.hatch[a]['origin']
    yaw = math.radians(L.hatch[a]['yaw'] or 0)
    near = [round(o[0] + math.cos(yaw) * 40, 1), round(o[1] + math.sin(yaw) * 40, 1), o[2]]
    s = [{'do': 'waves', 'on': False}, {'do': 'doors'}, {'do': 'money', 'value': 50000},
         {'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1}, {'do': 'wait', 's': 12},
         {'do': 'call', 'fn': 'szpost_unseal', 'args': [a], 's': 0}, {'do': 'call', 'fn': 'szpost_unseal', 'args': [b], 's': 0},
         {'do': 'dvar', 'name': 'cg_draw2D', 'value': '0'}, {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'},
         {'do': 'tp', 'at': near, 'snap': True}, {'do': 'wait', 's': 1}, {'do': 'lookat', 'at': [o[0], o[1], o[2] + 50]}, {'do': 'wait', 's': 1.5},
         {'do': 'capture', 'name': 'ride_0_before', 'pause': 0.5},
         {'do': 'call', 'fn': 'szpost_start', 'args': [a, b], 's': 0}]
    marks = [('ride_1_gun_on', 300, '1'), ('ride_2_t05', 500, '0'), ('ride_3_25', 1250, '0'), ('ride_4_50', 2500, '0'), ('ride_5_75', 3750, '0')]
    for name, ms, gun in marks:
        s += [{'do': 'dvar', 'name': 'cg_drawGun', 'value': gun}, {'do': 'call', 'fn': 'szpost_wait', 'args': [ms], 's': 0},
              {'do': 'capture', 'name': name, 'pause': 0}, {'do': 'call', 'fn': 'szpost_mark', 'args': [name], 's': 0}]
    s += [{'do': 'call', 'fn': 'szpost_wait', 'args': [5700], 's': 0}, {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'},
          {'do': 'capture', 'name': 'ride_6_arrived', 'pause': 0}, {'do': 'call', 'fn': 'szpost_mark', 'args': ['ride_6_arrived'], 's': 0}, {'do': 'wait', 's': 1}]
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_t2_frames' % L.map, 'map': L.map, 'conditions': 'quiet', 'libraries': ['szaccept', 'szpost'],
            'about': 'T2 frames of one Capsule Post ride (client plan): before, at 0.3 s, 0.5 s, 25, 50, 75 % and 0.5 s after the arrival.', 'steps': s}


def t1_rules(L):
    # the ring's first, second and third address (PLAZA, EXCHANGE, BARN on the 19-zone map; the older nine-zone g27 line used HALL, OLD_STATION, GENERATOR)
    H0, H1, H2 = RING[0], RING[1], RING[2]
    T0, T2 = 'iwz_t1_hatch_' + H0.lower(), 'iwz_t1_hatch_' + H2.lower()
    P, B, E = L.hatch[H0], L.hatch[H2], L.hatch[H1]
    lv = L.at('post_lever')
    s = head(500) + [{'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'},
                     {'do': 'use', 'name': 'nopower', 'ent': T0, 'near': P['origin'], 's': 1}]
    s += q1_power(L)
    s += [{'do': 'use', 'name': 'poor_unseal', 'ent': T0, 'near': P['origin'], 's': 1},
          {'do': 'money', 'value': 500000},
          {'do': 'use', 'name': 'unseal_first', 'ent': T0, 'near': P['origin'], 's': 1},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['to_sealed', H0, H2], 's': 2},
          {'do': 'use', 'name': 'unseal_third', 'ent': T2, 'near': B['origin'], 's': 1},
          {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '0'},
          {'do': 'use', 'name': 'tap1', 'ent': T0, 'near': P['origin'], 's': 1},
          {'do': 'call', 'fn': 'szq_state', 'args': ['dial1'], 's': 1},
          {'do': 'use', 'name': 'tap2', 'ent': T0, 'near': P['origin'], 's': 1},
          {'do': 'call', 'fn': 'szq_state', 'args': ['dial2'], 's': 1},
          {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, {'do': 'call', 'fn': 'szq_bots', 'args': [2], 's': 10},
          {'do': 'use', 'name': 'hold_send', 'ent': T0, 'near': P['origin'], 's': 1 + RIDE_S[2]},   # 0.8 s hold, then the ride of two segments (the black-out of version 1 was 4.5 s)
          {'do': 'call', 'fn': 'szq_state', 'args': ['sent'], 's': 1},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['rest', H2, H0], 's': 2}]
    e = [exp('probe:dial1.dial_' + H0.lower(), 'eq', 2, 'a tap turns the dial to the only unsealed address (the third address)'),
         exp('probe:dial2.dial_' + H0.lower(), 'eq', 2, 'a tap on a dial with one address does nothing'),
         exp('probe:to_sealed.started', 'eq', 0, 'a sealed address is refused'), exp('probe:to_sealed.spent', 'eq', 0, 'a refusal takes nothing'),
         exp('use:poor_unseal.spent', 'eq', 0, 'not enough points to unseal: nothing taken'),
         exp('probe:sent.arrivals', 'eq', 1, 'holding Use at the hatch sends the rider'),
         exp('probe:sent.lto', 'eq', H2, 'to the dialled address'), exp('probe:sent.lprice', 'eq', 400, 'two segments: 400'),
         exp('probe:sent.volume', 'eq', B['zone'], 'the rider stands in the third address zone'),
         exp('probe:rest.started', 'eq', 0, 'a rider who just arrived rests 45 s')]
    # capsules: the first hatch has used one; one more leaves, the third is refused
    # (T2: a ride takes 9 s, so the two capsules of the first hatch must go within 30 s of each other: sent, cap2, then the bot; back1 after)
    s += [{'do': 'call', 'fn': 'szq_rest_clear', 'args': [0], 's': 0}, {'do': 'call', 'fn': 'szq_ride', 'args': ['cap2', H0, H2], 's': RIDE_S[2]},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['cap_x', H2, H0], 's': 2},   # third hatch: rest not cleared -> rest
          {'do': 'call', 'fn': 'szq_bot_ride', 'args': [0, H0, H2], 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['caps'], 's': 1},
          {'do': 'call', 'fn': 'szq_rest_clear', 'args': [0], 's': 0}, {'do': 'call', 'fn': 'szq_ride', 'args': ['back1', H2, H0], 's': RIDE_S[2]}]
    e += [exp('probe:back1.arrived', 'eq', 1, 'third address to first address'), exp('probe:cap2.arrived', 'eq', 1, 'the second capsule of the first hatch leaves'),
          exp('probe:botride_0.started', 'eq', 0, 'no third capsule within 30 s'), exp('probe:caps.r_capsule', 'ge', 1, 'refused: no capsule')]
    # changeover and the lever's reset
    s += [{'do': 'use', 'name': 'lever', 'ent': 'iwz_t1_lever', 'near': lv, 's': 1}, {'do': 'call', 'fn': 'szq_rest_clear', 'args': [0], 's': 0},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['during_change', H0, H2], 's': 1}, {'do': 'call', 'fn': 'szq_wait_changeover', 's': 14},
          {'do': 'use', 'name': 'lever_again', 'ent': 'iwz_t1_lever', 'near': lv, 's': 1}, {'do': 'call', 'fn': 'szq_state', 'args': ['after_change'], 's': 1}]
    e += [exp('probe:during_change.started', 'eq', 0, 'no launch during the changeover'), exp('probe:changeover_done.dir', 'eq', 'DRAW', 'DRAW after 12 s'),
          exp('probe:after_change.throws', 'eq', 1, 'the lever cannot be thrown again for 45 s'), exp('probe:after_change.r_changeover', 'ge', 1, 'refused: changeover')]
    # inspection: a stand-in Inspector at the first hatch closes it, and for 15 s after he goes
    s += [{'do': 'call', 'fn': 'szq_inspector', 'args': [P['origin']], 's': 2}, {'do': 'call', 'fn': 'szq_rest_clear', 'args': [0], 's': 0},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['inspected', H0, H2], 's': 1},
          {'do': 'call', 'fn': 'szq_inspector', 'args': [[8700, 8700, 0]], 's': 2}, {'do': 'call', 'fn': 'szq_state', 'args': ['insp_after'], 's': 1},
          {'do': 'wait', 's': 15}, {'do': 'call', 'fn': 'szq_state', 'args': ['insp_open'], 's': 1}]
    e += [exp('probe:inspected.started', 'eq', 0, 'INSPECTION: the hatch sells nothing'), exp('probe:insp_after.insp_' + H0.lower(), 'eq', 1, 'closed until 15 s after he moved away'),
          exp('probe:insp_open.insp_' + H0.lower(), 'eq', 0, 'open again')]
    # downed, busy, points
    s += [{'do': 'call', 'fn': 'szq_bot_down', 'args': [1], 's': 6}, {'do': 'call', 'fn': 'szq_bot_ride', 'args': [1, H2, H0], 's': 1},
          {'do': 'call', 'fn': 'szq_busy', 'args': [1], 's': 0}, {'do': 'call', 'fn': 'szq_rest_clear', 'args': [1], 's': 0},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['busy', H0, H2], 's': 1}, {'do': 'call', 'fn': 'szq_busy', 'args': [0], 's': 0},
          {'do': 'money', 'value': 100}, {'do': 'call', 'fn': 'szq_ride', 'args': ['poor', H0, H2], 's': 1}, {'do': 'money', 'value': 500000},
          {'do': 'call', 'fn': 'szq_state', 'args': ['refusals'], 's': 1}]
    e += [exp('probe:botride_1.started', 'eq', 0, 'a downed player cannot board'), exp('probe:busy.started', 'eq', 0, 'a busy player (emote, Terminus) is refused'),
          exp('probe:poor.started', 'eq', 0, 'not enough points'), exp('probe:poor.spent', 'eq', 0, 'nothing taken'),
          exp('probe:refusals.r_downed', 'ge', 1, 'refused: downed'), exp('probe:refusals.r_busy', 'ge', 1, 'refused: busy'),
          exp('probe:refusals.r_points', 'ge', 2, 'refused: points (unseal and ride)'), exp('probe:refusals.r_power', 'ge', 1, 'refused: power'),
          exp('probe:refusals.r_rest', 'ge', 2, 'refused: rest'), exp('probe:refusals.r_sealed', 'ge', 1, 'refused: sealed'),
          exp('probe:refusals.r_inspection', 'ge', 1, 'refused: inspection')]
    # blowback: three zombies at the first hatch's mouth come out at the third 2 s after the rider; bot 0 stands on the third hatch
    s += [{'do': 'call', 'fn': 'szq_rest_clear', 'args': [1], 's': 0}, {'do': 'call', 'fn': 'szq_bot_to', 'args': [0, B['origin']], 's': 1},
          {'do': 'call', 'fn': 'szq_hatch_zombies', 'args': [H0, 3], 's': 12},
          {'do': 'call', 'fn': 'szq_ride', 'args': ['blowback', H0, H2], 's': 9}, {'do': 'wait', 's': 2.5},
          {'do': 'call', 'fn': 'szq_near_hatch', 'args': ['bb_out', H2], 's': 1}, {'do': 'call', 'fn': 'szq_kill_all', 's': 1}]
    e += [exp('probe:blowback.lbb', 'ge', 1, 'zombies at the hatch are drawn in'), exp('probe:bb_out.blowout', 'ge', 1, 'they come out of the destination hatch'),
          exp('probe:bb_out.near', 'ge', 1, 'standing at the third hatch')]
    # two riders on the last capsule in the same frame; a rider who leaves mid-ride
    s += [{'do': 'call', 'fn': 'szq_race', 'args': [0, H0, H2], 's': 9},
          {'do': 'call', 'fn': 'szq_ride_kick', 'args': [0, H2, H0], 's': 10}, {'do': 'call', 'fn': 'szq_state', 'args': ['t_end'], 's': 1}]
    e += [exp('probe:race.first', 'eq', 1, 'the first Use wins the last capsule'), exp('probe:race.second', 'eq', 0, 'the second is refused'),
          exp('probe:ride_kick.started', 'eq', 1, 'the leaving rider had launched'), exp('probe:ride_kick.riding', 'eq', 0, 'the capsule completed empty: nobody riding')]
    return plan(L.map, 't1_rules', 'T1: every refusal, the dial (tap and hold), capsules, rest, changeover, inspection, blowback, a player on the hatch, the last capsule raced, a rider who leaves (headless).', s + e, conditions=T1_RULES_CONDITIONS)


def travel_points(L):
    """every place a player arrives by the Post or the teleport: [(name, zone, point)]"""
    import math
    pts = []
    for h in RING:
        m = L.hatch[h]
        yaw = math.radians(m['yaw'] or 0)
        o = m['origin']
        pts.append(('hatch_' + h.lower(), m['zone'], [round(o[0] + math.cos(yaw) * 40, 1), round(o[1] + math.sin(yaw) * 40, 1), o[2]]))
    car = L.at('quest_cab')
    pts.append(('car1', 'platform_east', [car[0] + 200, car[1], car[2]]))
    pts.append(('terminus', 'terminus', L.at('terminus_arrival')))
    return pts


def travel(L, src, count=3, part=None, parts=3):
    """body walks and zombie cases at the travel points (the W1a method of scenegen.py labplans): the player walks with
    player physics from each arrival point to the zone's standing point and back, and zombies from that standing point
    reach a player standing on the arrival point. The Terminus has no spawner: the walk only, to Pack-a-Punch."""
    import math
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import iwz_emitcheck as EC
    from scenegen import simplify, NAV_LIFT
    nav = EC.Emit.load(src).nav
    zp = L.lay.get('zone_points', {})
    steps, e = head(), []
    tp_ = travel_points(L)
    for name, zone, p in [x for i, x in enumerate(tp_) if part is None or i * parts // len(tp_) == part]:
        goal = list(L.pap) if zone == 'terminus' else zp[zone]
        ln, path = nav.route(nav.nearest(p[0], p[1], p[2] + NAV_LIFT), nav.nearest(goal[0], goal[1], goal[2] + NAV_LIFT))
        if ln is None:
            e.append(exp('probe:no_route_%s.n' % name, 'eq', 1, 'no navigation route from %s to the zone point' % name))
            continue
        pts = [list(nav.a[k]['c']) for k in path]
        eps, s_ = 12.0, simplify(pts, 12.0)
        while len(s_) > 40:
            eps *= 1.5
            s_ = simplify(pts, eps)
        s_ = [[round(q[0], 1), round(q[1], 1), round(q[2] + 8, 1)] for q in s_]
        # car 1's doors are 84 units high: the headless walk's hull trace (18-unit step-up) cannot pass them, so the walk out
        # of car 1 is the client plan's real walk (walk:car_exit)
        if name != 'car1':
            steps += [{'do': 'move', 'name': name + '_out', 'path': s_}, {'do': 'move', 'name': name + '_in', 'path': s_[::-1]}]
            e += [exp('move:%s_out.reached' % name, 'eq', len(s_) - 1, 'a player walks from the %s arrival into %s' % (name, zone)),
                  exp('move:%s_in.reached' % name, 'eq', len(s_) - 1, 'and back to the %s arrival' % name)]
        if zone != 'terminus':
            tag = 'tz_' + name
            chase = max(30, int(math.ceil(ln / 20.0 + 10)))
            steps += [{'do': 'tp', 'at': p}, {'do': 'spawn', 'tag': tag, 'at': goal, 'count': count, 'place': True},
                      {'do': 'chase', 'tag': tag, 's': chase, 'allow_partial': True}, {'do': 'kill', 'tag': tag}]
            e.append(exp('chase:%s.reached' % tag, 'ge', count, 'zombies from the %s standing point reach a player at the %s arrival' % (zone, name)))
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_q1t1_travel%s' % (L.map, '' if part is None else part + 1), 'map': L.map,
            'about': 'Q1/T1 travel points: body walks with player physics from every hatch, car 1 and the Terminus arrival, and zombie cases reaching a player standing on each arrival point (headless).',
            'steps': steps + e}


def client(L):
    """one private client session with real input (keys/1 channel): the whole quest, the Terminus trip and one Capsule Post
    ride, Use held and tapped by the game's own key handling; the prompts and the HUD read by UI dumps (ui steps), the
    Terminus and the arrival captured with their camera and depth for the frame-facts tool"""
    car = L.at('quest_cab')
    pap = list(L.pap)
    P, B = L.hatch['PLAZA'], L.hatch['BARN']
    s = head() + [{'do': 'take', 'give': 'iw7_g18_zm'}] + q1_power(L)
    e = []
    for k, c in enumerate(L.m['quest_clock']):
        s += [{'do': 'call', 'fn': 'szq_face', 'args': ['iwz_q1_' + c['id'], 44], 's': 1}]
        if k == 0:
            s += [{'do': 'ui', 'name': 'clock_hint'}]
        s += [{'do': 'hold', 'button': 'use'}, {'do': 'wait', 's': 3.6}, {'do': 'release', 'button': 'use'}, {'do': 'wait', 's': 1}]
        if k == 0:
            s += [{'do': 'ui', 'name': 'clock_wound'}]
    s += [{'do': 'call', 'fn': 'szq_state', 'args': ['k_clocks'], 's': 1}, {'do': 'call', 'fn': 'szq_kill_all', 's': 1}]
    e += [exp('probe:k_clocks.clocks', 'eq', 4, 'four clocks wound by holding Use (real input)')]
    for n in range(3):
        s += [{'do': 'call', 'fn': 'szq_face_lit', 'args': [n], 's': 1}, {'do': 'press', 'button': 'use', 's': 0.3}, {'do': 'wait', 's': 0.6}]
    s += [{'do': 'ui', 'name': 'road_set'}, {'do': 'call', 'fn': 'szq_state', 'args': ['k_road'], 's': 1},
          {'do': 'wait', 's': 6}, {'do': 'call', 'fn': 'szq_kill_conductor', 's': 3},
          {'do': 'call', 'fn': 'szq_face', 'args': ['iwz_q1_handle', 30], 's': 1}, {'do': 'press', 'button': 'use', 's': 0.3}, {'do': 'wait', 's': 0.6},
          {'do': 'ui', 'name': 'handle'},
          {'do': 'call', 'fn': 'szq_face', 'args': ['iwz_q1_cab', 36], 's': 1}, {'do': 'ui', 'name': 'cab_hint'},
          {'do': 'hold', 'button': 'use'}, {'do': 'wait', 's': 2.2}, {'do': 'release', 'button': 'use'}, {'do': 'wait', 's': 0.5},
          {'do': 'call', 'fn': 'szq_state', 'args': ['k_armed'], 's': 1},
          {'do': 'press', 'button': 'use', 's': 0.3}, {'do': 'wait', 's': 1}, {'do': 'ui', 'name': 'boarding'},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['away', 12], 's': 12},
          {'do': 'lookat', 'at': [pap[0], pap[1], pap[2] + 40]}, {'do': 'ui', 'name': 'terminus'},
          {'do': 'dvar', 'name': 'cg_drawGun', 'value': '0'}, {'do': 'dvar', 'name': 'cg_draw2D', 'value': '0'},
          {'do': 'capture', 'name': 'terminus', 'depth': True, 'pause': 0.5},
          {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'}, {'do': 'dvar', 'name': 'cg_draw2D', 'value': '1'},
          {'do': 'call', 'fn': 'szq_wait_tp', 'args': ['cooldown', 45], 's': 45}, {'do': 'ui', 'name': 'back_car'},
          {'do': 'call', 'fn': 'szq_state', 'args': ['k_back'], 's': 1},
          {'do': 'walk', 'name': 'car_exit', 'path': [[car[0] + 117, car[1], car[2] + 8], [car[0] + 117, car[1] + 140, car[2] + 8], [car[0] + 400, car[1] + 300, car[2] + 8]], 's': 15}]
    e += [exp('probe:k_road.road', 'eq', 1, 'the road set with three real Use presses on the lit levers'),
          exp('probe:k_armed.armed', 'eq', 1, 'the Handle fitted by holding Use in the cab'),
          exp('probe:tp_away.volume', 'eq', 'terminus', 'a real press of Use at the cab sends the player to the Terminus'),
          exp('probe:k_back.volume', 'eq', 'platform_east', 'back in car 1 after 40 s'),
          exp('walk:car_exit.reached', 'eq', 2, 'a real player walks out of car 1 onto the platform')]
    for h in (P, B):
        s += [{'do': 'call', 'fn': 'szq_face', 'args': ['iwz_t1_hatch_' + h['id'].lower(), 44], 's': 1}]
        if h is P:
            s += [{'do': 'ui', 'name': 'hatch_sealed'}]
        s += [{'do': 'hold', 'button': 'use'}, {'do': 'wait', 's': 2}, {'do': 'release', 'button': 'use'}, {'do': 'wait', 's': 0.5}]
    s += [{'do': 'call', 'fn': 'szq_face', 'args': ['iwz_t1_hatch_plaza', 44], 's': 1},
          {'do': 'press', 'button': 'use', 's': 0.2}, {'do': 'wait', 's': 0.8}, {'do': 'ui', 'name': 'dial'},
          {'do': 'call', 'fn': 'szq_state', 'args': ['k_dial'], 's': 1},
          {'do': 'hold', 'button': 'use'}, {'do': 'wait', 's': 1.3}, {'do': 'release', 'button': 'use'}, {'do': 'wait', 's': 1},
          {'do': 'ui', 'name': 'riding'}, {'do': 'wait', 's': 4.5}, {'do': 'ui', 'name': 'arrived'},
          {'do': 'dvar', 'name': 'cg_drawGun', 'value': '0'}, {'do': 'dvar', 'name': 'cg_draw2D', 'value': '0'},
          {'do': 'capture', 'name': 'arrival', 'depth': True, 'pause': 0.5},
          {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'}, {'do': 'dvar', 'name': 'cg_draw2D', 'value': '1'},
          {'do': 'call', 'fn': 'szq_state', 'args': ['k_end'], 's': 1}, {'do': 'wait', 's': 2}]
    e += [exp('probe:k_dial.unsealed', 'eq', 2, 'two hatches unsealed by holding Use'), exp('probe:k_dial.dial_plaza', 'eq', 2, 'a tap of Use dials BARN'),
          exp('probe:k_end.arrivals', 'eq', 1, 'holding Use sent the rider'), exp('probe:k_end.lto', 'eq', 'BARN', 'to BARN'),
          exp('probe:k_end.volume', 'eq', B['zone'], 'the player stands in the Car Barn')]
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_q1t1_client' % L.map, 'map': L.map, 'libraries': ['szq'],
            'about': 'Q1 and T1 with a real player and real input (Use held and tapped): the whole quest, the Terminus trip and return, one Capsule Post ride; prompts and HUD as UI dumps, the Terminus and the arrival as frames with camera and depth.',
            'steps': s + e}


def cp3_frames(L):
    """(CP3) a client plan of the Capsule Post as level geometry: each hatch from the front and from three quarters (lit, unsealed), the lever, one ride HALL to
    OLD_STATION with frames at 10, 30, 50, 70, 90 % and after the arrival, and three frames from the hall floor while an EMPTY capsule passes overhead on the lane"""
    import sz_post_tubes as T
    a, b = RING[0], RING[1]

    def stand(m, out, side):
        o, yaw = m['origin'], math.radians(m.get('yaw') or 0)
        f, r = (math.cos(yaw), math.sin(yaw)), (math.sin(yaw), -math.cos(yaw))
        return [round(o[0] + f[0] * out + r[0] * side, 1), round(o[1] + f[1] * out + r[1] * side, 1), o[2]]

    s = [{'do': 'waves', 'on': False}, {'do': 'doors'}, {'do': 'money', 'value': 50000},
         {'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1}, {'do': 'wait', 's': 12}]
    for h in RING:
        s.append({'do': 'call', 'fn': 'szpost_unseal', 'args': [h], 's': 0})
    s += [{'do': 'wait', 's': 3}, {'do': 'dvar', 'name': 'cg_draw2D', 'value': '0'}, {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'}]

    def shot(name, at, look):
        return [{'do': 'tp', 'at': at, 'snap': True}, {'do': 'wait', 's': 0.8}, {'do': 'lookat', 'at': look}, {'do': 'wait', 's': 1.2},
                {'do': 'capture', 'name': name, 'pause': 0.3}]

    for h in RING:
        m = L.hatch[h]
        o = m['origin']
        mouth = [o[0], o[1], o[2] + 52]
        s += shot('post_%s_front' % h.lower(), stand(m, 120, 0), mouth)
        s += shot('post_%s_threeq' % h.lower(), stand(m, 90, 85), mouth)
    lv = L.m['post_lever'][0]
    s += shot('post_lever', stand(lv, 110, 0), [lv['origin'][0], lv['origin'][1], lv['origin'][2] + 40])
    # the ride
    m = L.hatch[a]
    o = m['origin']
    s += shot('ride_0_before', stand(m, 40, 0), [o[0], o[1], o[2] + 50])
    s.append({'do': 'call', 'fn': 'szpost_start', 'args': [a, b], 's': 0})
    for k, ms in enumerate((500, 1500, 2500, 3500, 4500), 1):
        nm = 'ride_%d_t%02d' % (k, ms // 50)
        s += [{'do': 'dvar', 'name': 'cg_drawGun', 'value': '0'}, {'do': 'call', 'fn': 'szpost_wait', 'args': [ms], 's': 0},
              {'do': 'capture', 'name': nm, 'pause': 0}, {'do': 'call', 'fn': 'szpost_mark', 'args': [nm], 's': 0}]
    s += [{'do': 'call', 'fn': 'szpost_wait', 'args': [5700], 's': 0}, {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'},
          {'do': 'capture', 'name': 'ride_6_arrived', 'pause': 0}, {'do': 'call', 'fn': 'szpost_mark', 'args': ['ride_6_arrived'], 's': 0}, {'do': 'wait', 's': 1}]
    # the hall floor, the capsule overhead: where the empty capsule is on the lane at x = -300 (distance along the ride's path, constant speed)
    pts = T.chain(a, 1)
    tot, at_x, d = T.length(pts), None, 0.0
    for p0, p1 in zip(pts, pts[1:]):
        if abs(p0[1] - 4040) < 1 and abs(p1[1] - 4040) < 1 and p0[2] == p1[2] and min(p0[0], p1[0]) <= -300 <= max(p0[0], p1[0]):
            at_x = d + abs(p0[0] + 300)
            break
        d += T.length([p0, p1])
    t_pass = int(RIDE_S[1] * 1000 * (at_x / tot)) if at_x else 1700
    s += [{'do': 'tp', 'at': [-300, 4040, 0], 'snap': True}, {'do': 'wait', 's': 1}, {'do': 'lookat', 'at': [-300, 4040, 275]}, {'do': 'wait', 's': 1.5},
          {'do': 'call', 'fn': 'szpost_pass', 'args': [a, b], 's': 0}]
    for k, ms in enumerate((t_pass - 350, t_pass, t_pass + 350), 1):
        nm = 'pass_%d' % k
        s += [{'do': 'call', 'fn': 'szpost_wait', 'args': [ms], 's': 0}, {'do': 'capture', 'name': nm, 'pause': 0}]
    s.append({'do': 'wait', 's': 5})
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_cp3_frames' % L.map, 'map': L.map, 'conditions': 'quiet', 'libraries': ['szaccept', 'szpost'],
            'about': 'CP3 frames: hatch fronts and three quarters, the lever, one ride with frames at 10..90 %, and the hall floor with an empty capsule overhead.', 'steps': s}


def _pass_time(a, n, secs, leg_pred, x=None):
    """ms into a ride of `n` segments from hatch `a` at which the capsule is on the first leg of its tube where leg_pred(p0, p1) is true: half way along it, or (x) at that x"""
    import sz_post_tubes as T
    pts = T.chain(a, n)
    tot, d = T.length(pts), 0.0
    for p0, p1 in zip(pts, pts[1:]):
        if leg_pred(p0, p1):
            return int(secs * 1000 * (d + (abs(p0[0] - x) if x is not None else T.length([p0, p1]) / 2)) / tot)
        d += T.length([p0, p1])
    return int(secs * 500)


def cp4_frames(L):
    """(CP4) the Capsule Post polished: hatch fronts (address plates, resting capsule), the rider's view at 10..90 % of HALL to OLD_STATION, the hall and the
    control room seen from the floor while an empty capsule passes, the three candidate tube stocks (A/B) and lane frames, the lever before and after a real throw"""
    a, b = RING[0], RING[1]
    SLOW = 40.0           # the empty capsule of the pass frames flies 40 s instead of 5 (lab entry): a window lasts about a second
    s = [{'do': 'waves', 'on': False}, {'do': 'doors'}, {'do': 'money', 'value': 50000},
         {'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1}, {'do': 'wait', 's': 12}]
    for h in RING:
        s.append({'do': 'call', 'fn': 'szpost_unseal', 'args': [h], 's': 0})
    s += [{'do': 'wait', 's': 3}, {'do': 'dvar', 'name': 'cg_draw2D', 'value': '0'}, {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'},
          {'do': 'call', 'fn': 'szpost_records', 'args': ['records_rest'], 's': 0}]

    def shot(name, at, look, pause=0.3):
        return [{'do': 'tp', 'at': at, 'snap': True}, {'do': 'wait', 's': 0.8}, {'do': 'lookat', 'at': look}, {'do': 'wait', 's': 1.2}, {'do': 'capture', 'name': name, 'pause': pause}]

    def stand(m, out, side):
        o, yaw = m['origin'], math.radians(m.get('yaw') or 0)
        f, r = (math.cos(yaw), math.sin(yaw)), (math.sin(yaw), -math.cos(yaw))
        return [round(o[0] + f[0] * out + r[0] * side, 1), round(o[1] + f[1] * out + r[1] * side, 1), o[2]]

    for h in RING:
        m = L.hatch[h]
        o = m['origin']
        mouth = [o[0], o[1], o[2] + 52]
        s += shot('post_%s_front' % h.lower(), stand(m, 120, 0), mouth)
        s += shot('post_%s_threeq' % h.lower(), stand(m, 90, 85), mouth)
    s += shot('ab_hall_1', [-900, 3680, 0], [-300, 3680, 275])
    s += shot('ab_hall_2', [-700, 3500, 0], [-300, 3680, 275])
    s += shot('lane_hall_c', [-900, 4040, 0], [300, 4040, 275])
    s += shot('lane_hall_b', [620, 3600, 0], [680, 4100, 275])
    m = L.hatch[a]
    o = m['origin']
    s += shot('ride_0_before', stand(m, 40, 0), [o[0], o[1], o[2] + 50])
    s.append({'do': 'call', 'fn': 'szpost_start', 'args': [a, b], 's': 0})
    for k, ms in enumerate((500, 1500, 2500, 3500, 4500), 1):
        nm = 'ride_%d_t%02d' % (k, ms // 50)
        s += [{'do': 'dvar', 'name': 'cg_drawGun', 'value': '0'}, {'do': 'call', 'fn': 'szpost_wait', 'args': [ms], 's': 0},
              {'do': 'capture', 'name': nm, 'pause': 0}, {'do': 'call', 'fn': 'szpost_mark', 'args': [nm], 's': 0}]
    s += [{'do': 'call', 'fn': 'szpost_wait', 'args': [5700], 's': 0}, {'do': 'dvar', 'name': 'cg_drawGun', 'value': '1'},
          {'do': 'capture', 'name': 'ride_6_arrived', 'pause': 0}, {'do': 'wait', 's': 1}]
    t_hall = _pass_time(a, 1, SLOW, lambda p0, p1: abs(p0[1] - 4040) < 1 and abs(p1[1] - 4040) < 1 and p0[2] == p1[2] and min(p0[0], p1[0]) <= -274 <= max(p0[0], p1[0]), x=-274)
    s += [{'do': 'tp', 'at': [-274, 3900, 0], 'snap': True}, {'do': 'wait', 's': 1}, {'do': 'lookat', 'at': [-274, 4040, 250]}, {'do': 'wait', 's': 1.5},
          {'do': 'call', 'fn': 'szpost_pass', 'args': [a, b, SLOW], 's': 0}]
    for k, ms in enumerate((t_hall - 500, t_hall, t_hall + 500), 1):
        s += [{'do': 'call', 'fn': 'szpost_wait', 'args': [ms], 's': 0}, {'do': 'capture', 'name': 'pass_hall_%d' % k, 'pause': 0}]
    s.append({'do': 'wait', 's': 12})
    c0, c1 = 'SIGNALS', 'HALL'
    t_ctl = _pass_time(c0, 1, SLOW, lambda p0, p1: abs(p0[1] - 3940) < 1 and abs(p1[1] - 3940) < 1 and p0[2] == p1[2] == -73 and min(p0[0], p1[0]) <= 2878 <= max(p0[0], p1[0]), x=2878)
    s += [{'do': 'tp', 'at': [2878, 3760, -320], 'snap': True}, {'do': 'wait', 's': 1}, {'do': 'lookat', 'at': [2878, 3940, -73]}, {'do': 'wait', 's': 1.5},
          {'do': 'call', 'fn': 'szpost_pass', 'args': [c0, c1, SLOW], 's': 0}]
    for k, ms in enumerate((t_ctl - 500, t_ctl, t_ctl + 500), 1):
        s += [{'do': 'call', 'fn': 'szpost_wait', 'args': [ms], 's': 0}, {'do': 'capture', 'name': 'pass_ctl_%d' % k, 'pause': 0}]
    s.append({'do': 'wait', 's': 12})
    s += [{'do': 'call', 'fn': 'szpost_face', 'args': ['iwz_t1_lever', 60], 's': 1}, {'do': 'call', 'fn': 'szpost_lever', 'args': ['lever_probe0'], 's': 0}, {'do': 'capture', 'name': 'lever_before', 'pause': 0.3},
          {'do': 'press', 'button': 'use', 's': 0.3}, {'do': 'wait', 's': 0.9}, {'do': 'capture', 'name': 'lever_after', 'pause': 0.3}, {'do': 'call', 'fn': 'szpost_lever', 'args': ['lever_probe1'], 's': 0}, {'do': 'wait', 's': 2}]
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_cp4_frames' % L.map, 'map': L.map, 'conditions': 'quiet', 'libraries': ['szaccept', 'szpost'],
            'about': 'CP4 frames: hatch fronts with their own address plates and resting capsule, the tube stock A/B and lanes in the hall, one ride with frames at 10..90 %, passes seen from the hall and control room floors, the lever before and after a throw.', 'steps': s}


def cp4_lever(L):
    """(CP4) the lever handle diagnosis: the plate from the front and from the side, with a second handle model 24 in front of it"""
    s = [{'do': 'waves', 'on': False}, {'do': 'doors'}, {'do': 'money', 'value': 50000},
         {'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1}, {'do': 'wait', 's': 12},
         {'do': 'dvar', 'name': 'cg_draw2D', 'value': '0'},
         {'do': 'call', 'fn': 'szpost_face', 'args': ['iwz_t1_lever', 60], 's': 1}, {'do': 'call', 'fn': 'szpost_lever_test', 'args': ['lever_test'], 's': 0},
         {'do': 'wait', 's': 1}, {'do': 'capture', 'name': 'lever_front', 'pause': 0.3}]
    lv = L.m['post_lever'][0]
    o = lv['origin']
    s += [{'do': 'tp', 'at': [o[0] + 70, o[1] - 40, o[2]], 'snap': True}, {'do': 'wait', 's': 0.8}, {'do': 'lookat', 'at': [o[0], o[1] - 9, o[2] + 34]}, {'do': 'wait', 's': 1}, {'do': 'capture', 'name': 'lever_side', 'pause': 0.3}]
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_cp4_lever' % L.map, 'map': L.map, 'conditions': 'quiet', 'libraries': ['szaccept', 'szpost'],
            'about': 'CP4 lever handle diagnosis.', 'steps': s}


# a short key press right after a capture or a cold boot is lost by the lab client under load (30 Nov 2026: 200 ms taps gave no server trigger
# 1/6, 4/6, 1/6 and 3/6 on old and new builds; with 1.5 s of quiet before each tap 6/6, trigger logged for every key; holds always pass);
# ledger lab-press-lost-after-capture: the lab's press step is the fault, a player's tap is not
SETTLE = {'do': 'wait', 's': 1.5}

def cp4_input(L):
    """(CP4) real input: at an unsealed HALL hatch a tap of Use turns the dial to the next address (the prompt on screen is captured after each press and the dial read back), a hold sends;
    the rider arrives. No iwz_test_hold dvar. (The ui dump of the client did not run its Lua context in this lab, 30 Nov 2026: the on-screen prompt is a captured frame.)"""
    a = RING[0]
    s = [{'do': 'waves', 'on': False}, {'do': 'doors'}, {'do': 'money', 'value': 50000},
         {'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1}, {'do': 'wait', 's': 12}]
    for h in RING:
        s.append({'do': 'call', 'fn': 'szpost_unseal', 'args': [h], 's': 0})
    s += [{'do': 'wait', 's': 3}, {'do': 'call', 'fn': 'szpost_face', 'args': ['iwz_t1_hatch_' + a.lower(), 44], 's': 1},
          {'do': 'dvar', 'name': 'cg_draw2D', 'value': '1'},
          {'do': 'call', 'fn': 'szpost_state', 'args': ['k_before', a], 's': 0}, {'do': 'capture', 'name': 'prompt_0', 'pause': 0.3}, SETTLE,
          {'do': 'press', 'button': 'use', 's': 0.2}, {'do': 'wait', 's': 0.8}, {'do': 'call', 'fn': 'szpost_state', 'args': ['k_tap1', a], 's': 0}, {'do': 'capture', 'name': 'prompt_1', 'pause': 0.3}, SETTLE,
          {'do': 'press', 'button': 'use', 's': 0.2}, {'do': 'wait', 's': 0.8}, {'do': 'call', 'fn': 'szpost_state', 'args': ['k_tap2', a], 's': 0}, {'do': 'capture', 'name': 'prompt_2', 'pause': 0.3}, SETTLE,
          {'do': 'hold', 'button': 'use'}, {'do': 'wait', 's': 1.2}, {'do': 'release', 'button': 'use'}, {'do': 'wait', 's': 1.5},
          {'do': 'call', 'fn': 'szpost_state', 'args': ['k_riding', a], 's': 0}, {'do': 'wait', 's': 9}, {'do': 'call', 'fn': 'szpost_state', 'args': ['k_end', a], 's': 0}, {'do': 'wait', 's': 1}]
    to0, to1 = RING[1], RING[2]
    e = [exp('probe:k_before.rides', 'eq', 0, 'nothing sent before the keys'),
         exp('probe:k_tap1.dialed', 'eq', to0, 'a first tap of Use (real key) shows the nearest address'),
         exp('probe:k_tap2.dialed', 'eq', to1, 'a second tap of Use (real key) turns the dial to the next address'),
         exp('probe:k_riding.riding', 'eq', 1, 'holding Use 1.2 s (real key) sent the rider'),
         exp('probe:k_end.arrivals', 'eq', 1, 'the rider arrived'), exp('probe:k_end.last', 'eq', to1, 'at the dialled address')]
    return {'schema': 'iw7.gamelab-plan/1', 'name': '%s_cp4_input' % L.map, 'map': L.map, 'conditions': 'quiet', 'libraries': ['szaccept', 'szpost'],
            'about': 'CP4 real input at the first unsealed hatch of the ring (PLAZA): taps of Use turn the dial, a hold sends, the rider arrives; the prompt as captured frames.', 'steps': s + e}


def post_plans(src):
    """the plans the layout supports: the Capsule Post plans always, the Q1 and travel plans when the layout has the quest markers
    (the nine-zone g27 line and the film base have a Capsule Post but no Q1 quest: the film base's quest_cab is the Terminus trip)"""
    L = Lay(src)
    if 'quest_lever' in L.m and L.pap is not None:
        return all_plans(src)
    # P3 (2 Dec 2026): the tubes are hidden behind walls, over ceilings and under floors, so the CP3 and CP4 frame plans that watch a capsule pass a room's ceiling (cp3_frames, cp4_frames) are not generated
    return [t1_routes(L), t1_rules(L), t2_zones(L), t2_frames(L), cp4_input(L), cp4_lever(L)]


def all_plans(src):
    L = Lay(src)
    return [q1_steps(L), q1_order_coop(L), q1_late_round(L), t1_routes(L), t1_rules(L)] + [travel(L, src, part=k) for k in range(3)] + [client(L)]


# ------------------------------------------------------------------------------------------------ report

LINE = re.compile(r'\[IWZ level\] (Q1|T1) (\S+)(.*)')
PAIR = re.compile(r'(\w+)=(\([^)]*\)|\S+)')


def vec(txt):
    return [float(x) for x in txt.strip('()').replace(' ', '').split(',')]


def report(runs, zone_by_hatch=None):
    rides, samples, events, errors = {}, [], [], []
    zone_by_hatch = zone_by_hatch or {'PLAZA': 'cordon', 'EXCHANGE': 'exchange', 'BARN': 'car_barn', 'PARLOUR': 'parlour'}
    for run in runs:
        logs = glob.glob(os.path.join(run, '**', 'client.stdout.log'), recursive=True)
        for lg in logs:
            with open(lg, encoding='utf-8', errors='replace') as fh:
                lines_ = fh.readlines()
            for ln in lines_:
                m = LINE.search(ln)
                if m:
                    sysname, ev, rest = m.groups()
                    f = dict(PAIR.findall(rest))
                    if ev == 'RIDE_S':
                        samples.append(dict(f, run=lg))
                    elif ev in ('LAUNCH', 'ARRIVE', 'PATH'):
                        events.append(dict(f, ev=ev, run=lg))
                    else:
                        events.append({'sys': sysname, 'ev': ev, 'run': lg})
                if 'script runtime error' in ln.lower() or 'unresolved' in ln.lower():
                    errors.append(ln.strip()[:240])
        for res in glob.glob(os.path.join(run, '**', 'result.local.json'), recursive=True):
            try:
                errors += [e for e in (json.load(open(res, encoding='utf-8-sig')).get('EngineErrors') or [])]
            except Exception:
                pass
    launches = [e for e in events if e.get('ev') == 'LAUNCH']
    paths = [e for e in events if e.get('ev') == 'PATH']
    bad = []
    for e in launches:
        key = (e['run'], e['ride'])
        rs = sorted([s for s in samples if (s['run'], s['ride']) == key], key=lambda s: int(s['ms']))
        pts = [vec(s['origin']) for s in rs]
        step = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        pth = [x for x in paths if x['run'] == e['run'] and x.get('ride') == e['ride']]
        rides[key] = {'from': e['from'], 'to': e['to'], 'dir': e['dir'], 'segs': int(e['segs']), 'price': int(e['price']), 'samples': len(rs),
                      'path_len': int(pth[0]['len']) if pth else None, 'sampled_len': int(sum(step)), 'max_speed_per_s': int(max(step) * 4) if step else None,
                      'engine_volume': sorted({s.get('volume') for s in rs}), 'zones_flown': sorted({s.get('zone') for s in rs})}
        if not rs or not pth:
            bad.append({'ride': e['ride'], 'to': e['to'], 'why': 'no samples or no PATH line', 'samples': len(rs)})
    pending = {}
    for e in events:        # the arrival's own clock: the ride takes its seconds, to a frame
        if e.get('ev') == 'LAUNCH':
            pending[(e['run'], e['to'])] = e
        elif e.get('ev') == 'ARRIVE':
            ln = pending.pop((e['run'], e['to']), None)
            if ln and abs(int(e['ms']) - RIDE_S[int(ln['segs'])] * 1000) > 400:
                bad.append({'ride': ln['ride'], 'to': e['to'], 'why': 'the ride took %s ms, not %d' % (e['ms'], RIDE_S[int(ln['segs'])] * 1000)})
    counts = {}
    for e in events:
        k = '%s %s' % (e.get('sys', 'T1'), e['ev'])
        counts[k] = counts.get(k, 0) + 1
    out = {'rides': len(rides), 'ride_samples': len(samples), 'rides_bad': bad, 'events': counts, 'script_errors': len(errors),
           'error_lines': errors[:20], 'per_ride': [dict(v, run=k[0], ride=k[1]) for k, v in rides.items()]}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plans'); p.add_argument('src'); p.add_argument('out')
    p.add_argument('--all', action='store_true', help='every plan (the 19-zone map: the Q1 quest markers must exist); default: the layout decides')
    p = sub.add_parser('report'); p.add_argument('runs', nargs='+'); p.add_argument('--json')
    p.add_argument('--src', help='the emitted source of the map: its hatch markers give the zone of each address (default: the 19-zone map)')
    a = ap.parse_args(argv)
    if a.cmd == 'plans':
        os.makedirs(a.out, exist_ok=True)
        for pl in (all_plans(a.src) if a.all else post_plans(a.src)):
            path = os.path.join(a.out, pl['name'] + '.json')
            json.dump(pl, open(path, 'w'), indent=1)
            print('%s: %d steps' % (path, len(pl['steps'])))
        return 0
    hz = None
    if a.src:
        hz = {m['id']: m['zone'] for m in Lay(a.src).m.get('hatch', [])}
    r = report(a.runs, hz)
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != 'per_ride'}, indent=1))
    return 1 if r['rides_bad'] or r['script_errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
