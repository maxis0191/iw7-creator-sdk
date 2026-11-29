// sz_modules: opt-in
// Station Zero: a vision of its own for a section, switched on the player's zone (F5, 29 Nov 2026; docs/station-zero/redesign/F1-FARE-HALL.md section 7).
// One map-wide vision (fog that builds with distance) cannot fit rooms of different depth (F4's A/B: the Arcade's hall is in stock's range where the Fare Hall is flat).
// So each section may declare a vision of its own: the document writes it as a darkness variant under a spare stock vision name (settings.build.darkness.args
// --variants / --alias: custom names do not apply, darkness NOTES dk4 / dk6) and declares which zones use it with marker rows
//     [ "zone_vision", <stock vision name>, <zone>, origin, yaw ]        (film/zone_visions.py: the one table, a section adds a row there)
// Per player, four times a second: the spawn volume the player touches names his zone; the zone's vision is set with a 1 s blend when it changes, and the
// map's lit vision (empty name, or the private test dvar paris_iwz_lit_vision) is set when he leaves it. While the darkness module holds the dark vision
// (level.vision_set_override: power off) nothing here applies, so power off gives the dark state in every zone; at power on the zone vision applies at once.
// A rider at the Terminus (p.iwz_terminus_vision) keeps his own vision. The name last sent to a player is p.iwz_zvision (what `f5_zone_vision` style probes read).
// Self-contained (no call into another module or the level script by path).

init()
{
    if ( getdvar( "mapname" ) != "cp_iwz" || isdefined( level.iwz_visions ) )
        return;
    v = spawnstruct();
    level.iwz_visions = v;
    v.table = [];
    v.switches = 0;
    foreach ( m in visions_markers() )
    {
        if ( m[0] == "zone_vision" )
            v.table[m[2]] = m[1];
    }
    print( "[IWZ level] VISIONS table=" + v.table.size );
    if ( v.table.size > 0 )
        level thread visions_players();
}

// filled by the emit (sz_modules.py): [ kind, id, zone, origin, yaw ( , lo, hi ) ]
visions_markers()
{
    m = [];
    //@MARKERS@
    return m;
}

visions_players()
{
    level endon( "game_ended" );
    for ( ;; )
    {
        foreach ( p in level.players )
        {
            if ( isdefined( p ) && isalive( p ) )
                p visions_update();
        }
        wait 0.25;
    }
}

visions_lit()
{
    return getdvar( "paris_iwz_lit_vision" );
}

visions_zone_of()
{
    zn = "";
    foreach ( v in getentarray( "spawn_volume", "targetname" ) )
    {
        if ( isdefined( v.basename ) && self istouching( v ) && isdefined( level.iwz_visions.table[v.basename] ) )
            zn = v.basename;
    }
    return zn;
}

visions_update()
{
    if ( isdefined( level.vision_set_override ) || isdefined( self.iwz_terminus_vision ) || ( isdefined( self.iwz_busy ) && self.iwz_busy == "terminus" ) )
    {
        self.iwz_zvision = undefined;                   // the dark vision, or the Terminus's own, is on: apply again when it is gone
        return;
    }
    want = visions_lit();
    zn = self visions_zone_of();
    if ( zn != "" )
        want = level.iwz_visions.table[zn];
    if ( isdefined( self.iwz_zvision ) && self.iwz_zvision == want )
        return;
    self.iwz_zvision = want;
    self visionsetnakedforplayer( want, 1.0 );
    level.iwz_visions.switches++;
    print( "[IWZ level] VISION_SWITCH player=" + self.name + " zone=" + zn + " vision=" + want );
}
