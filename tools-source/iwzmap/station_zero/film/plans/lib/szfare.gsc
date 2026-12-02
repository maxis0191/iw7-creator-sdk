// real round in the Fare Hall: every zombie the stock spawning makes is tracked from its first sight: where it came from, whether it came within 96 of the player, how long, or that it vanished / stood
fare_round( seconds )
{
    p = level.players[0];
    level.stop_spawning = 0;
    tr = [];
    n = 0;
    t0 = gettime();
    while ( gettime() - t0 < seconds * 1000 )
    {
        wait 0.25;
        if ( !isdefined( level.spawned_enemies ) )
            continue;
        foreach ( z in level.spawned_enemies )
        {
            if ( !isdefined( z ) || !isalive( z ) )
                continue;
            k = z getentitynumber();
            if ( !isdefined( tr[k] ) )
            {
                tr[k] = spawnstruct();
                tr[k].o = z.origin;
                tr[k].t = gettime();
                tr[k].z = z;
                tr[k].done = 0;
                tr[k].id = n;
                n++;
            }
        }
        foreach ( k, s in tr )
        {
            if ( s.done )
                continue;
            z = s.z;
            if ( !isdefined( z ) || !isalive( z ) )
            {
                s.done = 1;
                fare_line( s, "gone", gettime() - s.t );
                continue;
            }
            if ( distance( z.origin, p.origin ) < 96 )
            {
                s.done = 1;
                fare_line( s, "reached", gettime() - s.t );
                z dodamage( z.health + 1000, z.origin, p, p, "MOD_SUICIDE" );
                continue;
            }
            if ( gettime() - s.t > 40000 )
            {
                s.done = 1;
                fare_line( s, "timeout", gettime() - s.t );
                z dodamage( z.health + 1000, z.origin, p, p, "MOD_SUICIDE" );
            }
        }
    }
    level.stop_spawning = 1;
    print( "[IWZ local] GL PROBE name=fr_end seen=" + n + " wave=" + level.wave_num );
}

fare_line( s, how, ms )
{
    print( "[IWZ local] GL PROBE name=fr_" + s.id + " ox=" + int( s.o[0] ) + " oy=" + int( s.o[1] ) + " oz=" + int( s.o[2] ) + " res_" + how + "=1 ms=" + ms );
}
