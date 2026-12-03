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
      egg_min55       23:55 the Exchange: the core card (from 23:56) seated in the ZERO CORE bay, the printer tears off the manifest (sheets drop)
      egg_min56       23:56 Shelter 7: the warden's log signed ALL CLEAR, the drawer slides out, the core card is taken (a carried item)
      egg_min57       23:57 the Boneyard: the Kings' cyan can taken, the crown on car 6 finished (three painted pieces appear)
      egg_min58       23:58 Bellows Vault: power on, the six stops in the stand-in order, the Departure Note, the blower lamps light
      egg_min59       23:59 the Parlour: capsule No. 12, every living player claims a number, the lid turns, Strand's eighth tape is taken
      egg_min00       00:00 the Terminus: run 047, fare validation, arrival, reward, the quiet round and the next service board
      egg_all12       the token and all twelve minutes in a mixed order (23:56 before 23:55)
      egg_pages       Vayle's six notebook pages: read without the token, a tap reads nothing, a page counts once, all six -> FOUND PAGES 6/6, the Note is not played by them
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
    # slice 3 (Q4); each snapped to the film's real geometry (the cards' coordinates differ: see the report)
    'egg_log': [-3770.0, 3770.0, -96.0],              # the warden's steel desk (the radio table, x -3790..-3750, y 3740..3800, top z -65), floor point
    'egg_core': [3549.0, 3595.0, -320.0],             # row 3 segment 1's middle rack (x 3549..3571), its west front, the empty bay z -286..-258
    'egg_printer': [4040.0, 3878.0, -320.0],          # the line printer's output slot (south face), print room
    'egg_can': [-3052.0, 2514.0, -384.0],             # the stash's footlocker lid (z +21), north-east corner of the camp
    'egg_crown': [3330.0, 1421.0, -226.0],            # car 6's door side (south skin y 1421), beside the door bay
    'egg_organ': [-4180.0, 3406.0, -384.0],           # the organ console's clip face is y 3408: the use points stand 2 in front of it (the keyboard is y 3410..3434, x -4230..-4130)
    'egg_blower': [-4302.0, 3000.0, -110.0],          # the blower drum's east face (x -4308), over its middle
    'egg_capsule': [-3706.0, 3170.0, -384.0],         # capsule No. 12's room side (the pill at x -3738, y 3094..3246, z -328)
}
YAWS = {'egg_token': 270, 'egg_typewriter': 270, 'egg_ribbon': 0, 'egg_lever': 270, 'egg_hatch': 270, 'egg_punch': 0, 'egg_phone': 270, 'egg_g2tag': 0, 'egg_bypass': 180,
         'egg_log': 0, 'egg_core': 180, 'egg_printer': 270, 'egg_can': 270, 'egg_crown': 270, 'egg_organ': 270, 'egg_blower': 0, 'egg_capsule': 0}
ZONES = {'egg_token': 'fare_hall', 'egg_typewriter': 'cordon', 'egg_ribbon': 'fare_hall', 'egg_lever': 'signal_cabin', 'egg_hatch': 'arcade', 'egg_punch': 'police_post', 'egg_phone': 'car_barn',
         'egg_g2tag': 'converter_hall', 'egg_bypass': 'converter_hall', 'egg_log': 'shelter7', 'egg_core': 'exchange', 'egg_printer': 'exchange', 'egg_can': 'boneyard', 'egg_crown': 'tunnel_e',
         'egg_organ': 'vault', 'egg_blower': 'vault', 'egg_capsule': 'parlour'}
# Vayle's six notebook pages: one marker kind (vayle_page) with six names; the read points are the film's (station_zero/film/vayle_pages.py), keyed 'vayle_page_<n>' in a places dict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'station_zero', 'film'))
import vayle_pages as VP  # noqa: E402
PAGES = {'vayle_page_%d' % n: (list(VP.read_point(n)), VP.marker_yaw(n), VP.PLACES[n]['zone']) for n in range(1, 7)}
BOARD0 = '047_-_DUE_00:00_-_NOW_'      # a probe has no spaces: the board's spaces are written "_"


def places(layout=None):
    out = dict((k, list(v)) for k, v in DEFAULTS.items())
    out.update((k, list(v[0])) for k, v in PAGES.items())
    if layout:
        with open(layout, encoding='utf-8') as f:
            lay = json.load(f)
        for m in lay.get('markers', []):
            if m.get('origin') is None:
                continue
            k = m.get('id') if m.get('kind') == 'vayle_page' else m.get('kind')
            if k in out:
                out[k] = [round(float(c), 1) for c in m['origin']]
    return out


def markers(P):
    rows = []
    for k in sorted(P):
        if k in PAGES:
            rows.append({'kind': 'vayle_page', 'id': k, 'zone': PAGES[k][2], 'origin': P[k], 'yaw': PAGES[k][1]})
        else:
            rows.append({'kind': k, 'id': '', 'zone': ZONES[k], 'origin': P[k], 'yaw': YAWS[k]})
    return rows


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


STOPSEQ = VP.STOPSEQ                    # the order of the six stops (modules/egg.gsc q.stopseq): each notebook page's margin mark (vayle_pages.MARKS) gives its knob's place


def pick(who, name, P, key, s=2):
    """walk to an object and use it: go + use (the use step fires the object's trigger)"""
    return [go(who), use(name, TARGET[who], P[key], s)]


TARGET = {'page%d' % _n: 'iwz_q2_page%d' % _n for _n in range(1, 7)}
TARGET.update({'token': 'iwz_q2_token', 'log': 'iwz_q2_log', 'card': 'iwz_q2_corecard', 'core': 'iwz_q2_core', 'can': 'iwz_q2_can', 'crown': 'iwz_q2_crown', 'play': 'iwz_q2_play', 'capsule': 'iwz_q2_capsule',
          'tape': 'iwz_q2_tape'})
for _k in range(1, 7):
    TARGET['stop%d' % _k] = 'iwz_q2_stop%d' % _k
PLACE = {'page%d' % _n: 'vayle_page_%d' % _n for _n in range(1, 7)}
PLACE.update({'log': 'egg_log', 'card': 'egg_log', 'core': 'egg_core', 'can': 'egg_can', 'crown': 'egg_crown', 'play': 'egg_organ', 'capsule': 'egg_capsule', 'tape': 'egg_capsule'})
for _k in range(1, 7):
    PLACE['stop%d' % _k] = 'egg_organ'


def act(who, name, P, s=2):
    return [go(who), use(name, TARGET[who], P[PLACE[who]], s)]


def wait(s):
    return {'do': 'wait', 's': s}


def log_steps(P, tag):
    """sign the log (a hold), wait for the drawer, take the core card: probes tag+'a' (signed, drawer sliding), tag+'b' (the card carried)"""
    return [hold(1)] + act('log', 'log_hold', P) + [wait(2), st(tag + 'a')] + act('card', 'card_hold', P) + [st(tag + 'b')]


def core_steps(P, tag):
    return [hold(1)] + act('core', 'core_hold', P) + [wait(3), st(tag)]


def can_steps(P, tag):
    """take the can, finish the crown: probes tag+'a' (can carried), tag+'b' (crown done)"""
    return [hold(1)] + act('can', 'can_hold', P) + [st(tag + 'a')] + act('crown', 'crown_hold', P, s=4) + [wait(1.5), st(tag + 'b')]


def vault_steps(P, tag):
    """the six stops in the stand-in order and the Note: probes tag+'a' (six set), tag+'b' (the Note played, the blower lamps lit)"""
    steps = [hold(1)]
    for k in STOPSEQ:
        steps += act('stop%d' % k, 'stop%d' % k, P, s=1)
    steps += [st(tag + 'a')] + act('play', 'play_hold', P) + [wait(2), st(tag + 'b')]
    return steps


def capsule_steps(P, tag):
    """claim the number, the lid opens, take the tape: probes tag+'a' (lid open, tape inside), tag+'b' (tape taken)"""
    return [hold(1)] + act('capsule', 'capsule_hold', P, s=3) + [wait(3), st(tag + 'a')] + act('tape', 'tape_hold', P) + [st(tag + 'b')]


def minute_expect(n, p, lab, count, order=None):
    e = [exp('probe:%s.m%s' % (p, lab[3:5]), 'eq', 1, lab + ' is filled'), exp('probe:%s.count' % p, 'eq', count, 'MINUTES %d/12' % count),
         exp('probe:%s.now' % p, 'eq', lab, 'NOW ' + lab)]
    if count == 12:
        e += [exp('probe:%s.board' % p, 'eq', '047_-_DUE_00:00_-_TERMINUS', 'the board directs the team to Terminus'),
              exp('probe:%s.tab' % p, 'eq', '00:00_TERMINUS:_BOARDING', 'the Tab line shows boarding')]
    else:
        e += [exp('probe:%s.board' % p, 'eq', BOARD0 + lab, 'the board shows NOW ' + lab),
              exp('probe:%s.tab' % p, 'eq', 'ZERO_TOKEN_-_MINUTES_%d/12' % count, 'the Tab line reads %d/12' % count)]
    if order:
        e.append(exp('probe:%s.order' % p, 'eq', order, 'the order they were done in is kept'))
    return e


def egg_min56(P):
    s = head() + power() + act('log', 'log_notoken', P) + [st('g0')] + take_token(P) + [hold(0)] + act('log', 'log_tap', P) + [st('g1'), hold(1)] + act('log', 'log_hold', P) + [wait(2), st('g2')] + act('card', 'card_hold', P) + [st('g3')]
    e = [exp('probe:g0.log', 'eq', 'standing', 'the log stands by without the token'), exp('probe:g0.refused', 'ge', 1, 'the refusal is counted'), exp('probe:g0.has_log', 'eq', 1, 'the log is placed'),
         exp('probe:g0.drawer', 'eq', 'shut', 'the drawer is shut'), exp('probe:g0.drawout', 'eq', 0, 'the drawer tray has not moved'), exp('probe:g0.pagevis', 'eq', 0, 'no signed page yet'),
         exp('probe:g1.log', 'eq', 'standing', 'a tap does not sign'), exp('probe:g1.drawer', 'eq', 'shut', 'a tap does not open the drawer'),
         exp('probe:g2.log', 'eq', 'clear', 'a hold signs ALL CLEAR'), exp('probe:g2.pagevis', 'eq', 1, 'the signed page lies on the ledger'),
         exp('probe:g2.drawer', 'eq', 'open', 'the drawer slides out'), exp('probe:g2.drawout', 'eq', 26, 'the tray is 26 out (read from the entity)'), exp('probe:g2.cardvis', 'eq', 1, 'the core card lies in the drawer'),
         exp('probe:g2.card', 'eq', 'found', 'the card waits to be taken'), exp('probe:g3.card', 'eq', 'carried', 'a hold takes the card (a carried item)'), exp('probe:g3.items', 'eq', 'ZERO_CORE_CARD', 'the Tab screen lists the core card')]
    e += minute_expect(56, 'g2', '23:56', 1, '23:56')
    return plan('egg_min56', 'Q4 minute 23:56, Shelter 7: the warden\'s log is not signed without the token or by a tap; a hold signs ALL CLEAR, the drawer slides out with the core card, the card is taken and listed on the Tab; board NOW 23:56.', s + e)


def egg_min55(P):
    s = head() + power() + act('core', 'core_notoken', P) + [st('c0')] + take_token(P) + act('core', 'core_nocard', P) + [st('c1')] + log_steps(P, 'c2') + [hold(0)] + act('core', 'core_tap', P) + [st('c3')] + core_steps(P, 'c4')
    e = [exp('probe:c0.core', 'eq', 'empty', 'the bay stays empty without the token'), exp('probe:c0.has_core', 'eq', 1, 'the bay is placed'), exp('probe:c0.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:c1.core', 'eq', 'empty', 'without the card the bay refuses'), exp('probe:c1.card', 'eq', 'none', 'no card yet'), exp('probe:c1.refused', 'ge', 2, 'the second refusal is counted'),
         exp('probe:c1.manifest', 'eq', 'attached', 'the manifest is still on the printer'), exp('probe:c1.sheetsout', 'eq', 0, 'no sheet moved'),
         exp('probe:c2b.card', 'eq', 'carried', 'the card from 23:56 is carried'),
         exp('probe:c3.core', 'eq', 'empty', 'a tap does not seat the card'), exp('probe:c3.seatvis', 'eq', 0, 'no card in the bay'),
         exp('probe:c4.core', 'eq', 'seated', 'a hold seats the core card'), exp('probe:c4.seatvis', 'eq', 1, 'the card shows in the bay'), exp('probe:c4.card', 'eq', 'seated', 'the card is no longer carried'),
         exp('probe:c4.items', 'eq', 'none', 'nothing is carried any more'), exp('probe:c4.manifest', 'eq', 'torn', 'the printer tore off the manifest'),
         exp('probe:c4.sheetsout', 'eq', 3, 'three manifest sheets left the slot and fell (read from the entities)')]
    e += minute_expect(55, 'c4', '23:55', 2, '23:56+23:55')
    return plan('egg_min55', 'Q4 minute 23:55, the Exchange: the bay refuses without the token and without the core card of 23:56; a tap does not seat; a hold seats the card and the printer tears off the manifest (sheets drop); board NOW 23:55 after 23:56.', s + e)


def egg_min57(P):
    s = head() + power() + act('can', 'can_notoken', P) + [st('k0')] + take_token(P) + act('crown', 'crown_nocan', P) + [st('k1'), hold(0)] + act('can', 'can_tap', P) + [st('k2')] + can_steps(P, 'k3')
    e = [exp('probe:k0.can', 'eq', 'stash', 'the can stays in the stash without the token'), exp('probe:k0.has_can', 'eq', 1, 'the can is placed'), exp('probe:k0.has_crown', 'eq', 1, 'the crown is placed'),
         exp('probe:k0.refused', 'ge', 1, 'the refusal is counted'), exp('probe:k0.crownparts', 'eq', 3, 'the crown is three pieces'), exp('probe:k0.crownshown', 'eq', 0, 'none shown yet'),
         exp('probe:k1.crown', 'eq', 'stencil', 'without the can the crown stays a stencil'), exp('probe:k1.refused', 'ge', 2, 'the second refusal is counted'),
         exp('probe:k2.can', 'eq', 'stash', 'a tap does not take the can'),
         exp('probe:k3a.can', 'eq', 'carried', 'a hold takes the can'), exp('probe:k3a.items', 'eq', 'KINGS\'_CYAN_PAINT_CAN', 'the Tab screen lists the can'), exp('probe:k3a.m57', 'eq', 0, 'not done until the crown is finished'),
         exp('probe:k3b.crown', 'eq', 'done', 'the crown is finished'), exp('probe:k3b.crownshown', 'eq', 3, 'all three painted pieces are shown'), exp('probe:k3b.can', 'eq', 'used', 'the can is spent'),
         exp('probe:k3b.items', 'eq', 'none', 'nothing carried')]
    e += minute_expect(57, 'k3b', '23:57', 1, '23:57')
    return plan('egg_min57', 'Q4 minute 23:57, the Boneyard: the can needs the token and a hold; the crown on car 6 needs the can; the painted pieces appear; board NOW 23:57.', s + e)


def egg_min58(P):
    o = P['egg_organ']
    s = head() + power() + act('stop4', 'stop_notoken', P, s=1) + [st('v0')] + take_token(P) + act('play', 'play_early', P) + [st('v1'), hold(1)] + act('stop1', 'stop_wrong', P, s=1) + [st('v2')] + act('stop4', 'stop_first', P, s=1) + [st('v3')] + act('stop4', 'stop_again', P, s=1) + [st('v4')] + vault_steps(P, 'v5')
    e = [exp('probe:v0.stops', 'eq', 0, 'no stop is set without the token'), exp('probe:v0.has_stops', 'eq', 6, 'six stops are placed'), exp('probe:v0.has_play', 'eq', 1, 'the play key is placed'),
         exp('probe:v0.blowlamps', 'eq', 3, 'three blower lamps'), exp('probe:v0.blowlit', 'eq', 0, 'the blower lamps are dark'), exp('probe:v0.refused', 'ge', 1, 'the refusal is counted'),
         exp('probe:v1.note', 'eq', 'unplayed', 'the Note does not play with no stops set'), exp('probe:v1.refused', 'ge', 2, 'the second refusal is counted'),
         exp('probe:v2.stops', 'eq', 0, 'a wrong first stop sets nothing'), exp('probe:v2.stopfails', 'eq', 1, 'the wrong stop is counted'),
         exp('probe:v3.stops', 'eq', 1, 'the right first stop (4) takes'), exp('probe:v4.stops', 'eq', 1, 'a set stop is not set twice'),
         exp('probe:v5a.stops', 'eq', 6, 'six stops set in the stand-in order 4 2 6 1 5 3'), exp('probe:v5a.m58', 'eq', 0, 'not done until the Note is played'),
         exp('probe:v5b.note', 'eq', 'played', 'the Departure Note is played'), exp('probe:v5b.blowlit', 'eq', 3, 'the blower lamps are lit (the visible change in the vault)'), exp('probe:v5b.blower', 'eq', 'breathing', 'the blower breathes')]
    e += minute_expect(58, 'v5b', '23:58', 1, '23:58')
    return plan('egg_min58', 'Q4 minute 23:58, Bellows Vault: with power on the six stops are set in the stand-in order (a wrong stop resets, nothing without the token), then the Note is played and the blower lamps light; board NOW 23:58.', s + e)


def egg_min59(P):
    s = head() + power() + act('capsule', 'cap_notoken', P) + [st('z0')] + take_token(P) + [hold(0)] + act('capsule', 'cap_tap', P) + [st('z1')] + capsule_steps(P, 'z2')
    e = [exp('probe:z0.capsule', 'eq', 'sealed', 'the capsule stays sealed without the token'), exp('probe:z0.has_capsule', 'eq', 1, 'the capsule is placed'), exp('probe:z0.has_tape', 'eq', 1, 'the tape is placed'),
         exp('probe:z0.refused', 'ge', 1, 'the refusal is counted'), exp('probe:z0.tapevis', 'eq', 0, 'the tape is not shown'),
         exp('probe:z1.claimed', 'eq', 0, 'a tap does not claim a number'), exp('probe:z1.capsule', 'eq', 'sealed', 'still sealed'),
         exp('probe:z2a.claimed', 'eq', 1, 'the one living player claimed his number'), exp('probe:z2a.capsule', 'eq', 'open', 'the lid is open'), exp('probe:z2a.lid', 'eq', 'open', 'lid state'),
         exp('probe:z2a.lidang', 'ne', 0, 'the lid model turned (read from the entity)'), exp('probe:z2a.tape', 'eq', 'inside', 'the tape lies inside'), exp('probe:z2a.tapevis', 'eq', 1, 'the tape is shown'),
         exp('probe:z2b.tape', 'eq', 'taken', 'a hold takes the tape'), exp('probe:z2b.items', 'eq', 'DR._STRAND\'S_TAPE_8', 'the Tab screen lists the tape')]
    e += minute_expect(59, 'z2a', '23:59', 1, '23:59')
    return plan('egg_min59', 'Q4 minute 23:59, the Parlour: the capsule needs the token and a hold from every living player (one player here); the lid turns, the tape lies inside and is taken; board NOW 23:59.', s + e)


# the twelve minutes in a mixed order: 23:56 before 23:55, the rest shuffled; one block of steps per minute (the probe names are the minute's label)
ORDER12 = ['23:52', '23:56', '23:48', '23:55', '23:58', '23:51', '23:50', '23:57', '23:54', '23:59', '23:49', '23:53']


def block12(lab, P):
    r, l, w, h, u, f, t, b = P['egg_typewriter'], P['egg_lever'], P['egg_ribbon'], P['egg_hatch'], P['egg_punch'], P['egg_phone'], P['egg_g2tag'], P['egg_bypass']
    if lab == '23:48':
        return [go('report'), use('report_hold', 'iwz_q2_report', r)]
    if lab == '23:49':
        return [go('ribbon'), {'do': 'call', 'fn': 'szegg_swing', 's': 2}]
    if lab == '23:50':
        return [go('hatch'), use('hatch_hold', 'iwz_q2_hatch', h)]
    if lab == '23:51':
        return [go('lever'), use('lever_hold', 'iwz_q2_lever47', l)]
    if lab == '23:52':
        return [go('punch'), use('punch_hold', 'iwz_q2_punch', u)]
    if lab == '23:53':
        return phone_steps(P, 'ph')
    if lab == '23:54':
        return [go('tag'), use('tag_hold', 'iwz_q2_g2tag', t), go('breaker'), use('breaker_hold', 'iwz_q2_breaker', b, s=4)]
    if lab == '23:55':
        return core_steps(P, 'x55')
    if lab == '23:56':
        return log_steps(P, 'x56')
    if lab == '23:57':
        return can_steps(P, 'x57')
    if lab == '23:58':
        return vault_steps(P, 'x58')
    if lab == '23:59':
        return capsule_steps(P, 'x59')


def egg_all12(P):
    s = head() + power() + take_token(P)
    e = []
    for i, lab in enumerate(ORDER12):
        n = 'q%02d' % (i + 1)
        s += block12(lab, P) + [wait(0.5), st(n)]
        e += minute_expect(i, n, lab, i + 1, None)
    e += [exp('probe:q12.order', 'eq', '+'.join(ORDER12), 'the order they were done in is kept (23:56 before 23:55)'), exp('probe:q12.refused', 'eq', 0, 'nothing was refused on the way'),
          exp('probe:q12_ending.ending', 'eq', 'armed', 'all twelve minutes arm the Terminus'),
          exp('probe:q12.lit', 'eq', 0, 'the bypass lamps are dark'), exp('probe:q12.blowlit', 'eq', 3, 'the blower lamps are lit'), exp('probe:q12.crownshown', 'eq', 3, 'the crown is finished'),
          exp('probe:q12.sheetsout', 'eq', 3, 'the manifest tore off'), exp('probe:q12.drawout', 'eq', 26, 'the drawer is out'), exp('probe:q12.tape', 'eq', 'taken', 'the tape is taken'),
          exp('probe:q12.ribdown', 'eq', 4, 'the ribbon lies on the floor'), exp('probe:q12.keyvis', 'eq', 0, 'the key is in the hatch')]
    s.append({'do': 'call', 'fn': 'szegg_ending', 'args': ['q12_ending'], 's': 1})
    return plan('egg_all12', 'Q4: all twelve minutes in a mixed order, with the Terminus armed on the last notch.', s + e)


def egg_min00(P):
    def ending(name):
        return {'do': 'call', 'fn': 'szegg_ending', 'args': [name], 's': 1}

    pap = [-10210.0, -4640.0, 40.0]
    fare = [-10210.0, -4688.0, 74.0]
    # Finish the capsule last, with the real pick-ups and interactions used by egg_all12.
    s = head() + power() + take_token(P) + [ending('locked')]
    for label in [label for label in ORDER12 if label != '23:59'] + ['23:59']:
        s += block12(label, P)
    s += [ending('armed'), {'do': 'tp', 'at': [pap[0] - 64, pap[1], 8], 'yaw': 0}, wait(1), ending('boarding'),
          {'do': 'take', 'give': 'iw7_fhr_zm'}, use('base_refused', 'iwz_q2_fare', fare, s=1), ending('base_refused'),
          {'do': 'call', 'fn': 'szegg_fare_fixture', 's': 1}, hold(0), use('fare_tap', 'iwz_q2_fare', fare, s=1), ending('tap'),
          {'do': 'waves', 'on': True}, hold(1), use('fare_paid', 'iwz_q2_fare', fare, s=1), ending('doors'),
          # egg.gsc q2_arrive: DOORS CLOSED holds 4 s (wait 2 + wait 2), ARRIVED holds 4 s, then PLATFORM CLEAR.
          # Probe arrival mid-window (+5 s) and clear after the 8 s mark (+9 s).
          wait(5), ending('arrival'), wait(4),
          {'do': 'call', 'fn': 'szegg_hand', 'args': ['iw7_fhr_zm'], 's': 1}, ending('clear'), wait(55), ending('closed')]
    expected = [
        ('locked', 'ending', 'eq', 'locked', 'Terminus starts locked'),
        ('armed', 'ending', 'eq', 'armed', 'the last capsule notch arms Terminus'),
        ('armed', 'tape_segment', 'ge', 1, 'taking tape 8 starts its timed text'),
        ('boarding', 'board', 'eq', '047_-_TERMINUS', 'the team arrives at the platform'),
        ('boarding', 'detail', 'eq', 'FARE_VALIDATION_REQUIRED', 'the gate calls for fare'),
        ('boarding', 'gate', 'eq', 1, 'the fare use point is at Pack-a-Punch'),
        ('base_refused', 'tier', 'eq', 1, 'a base weapon stays in hand'),
        ('base_refused', 'fare', 'eq', 0, 'a base weapon cannot pay'),
        ('tap', 'tier', 'eq', 2, 'the player is holding a PaP weapon'),
        ('tap', 'fare', 'eq', 0, 'a tap cannot pay'),
        ('doors', 'fare', 'eq', 1, 'the gate holds the surrendered weapon'),
        ('doors', 'weapon', 'ne', 'iw7_fhr_zm', 'the paid weapon left the inventory'),
        ('doors', 'board', 'eq', '047_-_DOORS_CLOSED', 'everyone paid and the doors closed'),
        ('arrival', 'board', 'eq', '047_-_ARRIVED_00:00', 'the board records the arrival'),
        ('arrival', 'clock', 'eq', '00:00:00', 'the clock strikes midnight'),
        ('arrival', 'tab', 'eq', '00:00_-_SERVICE_ARRIVED', 'Tab records the arrival'),
        ('clear', 'board', 'eq', '047_-_PLATFORM_CLEAR', 'the platform clears'),
        ('clear', 'returned', 'eq', 1, 'the gate returns the surrendered weapon'),
        ('clear', 'perks', 'ge', 1, 'the reward grants perks'),
        ('clear', 'weapon', 'eq', 'iw7_fhr_zm', 'the FHR is back in hand'),
        ('clear', 'tier', 'eq', 1, 'the returned weapon is unpacked'),
        ('clear', 'complete', 'eq', 1, 'the team completed the egg'),
        ('clear', 'card', 'eq', 'ARRIVED', 'calling-card state is set'),
        ('closed', 'board', 'eq', 'NEXT_SERVICE:_NONE_SCHEDULED', 'the native quiet round has ended'),
        ('closed', 'quiet_peak', 'eq', 0, 'no native wave enemies spawned during the quiet round'),
        ('closed', 'ending_order', 'eq', 'locked+armed+boarding+doors_closed+arrived+quiet+closed', 'each ending phase ran once in order'),
    ]
    s += [exp('probe:%s.%s' % (name, key), op, v, why) for name, key, op, v, why in expected]
    result = plan('egg_min00', 'Q5: all twelve notches, tape 8, Terminus fare and rewards, then the native empty round and closure.', s)
    result['conditions'] = {'zombies': 'ignore', 'damage': 'off', 'kick': 'off', 'rounds': 'run'}
    return result


def egg_pages(P):
    s = head() + [st('p0')] + act('page4', 'page4_read', P, s=1) + [st('p1')] + act('page4', 'page4_again', P, s=1) + [st('p2'), hold(0)] + act('page6', 'page6_tap', P, s=1) + [st('p3'), hold(1)]
    for n in (2, 6, 1, 5, 3):
        s += act('page%d' % n, 'page%d_read' % n, P, s=1)
    s += [st('p4')]
    e = [exp('probe:p0.pageplaced', 'eq', 6, 'six page read points are placed'), exp('probe:p0.pagecount', 'eq', 0, 'no page is read yet'), exp('probe:p0.token', 'eq', 'none', 'no token on the way'),
         exp('probe:p1.pagecount', 'eq', 1, 'page 4 is read without the token'), exp('probe:p1.pageorder', 'eq', 4, 'the journal keeps page 4 (one page: the probe reads a number)'),
         exp('probe:p2.pagecount', 'eq', 1, 'a page read twice counts once'), exp('probe:p2.pagereads', 'eq', 2, 'the second read is still shown'),
         exp('probe:p3.pagecount', 'eq', 1, 'a tap reads nothing'),
         exp('probe:p4.pagecount', 'eq', 6, 'all six pages read'), exp('probe:p4.found', 'eq', 'PAGES_6/6', 'the Tab FOUND line'), exp('probe:p4.pageorder', 'eq', '4+2+6+1+5+3', 'the order read is kept'),
         exp('probe:p4.m58', 'eq', 0, 'the pages do not play the Note'), exp('probe:p4.note', 'eq', 'unplayed', 'the Note is unplayed')]
    return plan('egg_pages', "Vayle's six notebook pages (lore pickups): read with a hold and no token, once each, in the knob order I..VI; FOUND PAGES 6/6; 23:58 untouched.", s + e)


def all_plans(P):
    return [egg_token(P), egg_min48(P), egg_min49(P), egg_min50(P), egg_min51(P), egg_min52(P), egg_min53(P), egg_min54(P), egg_three(P), egg_all7(P),
            egg_min55(P), egg_min56(P), egg_min57(P), egg_min58(P), egg_min59(P), egg_all12(P), egg_min00(P), egg_pages(P)]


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
