"""Station Zero Q2 (the Thirteen Minutes, slice 1): the headless Forge plans of modules/egg.gsc.

  sz_egg_plans.py plans <out> [--layout <layout.json>]    write the plans to <out> (the film's plans/egg/ folder):
      egg_token       the Zero token: the booth refuses before the Terminus is open, then the token is taken (hold Use; a tap does not take it)
      egg_min48       23:48 the Cordon: the report reprints CARRIER (needs the token, a hold, not a tap), board NOW 23:48
      egg_min49       23:49 the Fare Hall: the ribbon (a bullet does not cut it, a melee blow does, only with the token), board NOW 23:49
      egg_min49_swing the same minute through the swing read (the melee button held, as the zero stud is read)
      egg_min51       23:51 the Signal Cabin: lever 47 set back to danger (needs the token and the road), board NOW 23:51
      egg_three       the token and the three minutes in the order 23:51, 23:49, 23:48 (any order): count 3/12, the order kept, the board and the Tab line
  The plans run on the whole-map usermap (forge run <plan> --usermap <folder> --library-dir <this SDK's gamelab_lib>); the library szaccept
  (iw7-paris-server ops/gamelab/lib) powers the generator, szegg (gamelab_lib) reads level.iwz_q2. Marker places are read from the
  layout.json of the emitted map when --layout is given, else the constants of the film files (north_cordon.py, fare_hall.py, east_cabin.py).
"""
import argparse
import json
import os
import sys

MAP = 'cp_iwz'
DEFAULTS = {            # kind: origin (the floor point the module reads), as the film's doc side places them
    'egg_token': [-516.0, 4372.0, 0.0],
    'egg_typewriter': [-930.0, 5168.0, 192.0],
    'egg_ribbon': [-600.0, 3276.0, 0.0],
    'egg_lever': [2784.0, 2372.0, -160.0],
}
BOARD0 = '047_-_DUE_00:00_-_NOW_'      # a probe has no spaces: the board's spaces are written "_"


def places(layout=None):
    out = dict((k, list(v)) for k, v in DEFAULTS.items())
    if layout:
        lay = json.load(open(layout, encoding='utf-8'))
        for m in lay.get('markers', []):
            if m.get('kind') in out and m.get('origin') is not None:
                out[m['kind']] = [round(float(c), 1) for c in m['origin']]
    return out


def exp(that, op, v, why):
    return {'do': 'expect', 'that': that, op: v, 'why': why}


def st(name):
    return {'do': 'call', 'fn': 'szegg_state', 'args': [name], 's': 1}


def go(which):
    return {'do': 'call', 'fn': 'szegg_go', 'args': [which], 's': 1}


def use(name, ent, near, s=2):
    return {'do': 'use', 'name': name, 'ent': ent, 'near': near, 's': s}


def head():
    return [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'money', 'value': 20000}, {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'},
            {'do': 'dvar', 'name': 'iwz_test_melee', 'value': '0'}]


def power():
    """the stock generator through the library (as the film's t1 plans): the Terminus module arms with the power, and the egg opens on it"""
    return [{'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1}, {'do': 'wait', 's': 2}]


def plan(name, about, steps):
    return {'schema': 'iw7.gamelab-plan/1', 'name': name, 'map': MAP, 'conditions': 'ignored', 'libraries': ['szaccept', 'szegg'], 'about': about, 'steps': steps}


def take_token(P):
    t = P['egg_token']
    return [go('token'), use('token', 'iwz_q2_token', t), st('tok')]


def egg_token(P):
    t = P['egg_token']
    s = head() + [st('s0'), go('token'), use('token_closed', 'iwz_q2_token', t), st('closed')] + power() + [st('open'),
        {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '0'}, go('token'), use('token_tap', 'iwz_q2_token', t), st('tap'),
        {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, go('token'), use('token_hold', 'iwz_q2_token', t), st('taken')]
    e = [exp('probe:s0.q2', 'eq', 1, 'the egg module runs on this map'), exp('probe:s0.has_token', 'eq', 1, 'the token use point is placed'),
         exp('probe:s0.token', 'eq', 'none', 'the token starts in the booth'), exp('probe:s0.open', 'eq', 0, 'closed before the Terminus is open'),
         exp('probe:closed.token', 'eq', 'none', 'the booth refuses before the Terminus is open'), exp('probe:closed.refused', 'eq', 1, 'the refusal is counted'),
         exp('probe:open.open', 'eq', 1, 'the power opens the Terminus and the egg'),
         exp('probe:tap.token', 'eq', 'none', 'a tap does not take the token (hold Use)'),
         exp('probe:taken.token', 'eq', 'taken', 'the hold takes the token'), exp('probe:taken.count', 'eq', 0, 'no minute yet'),
         exp('probe:taken.board', 'eq', BOARD0 + '23:47', 'the board counts from 23:47'),
         exp('probe:taken.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_0/12', 'the Tab line: ZERO TOKEN, MINUTES 0/12')]
    return plan('egg_token', 'Q2 the Zero token: the booth is shut until the Terminus is open, a tap does not take it, a hold does; the board starts at 23:47 and the Tab line reads MINUTES 0/12.', s + e)


def egg_min48(P):
    t, r = P['egg_token'], P['egg_typewriter']
    s = head() + power() + [go('report'), use('report_notoken', 'iwz_q2_report', r), st('m0')] + take_token(P) + [
        {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '0'}, go('report'), use('report_tap', 'iwz_q2_report', r), st('m1'),
        {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, go('report'), use('report_hold', 'iwz_q2_report', r), st('m2')]
    e = [exp('probe:m0.report', 'eq', 'GAS', 'the report says GAS and stays so without the token'), exp('probe:m0.m48', 'eq', 0, 'no minute without the token'),
         exp('probe:m0.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:m1.report', 'eq', 'GAS', 'a tap does not type'),
         exp('probe:m2.report', 'eq', 'CARRIER', 'held Use reprints the report with CARRIER'), exp('probe:m2.m48', 'eq', 1, 'the minute 23:48 is filled'),
         exp('probe:m2.count', 'eq', 1, 'MINUTES 1/12'), exp('probe:m2.now', 'eq', '23:48', 'NOW 23:48'),
         exp('probe:m2.board', 'eq', BOARD0 + '23:48', 'the board shows 047 - DUE 00:00 - NOW 23:48'),
         exp('probe:m2.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_1/12', 'the Tab line')]
    return plan('egg_min48', 'Q2 minute 23:48, the Cordon: the typewriter does nothing without the token, a tap does not type, a hold reprints the report CARRIER; board NOW 23:48.', s + e)


def egg_min49(P, swing=False):
    r = P['egg_ribbon']
    blow = [{'do': 'call', 'fn': 'szegg_swing', 's': 2}] if swing else [{'do': 'call', 'fn': 'szegg_hit', 's': 1}]
    s = head() + power() + [go('ribbon'), {'do': 'call', 'fn': 'szegg_shoot', 's': 1}, st('r0')] + blow + [st('r1')] + take_token(P) + [go('ribbon'), {'do': 'call', 'fn': 'szegg_shoot', 's': 1}, st('r2')] + [
        go('ribbon')] + blow + [st('r3')]
    e = [exp('probe:r0.ribbon', 'eq', 'tied', 'a bullet does not cut the ribbon'), exp('probe:r1.ribbon', 'eq', 'tied', 'a blow without the token does not cut it'),
         exp('probe:r1.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:r2.ribbon', 'eq', 'tied', 'a bullet still does not cut it with the token'),
         exp('probe:r3.ribbon', 'eq', 'cut', 'a melee blow with the token cuts the ribbon'), exp('probe:r3.bunting', 'eq', 'fallen', 'the gala bunting falls'),
         exp('probe:r3.m49', 'eq', 1, 'the minute 23:49 is filled'), exp('probe:r3.count', 'eq', 1, 'MINUTES 1/12'),
         exp('probe:r3.board', 'eq', BOARD0 + '23:49', 'the board shows NOW 23:49')]
    name = 'egg_min49_swing' if swing else 'egg_min49'
    return plan(name, 'Q2 minute 23:49, the Fare Hall: the ribbon is not cut by a bullet or without the token; a melee %s with the token cuts it, the bunting falls, board NOW 23:49.' % ('swing (the swing read)' if swing else 'blow (the damage trigger)'), s + e)


def egg_min51(P):
    l = P['egg_lever']
    s = head() + power() + [go('lever'), use('lever_notoken', 'iwz_q2_lever47', l), st('l0')] + take_token(P) + [
        {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '0'}, go('lever'), use('lever_tap', 'iwz_q2_lever47', l), st('l1'),
        {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1'}, go('lever'), use('lever_hold', 'iwz_q2_lever47', l), st('l2')]
    e = [exp('probe:l0.lever47', 'eq', 'pulled', 'lever 47 stays pulled over without the token'), exp('probe:l0.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:l1.lever47', 'eq', 'pulled', 'a tap does not move it'),
         exp('probe:l2.lever47', 'eq', 'danger', 'held Use sets lever 47 back to danger'), exp('probe:l2.m51', 'eq', 1, 'the minute 23:51 is filled'),
         exp('probe:l2.count', 'eq', 1, 'MINUTES 1/12'), exp('probe:l2.board', 'eq', BOARD0 + '23:51', 'the board shows NOW 23:51')]
    return plan('egg_min51', 'Q2 minute 23:51, the Signal Cabin: lever 47 does not move without the token, a tap does not move it, a hold sets it back to danger; board NOW 23:51.', s + e)


def egg_three(P):
    r, l, w = P['egg_typewriter'], P['egg_lever'], P['egg_ribbon']
    s = head() + power() + take_token(P) + [
        go('lever'), use('lever_hold', 'iwz_q2_lever47', l), st('t1'),
        go('ribbon'), {'do': 'call', 'fn': 'szegg_hit', 's': 1}, st('t2'),
        go('report'), use('report_hold', 'iwz_q2_report', r), st('t3')]
    e = [exp('probe:t1.count', 'eq', 1, 'the first minute (any order)'), exp('probe:t1.now', 'eq', '23:51', 'NOW 23:51'),
         exp('probe:t2.count', 'eq', 2, 'the second'), exp('probe:t2.board', 'eq', BOARD0 + '23:49', 'NOW is the last minute filled'),
         exp('probe:t3.count', 'eq', 3, 'MINUTES 3/12'), exp('probe:t3.order', 'eq', '23:51+23:49+23:48', 'the order they were done in is kept'),
         exp('probe:t3.board', 'eq', BOARD0 + '23:48', 'the board shows NOW 23:48'), exp('probe:t3.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_3/12', 'the Tab line reads 3/12'),
         exp('probe:t3.m48', 'eq', 1, '23:48'), exp('probe:t3.m49', 'eq', 1, '23:49'), exp('probe:t3.m51', 'eq', 1, '23:51'), exp('probe:t3.m50', 'eq', 0, 'the others are not touched')]
    return plan('egg_three', 'Q2 slice 1: the token and the three minutes in the order 23:51, 23:49, 23:48: count 3/12, the order kept, the board and the Tab line.', s + e)


def all_plans(P):
    return [egg_token(P), egg_min48(P), egg_min49(P), egg_min49(P, swing=True), egg_min51(P), egg_three(P)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['plans'])
    ap.add_argument('out')
    ap.add_argument('--layout')
    a = ap.parse_args(argv)
    P = places(a.layout)
    os.makedirs(a.out, exist_ok=True)
    for pl in all_plans(P):
        with open(os.path.join(a.out, pl['name'] + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(pl, f, indent=1)
            f.write('\n')
        print('plan %s: %d steps' % (pl['name'], len(pl['steps'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
