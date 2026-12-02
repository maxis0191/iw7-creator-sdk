// Station Zero, packages T1 and T2: the Capsule Post (iw7-creator-sdk docs/station-zero/03-TRANSPORT.md).
// Four hatches (PLAZA, EXCHANGE, BARN, PARLOUR) on a ring driven by the Bellows. Needs power. Unsealing a hatch: 750, once
// per match, hold Use 1.5 s. At an unsealed hatch a tap of Use turns the dial to the next unsealed address, holding Use
// 0.8 s sends: 1, 2 or 3 ring segments = 250, 400, 550 points and 5, 9, 13 s. Two
// capsules per hatch, each back 30 s after it leaves; a rider rests 45 s after arriving. The lever in the Bellows Vault
// swaps BLOW and DRAW (near and far): 12 s changeover with no launch, then 45 s before it can be thrown again.
// Blowback: up to 3 zombies within 48 units of the hatch at launch come out of the destination hatch 2 s after the rider.
// Refusals (no points, sealed, no capsule, changeover, inspection, rest, downed, busy) take nothing and say why.
// The ride (T2): the rider is linked to a capsule (a script_origin, the stock method of cp_final_fast_travel.gsc: setorigin, playerlinkto,
// moveto, unlink) that flies the tube path of the ring segments (modules table "post_tube", sz_post_tubes.py) at a constant speed so the
// whole ride takes exactly 5, 9 or 13 s: into the wall behind the hatch, up above the rooms, across, down behind the destination's wall and out
// of its hatch. During it the rider cannot shoot (weapons off), takes no damage, is ignored, and is hidden to the others (who see the capsule).
// A ride of several segments flies past the intermediate hatches at the cruise height (their junctions). The spawn system sees the rider where
// he really is.
// Self-contained (no call by path): runs from the map zone or as a server custom script. State in level.iwz_t1, every
// event printed "[IWZ level] T1 ...". Test entry: [[ level.iwz_post_ride ]]( player, from, to ) rides without Use (refusals
// apply, points are taken); lab sessions (dvar "gamelab") also read dvar iwz_test_hold (1 = held, 0 = a tap).
// Hooks for later packages: player.iwz_bon_voyages (P1: half postage, weapon up on arrival), level.iwz_inspector (E4: an
// entity or an array of entities; hatches within 300 units say INSPECTION until 15 s after he moved away),
// player.iwz_busy (shared with the Q1 teleport and the emotes of M1).

init()
{
    if ( getdvar( "mapname" ) != "cp_iwz" || isdefined( level.iwz_t1 ) )
        return;
    s = spawnstruct();
    level.iwz_t1 = s;
    s.ring = [ "PLAZA", "EXCHANGE", "BARN", "PARLOUR" ];
    s.price = [ 0, 250, 400, 550 ];
    s.ride_s = [ 0, 5, 9, 13 ];
    s.dir = "BLOW";
    s.changeover_until = 0;
    s.lever_ready_at = 0;
    s.hatches = [];
    s.rides = 0;
    s.arrivals = 0;
    s.unsealed = 0;
    s.refusals = 0;
    s.refused = [];
    s.blowback = 0;
    s.blowback_out = 0;
    s.lever_throws = 0;
    s.riding = 0;
    s.events = 0;
    s.markers = t1_markers();
    s.rec_spawned = 0;
    s.rec_parked = 3;       // the parked capsule, green and amber lamp (map entities)
    s.capsules = [];        // the capsule models in flight: the parked one first, then up to 4 more (records: see t1_main)
    s.extra_caps = 0;
    t1_tubes();
    // a map whose hatches carry other addresses than the four above (Station Zero g27: HALL, OLD_STATION, GENERATOR, SIGNALS):
    // the hatch markers, in their order, are the ring (ids are single words: they name entities and test probes)
    ids = [];
    foreach ( m in s.markers )
    {
        if ( m[0] == "hatch" )
            ids[ids.size] = m[1];
    }
    named = 0;
    foreach ( r in s.ring )
    {
        foreach ( i in ids )
        {
            if ( i == r )
                named++;
        }
    }
    if ( ids.size == 4 && named < 4 )
        s.ring = ids;
    level.iwz_post_ride = ::t1_test_ride;
    level.iwz_post_pass = ::t1_test_pass;
    level thread t1_main();
}

// a moving part of the module: the map's parked entity of this kind the first time (its model is linked into the zone by that entity), a spawned one after; counted in the record budget
t1_part( kind, model, origin )
{
    s = level.iwz_t1;
    e = undefined;
    if ( !isdefined( s.parts_taken ) )
        s.parts_taken = [];
    if ( !isdefined( s.parts_taken[kind] ) && kind != "capsule_rest" )
    {
        e = getent( "iwz_post_park_" + kind, "targetname" );
        if ( isdefined( e ) )
        {
            s.parts_taken[kind] = 1;
            s.rec_parked++;
            e.origin = origin;
        }
    }
    if ( !isdefined( e ) )
    {
        e = spawn( "script_model", origin );
        e setmodel( model );
        s.rec_spawned++;
    }
    return e;
}

// filled by the emit (sz_modules.py): [ kind, id, zone, origin, yaw ( , lo, hi ) ]
t1_markers()
{
    m = [];
    //@MARKERS@
    return m;
}

// the tube paths: markers [ "post_tube", "FROM>TO", zone, point, 0 ] in path order, one marker per point (sz_post_tubes.py)
t1_tubes()
{
    s = level.iwz_t1;
    s.tubes = [];
    s.tube_keys = [];
    foreach ( m in s.markers )
    {
        if ( m[0] != "post_tube" )
            continue;
        if ( !isdefined( s.tubes[m[1]] ) )
        {
            parts = strtok( m[1], ">" );
            t = spawnstruct();
            t.from = parts[0];
            t.to = parts[1];
            t.points = [];
            t.tail = 0;
            t.head = 0;
            s.tubes[m[1]] = t;
            s.tube_keys[s.tube_keys.size] = m[1];
        }
        t = s.tubes[m[1]];
        // the marker's yaw: 1 = the point up to which a ride goes on into the next tube, 2 = the point from which a ride that comes from the previous one flies on
        if ( m[4] == 1 )
            t.tail = t.points.size;
        if ( m[4] == 2 )
            t.head = t.points.size;
        t.points[t.points.size] = m[3];
    }
}

// the tube centre line of a ride of `segs` ring segments from hatch id `from` (BLOW: the ring order, DRAW: the other way): the segments joined
// at the cruise point above each intermediate hatch's pocket (no stop at the hatch: the capsule does not go down and up again). undefined when
// a segment has no tube
t1_path( from, segs, dir )
{
    s = level.iwz_t1;
    out = [];
    here = from;
    prev_leave = 0;
    for ( k = 0; k < segs; k++ )
    {
        pts = undefined;
        nxt = undefined;
        enter = 0;
        leave = 0;
        foreach ( key in s.tube_keys )
        {
            t = s.tubes[key];
            if ( dir == "BLOW" && t.from == here )
            {
                pts = t.points;
                nxt = t.to;
                enter = t.head;
                leave = t.tail;
            }
            else if ( dir != "BLOW" && t.to == here )
            {
                pts = [];
                for ( i = t.points.size - 1; i >= 0; i-- )
                    pts[pts.size] = t.points[i];
                nxt = t.from;
                enter = t.points.size - 1 - t.tail;
                leave = t.points.size - 1 - t.head;
            }
        }
        if ( !isdefined( pts ) )
            return undefined;
        if ( out.size )
        {
            // the junction: the ride leaves the tube it flies at its tail (head, seen the other way round) and goes on at the head (tail) of the next
            joined = [];
            for ( i = 0; i <= prev_leave; i++ )
                joined[joined.size] = out[i];
            for ( i = enter; i < pts.size; i++ )
            {
                if ( i == enter && pts[i] == out[prev_leave] )
                    continue;
                joined[joined.size] = pts[i];
            }
            out = joined;
        }
        else
            out = pts;
        // where this tube is left inside `out`
        prev_leave = out.size - ( pts.size - leave );
        here = nxt;
    }
    return out;
}

t1_volumes()
{
    if ( isdefined( level.iwz_t1.vols ) )
        return level.iwz_t1.vols;
    v = [];
    //@VOLUMES@
    level.iwz_t1.vols = v;
    return v;
}

t1_zone_of( p )
{
    foreach ( v in t1_volumes() )
    {
        if ( p[0] >= v[2][0] && p[0] <= v[3][0] && p[1] >= v[2][1] && p[1] <= v[3][1] && p[2] >= v[2][2] && p[2] <= v[3][2] )
            return v[1];
    }
    return "none";
}

// the spawn volume the engine says the player touches (what the stock spawning uses)
t1_touching( p )
{
    if ( !isdefined( level.spawn_volume_array ) )
        return "none";
    foreach ( name, v in level.spawn_volume_array )
    {
        if ( isdefined( v ) && p istouching( v ) )
            return name;
    }
    return "none";
}

t1_log( text )
{
    level.iwz_t1.events++;
    print( "[IWZ level] T1 " + text + " t=" + gettime() );
}

t1_main()
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    level thread t1_players();
    level thread t1_end_cleanup();
    wait 1;
    t1_sounds_check();
    foreach ( m in s.markers )
    {
        if ( m[0] != "hatch" )
            continue;
        // the hatch: the body is a static model of the map (sz_post_place.py); the door is the entity that is used, the gauge needle, the dial pointer
        // and the lamp lens are the moving parts (iwz_post_* anchors: body origin = the wall face, +x out of the wall, +y to the left, z up from the floor)
        h = t1_part( "door", "iwz_post_hatch_door", t1_world( m[3], m[4], ( 8.8, -24, 52 ) ) );
        h.angles = ( 0, m[4], 0 );
        h.iwz_yaw = m[4];
        h.iwz_base = m[3];
        h.needle = t1_part( "needle", "iwz_post_gauge_needle", t1_world( m[3], m[4], ( 9.2, -14, 91 ) ) );
        h.needle.angles = ( 0, m[4], 0 );
        h.pointer = t1_part( "pointer", "iwz_post_dial_pointer", t1_world( m[3], m[4], ( 7.8, 52, 62 ) ) );
        h.pointer.angles = ( 0, m[4], 0 );
        h.lamp = t1_part( "lamp_red", "iwz_post_lamp_red", t1_world( m[3], m[4], ( 7.6, 18, 91 ) ) );
        h.lamp.angles = ( 0, m[4], 0 );
        h.iwz_lamp = "red";
        // the resting capsule behind the door's glass (CP4): rear lid at the mouth, nose into the pocket; shown while a capsule of this hatch is available,
        // it is also the model that flies when this hatch sends a rider (the model's origin is the rider's eye: 22 forward of the capsule's centre, 4 above its axis)
        h.iwz_rest = t1_part( "capsule_rest", "iwz_post_capsule", t1_world( m[3], m[4], ( -62, 0, 56 ) ) );
        h.iwz_rest.angles = ( 0, m[4] + 180, 0 );
        h.iwz_rest.iwz_home = h.iwz_rest.origin;
        h.iwz_rest.iwz_home_ang = h.iwz_rest.angles;
        h.targetname = "iwz_t1_hatch_" + tolower( m[1] );
        h.iwz_id = m[1];
        h.iwz_zone = m[2];
        h.iwz_sealed = 1;
        h.iwz_dial = -1;
        h.iwz_caps = [ 0, 0 ];
        h.iwz_insp_until = 0;
        f = anglestoforward( ( 0, m[4], 0 ) );
        g = getclosestpointonnavmesh( m[3] + f * 44 );
        if ( !isdefined( g ) )
            g = m[3] + f * 44;
        h.iwz_out = g;
        h makeusable();
        h sethintstring( "No air pressure. Restore power first." );
        s.hatches[m[1]] = h;
        h thread t1_hatch_use();
        h thread t1_lamp_loop();
    }
    lm = undefined;
    foreach ( m in s.markers )
    {
        if ( m[0] == "post_lever" )
            lm = m;
    }
    if ( isdefined( lm ) )
    {
        // the lever plate is a static model; the handle (the used entity) swings about the plate's pivot
        s.lever = t1_part( "lever", "iwz_post_lever_handle", t1_world( lm[3], lm[4], ( 9, 0, 34 ) ) );
        s.lever.iwz_yaw = lm[4];
        s.lever.angles = ( 0, lm[4], t1_lever_roll( s.dir ) );
        s.lever.targetname = "iwz_t1_lever";
        s.lever makeusable();
        s.lever sethintstring( "Bellows offline. Restore power first." );
        s.lever thread t1_lever_use();
    }
    // script_model records of this module (CP4): 4 hatches x (door, needle, pointer, lamp, resting capsule) + the lever handle + the parked capsule, green and amber
    // lamp = 24 in all, 8 of them the map's parked entities: a model that is only spawned at run time is not linked into the zone and is not drawn (the door, needle, pointer,
    // red lamp and lever handle were invisible until CP4), so the first hatch and the lever take the parked entity of their model. And no more than 24: a hatch sends with its own resting capsule model, a second one in flight from the same hatch takes
    // the parked capsule, a third flies without a model (the rider still flies)
    s.records = s.rec_spawned + s.rec_parked;
    t1_log( "INIT hatches=" + s.hatches.size + " lever=" + isdefined( s.lever ) + " dir=" + s.dir + " records=" + s.records + " max=" + s.records );
    while ( !scripts\engine\utility::flag_exist( "power_on" ) )
        wait 0.5;
    scripts\engine\utility::flag_wait( "power_on" );
    t1_log( "POWER on" );
    t1_hints();
    level thread t1_inspection_watch();
}

t1_sounds_check()
{
    s = level.iwz_t1;
    s.sounds = [];
    have = 0;
    names = [ "purchase_deny", "purchase_generic", "zmb_wheel_spin_tick", "ftl_phase_out", "ftl_phase_in", "zmb_portal_travel_lr", "trap_rocket_start", "zmb_challenge_start", "zmb_challenge_complete" ];
    missing = "";
    foreach ( n in names )
    {
        s.sounds[n] = soundexists( n );
        if ( s.sounds[n] )
            have++;
        else
            missing += n + " ";
    }
    t1_log( "SOUNDS have=" + have + " of=" + names.size + " missing=" + missing );
}

t1_sound( ent, alias )
{
    if ( isdefined( level.iwz_t1.sounds[alias] ) && level.iwz_t1.sounds[alias] )
        ent playsound( alias );
}

t1_local_sound( p, alias )
{
    if ( isdefined( level.iwz_t1.sounds[alias] ) && level.iwz_t1.sounds[alias] )
        p playlocalsound( alias );
}

t1_fx( name, origin )
{
    if ( isdefined( level._effect ) && isdefined( level._effect[name] ) )
        playfx( level._effect[name], origin );
}

// ---------------------------------------------------------------------------------------------- the ring

t1_index( id )
{
    s = level.iwz_t1;
    for ( i = 0; i < s.ring.size; i++ )
    {
        if ( s.ring[i] == id )
            return i;
    }
    return -1;
}

// ring segments from a to b in the current direction: BLOW runs PLAZA, EXCHANGE, BARN, PARLOUR; DRAW the other way
t1_segments( a, b, dir )
{
    ia = t1_index( a );
    ib = t1_index( b );
    if ( dir == "BLOW" )
        return ( ib - ia + 4 ) % 4;
    return ( ia - ib + 4 ) % 4;
}

t1_price( p, segs )
{
    c = level.iwz_t1.price[segs];
    if ( isdefined( p ) && scripts\engine\utility::is_true( p.iwz_bon_voyages ) )
        c = int( c / 2 );
    return c;
}

t1_lamps( segs )
{
    if ( segs == 1 )
        return "*";
    if ( segs == 2 )
        return "**";
    return "***";
}

// the next unsealed address after the dial's current one (never the hatch itself); -1 when none
t1_next_address( h )
{
    s = level.iwz_t1;
    me = t1_index( h.iwz_id );
    start = h.iwz_dial;
    if ( start < 0 )
        start = me;
    for ( k = 1; k <= 4; k++ )
    {
        i = ( start + k ) % 4;
        if ( i == me )
            continue;
        o = s.hatches[s.ring[i]];
        if ( isdefined( o ) && !o.iwz_sealed )
            return i;
    }
    return -1;
}

// the name on an address plate (post_models / make_post_art COPY 'addr' carries the same four). All player-facing lines of this module are Gemini 4 Neon's,
// verbatim, 30 Nov 2026 (C:/studio-data/sz/film/post/copy/post_copy_neon.json); the four address names are Gemini 4 Neon's of 2 Dec 2026 (P3, C:/studio-data/sz/film/station/post2/copy/reply_addr.md)
t1_label( id )
{
    if ( id == "PLAZA" )
        return "THE CORDON";
    if ( id == "EXCHANGE" )
        return "EXCHANGE";
    if ( id == "BARN" )
        return "CAR BARN";
    if ( id == "PARLOUR" )
        return "THE PARLOUR";
    return id;
}

t1_hints()
{
    s = level.iwz_t1;
    foreach ( h in s.hatches )
        t1_hint( h );
    if ( isdefined( s.lever ) )
    {
        if ( gettime() < s.changeover_until )
            s.lever sethintstring( "Bellows reversing airflow. Stand by." );
        else if ( gettime() < s.lever_ready_at )
            s.lever sethintstring( "Bellows lever resetting. Wait." );
        else
            s.lever sethintstring( "Press Use to throw Bellows lever (Flow: " + s.dir + ")" );
    }
}

t1_hint( h )
{
    s = level.iwz_t1;
    if ( !scripts\engine\utility::flag( "power_on" ) )
        return;
    if ( h.iwz_sealed )
    {
        h sethintstring( "Hold Use to unseal hatch (750)" );
        return;
    }
    if ( gettime() < h.iwz_insp_until )
    {
        h sethintstring( "Hatch sealed. Clear nearby threats." );
        return;
    }
    if ( gettime() < s.changeover_until )
    {
        h sethintstring( "Bellows changing over. Wait for clear signal." );
        return;
    }
    if ( h.iwz_dial < 0 || s.hatches[s.ring[h.iwz_dial]].iwz_sealed )
        h.iwz_dial = t1_next_address( h );
    if ( h.iwz_dial < 0 )
    {
        h sethintstring( "No destination open. Unseal another hatch first." );
        return;
    }
    to = s.ring[h.iwz_dial];
    segs = t1_segments( h.iwz_id, to, s.dir );
    h sethintstring( "To " + t1_label( to ) + " " + t1_lamps( segs ) + " (" + s.price[segs] + ") - Tap Use: Next, Hold Use: Send" );
}

// ---------------------------------------------------------------------------------------------- use

t1_hold( p, ent, seconds )
{
    if ( ( getdvar( "gamelab" ) != "" || getdvar( "soak_driver" ) == "1" ) && getdvar( "iwz_test_hold" ) != "" )
        return getdvarint( "iwz_test_hold" ) == 1;
    t = 0;
    while ( t < seconds )
    {
        if ( !isdefined( p ) || !isalive( p ) || !p usebuttonpressed() || distance( p.origin, ent.origin ) > 140 )
            return 0;
        wait 0.05;
        t += 0.05;
    }
    return 1;
}

t1_downed( p )
{
    return scripts\engine\utility::is_true( p.inlaststand );
}

t1_hatch_use()
{
    level endon( "game_ended" );
    for ( ;; )
    {
        self waittill( "trigger", p );
        // every Use the server receives at a hatch, and whether it was dropped as a repeat (30 Nov 2026: real-key taps were missed in the lab under
        // load, on old and new builds alike; this line tells a missed key from a dropped trigger)
        t1_log( "TRIGGER hatch=" + self.iwz_id + " player=" + isplayer( p ) + " dropped=" + isdefined( p.iwz_t1_pressing ) + " held=" + ( isplayer( p ) && p usebuttonpressed() ) );
        if ( !isplayer( p ) || isdefined( p.iwz_t1_pressing ) )
            continue;
        level thread t1_press( self, p );
    }
}

t1_press( h, p )
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    p.iwz_t1_pressing = 1;
    if ( !scripts\engine\utility::flag( "power_on" ) )
    {
        t1_refuse( p, h, "power", "No air pressure. Restore power first." );
    }
    else if ( h.iwz_sealed )
    {
        if ( t1_hold( p, h, 1.5 ) )
            t1_unseal( h, p );
        else if ( isdefined( p ) )
            t1_msg( p, "Hold Use on the pressure wheel to unseal.", 1.5 );
    }
    else
    {
        held = t1_hold( p, h, 0.8 );
        if ( isdefined( p ) )
        {
            if ( held )
                t1_send( h, p, -1 );
            else
                t1_dial( h, p );
        }
    }
    if ( isdefined( p ) )
        p.iwz_t1_pressing = undefined;
}

t1_unseal( h, p )
{
    s = level.iwz_t1;
    if ( !h.iwz_sealed )
        return;
    if ( !p scripts\cp\cp_persistence::player_has_enough_currency( 750 ) )
    {
        t1_refuse( p, h, "points", "Not enough points (750 required)." );
        return;
    }
    p scripts\cp\cp_persistence::take_player_currency( 750, 1, "door" );
    h.iwz_sealed = 0;
    s.unsealed++;
    t1_sound( h, "purchase_generic" );
    t1_fx( "iwz_rail_spark", h.origin );
    t1_log( "UNSEAL hatch=" + h.iwz_id + " by=" + p.name + " unsealed=" + s.unsealed );
    t1_msg( p, t1_label( h.iwz_id ) + " hatch unsealed.", 2 );
    t1_hints();
}

t1_dial( h, p )
{
    s = level.iwz_t1;
    n = t1_next_address( h );
    if ( n < 0 )
    {
        t1_refuse( p, h, "sealed", "No other hatch is unsealed." );
        return;
    }
    if ( n == h.iwz_dial )
        return;          // a dial with one address does nothing
    h.iwz_dial = n;
    h thread t1_pointer();
    t1_local_sound( p, "zmb_wheel_spin_tick" );
    t1_hint( h );
    t1_log( "DIAL hatch=" + h.iwz_id + " to=" + s.ring[n] + " by=" + p.name );
}

t1_refuse( p, h, why, text )
{
    s = level.iwz_t1;
    s.refusals++;
    if ( !isdefined( s.refused[why] ) )
        s.refused[why] = 0;
    s.refused[why]++;
    if ( isdefined( p ) )
    {
        t1_local_sound( p, "purchase_deny" );
        t1_msg( p, text, 2 );
    }
    name = "none";
    if ( isdefined( p ) )
        name = p.name;
    t1_log( "REFUSE why=" + why + " hatch=" + h.iwz_id + " by=" + name + " n=" + s.refused[why] );
    return 0;
}

t1_inspected( h )
{
    return gettime() < h.iwz_insp_until;
}

// send the player from hatch h to ring address 'to' (-1: the dial's address); every refusal is checked before anything
// is taken. Returns 1 when the ride started.
t1_send( h, p, to )
{
    s = level.iwz_t1;
    if ( to < 0 )
        to = h.iwz_dial;
    if ( t1_downed( p ) )
        return t1_refuse( p, h, "downed", "Cannot board while downed." );
    if ( isdefined( p.iwz_busy ) )
        return t1_refuse( p, h, "busy", "Cannot use hatch right now." );
    if ( gettime() < s.changeover_until )
        return t1_refuse( p, h, "changeover", "Bellows reversing. All lamps amber." );
    if ( t1_inspected( h ) )
        return t1_refuse( p, h, "inspection", "Hatch sealed. Clear nearby threats." );
    if ( h.iwz_sealed || to < 0 || !isdefined( s.hatches[s.ring[to]] ) || s.hatches[s.ring[to]].iwz_sealed || s.ring[to] == h.iwz_id )
        return t1_refuse( p, h, "sealed", "No other hatch is unsealed." );
    if ( isdefined( p.iwz_t1_rest_until ) && gettime() < p.iwz_t1_rest_until )
        return t1_refuse( p, h, "rest", "Pressure settling. Wait before boarding." );
    cap = -1;
    for ( k = 0; k < h.iwz_caps.size; k++ )
    {
        if ( gettime() >= h.iwz_caps[k] )
        {
            cap = k;
            break;
        }
    }
    if ( cap < 0 )
        return t1_refuse( p, h, "capsule", "No capsule in berth. Wait for return." );
    segs = t1_segments( h.iwz_id, s.ring[to], s.dir );
    path = t1_path( h.iwz_id, segs, s.dir );
    if ( !isdefined( path ) )
        return t1_refuse( p, h, "sealed", "No other hatch is unsealed." );
    price = t1_price( p, segs );
    if ( !p scripts\cp\cp_persistence::player_has_enough_currency( price ) )
        return t1_refuse( p, h, "points", "Not enough points (" + price + " required)." );
    // from here nothing waits: the first of two players on the last capsule wins it, the second is refused above
    h.iwz_caps[cap] = gettime() + 30000;
    p scripts\cp\cp_persistence::take_player_currency( price, 1, "trap" );
    p.iwz_busy = "post";
    level thread t1_ride( h, s.hatches[s.ring[to]], p, segs, price, cap, path );
    return 1;
}

t1_ride( from, to, p, segs, price, cap, path )
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    s.rides++;
    s.riding++;
    ride = s.rides;
    secs = s.ride_s[segs];
    name = p.name;
    t0 = gettime();
    // blowback: up to three zombies touching the hatch go into the tube behind the rider
    bb = [];
    if ( isdefined( level.spawned_enemies ) )
    {
        foreach ( z in level.spawned_enemies )
        {
            if ( bb.size < 3 && isdefined( z ) && isalive( z ) && distance2d( z.origin, from.iwz_out ) < 48 + 40 && abs( z.origin[2] - from.iwz_out[2] ) < 72 )
                bb[bb.size] = z;
        }
    }
    s.blowback += bb.size;
    t1_log( "LAUNCH from=" + from.iwz_id + " to=" + to.iwz_id + " segs=" + segs + " price=" + price + " s=" + secs + " dir=" + s.dir + " capsule=" + cap + " by=" + name + " blowback=" + bb.size + " ride=" + s.rides );
    t1_sound( from, "ftl_phase_out" );
    t1_fx( "iwz_rail_arc", from.origin );
    // drawn in: hidden and held where they stood (scripted, ignoring everyone) until they come out at the destination
    // (22 Nov 2026, Station Zero g27l: left at the departure hatch with no player near, all three were removed by the stock
    // far-from-players cleanup before they came out: BLOWBACK_OUT n=0 of 3) they travel with the capsule: hidden at once at the
    // destination hatch, held there until they come out
    foreach ( z in bb )
    {
        z hide();
        z.ignoreall = 1;
        z.scripted_mode = 1;
        z.iwz_t1_tube = 1;
        q = getclosestpointonnavmesh( to.iwz_out + ( randomintrange( -32, 32 ), randomintrange( -32, 32 ), 0 ) );
        if ( isdefined( q ) )
            z setorigin( q, 1 );
        z scragentsetgoalpos( z.origin );
    }
    // the rider: protected, frozen, ignored, unarmed
    p scripts\cp\utility::adddamagemodifier( "iwz_t1_ride", 0.0, 0 );
    p.is_off_grid = 1;
    p.iwz_t1_ignore = p.ignoreme;
    p.ignoreme = 1;
    p freezecontrols( 1 );
    bon = scripts\engine\utility::is_true( p.iwz_bon_voyages );
    if ( !bon )
        p disableweapons();
    p allowfire( 0 );
    p playlocalsound( "zmb_portal_travel_lr" );
    p earthquakeforplayer( 0.25, secs, p.origin, 200 );
    p playerhide();
    // the capsule: the rider's feet fly 52 under the tube's centre line (the mouth is 52 above the hatch marker), from where he stands to
    // the destination hatch's out point; the stock method (cp_final_fast_travel.gsc): a script_origin, playerlinkto, moveto, unlink
    g = playerphysicstrace( to.iwz_out + ( 0, 0, 32 ), to.iwz_out - ( 0, 0, 64 ) );
    eyez = p geteye()[2] - p.origin[2];
    feet = [ p.origin ];
    foreach ( pt in path )
        feet[feet.size] = pt - ( 0, 0, eyez );
    feet[feet.size] = g;
    heads = t1_headings( feet, p.angles[1] );
    plen = t1_length( path );
    mover = spawn( "script_origin", feet[0] );
    mover.angles = heads[1];
    p dontinterpolate();
    p setvelocity( ( 0, 0, 0 ) );
    p playerlinkto( mover, undefined, 1, 0, 0, 0, 0, 0 );
    // the capsule (iwz_post_capsule): everybody sees it, the rider sits in it and sees its canopy rim and the tube through it. It flies the same legs as
    // the rider's link (his eye on the tube's centre line), oriented along each leg
    cap = t1_take_capsule( path[0], heads[1], from );
    t1_door_cycle( from );
    from thread t1_gauge();
    t1_log( "PATH ride=" + ride + " points=" + path.size + " len=" + int( plen ) + " speed=" + int( plen / secs ) );
    if ( getdvar( "gamelab" ) != "" )
        level thread t1_ride_samples( ride, p, mover, secs );
    cpts = [ path[0] ];
    foreach ( pt in path )
        cpts[cpts.size] = pt;
    cpts[cpts.size] = path[path.size - 1];
    t1_fly( mover, feet, heads, secs, cap, cpts );
    s.riding--;
    if ( isdefined( p ) )
        p unlink();
    mover delete();
    t1_free_capsule( cap, from );
    t1_door_cycle( to );
    if ( !isdefined( p ) )
    {
        // the rider left mid-ride: the capsule completed the path empty and returns on its own time; nothing stays linked or frozen
        t1_log( "RIDER_LEFT ride=" + ride + " from=" + from.iwz_id + " to=" + to.iwz_id );
        level thread t1_blowback_out( bb, to );
        return;
    }
    // arrival: a player standing on the hatch is moved aside
    foreach ( o in level.players )
    {
        if ( isdefined( o ) && o != p && isalive( o ) && distance2d( o.origin, to.iwz_out ) < 32 )
        {
            side = to.iwz_out + anglestoright( ( 0, to.iwz_yaw, 0 ) ) * 64;
            g = getclosestpointonnavmesh( side );
            if ( isdefined( g ) )
                o setorigin( g );
            t1_log( "PUSHED player=" + o.name + " hatch=" + to.iwz_id );
        }
    }
    g = playerphysicstrace( to.iwz_out + ( 0, 0, 32 ), to.iwz_out - ( 0, 0, 64 ) );
    p dontinterpolate();
    p setorigin( g );
    p setplayerangles( ( 0, to.iwz_yaw, 0 ) );
    p playershow();
    p freezecontrols( 0 );
    if ( !bon )
        p enableweapons();      // the weapon is drawn on arrival; fire is held 1 s (t1_arm)
    p scripts\cp\utility::removedamagemodifier( "iwz_t1_ride", 0 );
    p.is_off_grid = undefined;
    p.ignoreme = p.iwz_t1_ignore;
    p.iwz_busy = undefined;
    p.iwz_t1_rest_until = gettime() + 45000;
    p thread t1_arm( bon );
    t1_sound( to, "ftl_phase_in" );
    t1_fx( "iwz_rail_spark", to.origin );
    s.arrivals++;
    s.last = spawnstruct();
    s.last.from = from.iwz_id;
    s.last.to = to.iwz_id;
    s.last.ms = gettime() - t0;
    s.last.origin = p.origin;
    s.last.zone = t1_zone_of( p.origin );
    s.last.volume = t1_touching( p );
    s.last.price = price;
    s.last.segs = segs;
    s.last.blowback = bb.size;
    s.last.len = plen;
    t1_log( "ARRIVE to=" + to.iwz_id + " by=" + p.name + " ms=" + s.last.ms + " origin=" + p.origin + " zone=" + s.last.zone + " volume=" + s.last.volume + " arrivals=" + s.arrivals );
    level thread t1_blowback_out( bb, to );
}

// arrival: the weapon comes up over 1 s (a Bon Voyages rider has it up already)
t1_arm( bon )
{
    self endon( "disconnect" );
    if ( !bon )
        wait 1;
    self allowfire( 1 );
}

t1_length( pts )
{
    n = 0;
    for ( i = 1; i < pts.size; i++ )
        n += distance( pts[i - 1], pts[i] );
    return n;
}

// the capsule's angles on each leg i (index 0 unused): yaw along a horizontal leg, pitch 75 up or down on a shaft (the yaw is kept); the lead-in
// leg from where the rider stood takes the next leg's heading, so he faces the hatch
t1_headings( feet, yaw0 )
{
    h = [];
    yaw = yaw0;
    for ( i = 1; i < feet.size; i++ )
    {
        d = feet[i] - feet[i - 1];
        pitch = 0;
        if ( abs( d[0] ) < 0.5 && abs( d[1] ) < 0.5 )
        {
            if ( d[2] > 0 )
                pitch = -80;
            else
                pitch = 80;
        }
        else if ( i > 1 )
            yaw = vectortoyaw( ( d[0], d[1], 0 ) );
        h[i] = ( pitch, yaw, 0 );
    }
    if ( feet.size > 2 )
        h[1] = ( 0, vectortoyaw( ( feet[2][0] - feet[1][0], feet[2][1] - feet[1][1], 0 ) ), 0 );
    return h;
}

// fly the feet points at a constant speed. Every leg is a whole number of server frames (a moveto ends on a frame; waiting for its movedone
// costs another one: measured, each leg took its time rounded up plus 50 ms and a 13 s ride took 13.35 s), and its time is the time left times
// its share of the length left, so the legs add up to `secs` to within one frame
t1_fly( mover, feet, heads, secs, cap, cpts )
{
    n = feet.size;
    rem = [];
    rem[n - 1] = 0;
    for ( i = n - 2; i >= 0; i-- )
        rem[i] = rem[i + 1] + distance( feet[i], feet[i + 1] );
    lab = getdvar( "gamelab" ) != "";
    t0 = gettime();
    for ( i = 1; i < n; i++ )
    {
        left = secs - ( gettime() - t0 ) / 1000;
        t = left * distance( feet[i - 1], feet[i] ) / rem[i - 1];
        k = int( t / 0.05 + 0.5 );
        if ( k < 1 )
            k = 1;
        t = k * 0.05;
        rt = t;
        if ( rt > 0.3 )
            rt = 0.3;
        l0 = gettime();
        mover rotateto( heads[i], rt );
        mover moveto( feet[i], t );
        if ( isdefined( cap ) )
        {
            cap rotateto( heads[i], rt );
            cap moveto( cpts[i], t );
        }
        wait t;
        if ( lab )
            print( "[IWZ level] T1 LEG i=" + i + " of=" + ( n - 1 ) + " len=" + int( distance( feet[i - 1], feet[i] ) ) + " frames=" + k + " took=" + ( gettime() - l0 ) + " t=" + gettime() );
    }
    level.iwz_t1.fly_ms = gettime() - t0;
}

// lab sessions: the rider's real position every 0.25 s (T1 RIDE_S)
t1_ride_samples( ride, p, mover, secs )
{
    level endon( "game_ended" );
    for ( e = 0; e < secs * 1000; e += 250 )
    {
        if ( !isdefined( mover ) )
            return;
        o = mover.origin;
        z = "none";
        v = "none";
        if ( isdefined( p ) )
        {
            o = p.origin;
            z = t1_zone_of( o );
            v = t1_touching( p );
        }
        print( "[IWZ level] T1 RIDE_S ride=" + ride + " ms=" + e + " origin=" + o + " zone=" + z + " volume=" + v );
        wait 0.25;
    }
}

// blown-back zombies come out of the destination hatch 2 s after the rider
t1_blowback_out( bb, to )
{
    level endon( "game_ended" );
    wait 2;
    n = 0;
    foreach ( z in bb )
    {
        if ( !isdefined( z ) || !isalive( z ) )
            continue;
        q = getclosestpointonnavmesh( to.iwz_out + ( randomintrange( -32, 32 ), randomintrange( -32, 32 ), 0 ) );
        if ( isdefined( q ) )
        {
            z setorigin( q, 1 );
            z scragentsetgoalpos( q );
        }
        z show();
        n++;
    }
    level.iwz_t1.blowback_out += n;
    if ( bb.size )
        t1_log( "BLOWBACK_OUT hatch=" + to.iwz_id + " n=" + n + " of=" + bb.size + " total=" + level.iwz_t1.blowback_out );
    // thrown out and down for 1 s, then they behave normally
    wait 1;
    foreach ( z in bb )
    {
        if ( !isdefined( z ) || !isalive( z ) )
            continue;
        z.ignoreall = 0;
        z.scripted_mode = 0;
        z.iwz_t1_tube = undefined;
    }
}

// test entry (03-TRANSPORT.md section 7): ride without Use, from hatch 'from' to hatch 'to' (ids); same rules
t1_test_ride( p, from, to )
{
    s = level.iwz_t1;
    h = s.hatches[from];
    i = t1_index( to );
    if ( !isdefined( h ) || i < 0 || !isdefined( p ) )
        return 0;
    // Use is pressed at the hatch: a rider sent from far away (a test) is put there first, so the flight starts at the mouth
    if ( distance( p.origin, h.iwz_out ) > 160 && isalive( p ) )
    {
        p dontinterpolate();
        p setorigin( h.iwz_out );
    }
    return t1_send( h, p, i );
}

// lab frames: an EMPTY capsule flies the tubes of the segments from `from` to `to`, the way a ride flies them (a camera standing in a room sees it pass overhead);
// no rider, no price, no hatch state. 1 when it left
t1_test_pass( from, to, secs )
{
    s = level.iwz_t1;
    i = t1_index( to );
    if ( !isdefined( s.hatches[from] ) || i < 0 )
        return 0;
    segs = t1_segments( from, s.ring[i], s.dir );
    path = t1_path( from, segs, s.dir );
    if ( !isdefined( path ) )
        return 0;
    if ( !isdefined( secs ) || secs <= 0 )
        secs = s.ride_s[segs];      // a lab frame may slow the empty capsule down (a window seen from the floor lasts a second) : secs > 0
    level thread t1_pass( s.hatches[from], path, secs );
    return 1;
}

t1_pass( h, path, secs )
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    heads = t1_headings( path, h.iwz_yaw );
    cap = t1_take_capsule( path[0], heads[1], h );
    if ( !isdefined( cap ) )
        return;
    t1_door_cycle( h );
    h thread t1_gauge();
    t1_fly( cap, path, heads, secs, undefined, undefined );
    t1_free_capsule( cap, h );
}

// ---------------------------------------------------------------------------------------------- the Bellows lever

t1_lever_use()
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) )
            continue;
        if ( !scripts\engine\utility::flag( "power_on" ) )
        {
            t1_local_sound( p, "purchase_deny" );
            t1_msg( p, "Bellows offline. Restore power first.", 2 );
            continue;
        }
        if ( gettime() < s.changeover_until || gettime() < s.lever_ready_at )
        {
            t1_local_sound( p, "purchase_deny" );
            t1_msg( p, "Bellows lever is resetting.", 2 );
            s.refusals++;
            continue;
        }
        s.lever_throws++;
        s.changeover_until = gettime() + 12000;
        t1_log( "LEVER thrown by=" + p.name + " from=" + s.dir + " throws=" + s.lever_throws );
        t1_sound( self, "trap_rocket_start" );
        self rotateto( ( 0, self.iwz_yaw, t1_lever_roll( t1_other_dir( s.dir ) ) ), 0.5 );
        t1_hints();
        level thread t1_changeover();
    }
}

t1_changeover()
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    foreach ( p in level.players )
        t1_msg( p, "Bellows reversing. All lamps amber.", 3 );
    wait 12;
    if ( s.dir == "BLOW" )
        s.dir = "DRAW";
    else
        s.dir = "BLOW";
    s.lever_ready_at = gettime() + 45000;
    t1_sound( s.lever, "zmb_challenge_start" );        // the stock alias trap_waterfall_valve is not in this zone (T1 SOUNDS missing=); zmb_challenge_start is, same role: a valve settling
    t1_log( "LEVER changed dir=" + s.dir );
    t1_hints();
    wait 45.5;
    t1_hints();
}

// ---------------------------------------------------------------------------------------------- the moving parts of the hatches, the lever and the capsules

// a point given in a hatch's frame (the model's x out of the wall, y to the left, z up) at the marker `o` with yaw `yaw`
t1_world( o, yaw, local )
{
    f = anglestoforward( ( 0, yaw, 0 ) );
    r = anglestoright( ( 0, yaw, 0 ) );
    return o + f * local[0] - r * local[1] + ( 0, 0, local[2] );
}

t1_other_dir( d )
{
    if ( d == "BLOW" )
        return "DRAW";
    return "BLOW";
}

// the handle's roll about the plate's pivot: one way for BLOW, the other for DRAW
t1_lever_roll( d )
{
    if ( d == "BLOW" )
        return -35;
    return 35;
}

// the lamp lens: green ready, amber waiting (changeover, no capsule) , red sealed / no power / inspection
t1_lamp_want( h )
{
    s = level.iwz_t1;
    if ( !scripts\engine\utility::flag_exist( "power_on" ) || !scripts\engine\utility::flag( "power_on" ) || h.iwz_sealed || t1_inspected( h ) )
        return "red";
    if ( gettime() < s.changeover_until )
        return "amber";
    free = 0;
    foreach ( c in h.iwz_caps )
    {
        if ( gettime() >= c )
            free = 1;
    }
    if ( !free )
        return "amber";
    return "green";
}

t1_lamp_loop()
{
    level endon( "game_ended" );
    for ( ;; )
    {
        w = t1_lamp_want( self );
        if ( w != self.iwz_lamp )
        {
            self.iwz_lamp = w;
            self.lamp setmodel( "iwz_post_lamp_" + w );
        }
        t1_rest_update( self );
        wait 0.25;
    }
}

// the dial pointer turns to the dialled address: 45 degrees either side of the middle one
t1_pointer()
{
    s = level.iwz_t1;
    me = t1_index( self.iwz_id );
    k = ( self.iwz_dial - me + 4 ) % 4;
    self.pointer rotateto( ( 0, self.iwz_yaw, ( k - 2 ) * 45 ), 0.3 );
}

// the door swings open for 0.5 s, stays open while the capsule goes in or out, swings shut
t1_door_cycle( h )
{
    h thread t1_door_thread();
}

t1_door_thread()
{
    level endon( "game_ended" );
    self notify( "iwz_door" );
    self endon( "iwz_door" );
    self rotateto( ( 0, self.iwz_yaw + 100, 0 ), 0.5 );
    wait 1.4;
    self rotateto( ( 0, self.iwz_yaw, 0 ), 0.5 );
}

// the needle rises during the 1 s inhale and falls after the launch
t1_gauge()
{
    level endon( "game_ended" );
    self.needle rotateto( ( 0, self.iwz_yaw, 110 ), 1 );
    wait 1.2;
    self.needle rotateto( ( 0, self.iwz_yaw, 0 ), 2 );
}

// the first capsule is the map's parked one; up to 4 more are spawned for rides in flight at the same time (24 records at most, see INIT); a ride
// with no capsule model left flies without one
t1_take_capsule( at, ang, h )
{
    s = level.iwz_t1;
    c = undefined;
    if ( isdefined( h ) && isdefined( h.iwz_rest ) && !isdefined( h.iwz_rest.iwz_flying ) )
        c = h.iwz_rest;
    else
    {
        if ( !isdefined( s.park ) )
            s.park = getent( "iwz_post_park_capsule", "targetname" );
        if ( isdefined( s.park ) && !isdefined( s.park.iwz_flying ) )
            c = s.park;
    }
    if ( !isdefined( c ) )
        return undefined;
    c.iwz_flying = 1;
    c.origin = at;
    c.angles = ang;
    c show();
    return c;
}

t1_free_capsule( c, h )
{
    if ( !isdefined( c ) )
        return;
    c.iwz_flying = undefined;
    if ( isdefined( c.iwz_home ) )
    {
        c.origin = c.iwz_home;
        c.angles = c.iwz_home_ang;
        if ( isdefined( h ) )
            t1_rest_update( h );
        return;
    }
    c.origin = ( 0, 0, -3000 );
}

// the resting capsule is seen behind the glass while one of the hatch's two capsules is back and the model is not out flying
t1_rest_update( h )
{
    if ( !isdefined( h.iwz_rest ) || isdefined( h.iwz_rest.iwz_flying ) )
        return;
    free = 0;
    foreach ( c in h.iwz_caps )
    {
        if ( gettime() >= c )
            free = 1;
    }
    if ( free )
        h.iwz_rest show();
    else
        h.iwz_rest hide();
}

// ---------------------------------------------------------------------------------------------- the Night Inspector

t1_inspection_watch()
{
    level endon( "game_ended" );
    s = level.iwz_t1;
    for ( ;; )
    {
        list = [];
        if ( isdefined( level.iwz_inspector ) )
        {
            if ( isarray( level.iwz_inspector ) )
                list = level.iwz_inspector;
            else
                list[0] = level.iwz_inspector;
        }
        changed = 0;
        foreach ( h in s.hatches )
        {
            near = 0;
            foreach ( e in list )
            {
                if ( isdefined( e ) && distance( e.origin, h.origin ) < 300 )
                    near = 1;
            }
            was = t1_inspected( h );
            if ( near )
                h.iwz_insp_until = gettime() + 15000;
            if ( was != t1_inspected( h ) )
            {
                changed = 1;
                t1_log( "INSPECTION hatch=" + h.iwz_id + " closed=" + t1_inspected( h ) );
            }
        }
        if ( changed )
            t1_hints();
        wait 0.5;
    }
}

// ---------------------------------------------------------------------------------------------- per-player text

t1_players()
{
    level endon( "game_ended" );
    foreach ( p in level.players )
        p thread t1_player_hud();
    for ( ;; )
    {
        level waittill( "connected", p );
        p thread t1_player_hud();
    }
}

t1_player_hud()
{
    self endon( "disconnect" );
    if ( isdefined( self.iwz_t1_msg ) )
        return;
    m = newclienthudelem( self );
    m.x = 0;
    m.y = 122;
    m.alignx = "center";
    m.aligny = "middle";
    m.horzalign = "center";
    m.vertalign = "middle";
    m.fontscale = 1.3;
    m.color = ( 1, 0.86, 0.55 );
    m.alpha = 0;
    m.sort = 3;
    m.hidewheninmenu = 1;
    m settext( "" );
    self.iwz_t1_msg = m;
}

t1_msg( p, text, seconds )
{
    if ( !isdefined( p ) || !isdefined( p.iwz_t1_msg ) )
        return;
    p notify( "iwz_t1_msg" );
    p.iwz_t1_msg settext( text );
    p.iwz_t1_msg.alpha = 1;
    p thread t1_msg_fade( seconds );
}

t1_msg_fade( seconds )
{
    self endon( "disconnect" );
    self endon( "iwz_t1_msg" );
    wait seconds;
    if ( isdefined( self.iwz_t1_msg ) )
    {
        self.iwz_t1_msg fadeovertime( 0.5 );
        self.iwz_t1_msg.alpha = 0;
    }
}

// a match that ends during a ride: the riders are let go first
t1_end_cleanup()
{
    level waittill( "game_ended" );
    foreach ( p in level.players )
    {
        if ( isdefined( p ) && isdefined( p.iwz_busy ) && p.iwz_busy == "post" )
        {
            p unlink();
            p playershow();
            p freezecontrols( 0 );
            p enableweapons();
            p allowfire( 1 );
            p.is_off_grid = undefined;
            p.iwz_busy = undefined;
        }
    }
}
