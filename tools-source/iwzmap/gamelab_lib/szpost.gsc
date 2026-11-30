// Station Zero T2 (the visible Capsule Post ride): a gamelab library for plans that ride 5, 9 and 13 s (plan field "libraries": ["szq", "szpost"]).
// It lives in the SDK, not in iw7-paris-server ops/gamelab/lib: run it with  forge run --library-dir <this folder>  (the folder is added to the
// plan compiler's libraries for the run, no checkout touched). szq_ride of ops/gamelab/lib waits 12 s for an arrival: a 3 segment ride takes 13.
// It reads the state modules/post.gsc keeps (level.iwz_t1) and prints "GL PROBE name=<name> key=value" lines (expectations probe:<name>.<key>).

szpost_alive()
{
    n = 0;
    foreach ( z in level.spawned_enemies )
    {
        if ( isdefined( z ) && isalive( z ) )
            n++;
    }
    return n;
}

// the names of the active spawn volumes, sorted by nothing (the order they became active), "none" when there are none
szpost_vols()
{
    out = "";
    if ( !isdefined( level.active_spawn_volumes ) || !level.active_spawn_volumes.size )
        return "none";
    foreach ( v in level.active_spawn_volumes )
    {
        if ( isdefined( v ) && isdefined( v.basename ) )
            out += v.basename + ",";
    }
    return out;
}

szpost_vol_active( zone )
{
    v = level.spawn_volume_array[zone];
    if ( isdefined( v ) && isdefined( v.active ) && v.active )
        return 1;
    return 0;
}

// ride from hatch to hatch through the module's test entry (no Use), wait for the arrival (up to 16 s), then probe the ride: what szq_ride prints, and
// the flight (path length, flight time, the capsule's own clock)
szpost_ride( name, from, to )
{
    s = level.iwz_t1;
    n0 = s.arrivals;
    m0 = self scripts\cp\cp_persistence::get_player_currency();
    ok = [[ level.iwz_post_ride ]]( self, from, to );
    t0 = gettime();
    if ( scripts\engine\utility::is_true( ok ) )
    {
        while ( s.arrivals == n0 && gettime() - t0 < 16000 )
            wait 0.05;
    }
    m1 = self scripts\cp\cp_persistence::get_player_currency();
    line = "[IWZ local] GL PROBE name=" + name + " started=" + scripts\engine\utility::is_true( ok ) + " arrived=" + ( s.arrivals - n0 ) + " spent=" + ( m0 - m1 )
        + " ms=" + ( gettime() - t0 ) + " px=" + int( self.origin[0] ) + " py=" + int( self.origin[1] ) + " pz=" + int( self.origin[2] ) + " fly=" + s.fly_ms;
    if ( isdefined( s.last ) )
        line += " lto=" + s.last.to + " lsegs=" + s.last.segs + " lprice=" + s.last.price + " lbb=" + s.last.blowback + " len=" + int( s.last.len ) + " lms=" + s.last.ms;
    h = s.hatches[to];
    if ( isdefined( h ) )
        line += " hdist=" + int( distance( self.origin, h.iwz_out ) ) + " volume=" + szpost_volume_of( self );
    print( line );
}

szpost_volume_of( p )
{
    foreach ( name, v in level.spawn_volume_array )
    {
        if ( isdefined( v ) && p istouching( v ) )
            return name;
    }
    return "none";
}

// the zombies alive within r of a point (an array of them)
szpost_near( at, r )
{
    out = [];
    foreach ( z in level.spawned_enemies )
    {
        if ( isdefined( z ) && isalive( z ) && distance( z.origin, at ) < r )
            out[out.size] = z;
    }
    return out;
}

szpost_gone( set )
{
    n = 0;
    foreach ( z in set )
    {
        if ( !isdefined( z ) || !isalive( z ) )
            n++;
    }
    return n;
}

// the zone and cull facts of one ride: the zombies within 1200 of the source hatch at launch and how many of them are gone at arrival (the stock
// far-from-players cleanup, or anything else), the spawn volumes active before, during (the most) and after, whether the destination's is active at arrival
szpost_zone_ride( name, from, to )
{
    s = level.iwz_t1;
    n0 = s.arrivals;
    dest = s.hatches[to].iwz_zone;
    set = szpost_near( s.hatches[from].iwz_out, 1200 );
    vols0 = level.active_spawn_volumes.size;
    names0 = szpost_vols();
    dest_before = szpost_vol_active( dest );
    ok = [[ level.iwz_post_ride ]]( self, from, to );
    t0 = gettime();
    vmax = vols0;
    far = 0;
    names_mid = names0;
    gone_at = -1;
    gone_d = -1;
    while ( scripts\engine\utility::is_true( ok ) && s.arrivals == n0 && gettime() - t0 < 16000 )
    {
        if ( level.active_spawn_volumes.size > vmax )
        {
            vmax = level.active_spawn_volumes.size;
            names_mid = szpost_vols();
        }
        d = distance( self.origin, s.hatches[from].iwz_out );
        if ( gone_at < 0 && szpost_gone( set ) > 0 )
        {
            gone_at = gettime() - t0;
            gone_d = int( d );
        }
        if ( d > far )
            far = d;
        wait 0.1;
    }
    print( "[IWZ local] GL PROBE name=" + name + " started=" + scripts\engine\utility::is_true( ok ) + " arrived=" + ( s.arrivals - n0 ) + " set=" + set.size + " gone=" + szpost_gone( set ) + " first_gone_ms=" + gone_at + " first_gone_rider_dist=" + gone_d
        + " vols0=" + vols0 + " vols_max=" + vmax + " vols1=" + level.active_spawn_volumes.size + " dest=" + dest + " dest_active_before=" + dest_before + " dest_active_at_arrival=" + szpost_vol_active( dest )
        + " farthest=" + int( far ) + " names0=" + names0 + " names_mid=" + names_mid + " names1=" + szpost_vols() );
}

// the control: the same zombies and the same time with the rider standing at the hatch (what the cleanup does with no ride)
szpost_stay( name, from, secs )
{
    s = level.iwz_t1;
    set = szpost_near( s.hatches[from].iwz_out, 1200 );
    wait secs;
    print( "[IWZ local] GL PROBE name=" + name + " set=" + set.size + " gone=" + szpost_gone( set ) + " secs=" + secs );
}

// test setup: a hatch unsealed without the 750 points and without a visit (so the zone it lies in stays unvisited)
szpost_unseal( id )
{
    h = level.iwz_t1.hatches[id];
    if ( isdefined( h ) )
        h.iwz_sealed = 0;
}

// the frames plan: start a ride at once (the plan's steps go on while it flies), keep its start time, wait for a time into it, print where it is
szpost_start( from, to )
{
    self.iwz_t1_rest_until = 0;
    ok = [[ level.iwz_post_ride ]]( self, from, to );
    level.szpost_t0 = gettime();
    print( "[IWZ local] GL PROBE name=start started=" + scripts\engine\utility::is_true( ok ) + " from=" + from + " to=" + to );
}

szpost_wait( ms )
{
    while ( gettime() - level.szpost_t0 < ms )
        wait 0.02;
}

szpost_mark( name )
{
    a = self getplayerangles();
    print( "[IWZ local] GL PROBE name=" + name + " ms=" + ( gettime() - level.szpost_t0 ) + " px=" + int( self.origin[0] ) + " py=" + int( self.origin[1] ) + " pz=" + int( self.origin[2] )
        + " ay=" + int( a[1] ) + " ap=" + int( a[0] ) + " arrivals=" + level.iwz_t1.arrivals + " riding=" + level.iwz_t1.riding );
}

// the frames plan: an empty capsule flies from `from` to `to` (the module's lab entry), its start time kept for szpost_wait
szpost_pass( from, to, secs )
{
    ok = [[ level.iwz_post_pass ]]( from, to, secs );
    level.szpost_t0 = gettime();
    print( "[IWZ local] GL PROBE name=pass started=" + scripts\engine\utility::is_true( ok ) + " from=" + from + " to=" + to );
}


// CP4 frames and real-input plans: stand `dist` in front of an entity (by targetname) on the floor and face it (as szq_face of the szq library does)
szpost_face( targetname, dist )
{
    e = getent( targetname, "targetname" );
    if ( !isdefined( e ) )
    {
        print( "[IWZ local] GL PROBE name=face_" + targetname + " found=0" );
        return;
    }
    f = anglestoforward( ( 0, e.angles[1], 0 ) );
    if ( isdefined( e.iwz_yaw ) )
        f = anglestoforward( ( 0, e.iwz_yaw, 0 ) );
    p = e.origin + f * dist;
    g = playerphysicstrace( ( p[0], p[1], e.origin[2] + 8 ), ( p[0], p[1], e.origin[2] - 200 ) );
    self setvelocity( ( 0, 0, 0 ) );
    self setorigin( g );
    wait 0.1;
    a = vectortoangles( e.origin - self geteye() );
    self setplayerangles( ( a[0], a[1], 0 ) );
    wait 0.4;
    print( "[IWZ local] GL PROBE name=face_" + targetname + " found=1 dist=" + int( distance( self geteye(), e.origin ) ) );
}

// the state a real-input plan reads back: the dial of a hatch, arrivals, the last arrival
szpost_state( name, id )
{
    s = level.iwz_t1;
    h = s.hatches[id];
    last = "none";
    if ( isdefined( s.last ) )
        last = s.last.to;
    dd = "none";
    if ( h.iwz_dial >= 0 )
        dd = s.ring[h.iwz_dial];
    print( "[IWZ local] GL PROBE name=" + name + " dial=" + h.iwz_dial + " dialed=" + dd + " arrivals=" + s.arrivals + " rides=" + s.rides + " last=" + last + " riding=" + s.riding + " records=" + s.records );
}

// the record budget (CP4: 24 script_models) and the resting capsules shown
szpost_records( name )
{
    s = level.iwz_t1;
    shown = 0;
    foreach ( id, h in s.hatches )
    {
        if ( isdefined( h.iwz_rest ) && !isdefined( h.iwz_rest.iwz_flying ) )
            shown++;
    }
    print( "[IWZ local] GL PROBE name=" + name + " records=" + s.records + " hatches=" + s.hatches.size + " rest=" + shown );
}

// the lever handle (CP4): where it is, its angles, whether it is hidden
szpost_lever( name )
{
    l = level.iwz_t1.lever;
    print( "[IWZ local] GL PROBE name=" + name + " defined=" + isdefined( l ) + " origin=" + l.origin + " angles=" + l.angles + " model=" + l.model );
}

// lab (CP4 lever diagnosis): a second handle model in front of the plate, and the facts of the real one
szpost_lever_test( name )
{
    l = level.iwz_t1.lever;
    f = anglestoforward( ( 0, l.iwz_yaw, 0 ) );
    t = spawn( "script_model", l.origin + f * 24 + ( 0, 0, 12 ) );
    t setmodel( "iwz_post_lever_handle" );
    t.angles = ( 0, l.iwz_yaw, 0 );
    d = getent( "iwz_t1_hatch_hall", "targetname" );
    print( "[IWZ local] GL PROBE name=" + name + " test_origin=" + t.origin + " real_origin=" + l.origin + " real_model=[" + l.model + "] door_model=[" + d.model + "] test_model=[" + t.model + "]" );
}
