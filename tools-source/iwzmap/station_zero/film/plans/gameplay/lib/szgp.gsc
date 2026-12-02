// szgp: probes of the gameplay contents (worker G, 2 Dec 2026). A gamelab library (plan field "libraries": ["szgp"]); called on the tested player with the "call" step; each prints
// "[IWZ local] GL PROBE name=<name> key=value ..." which `expect` reads as probe:<name>.<key>.

// gp_wheel: the stock magic wheel as the match left it: the zone it is active in (area_name of level.current_active_wheel; waits up to 20 s for the stock init to pick it), its
// place, and every wheel position that has a zone (count and area names; the stock wheels the map does not place are parked with no area and are not counted). Read only: nothing is moved.
gp_wheel( name )
{
    for ( i = 0; i < 200 && !isdefined( level.current_active_wheel ); i++ )
        wait 0.1;
    a = "none";
    x = 0;
    y = 0;
    if ( isdefined( level.current_active_wheel ) )
    {
        w = level.current_active_wheel;
        if ( isdefined( w.area_name ) )
            a = w.area_name;
        x = w.origin[0];
        y = w.origin[1];
    }
    n = 0;
    areas = "";
    foreach ( w in getentarray( "magic_wheel", "script_noteworthy" ) )
    {
        if ( isdefined( w.area_name ) )
        {
            n++;
            areas = areas + w.area_name + ";";
        }
    }
    print( "[IWZ local] GL PROBE name=" + name + " active=" + a + " x=" + x + " y=" + y + " wheels=" + n + " areas=" + areas );
}

// gp_perk: whether the player holds the stock perk `key` (self.zombies_perks[key], as a purchase sets it), how many perks, and the fast-reload flag that Quickies gives
gp_perk( name, key )
{
    has = 0;
    if ( isdefined( self.zombies_perks ) && isdefined( self.zombies_perks[key] ) && scripts\engine\utility::is_true( self.zombies_perks[key] ) )
        has = 1;
    fast = 0;
    if ( self hasperk( "specialty_fastreload" ) )
        fast = 1;
    print( "[IWZ local] GL PROBE name=" + name + " has=" + has + " fastreload=" + fast + " perks=" + self gl_perks() + " perklist=" + self gl_perk_names() );
}
