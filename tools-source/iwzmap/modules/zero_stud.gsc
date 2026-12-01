// sz_modules: opt-in
// Station Zero: the zero stud (lore 01-LORE.md section 11.4, hook H8): knifing the brass stud set in Platform A's floor makes every clock of the station tick once.
// Package ITEMS, 30 Nov 2026 (docs/station-zero/redesign/P1-PLATFORM-A.md).
//
// Rows the document writes (film/plat_items.py; sz_modules.emit fills the marker table of zstud_markers):
//     [ "zero_stud",     id, zone, origin, yaw ]   the brass stud (the floor point of its top)
//     [ "station_clock", id, zone, origin, yaw ]   one per stopped clock of the document (a sign_clock_04 prop, the hanging clock of Platform A among them): the point of its face
//     [ "quest_clock",   id, zone, origin, yaw ]   the Q1 quest's clocks (modules/quest.gsc: a floor point, the usable stands 88 above it); a quest clock that has a
//                                                  station_clock within 100 of it (the same clock) is not counted twice
// What it does: a player's melee press (a new press of the melee button, not a held one) within 100 of the stud, looking at it (eye to stud within 64 along the floor,
// the view within 37 degrees of the stud), plays one tick at every clock, the nearest first (4000 units a second, so the tick runs across the station like a pulse).
// A 3 s rest between two knives. A floor point has no collision to take a knife hit and a damage trigger cannot sit on it, so the swing itself is read.
// The tick is a stock mechanical click; the first alias of the list that the map's zone has (soundexists). level.iwz_zstud holds the state:
//     studs, clocks (origins), knifes, ticks (sounds played), alias (the one used, "" when the zone has none: the pulse still runs and is counted), last (clocks of the last knife)
// Every knife prints "[IWZ level] ZSTUD ...". A level notify "iwz_zero_stud" is sent per knife (a later package hooks the quest on it).
// Self-contained (no call into another module or the level script by path).
// Test entry (lab sessions only, dvar "gamelab" set): dvar iwz_test_zstud 1 counts as the melee button held.

init()
{
    if ( getdvar( "mapname" ) != "cp_iwz" || isdefined( level.iwz_zstud ) )
        return;
    z = spawnstruct();
    level.iwz_zstud = z;
    z.studs = [];
    z.clocks = [];
    z.knifes = 0;
    z.ticks = 0;
    z.last = 0;
    z.next = 0;
    z.alias = "";
    stations = [];
    foreach ( m in zstud_markers() )
    {
        if ( m[0] == "zero_stud" )
            z.studs[z.studs.size] = m[3];
        else if ( m[0] == "station_clock" )
        {
            z.clocks[z.clocks.size] = m[3];
            stations[stations.size] = m[3];
        }
    }
    foreach ( m in zstud_markers() )
    {
        if ( m[0] != "quest_clock" )
            continue;
        at = m[3] + ( 0, 0, 88 );
        same = 0;
        foreach ( s in stations )
        {
            if ( zstud_flat( s, at ) < 100 )
                same = 1;
        }
        if ( !same )
            z.clocks[z.clocks.size] = at;
    }
    names = [ "zmb_wheel_spin_tick", "zmb_shooting_gal_buzz", "zmb_item_pickup" ];
    foreach ( a in names )
    {
        if ( z.alias == "" && soundexists( a ) )
            z.alias = a;
    }
    zstud_log( "INIT studs=" + z.studs.size + " clocks=" + z.clocks.size + " alias=" + z.alias );
    if ( z.studs.size > 0 )
        level thread zstud_players();
}

// filled by the emit (sz_modules.py): [ kind, id, zone, origin, yaw ( , lo, hi ) ]
zstud_markers()
{
    m = [];
    //@MARKERS@
    return m;
}

zstud_log( text )
{
    print( "[IWZ level] ZSTUD " + text + " t=" + gettime() );
}

zstud_flat( a, b )
{
    return distance( ( a[0], a[1], 0 ), ( b[0], b[1], 0 ) );
}

zstud_players()
{
    level endon( "game_ended" );
    for ( ;; )
    {
        foreach ( p in level.players )
        {
            if ( isdefined( p ) && isalive( p ) )
                p zstud_watch();
        }
        wait 0.05;
    }
}

// a new press of the melee button, aimed at a stud
zstud_watch()
{
    held = self meleebuttonpressed();
    // test entry (lab sessions only, dvar "gamelab" set, as modules/quest.gsc): dvar iwz_test_zstud 1 = the melee button held (a headless bot cannot swing)
    if ( getdvar( "gamelab" ) != "" && getdvarint( "iwz_test_zstud" ) == 1 )
        held = 1;
    was = isdefined( self.iwz_zs_held ) && self.iwz_zs_held;
    self.iwz_zs_held = held;
    if ( !held || was )
        return;
    if ( isdefined( self.inlaststand ) && self.inlaststand )
        return;
    z = level.iwz_zstud;
    if ( gettime() < z.next )
        return;
    eye = self geteye();
    fwd = anglestoforward( self getplayerangles() );
    foreach ( s in z.studs )
    {
        if ( distance( eye, s ) > 100 || zstud_flat( eye, s ) > 64 )
            continue;
        if ( vectordot( fwd, vectornormalize( s - eye ) ) < 0.8 )
            continue;
        z.next = gettime() + 3000;
        level thread zstud_pulse( s, self );
        return;
    }
}

zstud_pulse( stud, who )
{
    z = level.iwz_zstud;
    z.knifes++;
    z.last = z.clocks.size;
    zstud_log( "KNIFE by=" + who.name + " clocks=" + z.clocks.size + " knifes=" + z.knifes );
    level notify( "iwz_zero_stud", who );
    // the nearest clock first: a pulse of 4000 units a second across the station
    order = [];
    foreach ( c in z.clocks )
    {
        k = order.size;
        order[k] = spawnstruct();
        order[k].at = c;
        order[k].d = distance( stud, c );
    }
    for ( n = 0; n < order.size; n++ )
    {
        best = n;
        for ( i = n + 1; i < order.size; i++ )
        {
            if ( order[i].d < order[best].d )
                best = i;
        }
        tmp = order[n];
        order[n] = order[best];
        order[best] = tmp;
    }
    foreach ( o in order )
        level thread zstud_tick( o.at, o.d / 4000 );
}

zstud_tick( at, delay )
{
    if ( delay > 0 )
        wait delay;
    z = level.iwz_zstud;
    z.ticks++;
    if ( z.alias == "" )
        return;
    e = spawn( "script_origin", at );
    e playsound( z.alias );
    wait 1.5;
    e delete();
}
