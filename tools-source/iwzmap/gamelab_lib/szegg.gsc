// Station Zero Q2 (the Thirteen Minutes, slice 1): a gamelab library for plans that read modules/egg.gsc (plan field "libraries": ["szaccept", "szegg"]).
// It lives in the SDK, not in iw7-paris-server ops/gamelab/lib: run it with  forge run --library-dir <this folder> ... (the folder is added to the
// plan compiler's libraries for the run). It reads the state the module keeps (level.iwz_q2) and prints "GL PROBE name=<name> key=value" lines
// (expectations probe:<name>.<key>). It calls nothing of the module by path. Strings have no spaces in a probe: the board's spaces are written "_".

szegg_un( v )
{
    if ( !isdefined( v ) )
        return "undef";
    return v;
}

szegg_us( s )
{
    out = "";
    for ( i = 0; i < s.size; i++ )
    {
        c = s[i];
        if ( c == " " )
            c = "_";
        if ( c == "," )
            c = "+";
        out += c;
    }
    return out;
}

szegg_vol( p )
{
    if ( !isdefined( p ) || !isdefined( level.spawn_volume_array ) )
        return "none";
    foreach ( name, v in level.spawn_volume_array )
    {
        if ( isdefined( v ) && p istouching( v ) )
            return name;
    }
    return "none";
}

// how many ribbon pieces lie on the floor (the visible effect of the cut, read from the entities), and the bunting's height
szegg_down()
{
    n = 0;
    foreach ( e in level.iwz_q2.ribbonparts )
    {
        if ( isdefined( e ) && e.origin[2] < 40 )
            n++;
    }
    return n;
}

szegg_buntz()
{
    if ( !isdefined( level.iwz_q2.buntingent ) )
        return "none";
    return int( level.iwz_q2.buntingent.origin[2] );
}

// slice 3 (Q4): how far the drawer is out, how many manifest sheets left the printer's slot
szegg_drawer()
{
    q = level.iwz_q2;
    if ( !isdefined( q.drawerent ) )
        return "none";
    return int( distance( q.drawerent.origin, q.drawerent.iwz_shut ) );
}

szegg_sheets()
{
    n = 0;
    foreach ( e in level.iwz_q2.sheets )
    {
        if ( isdefined( e ) && distance( e.origin, e.iwz_start ) > 20 )
            n++;
    }
    return n;
}

szegg_items()
{
    if ( level.iwz_q2.items == "" )
        return "none";
    return szegg_us( level.iwz_q2.items );
}

szegg_lid()
{
    q = level.iwz_q2;
    if ( !isdefined( q.lident ) )
        return "none";
    return int( q.lident.angles[0] );
}

// the whole state of Q2 and what it reads of the others, one line, plus the tested player's place
szegg_state( name )
{
    q = level.iwz_q2;
    line = "[IWZ local] GL PROBE name=" + name + " q2=" + isdefined( q ) + " px=" + int( self.origin[0] ) + " py=" + int( self.origin[1] ) + " pz=" + int( self.origin[2] )
        + " volume=" + szegg_vol( self ) + " power=" + scripts\engine\utility::is_true( scripts\engine\utility::flag_exist( "power_on" ) && scripts\engine\utility::flag( "power_on" ) );
    if ( isdefined( level.iwz_terminus ) )
        line += " term=" + level.iwz_terminus.state;
    else
        line += " term=none";
    if ( isdefined( level.iwz_q1 ) )
        line += " q1road=" + level.iwz_q1.road_set + " q1armed=" + level.iwz_q1.armed;
    else
        line += " q1road=none q1armed=none";
    if ( isdefined( q ) )
    {
        line += " open=" + q.opened + " token=" + q.token + " count=" + q.count + " now=" + q.now + " board=" + szegg_us( q.board ) + " order=" + szegg_us( q.order )
            + " report=" + q.report + " ribbon=" + q.ribbon + " bunting=" + q.bunting + " lever47=" + q.lever47 + " refused=" + q.refused + " qevents=" + q.events
            + " key=" + q.key + " keyvis=" + q.keyvis + " punch=" + q.punch + " phone=" + q.phone + " rings=" + q.rings + " listened=" + q.listened + " tag=" + q.tag + " bypass=" + q.bypass + " lit=" + q.lit
            + " ribparts=" + q.ribbonparts.size + " ribdown=" + szegg_down() + " buntz=" + szegg_buntz()
            + " tab=" + szegg_us( q.tab );
        foreach ( l in q.labels )
            line += " m" + getsubstr( l, 3, 5 ) + "=" + q.done[l];
        line += " log=" + q.log + " drawer=" + q.drawer + " drawout=" + szegg_drawer() + " card=" + q.card + " core=" + q.core + " manifest=" + q.manifest + " sheets=" + q.sheets.size + " sheetsout=" + szegg_sheets()
            + " pagevis=" + q.pagevis + " cardvis=" + q.cardvis + " seatvis=" + q.seatvis + " can=" + q.can + " crown=" + q.crown + " crownparts=" + q.crownparts.size + " crownshown=" + q.crownshown
            + " stops=" + q.stops + " stopfails=" + q.stopfails + " note=" + q.note + " blower=" + q.blower + " blowlit=" + q.blowlit + " blowlamps=" + q.blowlamps.size
            + " capsule=" + q.capsule + " claimed=" + q.claimed + " lid=" + q.lid + " lidang=" + szegg_lid() + " tape=" + q.tape + " tapevis=" + q.tapevis + " items=" + szegg_items();
        line += " has_log=" + isdefined( q.logent ) + " has_core=" + isdefined( q.coreent ) + " has_can=" + isdefined( q.canent ) + " has_crown=" + isdefined( q.crownent ) + " has_stops=" + q.stopents.size
            + " has_play=" + isdefined( q.playent ) + " has_capsule=" + isdefined( q.capent ) + " has_tape=" + isdefined( q.tapeent );
        line += " has_token=" + isdefined( q.tokenent ) + " has_report=" + isdefined( q.reportent ) + " has_ribbon=" + isdefined( q.ribbonent ) + " has_lever=" + isdefined( q.leverent )
            + " has_hatch=" + isdefined( q.hatchent ) + " has_punch=" + isdefined( q.punchent ) + " has_phone=" + isdefined( q.phoneent ) + " has_tag=" + isdefined( q.tagent ) + " has_breaker=" + isdefined( q.breakerent );
        if ( isdefined( q.pages ) )
            line += " pagecount=" + q.pagecount + " pageplaced=" + q.pageplaced + " pagereads=" + q.pagereads + " pageorder=" + szegg_us( q.pageorder ) + " found=" + szegg_us( q.found )
                + " canmodel=" + q.canmodel + " mtseq=" + q.mt_seq + " mtwrites=" + q.mt_writes + " mtlen=" + q.mt_body.size;
    }
    print( line );
}

// the tested player to the front of an object of the module (on the floor, facing it); which: token, report, ribbon, lever, hatch, punch, phone, tag, breaker
szegg_go( which )
{
    q = level.iwz_q2;
    e = undefined;
    if ( which == "token" )
        e = q.tokenent;
    else if ( which == "report" )
        e = q.reportent;
    else if ( which == "ribbon" )
        e = q.ribbonent;
    else if ( which == "lever" )
        e = q.leverent;
    else if ( which == "hatch" )
        e = q.hatchent;
    else if ( which == "punch" )
        e = q.punchent;
    else if ( which == "phone" )
        e = q.phoneent;
    else if ( which == "tag" )
        e = q.tagent;
    else if ( which == "breaker" )
        e = q.breakerent;
    else if ( which == "log" )
        e = q.logent;
    else if ( which == "card" )
        e = q.cardent;
    else if ( which == "core" )
        e = q.coreent;
    else if ( which == "can" )
        e = q.canent;
    else if ( which == "crown" )
        e = q.crownent;
    else if ( which == "play" )
        e = q.playent;
    else if ( which == "capsule" )
        e = q.capent;
    else if ( which == "tape" )
        e = q.tapeent;
    else if ( which == "fare" )
        e = q.fareent;
    else if ( getsubstr( which, 0, 4 ) == "page" && which.size == 5 && isdefined( q.pageents ) )
        e = q.pageents[int( getsubstr( which, 4, 5 ) ) - 1];
    else if ( getsubstr( which, 0, 4 ) == "stop" && which.size == 5 )
        e = q.stopents[int( getsubstr( which, 4, 5 ) ) - 1];
    if ( !isdefined( e ) )
    {
        print( "[IWZ local] GL PROBE name=go_" + which + " found=0" );
        return;
    }
    // 56 in front of it along its yaw (the object's own facing is where a player stands to use it)
    yaw = e.angles[1];
    if ( which == "ribbon" )
        yaw = yaw + 90;
    if ( which == "tag" && isdefined( q.tagent ) )
        yaw = q.tagent.angles[1];                         // the ribbon runs along its yaw: stand beside it, on the hall side (north of the gate line)
    spot = e.origin + anglestoforward( ( 0, yaw, 0 ) ) * 56;
    g = playerphysicstrace( spot + ( 0, 0, 32 ), spot - ( 0, 0, 120 ) );
    self setvelocity( ( 0, 0, 0 ) );
    self setorigin( g );
    self setplayerangles( ( 0, yaw + 180, 0 ) );
    wait 0.3;
    print( "[IWZ local] GL PROBE name=go_" + which + " found=1 dist=" + int( distance( self.origin, e.origin ) ) );
}

szegg_ending( name )
{
    q = level.iwz_q2;
    weapon = self getcurrentweapon();
    tier = 0;
    if ( weapon != "none" )
    {
        tier = self scripts\cp\cp_weapon::get_weapon_level( weapon );
        weapon = getweaponbasename( weapon );    // perks rebuild a held weapon with attachments (iw7_fhr_zm+doubletap+...): report the weapon, not its build
    }
    weps = "";
    foreach ( w in self getweaponslistall() )
        weps = weps + w + ",";
    detail = "none";
    if ( q.board_detail != "" )
        detail = szegg_us( q.board_detail );
    card = "none";
    if ( q.card_title != "" )
        card = szegg_us( q.card_title );
    print( "[IWZ local] GL PROBE name=" + name + " ending=" + q.ending + " ending_order=" + szegg_us( q.ending_order )
        + " board=" + szegg_us( q.board ) + " detail=" + detail + " tab=" + szegg_us( q.tab_terminus )
        + " clock=" + q.clock + " complete=" + q.complete + " card=" + card + " gate=" + isdefined( q.fareent )
        + " fare=" + isdefined( self.iwz_q2_fare ) + " fares=" + q.fares + " returned=" + q.returned_fares + " tape_segment=" + q.tape_segment
        + " tier=" + tier + " weapon=" + weapon + " weps=" + szegg_us( weps ) + " perks=" + self gl_perks()
        + " quiet_wave=" + q.quiet_wave + " quiet_peak=" + q.quiet_peak + " wave=" + level.wave_num );
}

// An engine bot never finishes a weapon switch by itself (gamelab_rt gl_give). Finish the switch the game asked for, to a weapon
// the player already holds with this base name; never give one, so a weapon the game did not return stays missing.
szegg_hand( base )
{
    target = undefined;
    foreach ( w in self getweaponslistall() )
    {
        if ( getweaponbasename( w ) == base )
            target = w;
    }
    if ( !isdefined( target ) )
        return;
    for ( n = 0; n < 20 && self getcurrentweapon() != target; n++ )
    {
        if ( n == 0 && level.gl_headless )
            self setspawnweapon( target );
        self switchtoweaponimmediate( target );
        wait 0.1;
    }
}

// Set the normal per-weapon PaP level for the FHR given by the plan. Fare validation still uses the real inventory and PaP getter.
szegg_fare_fixture()
{
    if ( getdvar( "gamelab" ) == "" || !self hasweapon( "iw7_fhr_zm" ) || !isdefined( self.pap ) )
        return;
    self.pap["fhr"] = spawnstruct();
    self.pap["fhr"].lvl = 2;
}

// the knife: a melee blow on the ribbon's model through the stock damage path
szegg_hit()
{
    q = level.iwz_q2;
    if ( !isdefined( q.ribbonent ) )
    {
        print( "[IWZ local] GL PROBE name=hit found=0" );
        return;
    }
    q.ribbonent dodamage( 100, self.origin, self, self, "MOD_MELEE" );
    wait 0.5;
    print( "[IWZ local] GL PROBE name=hit found=1 ribbon=" + q.ribbon );
}

// a blow that is not a melee one (a bullet): the ribbon is not cut by it
szegg_shoot()
{
    q = level.iwz_q2;
    if ( !isdefined( q.ribbonent ) )
        return;
    q.ribbonent dodamage( 100, self.origin, self, self, "MOD_PISTOL_BULLET" );
    wait 0.5;
    print( "[IWZ local] GL PROBE name=shoot ribbon=" + q.ribbon );
}

// the swing read: the melee button held for a second (the dvar is the module's lab entry), as a bot cannot press it
szegg_swing()
{
    setdvar( "iwz_test_melee", "1" );
    wait 1;
    setdvar( "iwz_test_melee", "0" );
    wait 0.3;
    print( "[IWZ local] GL PROBE name=swing ribbon=" + level.iwz_q2.ribbon );
}

// stand in for a Q1 that has done its road (a lab state set on the 19-zone line's data structure; never on the film line)
szegg_q1_road( v )
{
    if ( !isdefined( level.iwz_q1 ) )
    {
        print( "[IWZ local] GL PROBE name=q1_road found=0" );
        return;
    }
    level.iwz_q1.road_set = v;
    level.iwz_q1.armed = v;
    print( "[IWZ local] GL PROBE name=q1_road found=1 road=" + v );
}
