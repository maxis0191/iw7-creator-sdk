"""Station Zero Q2/Q3 (the Thirteen Minutes, slices 1 and 2): the headless Forge plans of modules/egg.gsc.

  sz_egg_plans.py emit <out>                              write cp_iwz_egg.gsc (the module with the markers below filled in) to <out>: it runs as a server custom script on a built map
  sz_egg_plans.py batch <out> --usermap <folder> --module <cp_iwz_egg.gsc> --library-dir <folder>   write batch.json (every plan one row, the module passed as a file)
  sz_egg_plans.py plans <out> [--layout <layout.json>]    write the plans to <out> (the film's plans/egg/ folder):
      egg_token       the Zero token: the booth refuses before the Terminus is open, then the token is taken (hold Use; a tap does not take it)
      egg_min48       23:48 the Cordon: the report reprints CARRIER (needs the token, a hold, not a tap), board NOW 23:48
      egg_min49       23:49 the Fare Hall: the ribbon (a bullet does not cut it, a melee swing does, only with the token), board NOW 23:49
      egg_min51       23:51 the Signal Cabin: lever 47 set back to danger (needs the token and the road), board NOW 23:51
      egg_three       the token and the three minutes in the order 23:51, 23:49, 23:48 (any order): count 3/12, the order kept, the board and the Tab line
      egg_min50       23:50 the Arcade: the hatch takes the skate key (needs the token, a hold), board NOW 23:50
      egg_min52       23:52 the Police Post: Pell's punch on the desk (stand-in for the Inspector), board NOW 23:52
      egg_min53       23:53 the Car Barn: the pay phone rings only on a round's last zombie (lab dvar); lift, listen 3 s, hang up
      egg_min54       23:54 the Converter Hall: G-2's tag taken, pinned on the bypass breaker, the bypass lamps dark
      egg_all7        the token and all seven minutes in a mixed order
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
    'egg_hatch': [-1400.0, 4296.0, 0.0],              # Heel & Key's counter front (y 4300 is the stall clip's face): in front of the clip, 90 east of the marksman buy
    'egg_punch': [1648.0, 4162.0, 0.0],               # the duty desk (x 1624..1656, y 4082..4178, top 35), north end, clear of the typewriter and the clipboard
    'egg_phone': [5090.0, 2183.0, -320.0],            # the foreman's glass office, north wall (inner face y 2184), west of the desk
    'egg_g2tag': [3520.0, 2930.0, -320.0],            # G-2's east end (its clip ends at x 3516)
    'egg_bypass': [4146.0, 2750.0, -320.0],           # switchboard panel 8 (y 2720..2780) on the east wall
}
YAWS = {'egg_token': 270, 'egg_typewriter': 270, 'egg_ribbon': 0, 'egg_lever': 270, 'egg_hatch': 270, 'egg_punch': 0, 'egg_phone': 270, 'egg_g2tag': 0, 'egg_bypass': 180}
ZONES = {'egg_token': 'fare_hall', 'egg_typewriter': 'cordon', 'egg_ribbon': 'fare_hall', 'egg_lever': 'signal_cabin', 'egg_hatch': 'arcade', 'egg_punch': 'police_post', 'egg_phone': 'car_barn',
         'egg_g2tag': 'converter_hall', 'egg_bypass': 'converter_hall'}
BOARD0 = '047_-_DUE_00:00_-_NOW_'      # a probe has no spaces: the board's spaces are written "_"


def places(layout=None):
    out = dict((k, list(v)) for k, v in DEFAULTS.items())
    if layout:
        lay = json.load(open(layout, encoding='utf-8'))
        for m in lay.get('markers', []):
            if m.get('kind') in out and m.get('origin') is not None:
                out[m['kind']] = [round(float(c), 1) for c in m['origin']]
    return out


def markers(P):
    return [{'kind': k, 'id': '', 'zone': ZONES[k], 'origin': P[k], 'yaw': YAWS[k]} for k in sorted(P)]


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
            {'do': 'dvar', 'name': 'iwz_test_melee', 'value': '0'}, {'do': 'dvar', 'name': 'iwz_test_lastzombie', 'value': '0'}]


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


def egg_min49(P):
    r = P['egg_ribbon']
    blow = [{'do': 'call', 'fn': 'szegg_swing', 's': 2}]       # the swing read: a dodamage on the rope model raises no damage event in the game (measured 3 Dec 2026)
    s = head() + power() + [go('ribbon'), {'do': 'call', 'fn': 'szegg_shoot', 's': 1}, st('r0')] + blow + [st('r1')] + take_token(P) + [go('ribbon'), {'do': 'call', 'fn': 'szegg_shoot', 's': 1}, st('r2')] + [
        go('ribbon')] + blow + [st('r3')]
    e = [exp('probe:r0.ribbon', 'eq', 'tied', 'a bullet does not cut the ribbon'), exp('probe:r1.ribbon', 'eq', 'tied', 'a blow without the token does not cut it'),
         exp('probe:r1.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:r2.ribbon', 'eq', 'tied', 'a bullet still does not cut it with the token'),
         exp('probe:r3.ribbon', 'eq', 'cut', 'a melee blow with the token cuts the ribbon'), exp('probe:r3.bunting', 'eq', 'fallen', 'the gala bunting falls'),
         exp('probe:r0.ribparts', 'eq', 4, 'the ribbon is four script models across the gate'), exp('probe:r0.ribdown', 'eq', 0, 'the ribbon hangs from the posts'),
         exp('probe:r0.buntz', 'ge', 100, 'the gala bunting hangs above the gate'), exp('probe:r2.ribdown', 'eq', 0, 'a bullet moves nothing'),
         exp('probe:r3.ribdown', 'eq', 4, 'the cut drops all four pieces to the floor (read from the entities)'), exp('probe:r3.buntz', 'le', 60, 'the bunting came down'),
         exp('probe:r3.m49', 'eq', 1, 'the minute 23:49 is filled'), exp('probe:r3.count', 'eq', 1, 'MINUTES 1/12'),
         exp('probe:r3.board', 'eq', BOARD0 + '23:49', 'the board shows NOW 23:49')]
    return plan('egg_min49', 'Q2 minute 23:49, the Fare Hall: the ribbon is not cut by a bullet or without the token; a melee swing (read as the zero stud is) with the token cuts it, the bunting falls, board NOW 23:49.', s + e)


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
        go('ribbon'), {'do': 'call', 'fn': 'szegg_swing', 's': 2}, st('t2'),
        go('report'), use('report_hold', 'iwz_q2_report', r), st('t3')]
    e = [exp('probe:t1.count', 'eq', 1, 'the first minute (any order)'), exp('probe:t1.now', 'eq', '23:51', 'NOW 23:51'),
         exp('probe:t2.count', 'eq', 2, 'the second'), exp('probe:t2.board', 'eq', BOARD0 + '23:49', 'NOW is the last minute filled'),
         exp('probe:t3.count', 'eq', 3, 'MINUTES 3/12'), exp('probe:t3.order', 'eq', '23:51+23:49+23:48', 'the order they were done in is kept'),
         exp('probe:t3.board', 'eq', BOARD0 + '23:48', 'the board shows NOW 23:48'), exp('probe:t3.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_3/12', 'the Tab line reads 3/12'),
         exp('probe:t3.m48', 'eq', 1, '23:48'), exp('probe:t3.m49', 'eq', 1, '23:49'), exp('probe:t3.m51', 'eq', 1, '23:51'), exp('probe:t3.m50', 'eq', 0, 'the others are not touched')]
    return plan('egg_three', 'Q2 slice 1: the token and the three minutes in the order 23:51, 23:49, 23:48: count 3/12, the order kept, the board and the Tab line.', s + e)


def hold(v):
    return {'do': 'dvar', 'name': 'iwz_test_hold', 'value': '1' if v else '0'}


def last(v):
    return {'do': 'dvar', 'name': 'iwz_test_lastzombie', 'value': '1' if v else '0'}


def min50_steps(P, tag='h'):
    h = P['egg_hatch']
    return [hold(1), go('hatch'), use('hatch_hold', 'iwz_q2_hatch', h), st(tag)]


def egg_min50(P):
    h = P['egg_hatch']
    s = head() + power() + [go('hatch'), use('hatch_notoken', 'iwz_q2_hatch', h), st('h0')] + take_token(P) + [
        hold(0), go('hatch'), use('hatch_tap', 'iwz_q2_hatch', h), st('h1'), hold(1), go('hatch'), use('hatch_hold', 'iwz_q2_hatch', h), st('h2')]
    e = [exp('probe:h0.key', 'eq', 'unclaimed', 'the hatch refuses without the token'), exp('probe:h0.refused', 'ge', 1, 'the refusal is counted'), exp('probe:h0.has_hatch', 'eq', 1, 'the key is placed'),
         exp('probe:h0.keyvis', 'eq', 1, 'the tagged key waits in its tray'),
         exp('probe:h1.key', 'eq', 'unclaimed', 'a tap does not hand it in'), exp('probe:h1.keyvis', 'eq', 1, 'the key is still in the tray'),
         exp('probe:h2.key', 'eq', 'handed', 'a hold hands the key into the hatch'), exp('probe:h2.keyvis', 'eq', 0, 'the key went into the hatch and is hidden'),
         exp('probe:h2.m50', 'eq', 1, 'the minute 23:50 is filled'), exp('probe:h2.count', 'eq', 1, 'MINUTES 1/12'), exp('probe:h2.now', 'eq', '23:50', 'NOW 23:50'),
         exp('probe:h2.board', 'eq', BOARD0 + '23:50', 'the board shows NOW 23:50'), exp('probe:h2.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_1/12', 'the Tab line')]
    return plan('egg_min50', 'Q3 minute 23:50, the Arcade: the lost property hatch does nothing without the token, a tap does not hand the key in, a hold does; the key leaves its tray; board NOW 23:50.', s + e)


def egg_min52(P):
    u = P['egg_punch']
    s = head() + power() + [go('punch'), use('punch_notoken', 'iwz_q2_punch', u), st('u0')] + take_token(P) + [
        hold(0), go('punch'), use('punch_tap', 'iwz_q2_punch', u), st('u1'), hold(1), go('punch'), use('punch_hold', 'iwz_q2_punch', u), st('u2')]
    e = [exp('probe:u0.punch', 'eq', 'loose', 'the punch lies on the desk and does nothing without the token'), exp('probe:u0.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:u0.has_punch', 'eq', 1, 'the punch is placed'),
         exp('probe:u1.punch', 'eq', 'loose', 'a tap does not punch'),
         exp('probe:u2.punch', 'eq', 'punched', 'a hold punches the token'), exp('probe:u2.m52', 'eq', 1, 'the minute 23:52 is filled'), exp('probe:u2.count', 'eq', 1, 'MINUTES 1/12'),
         exp('probe:u2.board', 'eq', BOARD0 + '23:52', 'the board shows NOW 23:52'), exp('probe:u2.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_1/12', 'the Tab line')]
    return plan('egg_min52', "Q3 minute 23:52, the Police Post: Pell's punch lies on the duty desk (a stand-in: the Inspector boss does not exist); needs the token and a hold; board NOW 23:52.", s + e)


def phone_steps(P, tag):
    """the whole call: ring on the last zombie, lift, listen 3 s, hang up; probes tag+'a' (ringing), tag+'b' (heard), tag+'c' (done)"""
    f = P['egg_phone']
    return [last(1), {'do': 'wait', 's': 1.5}, last(0), st(tag + 'a'), go('phone'), use('phone_lift', 'iwz_q2_phone', f, s=5), st(tag + 'b'), use('phone_hang', 'iwz_q2_phone', f), st(tag + 'c')]


def egg_min53(P):
    f = P['egg_phone']
    s = head() + power() + [last(1), {'do': 'wait', 's': 1.5}, last(0), st('p0')] + take_token(P) + [
        go('phone'), use('phone_dead', 'iwz_q2_phone', f), st('p1'), hold(0)] + [last(1), {'do': 'wait', 's': 1.5}, last(0), st('p2'), go('phone'), use('phone_tap', 'iwz_q2_phone', f), st('p3'), hold(1),
        use('phone_lift', 'iwz_q2_phone', f, s=5), st('p4'), use('phone_hang', 'iwz_q2_phone', f), st('p5')]
    e = [exp('probe:p0.rings', 'eq', 0, 'the phone does not ring without the token even on a last zombie'), exp('probe:p0.phone', 'eq', 'silent', 'silent'), exp('probe:p0.has_phone', 'eq', 1, 'the pay phone is placed'),
         exp('probe:p1.phone', 'eq', 'silent', 'on a normal round the line is dead'), exp('probe:p1.rings', 'eq', 0, 'no ring'), exp('probe:p1.refused', 'ge', 1, 'using the dead line is refused'),
         exp('probe:p2.phone', 'eq', 'ringing', 'it rings on the round\'s last zombie'), exp('probe:p2.rings', 'eq', 1, 'one ring'),
         exp('probe:p3.phone', 'eq', 'ringing', 'a tap does not lift it'),
         exp('probe:p4.phone', 'eq', 'heard', 'lifted and listened to for 3 s'), exp('probe:p4.listened', 'eq', 1, 'the call was heard out'), exp('probe:p4.m53', 'eq', 0, 'not done until it is hung up'),
         exp('probe:p5.phone', 'eq', 'done', 'hung up'), exp('probe:p5.m53', 'eq', 1, 'the minute 23:53 is filled'), exp('probe:p5.count', 'eq', 1, 'MINUTES 1/12'),
         exp('probe:p5.board', 'eq', BOARD0 + '23:53', 'the board shows NOW 23:53'), exp('probe:p5.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_1/12', 'the Tab line')]
    return plan('egg_min53', "Q3 minute 23:53, the Car Barn: the foreman's pay phone is dead on a normal round and rings only on a round's last zombie (a lab dvar answers for the round); lift, listen 3 s, hang up; board NOW 23:53.", s + e)


def egg_min54(P):
    t, b = P['egg_g2tag'], P['egg_bypass']
    s = head() + power() + [go('tag'), use('tag_notoken', 'iwz_q2_g2tag', t), st('b0')] + take_token(P) + [
        go('breaker'), use('breaker_notag', 'iwz_q2_breaker', b), st('b1'), hold(0), go('tag'), use('tag_tap', 'iwz_q2_g2tag', t), st('b2'), hold(1), go('tag'), use('tag_hold', 'iwz_q2_g2tag', t), st('b3'),
        go('breaker'), use('breaker_hold', 'iwz_q2_breaker', b, s=4), st('b4')]
    e = [exp('probe:b0.tag', 'eq', 'g2', 'the tag stays on G-2 without the token'), exp('probe:b0.has_tag', 'eq', 1, 'the tag is placed'), exp('probe:b0.has_breaker', 'eq', 1, 'the breaker is placed'),
         exp('probe:b0.lit', 'eq', 3, 'three bypass lamps are lit'), exp('probe:b0.bypass', 'eq', 'live', 'the bypass is live'),
         exp('probe:b1.bypass', 'eq', 'live', 'the breaker needs the tag first'), exp('probe:b1.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:b2.tag', 'eq', 'g2', 'a tap does not take the tag'),
         exp('probe:b3.tag', 'eq', 'carried', 'a hold takes the tag off G-2'), exp('probe:b3.m54', 'eq', 0, 'not done until it is pinned'),
         exp('probe:b4.tag', 'eq', 'breaker', 'the tag is pinned on the bypass breaker'), exp('probe:b4.bypass', 'eq', 'dark', 'the bypass feed is isolated'), exp('probe:b4.lit', 'eq', 0, 'the bypass lamps are dark'),
         exp('probe:b4.m54', 'eq', 1, 'the minute 23:54 is filled'), exp('probe:b4.count', 'eq', 1, 'MINUTES 1/12'),
         exp('probe:b4.board', 'eq', BOARD0 + '23:54', 'the board shows NOW 23:54'), exp('probe:b4.tab', 'eq', 'ZERO_TOKEN_-_MINUTES_1/12', 'the Tab line')]
    return plan('egg_min54', "Q3 minute 23:54, the Converter Hall: G-2's tag is taken (hold), the breaker refuses without it, the tag is pinned on the bypass breaker and the bypass lamps go dark; board NOW 23:54.", s + e)


def egg_all7(P):
    r, l, w, h, u, f, t, b = P['egg_typewriter'], P['egg_lever'], P['egg_ribbon'], P['egg_hatch'], P['egg_punch'], P['egg_phone'], P['egg_g2tag'], P['egg_bypass']
    s = head() + power() + take_token(P) + [
        go('tag'), use('tag_hold', 'iwz_q2_g2tag', t), go('breaker'), use('breaker_hold', 'iwz_q2_breaker', b, s=4), st('a1'),
        go('hatch'), use('hatch_hold', 'iwz_q2_hatch', h), st('a2')] + phone_steps(P, 'ph') + [st('a3'),
        go('ribbon'), {'do': 'call', 'fn': 'szegg_swing', 's': 2}, st('a4'),
        go('punch'), use('punch_hold', 'iwz_q2_punch', u), st('a5'),
        go('report'), use('report_hold', 'iwz_q2_report', r), st('a6'),
        go('lever'), use('lever_hold', 'iwz_q2_lever47', l), st('a7')]
    order = ['23:54', '23:50', '23:53', '23:49', '23:52', '23:48', '23:51']
    e = []
    for i, lab in enumerate(order):
        n = 'a%d' % (i + 1)
        e += [exp('probe:%s.count' % n, 'eq', i + 1, 'the minute %d of 7 (mixed order)' % (i + 1)), exp('probe:%s.now' % n, 'eq', lab, 'NOW ' + lab),
              exp('probe:%s.board' % n, 'eq', BOARD0 + lab, 'the board shows NOW ' + lab), exp('probe:%s.tab' % n, 'eq', 'ZERO_TOKEN_-_MINUTES_%d/12' % (i + 1), 'the Tab line reads %d/12' % (i + 1)),
              exp('probe:%s.m%s' % (n, lab[3:5]), 'eq', 1, lab + ' is filled')]
    e += [exp('probe:a7.order', 'eq', '+'.join(order), 'the order they were done in is kept'), exp('probe:a7.refused', 'eq', 0, 'nothing was refused on the way'),
          exp('probe:a7.ribdown', 'eq', 4, 'the ribbon lies on the floor'), exp('probe:a7.keyvis', 'eq', 0, 'the key is in the hatch'), exp('probe:a7.lit', 'eq', 0, 'the bypass lamps are dark'),
          exp('probe:a7.phone', 'eq', 'done', 'the phone is hung up'), exp('probe:a7.m55', 'eq', 0, 'the slice-3 minutes are not touched'), exp('probe:a7.m59', 'eq', 0, '23:59 is not touched')]
    return plan('egg_all7', 'Q3: the token and all seven minutes in the mixed order 23:54, 23:50, 23:53, 23:49, 23:52, 23:48, 23:51: count n after each, the board NOW, the Tab line and the order kept.', s + e)


def all_plans(P):
    return [egg_token(P), egg_min48(P), egg_min49(P), egg_min50(P), egg_min51(P), egg_min52(P), egg_min53(P), egg_min54(P), egg_three(P), egg_all7(P)]


def emit_module(out, P):
    """cp_iwz_egg.gsc: the module with the marker table filled (sz_modules.emit), the file a server custom script runs on a built map"""
    import sz_modules
    os.makedirs(out, exist_ok=True)
    sz_modules.emit(out, markers(P), [], MAP, only=['egg'])
    return os.path.join(out, MAP + '_egg.gsc')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['plans', 'emit', 'batch'])
    ap.add_argument('out')
    ap.add_argument('--layout')
    ap.add_argument('--usermap')
    ap.add_argument('--module')
    ap.add_argument('--library-dir', dest='library_dir')
    a = ap.parse_args(argv)
    P = places(a.layout)
    if a.cmd == 'emit':
        print(emit_module(a.out, P))
        return 0
    os.makedirs(a.out, exist_ok=True)
    if a.cmd == 'batch':
        runs = []
        for pl in all_plans(P):
            pf = os.path.join(a.out, pl['name'] + '.json')
            row = {'name': pl['name'], 'plan': pf.replace('\\', '/'), 'usermap': a.usermap.replace('\\', '/'), 'library_dir': a.library_dir.replace('\\', '/'),
                   'files': [[a.module.replace('\\', '/'), 'iw7-mod/custom_scripts/cp/' + MAP + '_egg.gsc']]}
            runs.append(row)
        with open(os.path.join(a.out, 'batch.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'schema': 'iw7.gamelab-batch/1', 'runs': runs}, f, indent=1)
            f.write('\n')
        print('batch %d runs' % len(runs))
    for pl in all_plans(P):
        with open(os.path.join(a.out, pl['name'] + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(pl, f, indent=1)
            f.write('\n')
        print('plan %s: %d steps' % (pl['name'], len(pl['steps'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
