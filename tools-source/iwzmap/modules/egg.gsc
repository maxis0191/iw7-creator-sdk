// sz_modules: opt-in
// Station Zero, package Q2: the Thirteen Minutes (iw7-creator-sdk docs/station-zero/15-THIRTEEN-MINUTES.md), slice 1.
// Once the Terminus is open (the Pack-a-Punch road is done) the players take the Zero token at the Fare Hall token booth (hold Use);
// the token carries the twelve minutes 23:48 .. 23:59 (Tab: ZERO TOKEN, MINUTES n/12), each a small act in its zone. Slice 1 builds three:
//   23:48 the Cordon      the Transit Cop's typewriter: hold Use, the report reprints with CARRIER instead of GAS
//   23:49 the Fare Hall   the inauguration ribbon across the platform gate: melee it (a damage trigger on the ribbon model; the melee swing is also read,
//                         as modules/zero_stud.gsc does, for a model that takes no knife hit), the bunting falls
//   23:51 the Signal Cabin lever 47, the lone lever left pulled over (a ninth lever: the frame of 40 has eight working levers, 47 is none of them):
//                         hold Use, only after the road is set
// Slice 2 (Q3) adds four more:
//   23:50 the Arcade      Heel & Key's lost property hatch: the tagged skate key on its board, hold Use, it goes into the hatch
//   23:52 the Police Post Pell's brass punch on the duty desk (a STAND-IN: the Night Inspector boss does not exist, the punch lies on the desk), hold Use to punch the token
//   23:53 the Car Barn    the foreman's pay phone: it rings only on a round's last zombie; lift it (hold Use), listen 3 s, hang up (hold Use)
//   23:54 the Converter   the DO NOT RESTART tag of G-2 (hold Use takes it) pinned on the bypass feed breaker (hold Use): the bypass lamps go dark
// The other five minutes are slice 3. A minute may be done in any order; the board counts them: "047 - DUE 00:00 - NOW 23:4x".
// "The Terminus is open": level.iwz_q1.armed (the 19-zone line's Q1, modules/quest.gsc: the Handle fitted) or, on the film line that has no
// Q1, level.iwz_terminus (modules/terminus.gsc) armed. "The road is set": level.iwz_q1.road_set; on a line without Q1 the road gate is the
// Terminus being open. Both are read as data: this module calls nothing of the other modules or of the level script by path, so the same file
// runs from the map zone (scripts/cp/maps/<map>/<map>_egg.gsc) or as a server custom script on a built map.
// Version 1: stand-in stock models (no stock typewriter exists: the tape recorder stands for it), stock sounds, the card lines of
// docs/station-zero/zones/*.md (copy by Gemini Neon, read by the lead; marked where this file adds a line of its own). The Tab screen is LUI and
// not built: its content is level.iwz_q2.tab (strings), printed on every change. Every state change prints "[IWZ level] Q2 ..."; the
// whole state is level.iwz_q2 (read as data by the gamelab library szegg).
// Test entries (lab sessions only, dvar "gamelab" set): iwz_test_hold 1 = a Use counts as held, 0 = a tap (shared with Q1);
// iwz_test_melee 1 = the melee button counts as held (a headless bot cannot swing).

init()
{
    if ( getdvar( "mapname" ) != "cp_iwz" || isdefined( level.iwz_q2 ) )
        return;
    q = spawnstruct();
    level.iwz_q2 = q;
    q.labels = [ "23:48", "23:49", "23:50", "23:51", "23:52", "23:53", "23:54", "23:55", "23:56", "23:57", "23:58", "23:59" ];
    q.done = [];
    foreach ( l in q.labels )
        q.done[l] = 0;
    q.count = 0;
    q.order = "";
    q.now = "23:47";
    q.opened = 0;
    q.token = "none";
    q.report = "GAS";
    q.ribbon = "tied";
    q.bunting = "hung";
    q.lever47 = "pulled";
    q.key = "unclaimed";
    q.punch = "loose";
    q.phone = "silent";
    q.tag = "g2";
    q.bypass = "live";
    q.rings = 0;
    q.listened = 0;
    q.peak = 0;
    q.keyvis = 0;
    q.ringready = 0;
    q.refused = 0;
    q.events = 0;
    q.board = "";
    q.tab = "";
    q.markers = q2_markers();
    q.tokenent = undefined;
    q.reportent = undefined;
    q.ribbonent = undefined;
    q.leverent = undefined;
    q.ribbonparts = [];
    q.buntingent = undefined;
    q.hatchent = undefined;
    q.punchent = undefined;
    q.phoneent = undefined;
    q.tagent = undefined;
    q.breakerent = undefined;
    q.lamps = [];
    q.lit = 0;
    q2_tab();
    q2_log( "INIT markers=" + q.markers.size );
    level thread q2_main();
}

// filled by the emit (sz_modules.py): [ kind, id, zone, origin, yaw ( , lo, hi ) ]
q2_markers()
{
    m = [];
    //@MARKERS@
    return m;
}

q2_marker( kind )
{
    foreach ( m in level.iwz_q2.markers )
    {
        if ( m[0] == kind )
            return m;
    }
    return undefined;
}

q2_log( text )
{
    level.iwz_q2.events++;
    print( "[IWZ level] Q2 " + text + " t=" + gettime() );
}

// ---------------------------------------------------------------------------------------------- gates (read as data)

// the Terminus is open: Q1's Handle is fitted (armed), or the film line's Terminus module is armed (power; its state leaves "unarmed")
q2_terminus_open()
{
    if ( isdefined( level.iwz_q1 ) )
        return level.iwz_q1.armed == 1 || level.iwz_q1.visits > 0;
    if ( isdefined( level.iwz_terminus ) )
        return level.iwz_terminus.state != "init" && level.iwz_terminus.state != "unarmed" && level.iwz_terminus.state != "no_terminus";
    return 0;
}

// the road is set: Q1's three lit levers pulled; without Q1 the Terminus being open stands for it
q2_road_set()
{
    if ( isdefined( level.iwz_q1 ) )
        return level.iwz_q1.road_set == 1;
    return q2_terminus_open();
}

q2_downed( p )
{
    return scripts\engine\utility::is_true( p.inlaststand );
}

// a Use held for 'seconds' by a player who stays near and on his feet; lab sessions can answer for a bot (no buttons)
q2_hold( p, ent, seconds )
{
    if ( ( getdvar( "gamelab" ) != "" || getdvar( "soak_driver" ) == "1" ) && getdvar( "iwz_test_hold" ) != "" )
        return getdvarint( "iwz_test_hold" ) == 1;
    t = 0;
    while ( t < seconds )
    {
        if ( !isdefined( p ) || !isalive( p ) || q2_downed( p ) || !p usebuttonpressed() || distance( p.origin, ent.origin ) > 140 )
            return 0;
        wait 0.05;
        t += 0.05;
    }
    return 1;
}

q2_sound( ent, alias )
{
    if ( isdefined( level.iwz_q2.sounds[alias] ) && level.iwz_q2.sounds[alias] )
        ent playsound( alias );
}

q2_local_sound( p, alias )
{
    if ( isdefined( level.iwz_q2.sounds[alias] ) && level.iwz_q2.sounds[alias] )
        p playlocalsound( alias );
}

q2_usable( model, origin, yaw, name, hint )
{
    e = spawn( "script_model", origin );
    e setmodel( model );
    e.angles = ( 0, yaw, 0 );
    e.targetname = name;
    e makeusable();
    e sethintstring( hint );
    return e;
}

// ---------------------------------------------------------------------------------------------- main

q2_main()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    level thread q2_players();
    wait 1;
    q.sounds = [];
    names = [ "zmb_item_pickup", "purchase_deny", "zmb_challenge_complete", "zmb_wheel_spin_tick", "trap_waterfall_valve", "zmb_shooting_gal_bell", "zmb_shooting_gal_buzz" ];
    foreach ( n in names )
        q.sounds[n] = soundexists( n );
    q2_spawn_token();
    q2_spawn_report();
    q2_spawn_ribbon();
    q2_spawn_lever();
    q2_spawn_hatch();
    q2_spawn_punch();
    q2_spawn_phone();
    q2_spawn_bypass();
    q2_log( "PLACED token=" + isdefined( q.tokenent ) + " report=" + isdefined( q.reportent ) + " ribbon=" + isdefined( q.ribbonent ) + " lever=" + isdefined( q.leverent )
        + " hatch=" + isdefined( q.hatchent ) + " punch=" + isdefined( q.punchent ) + " phone=" + isdefined( q.phoneent ) + " tag=" + isdefined( q.tagent ) + " breaker=" + isdefined( q.breakerent ) );
    while ( !q2_terminus_open() )
        wait 0.5;
    q.opened = 1;
    if ( isdefined( q.tokenent ) )
        q.tokenent sethintstring( "Hold Use to take the Zero token" );
    q2_log( "OPEN the Terminus is open: the Zero token can be taken" );
    q2_refresh_hints();
}

q2_refresh_hints()
{
    q = level.iwz_q2;
    if ( isdefined( q.reportent ) && q.done["23:48"] == 0 )
        q.reportent sethintstring( q2_hint( "Type the true cause on the report" ) );
    if ( isdefined( q.ribbonent ) && q.done["23:49"] == 0 )
        q.ribbonent sethintstring( q2_hint( "Cut the inauguration ribbon" ) );
    if ( isdefined( q.leverent ) && q.done["23:51"] == 0 )
        q.leverent sethintstring( q2_hint( "Set lever 47 back to danger" ) );
    if ( isdefined( q.hatchent ) && q.done["23:50"] == 0 )
        q.hatchent sethintstring( q2_hint( "Return the tagged skate key" ) );
    if ( isdefined( q.punchent ) && q.done["23:52"] == 0 )
        q.punchent sethintstring( q2_hint( "Punch the Zero token with Pell's punch" ) );
    if ( isdefined( q.phoneent ) && q.done["23:53"] == 0 )
        q.phoneent sethintstring( q2_hint( "Answer the foreman's pay phone" ) );
    if ( isdefined( q.tagent ) && q.done["23:54"] == 0 && q.tag == "g2" )
        q.tagent sethintstring( q2_hint( "Take the DO NOT RESTART tag off G-2" ) );
    if ( isdefined( q.breakerent ) && q.done["23:54"] == 0 )
        q.breakerent sethintstring( q2_hint( "Tag the bypass feed breaker" ) );
}

// before the token is taken a minute's object tells what is missing (PLACEHOLDER COPY: Neon)
q2_hint( text )
{
    q = level.iwz_q2;
    if ( q.token != "taken" )
        return "Needs the Zero token (Fare Hall token booth)";
    return text;
}

// ---------------------------------------------------------------------------------------------- per-player text

// the board line and one message line per player; the board stands below Q1's line when Q1 runs (y 22 is Q1's)
q2_players()
{
    level endon( "game_ended" );
    foreach ( p in level.players )
        p thread q2_player_hud();
    for ( ;; )
    {
        level waittill( "connected", p );
        p thread q2_player_hud();
    }
}

q2_player_hud()
{
    self endon( "disconnect" );
    if ( isdefined( self.iwz_q2_board ) )
        return;
    y = 22;
    if ( isdefined( level.iwz_q1 ) )
        y = 40;
    b = newclienthudelem( self );
    b.x = 0;
    b.y = y;
    b.alignx = "center";
    b.aligny = "top";
    b.horzalign = "center";
    b.vertalign = "top";
    b.fontscale = 1.1;
    b.color = ( 1, 0.78, 0.35 );
    b.alpha = 0.9;
    b.sort = 2;
    b.hidewheninmenu = 1;
    b settext( level.iwz_q2.board );
    self.iwz_q2_board = b;
    m = newclienthudelem( self );
    m.x = 0;
    m.y = 124;
    m.alignx = "center";
    m.aligny = "middle";
    m.horzalign = "center";
    m.vertalign = "middle";
    m.fontscale = 1.3;
    m.color = ( 1, 1, 1 );
    m.alpha = 0;
    m.sort = 3;
    m.hidewheninmenu = 1;
    m settext( "" );
    self.iwz_q2_msg = m;
}

q2_board( text )
{
    level.iwz_q2.board = text;
    q2_log( "BOARD " + text );
    foreach ( p in level.players )
    {
        if ( isdefined( p.iwz_q2_board ) )
            p.iwz_q2_board settext( text );
    }
}

q2_msg( p, text, seconds )
{
    if ( !isdefined( p ) || !isdefined( p.iwz_q2_msg ) )
        return;
    p notify( "iwz_q2_msg" );
    p.iwz_q2_msg settext( text );
    p.iwz_q2_msg.alpha = 1;
    p thread q2_msg_fade( seconds );
}

q2_msg_fade( seconds )
{
    self endon( "disconnect" );
    self endon( "iwz_q2_msg" );
    wait seconds;
    if ( isdefined( self.iwz_q2_msg ) )
    {
        self.iwz_q2_msg fadeovertime( 0.5 );
        self.iwz_q2_msg.alpha = 0;
    }
}

q2_msg_all( text, seconds )
{
    foreach ( p in level.players )
        q2_msg( p, text, seconds );
}

// the Tab entry of the quest (the Tab screen is LUI, not built: the strings are the data it will show)
q2_tab()
{
    q = level.iwz_q2;
    t = "";
    if ( q.token == "taken" )
        t = "ZERO TOKEN - MINUTES " + q.count + "/12";
    else
        t = "ZERO TOKEN - NOT TAKEN - MINUTES " + q.count + "/12";
    q.tab = t;
    q2_log( "TAB " + t );
}

// a minute is done: the token's notch, the board, the card's board line
q2_minute( label, tabline, boardline, p )
{
    q = level.iwz_q2;
    if ( q.done[label] == 1 )
        return;
    q.done[label] = 1;
    q.count++;
    if ( q.order != "" )
        q.order += ",";
    q.order += label;
    q.now = label;
    q2_tab();
    q2_log( "MINUTE " + label + " by=" + p.name + " minutes=" + q.count + "/12 tab=" + tabline );
    q2_board( "047 - DUE 00:00 - NOW " + label );
    q2_msg_all( boardline, 4 );
}

// ---------------------------------------------------------------------------------------------- the Zero token (H10)

q2_spawn_token()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_token" );
    if ( !isdefined( m ) )
        return;
    // the token itself is the film's authored disc under its dome; this is its use point (invisible)
    q.tokenent = q2_usable( "tag_origin", m[3] + ( 0, 0, 52 ), m[4], "iwz_q2_token", "The booth is shut: the Terminus is closed" );
    q.tokenent thread q2_token_use();
}

q2_token_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.token == "taken" || q2_downed( p ) )
            continue;
        if ( !q.opened )
        {
            q.refused++;
            q2_msg( p, "THE BOOTH IS SHUT: THE TERMINUS IS CLOSED", 2.5 );
            q2_local_sound( p, "purchase_deny" );
            q2_log( "REFUSED token why=closed by=" + p.name );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 1.5 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO TAKE THE ZERO TOKEN", 1.5 );
            continue;
        }
        q.token = "taken";
        self makeunusable();
        q2_local_sound( p, "zmb_item_pickup" );
        q2_msg_all( "THE ZERO TOKEN: ITS HOLE IS WHERE THE BAR SHOULD BE", 4 );
        q2_tab();
        q2_log( "TOKEN taken by=" + p.name );
        q2_board( "047 - DUE 00:00 - NOW " + q.now );
        q2_refresh_hints();
    }
}

// a minute's object is used before its turn: why not (the same refusal for all three)
q2_refuse( p, why, text )
{
    q = level.iwz_q2;
    q.refused++;
    q2_msg( p, text, 2.5 );
    q2_local_sound( p, "purchase_deny" );
    q2_log( "REFUSED why=" + why + " by=" + p.name );
}

// ---------------------------------------------------------------------------------------------- 23:48 the Cordon: the report

q2_spawn_report()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_typewriter" );
    if ( !isdefined( m ) )
        return;
    // no stock typewriter model exists in the dumps: the tape recorder of cp_town stands for it (a hero stand-in, version 1)
    q.reportent = q2_usable( "cp_town_tape_recorder", m[3] + ( 0, 0, 36 ), m[4], "iwz_q2_report", "Needs the Zero token (Fare Hall token booth)" );
    q.reportent thread q2_report_use();
}

q2_report_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:48"] == 1 || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        q2_local_sound( p, "zmb_wheel_spin_tick" );
        ok = q2_hold( p, self, 3 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "KEEP HOLDING USE TO TYPE", 1.5 );
            continue;
        }
        q.report = "CARRIER";
        self makeunusable();
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "REPORT reprinted GAS -> CARRIER by=" + p.name );
        q2_minute( "23:48", "Reprinted the Transit Cop's report on Lodestar letterhead to read CARRIER, ending Port Halcyon's gas-leak cover story.", "INCIDENT CAUSE - CARRIER", p );
    }
}

// ---------------------------------------------------------------------------------------------- 23:49 the Fare Hall: the ribbon

q2_spawn_ribbon()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_ribbon" );
    if ( !isdefined( m ) )
        return;
    // the ribbon and the gala bunting are SCRIPT MODELS (Q3: the film's baked ribbon is gone): the stock queue rope in four pieces side by side across the gate (192 across, the
    // marker the middle, its yaw the way it runs), the stock street bunting hung above it; a cut drops them. The anchor (an invisible entity at the middle) takes the knife and
    // the swing read; every piece also takes a melee blow (a model with no collision takes none: the swing read is the one that works in the game, measured 3 Dec 2026).
    a = spawn( "script_model", m[3] + ( 0, 0, 58 ) );
    a setmodel( "tag_origin" );
    a.angles = ( 0, m[4], 0 );
    a.targetname = "iwz_q2_ribbon";
    a setcandamage( 1 );
    q.ribbonent = a;
    q.ribbonent thread q2_ribbon_damage();
    run = anglestoforward( ( 0, m[4], 0 ) );
    for ( k = 0; k < 4; k++ )
    {
        e = spawn( "script_model", m[3] + run * ( -96 + 48 * k ) + ( 0, 0, 66 ) );
        e setmodel( "queue_pole_rope_b_iw6" );
        e.angles = ( 0, m[4], 0 );
        e.targetname = "iwz_q2_ribbon_part";
        e setcandamage( 1 );
        e thread q2_ribbon_damage();
        q.ribbonparts[q.ribbonparts.size] = e;
    }
    b = spawn( "script_model", m[3] + run * -134 + ( 0, -2, 124 ) );
    b setmodel( "decor_ph_street_banner_flags_01_plain" );
    b.angles = ( 0, m[4], 0 );
    b.targetname = "iwz_q2_bunting";
    q.buntingent = b;
    level thread q2_ribbon_swing();
}

// the model took a blow: a melee one cuts it
q2_ribbon_damage()
{
    level endon( "game_ended" );
    self endon( "death" );
    for ( ;; )
    {
        self waittill( "damage", amount, attacker, dir, point, mod );
        if ( !isdefined( mod ) || !isdefined( attacker ) || !isplayer( attacker ) )
            continue;
        if ( issubstr( mod, "MELEE" ) )
            q2_ribbon_cut( attacker, "damage" );
    }
}

// the swing itself, read as the zero stud does (a new press of the melee button, aimed at the ribbon, within reach): a model with no collision takes no knife hit
q2_ribbon_swing()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        if ( q.done["23:49"] == 1 || !isdefined( q.ribbonent ) )
            return;
        foreach ( p in level.players )
        {
            if ( isdefined( p ) && isalive( p ) )
                p q2_melee_watch();
        }
        wait 0.05;
    }
}

q2_melee_watch()
{
    held = self meleebuttonpressed();
    if ( getdvar( "gamelab" ) != "" && getdvarint( "iwz_test_melee" ) == 1 )
        held = 1;
    was = isdefined( self.iwz_q2_held ) && self.iwz_q2_held;
    self.iwz_q2_held = held;
    if ( !held || was || q2_downed( self ) )
        return;
    r = level.iwz_q2.ribbonent;
    if ( !isdefined( r ) )
        return;
    eye = self geteye();
    fwd = anglestoforward( self getplayerangles() );
    // the nearest point of the ribbon (a segment 192 long about the middle, along its yaw)
    run = anglestoforward( ( 0, r.angles[1], 0 ) );
    t = vectordot( eye - r.origin, run );
    if ( t > 96 )
        t = 96;
    if ( t < -96 )
        t = -96;
    near = r.origin + run * t;
    if ( distance( eye, near ) > 100 )
        return;
    if ( vectordot( fwd, vectornormalize( near - eye ) ) < 0.6 )
        return;
    q2_ribbon_cut( self, "swing" );
}

q2_ribbon_cut( p, how )
{
    q = level.iwz_q2;
    if ( q.done["23:49"] == 1 || q.ribbon == "cut" )
        return;
    if ( q.token != "taken" )
    {
        q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
        return;
    }
    q.ribbon = "cut";
    q.bunting = "fallen";
    if ( isdefined( q.ribbonent ) )
        q.ribbonent setcandamage( 0 );
    // the ribbon drops from the posts to the floor in pieces, the bunting comes down after it
    foreach ( e in q.ribbonparts )
    {
        e setcandamage( 0 );
        e moveto( ( e.origin[0], e.origin[1], 22 ), 0.5 + randomfloat( 0.3 ), 0.3, 0 );
        e rotateroll( -40 + randomint( 80 ), 0.7 );
    }
    if ( isdefined( q.buntingent ) )
    {
        q.buntingent moveto( ( q.buntingent.origin[0], q.buntingent.origin[1], 50 ), 1.1, 0.6, 0 );
        q.buntingent rotateroll( 8, 1.1 );
    }
    q2_sound( q.ribbonent, "zmb_shooting_gal_bell" );
    q2_log( "RIBBON cut how=" + how + " by=" + p.name );
    q2_minute( "23:49", "Severed the uncut inauguration ribbon at the platform gate, dropping the gala bunting and finishing Dellinger's stalled ceremony.", "INAUGURATION - CONCLUDED", p );
}

// ---------------------------------------------------------------------------------------------- 23:51 the Signal Cabin: lever 47

q2_spawn_lever()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_lever" );
    if ( !isdefined( m ) )
        return;
    // lever 47: the frame has forty levers, eight working (Q1's) and lever 47 a ninth in a dead slot; the stock panel switch, left pulled over
    l = q2_usable( "icbm_electricpanel_switch_02", m[3] + ( 0, 0, 40 ), m[4], "iwz_q2_lever47", "Needs the Zero token (Fare Hall token booth)" );
    l.iwz_base = l.angles;
    l.angles = l.iwz_base + ( 0, 0, 70 );
    q.leverent = l;
    l thread q2_lever_use();
}

q2_lever_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:51"] == 1 || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( !q2_road_set() )
        {
            q2_refuse( p, "road", "THE ROAD IS NOT SET: LEVER 47 WILL NOT MOVE" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO SET LEVER 47 BACK", 1.5 );
            continue;
        }
        q.lever47 = "danger";
        self rotateto( self.iwz_base, 0.5 );
        self makeunusable();
        q2_sound( self, "trap_waterfall_valve" );
        q2_log( "LEVER47 danger by=" + p.name );
        q2_minute( "23:51", "Lever 47 was returned to danger in the order shown by the eight moving levers. The signal road behind run 047 finally closed.", "LEVER 47 RESTORED TO DANGER", p );
    }
}

// ---------------------------------------------------------------------------------------------- 23:50 the Arcade: Heel & Key's lost property hatch

q2_spawn_hatch()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_hatch" );
    if ( !isdefined( m ) )
        return;
    // the red-tagged skate key waits in the hatch's tray (the film's board on the counter's front edge, in the plane of the stall's clip: a use point behind the clip draws no prompt).
    // The stock locker key is the use point itself; a hold sends it into the hatch.
    k = q2_usable( "cp_disco_subway_locker_key", m[3] + ( 0, 0, 56 ), m[4], "iwz_q2_hatch", "Needs the Zero token (Fare Hall token booth)" );
    q.hatchent = k;
    q.keyvis = 1;
    k thread q2_hatch_use();
}

q2_hatch_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:50"] == 1 || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO HAND THE KEY IN", 1.5 );
            continue;
        }
        q.key = "handed";
        self makeunusable();
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "HATCH key handed in by=" + p.name );
        q2_minute( "23:50", "Handed the Roller's tagged skate key into Heel & Key's lost property hatch, closing the unclaimed ledger of the 23:47.", "LOST PROPERTY - ACCOUNTED", p );
        // the key goes into the hatch (north, through the counter's face) and is gone
        self moveto( self.origin + ( 0, 18, 2 ), 0.7, 0.2, 0.2 );
        wait 0.8;
        self hide();
        q.keyvis = 0;
    }
}

// ---------------------------------------------------------------------------------------------- 23:52 the Police Post: Pell's punch

q2_spawn_punch()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_punch" );
    if ( !isdefined( m ) )
        return;
    // STAND-IN: the Night Inspector (boss, H6) does not exist yet, so Pell's brass punch lies on the duty desk instead of dropping at his death. No stock punch model exists: the stock pliers stand for it.
    p = q2_usable( "zmb_tool_pliers_01", m[3] + ( 0, 0, 36 ), m[4], "iwz_q2_punch", "Needs the Zero token (Fare Hall token booth)" );
    p.iwz_base = p.origin;
    q.punchent = p;
    p thread q2_punch_use();
}

q2_punch_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:52"] == 1 || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO PUNCH THE TOKEN", 1.5 );
            continue;
        }
        q.punch = "punched";
        self makeunusable();
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "PUNCH the token punched by=" + p.name );
        // the jaws close: the punch lifts off the desk and comes down on the token
        self moveto( self.iwz_base + ( 0, 0, 8 ), 0.25 );
        wait 0.3;
        self moveto( self.iwz_base, 0.15 );
        // PLACEHOLDER COPY (Neon): the note under the punch, stand-in for the Inspector who does not exist yet
        q2_msg_all( "A NOTE UNDER THE PUNCH: PELL IS NOT HERE. PUNCH IT YOURSELF.", 4 );
        q2_minute( "23:52", "Used Horace Pell's brass punch on the Zero token. After 31 years on the Rapid, the Night Inspector finally validated the automated era's first ticket.", "FIRST FARE VALIDATED", p );
    }
}

// ---------------------------------------------------------------------------------------------- 23:53 the Car Barn: the foreman's pay phone

q2_spawn_phone()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_phone" );
    if ( !isdefined( m ) )
        return;
    // the wall pay phone on the glass office's north wall (flush to the wall: the model's back is its origin)
    e = q2_usable( "equipment_wall_mounted_phone_01_yellow", m[3] + ( 0, 0, 58 ), m[4], "iwz_q2_phone", "Needs the Zero token (Fare Hall token booth)" );
    e.iwz_base = e.origin;
    e.iwz_ang = e.angles;
    q.phoneent = e;
    q.ringready = 1;
    e thread q2_phone_use();
    level thread q2_phone_watch();
}

// the round's last zombie: the stock list of living enemies (the team axis) is one after the field was at least three: a lab session can answer for it (dvar iwz_test_lastzombie)
q2_alive_enemies()
{
    return scripts\cp\cp_agent_utils::getaliveagentsofteam( "axis" ).size;
}

q2_last_zombie()
{
    q = level.iwz_q2;
    if ( ( getdvar( "gamelab" ) != "" || getdvar( "soak_driver" ) == "1" ) && getdvar( "iwz_test_lastzombie" ) != "" )
        return getdvarint( "iwz_test_lastzombie" ) == 1;
    n = q2_alive_enemies();
    if ( n > q.peak )
        q.peak = n;
    if ( n == 0 )
    {
        q.peak = 0;
        q.ringready = 1;
    }
    return n == 1 && q.peak >= 3 && q.ringready == 1;
}

q2_phone_watch()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        wait 0.25;
        if ( q.done["23:53"] == 1 )
            return;
        if ( q.phone != "silent" || q.token != "taken" || !isdefined( q.phoneent ) )
            continue;
        if ( !q2_last_zombie() )
            continue;
        q2_phone_ring();
    }
}

// it rings for 25 seconds from the last zombie: the shake of the whole phone and a bell (no stock ring sound is known: the bell stands in)
q2_phone_ring()
{
    q = level.iwz_q2;
    e = q.phoneent;
    q.phone = "ringing";
    q.ringready = 0;
    q.rings++;
    q2_log( "RING the last zombie: the foreman's phone rings (" + q.rings + ")" );
    e sethintstring( "Answer the foreman's pay phone" );
    t = 0;
    k = 0;
    while ( q.phone == "ringing" && t < 25 )
    {
        if ( k % 8 == 0 )
            q2_sound( e, "zmb_shooting_gal_bell" );
        if ( k % 2 == 0 )
            e rotateto( e.iwz_ang + ( 0, 0, 5 ), 0.08 );
        else
            e rotateto( e.iwz_ang + ( 0, 0, -5 ), 0.08 );
        k++;
        wait 0.15;
        t += 0.15;
    }
    if ( q.phone == "ringing" )
    {
        q.phone = "silent";
        q2_log( "RING missed: nobody answered in 25 s" );
    }
    if ( q.phone == "silent" )
    {
        e rotateto( e.iwz_ang, 0.1 );
        e sethintstring( q2_hint( "Answer the foreman's pay phone" ) );
    }
}

q2_phone_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:53"] == 1 || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        if ( q.phone == "silent" )
        {
            q2_refuse( p, "silent", "THE LINE IS DEAD. IT RINGS ON A ROUND'S LAST ZOMBIE" );
            continue;
        }
        if ( q.phone == "ringing" )
        {
            self.iwz_busy = 1;
            ok = q2_hold( p, self, 0.5 );
            self.iwz_busy = undefined;
            if ( !ok || q.phone != "ringing" )
                continue;
            q.phone = "lifted";
            self rotateto( self.iwz_ang, 0.1 );
            self moveto( self.iwz_base + anglestoforward( self.iwz_ang ) * 4, 0.3 );
            q2_log( "PHONE lifted by=" + p.name );
            // PLACEHOLDER COPY (Neon): the foreman's call, heard for three seconds
            q2_msg_all( "...THE LINE HISSES. A TIRED VOICE: CALL BACK. CALL BACK THE NIGHT FOREMAN.", 3 );
            if ( !q2_listen( p, self, 3 ) )
            {
                q.phone = "silent";
                self moveto( self.iwz_base, 0.3 );
                q2_log( "PHONE dropped: the listener left" );
                continue;
            }
            q.phone = "heard";
            q.listened = 1;
            self sethintstring( "Hang up the foreman's pay phone" );
            q2_log( "PHONE heard out (3 s)" );
            continue;
        }
        if ( q.phone == "heard" )
        {
            self.iwz_busy = 1;
            ok = q2_hold( p, self, 0.5 );
            self.iwz_busy = undefined;
            if ( !ok )
                continue;
            q.phone = "done";
            self moveto( self.iwz_base, 0.3 );
            self makeunusable();
            q2_sound( self, "zmb_shooting_gal_bell" );
            q2_log( "PHONE hung up by=" + p.name );
            q2_minute( "23:53", "The foreman's ringing pay phone was lifted, heard out, and hung back up. The Car Barn's last night-shift call finally closed.", "NIGHT FOREMAN CALL COMPLETE", p );
        }
    }
}

// listen for 'seconds': the player stays near the phone and on his feet (a lab session answers for a bot, as q2_hold does)
q2_listen( p, ent, seconds )
{
    if ( ( getdvar( "gamelab" ) != "" || getdvar( "soak_driver" ) == "1" ) && getdvar( "iwz_test_hold" ) != "" )
    {
        wait seconds;
        return getdvarint( "iwz_test_hold" ) == 1;
    }
    t = 0;
    while ( t < seconds )
    {
        if ( !isdefined( p ) || !isalive( p ) || q2_downed( p ) || distance( p.origin, ent.origin ) > 160 )
            return 0;
        wait 0.05;
        t += 0.05;
    }
    return 1;
}

// ---------------------------------------------------------------------------------------------- 23:54 the Converter Hall: the tag moved to the bypass breaker

q2_spawn_bypass()
{
    q = level.iwz_q2;
    mt = q2_marker( "egg_g2tag" );
    mb = q2_marker( "egg_bypass" );
    if ( isdefined( mt ) )
    {
        // G-2's DO NOT RESTART tag, wired to the generator's frame (a paper on its clip stands for the tag: no stock tag model exists)
        t = q2_usable( "hjk_clipboard_wpaper", mt[3] + ( 0, 0, 62 ), mt[4], "iwz_q2_g2tag", "Needs the Zero token (Fare Hall token booth)" );
        t.angles = ( 90, mt[4], 0 );
        q.tagent = t;
        t thread q2_tag_use();
    }
    if ( !isdefined( mb ) )
        return;
    // the bypass feed breaker: the handle thrown up on the marble panel (the stock panel switch), three lamps above it that are lit while the bypass lives (the stock tube pair, lit / unlit models:
    // no script-switched light exists in the built map, so the lamps are models; the light on the floor stays baked)
    b = q2_usable( "icbm_electricpanel_switch_02", mb[3] + ( 0, 0, 88 ), mb[4], "iwz_q2_breaker", "Needs the Zero token (Fare Hall token booth)" );
    b.iwz_base = b.angles;
    b.angles = b.iwz_base + ( 0, 0, 70 );
    q.breakerent = b;
    b thread q2_breaker_use();
    for ( k = 0; k < 3; k++ )
    {
        l = spawn( "script_model", mb[3] + ( 4, -18 + 18 * k, 214 ) );
        l setmodel( "mp_dart_lightfluo_on" );
        l.angles = ( 0, mb[4], 0 );
        l.targetname = "iwz_q2_bypass_lamp";
        q.lamps[q.lamps.size] = l;
    }
    q.lit = q.lamps.size;
}

q2_tag_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.tag != "g2" || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 1.5 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO TAKE THE TAG OFF G-2", 1.5 );
            continue;
        }
        q.tag = "carried";
        self makeunusable();
        self hide();
        q2_local_sound( p, "zmb_item_pickup" );
        // PLACEHOLDER COPY (Neon)
        q2_msg_all( "G-2'S TAG: DO NOT RESTART. THE BYPASS FEED IS STILL BRIDGED.", 4 );
        q2_log( "TAG taken off G-2 by=" + p.name );
        q2_refresh_hints();
    }
}

q2_breaker_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:54"] == 1 || q2_downed( p ) )
            continue;
        if ( q.token != "taken" )
        {
            q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
            continue;
        }
        if ( q.tag != "carried" )
        {
            q2_refuse( p, "notag", "THE BREAKER NEEDS A TAG: TAKE IT OFF G-2" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO PIN THE TAG ON THE BREAKER", 1.5 );
            continue;
        }
        q.tag = "breaker";
        q.bypass = "dark";
        self makeunusable();
        self rotateto( self.iwz_base, 0.5 );
        q2_sound( self, "trap_waterfall_valve" );
        // the tag is pinned on the empty hook beside the handle
        if ( isdefined( q.tagent ) )
        {
            q.tagent.origin = self.origin + ( 2, -24, 22 );
            q.tagent.angles = ( 90, 180, 0 );
            q.tagent show();
        }
        q2_log( "BREAKER tag pinned, bypass isolated by=" + p.name );
        foreach ( l in q.lamps )
        {
            l setmodel( "mp_dart_lightfluo" );
            wait 0.3;
            q.lit--;
        }
        q2_log( "BYPASS lamps dark (" + q.lit + " lit)" );
        q2_minute( "23:54", "The DO NOT RESTART tag was moved from Generator G-2 onto the bypass feed breaker. Lodestar's shortcut feed finally went dark.", "BYPASS FEED ISOLATED - DARK", p );
    }
}
