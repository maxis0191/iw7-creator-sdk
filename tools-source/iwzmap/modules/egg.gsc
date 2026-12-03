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
// Slice 3 (Q4) adds the last five:
//   23:55 the Exchange   the empty ZERO CORE bay: seat the core card from Shelter 7 (hold Use; without the card a refusal); the line printer tears off the manifest (paper drops at the printer)
//   23:56 Shelter 7      the warden's log on the desk: sign it ALL CLEAR (hold Use); the desk drawer slides out with the core card (a carried item, Tab: ITEMS)
//   23:57 the Boneyard   the Kings' cyan can in the stash (hold Use takes it), then the crown stencil on car 6 is finished (three painted pieces appear)
//   23:58 Bellows Vault  with power on: the six stops of the organ console set in Vayle's order, then play the Departure Note: the blower lamps light. The knobs are labelled 1 to 6 for
//                        his six notebook pages (zones/vault.md); each page carries a drawn ordinal mark in its margin (I..VI, no words) that gives its knob's place in the order:
//                        q.stopseq [4,2,6,1,5,3] (page 4 is I, page 2 II, ...; the permutation is its own inverse, so page n's mark is also stopseq[n-1]). The pages do not gate the minute.
// Vayle's six notebook pages (wiki/vayle-notebook.md): lore pickups from the start, no token: markers vayle_page / vayle_page_1..6 (the read point, 12 in front of the leaf); hold Use reads
// one into the team's journal (q.pages, Tab FOUND PAGES n/6). The Tab channel maxis_t (09-TAB-AND-HUD.md): one stamped payload per player, only on change, at most one write per 5 s,
// only to a client whose Maxis LUI answered the handshake (p.paris_ui_observed 2) and only while the server dvar iwz_maxis_t is 1 (default off: iw7-mod's setclientdvar crashes a client
// on a dvar it does not have, and no client Lua registers maxis_t yet).
//   23:59 the Parlour    capsule No. 12: every living player holds Use on it once, then the lid opens (a script model turns) and Strand's eighth tape lies inside (a pickup)
// A minute may be done in any order (23:55 needs the core card of 23:56); the board counts them: "047 - DUE 00:00 - NOW 23:xx".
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
    if ( !getdvarint( "dedicated" ) || getdvar( "mapname" ) != "cp_iwz" || isdefined( level.iwz_q2 ) )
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
    q.log = "standing";
    q.drawer = "shut";
    q.card = "none";
    q.core = "empty";
    q.manifest = "attached";
    q.can = "stash";
    q.crown = "stencil";
    q.stopseq = [ 4, 2, 6, 1, 5, 3 ];
    q.stopset = [];
    for ( i = 0; i < 6; i++ )
        q.stopset[i] = 0;
    q.stops = 0;
    q.stopfails = 0;
    q.note = "unplayed";
    q.blower = "still";
    q.blowlit = 0;
    q.capsule = "sealed";
    q.claims = [];
    q.claimed = 0;
    q.lid = "shut";
    q.tape = "none";
    q.items = "";
    q.pagevis = 0;
    q.cardvis = 0;
    q.seatvis = 0;
    q.crownshown = 0;
    q.tapevis = 0;
    q.logent = undefined;
    q.paperent = undefined;
    q.drawerent = undefined;
    q.cardent = undefined;
    q.coreent = undefined;
    q.seatent = undefined;
    q.sheets = [];
    q.canent = undefined;
    q.crownent = undefined;
    q.crownparts = [];
    q.stopents = [];
    q.knobs = [];
    q.stoplamps = [];
    q.playent = undefined;
    q.blowlamps = [];
    q.capent = undefined;
    q.lident = undefined;
    q.tapeent = undefined;
    q.ending = "locked";
    q.ending_order = "locked";
    q.tab_terminus = "00:00 TERMINUS: LOCKED";
    q.fareent = undefined;
    q.fares = 0;
    q.returned_fares = 0;
    q.complete = 0;
    q.clock = "23:59:59";
    q.quiet_wave = -1;
    q.quiet_peak = -1;
    q.tape_segment = 0;
    q.board_detail = "";
    q.card_title = "";
    q.card_subtitle = "";
    q.pages = [];
    q.pagemark = [];
    for ( i = 0; i < 6; i++ )
    {
        q.pages[i] = 0;
        q.pagemark[q.stopseq[i] - 1] = i + 1;
    }
    q.pagecount = 0;
    q.pageorder = "";
    q.pageents = [];
    q.pageplaced = 0;
    q.pagereads = 0;
    q.found = "PAGES 0/6";
    q.canmodel = "food_trash_can_soda_01";
    q.mt_body = "";
    q.mt_core = "";
    q.mt_seq = 0;
    q.mt_writes = 0;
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
    names[names.size] = "zmb_packapunch_machine_on";
    names[names.size] = "iwz_terminus_boarding";
    names[names.size] = "iwz_terminus_departure_note";
    names[names.size] = "iwz_terminus_arrived";
    names[names.size] = "iwz_strand_tape_08";
    names[names.size] = "iwz_notebook_page";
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
    q2_spawn_log();
    q2_spawn_core();
    q2_spawn_can();
    q2_spawn_organ();
    q2_spawn_capsule();
    q2_spawn_pages();
    level thread q2_ending_watch();
    level thread q2_maxis_t();
    q2_log( "PLACED token=" + isdefined( q.tokenent ) + " report=" + isdefined( q.reportent ) + " ribbon=" + isdefined( q.ribbonent ) + " lever=" + isdefined( q.leverent )
        + " hatch=" + isdefined( q.hatchent ) + " punch=" + isdefined( q.punchent ) + " phone=" + isdefined( q.phoneent ) + " tag=" + isdefined( q.tagent ) + " breaker=" + isdefined( q.breakerent )
        + " log=" + isdefined( q.logent ) + " core=" + isdefined( q.coreent ) + " can=" + isdefined( q.canent ) + " crown=" + isdefined( q.crownent ) + " stops=" + q.stopents.size + " capsule=" + isdefined( q.capent ) + " pages=" + q.pageplaced + " canmodel=" + q.canmodel );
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
        q.reportent sethintstring( q2_hint( "Hold Use to type the true cause" ) );
    if ( isdefined( q.ribbonent ) && q.done["23:49"] == 0 )
        q.ribbonent sethintstring( q2_hint( "Knife the inauguration ribbon" ) );
    if ( isdefined( q.leverent ) && q.done["23:51"] == 0 )
        q.leverent sethintstring( q2_hint( "Hold Use to return lever 47 to danger" ) );
    if ( isdefined( q.hatchent ) && q.done["23:50"] == 0 )
        q.hatchent sethintstring( q2_hint( "Hold Use to return the tagged skate key" ) );
    if ( isdefined( q.punchent ) && q.done["23:52"] == 0 )
        q.punchent sethintstring( q2_hint( "Hold Use to punch the Zero token" ) );
    if ( isdefined( q.phoneent ) && q.done["23:53"] == 0 )
        q.phoneent sethintstring( q2_hint( "Hold Use to answer the foreman's phone" ) );
    if ( isdefined( q.tagent ) && q.done["23:54"] == 0 && q.tag == "g2" )
        q.tagent sethintstring( q2_hint( "Hold Use to remove the tag from G-2" ) );
    if ( isdefined( q.breakerent ) && q.done["23:54"] == 0 )
        q.breakerent sethintstring( q2_hint( "Hold Use to tag the bypass feed breaker" ) );
    // slice 3: the card lines' hints, verbatim
    if ( isdefined( q.logent ) && q.done["23:56"] == 0 )
        q.logent sethintstring( q2_hint( "Sign the warden's log ALL CLEAR" ) );
    if ( isdefined( q.coreent ) && q.done["23:55"] == 0 )
        q.coreent sethintstring( q2_hint( "Seat the core card in ZERO" ) );
    if ( isdefined( q.canent ) && q.can == "stash" )
        q.canent sethintstring( q2_hint( "Take the cyan can; finish the crown" ) );
    if ( isdefined( q.crownent ) && q.done["23:57"] == 0 )
        q.crownent sethintstring( q2_hint( "Take the cyan can; finish the crown" ) );
    foreach ( e in q.stopents )
        e sethintstring( q2_hint( "Set stops and play the Departure Note" ) );
    if ( isdefined( q.playent ) && q.done["23:58"] == 0 )
        q.playent sethintstring( q2_hint( "Set stops and play the Departure Note" ) );
    if ( isdefined( q.capent ) && q.done["23:59"] == 0 )
        q.capent sethintstring( q2_hint( "Claim your number on the glass" ) );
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
    b settext( q2_board_text() );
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

q2_board_text()
{
    q = level.iwz_q2;
    if ( q.board_detail != "" )
        return q.board + "\n" + q.board_detail;
    return q.board;
}

q2_board( text, detail )
{
    level.iwz_q2.board = text;
    level.iwz_q2.board_detail = "";
    if ( isdefined( detail ) )
        level.iwz_q2.board_detail = detail;
    q2_log( "BOARD " + text );
    foreach ( p in level.players )
    {
        if ( isdefined( p.iwz_q2_board ) )
            p.iwz_q2_board settext( q2_board_text() );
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
    if ( q.ending != "locked" )
        t = q.tab_terminus;
    q.tab = t;
    q2_log( "TAB " + t + " items=" + q.items );
    q2_mt_build();
}

// the carried items (the Tab screen lists them under the token): the core card, the Kings' can, Strand's eighth tape
q2_items()
{
    q = level.iwz_q2;
    t = "";
    if ( q.card == "carried" )
        t += "ZERO CORE CARD";
    if ( q.can == "carried" )
    {
        if ( t != "" )
            t += ", ";
        t += "KINGS' CYAN PAINT CAN";
    }
    if ( q.tape == "taken" )
    {
        if ( t != "" )
            t += ", ";
        t += "DR. STRAND'S TAPE 8";
    }
    q.items = t;
    q2_log( "ITEMS " + t );
    q2_mt_build();
}

// a script model with no use point
q2_prop( model, origin, angles, name )
{
    e = spawn( "script_model", origin );
    e setmodel( model );
    e.angles = angles;
    e.targetname = name;
    return e;
}

q2_power_on()
{
    return scripts\engine\utility::is_true( scripts\engine\utility::flag_exist( "power_on" ) && scripts\engine\utility::flag( "power_on" ) );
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
    who = "disconnected";
    if ( isdefined( p ) )
        who = p.name;
    q2_log( "MINUTE " + label + " by=" + who + " minutes=" + q.count + "/12 tab=" + tabline );
    q2_board( "047 - DUE 00:00 - NOW " + label );
    q2_msg_all( boardline, 4 );
    if ( q.count == q.labels.size )
    {
        q2_ending_phase( "armed" );
        q.tab_terminus = "00:00 TERMINUS: BOARDING";
        q2_tab();
        q2_board( "047 - DUE 00:00 - TERMINUS", "PROCEED TO FARE VALIDATION" );
    }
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
            q2_msg( p, "TOKEN BOOTH CLOSED. TERMINUS OUT OF SERVICE.", 2.5 );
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
        q2_msg_all( "ZERO TOKEN: A HOLE CUT WHERE THE HRT BAR SHOULD BE", 4 );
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
            q2_msg( p, "KEEP HOLDING USE TO TYPE THE REPORT", 1.5 );
            continue;
        }
        q.report = "CARRIER";
        self makeunusable();
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "REPORT reprinted GAS -> CARRIER by=" + p.name );
        q2_minute( "23:48", "Retyped the Transit Cop's report on Lodestar letterhead to read CARRIER, replacing the gas-leak cover story.", "INCIDENT CAUSE: CARRIER", p );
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
    q2_minute( "23:49", "Cut the inauguration ribbon at the platform gate and concluded HRT Chairman Dellinger's stalled ceremony.", "INAUGURATION: CONCLUDED", p );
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
            q2_refuse( p, "road", "ROAD NOT SET: LEVER 47 WILL NOT MOVE" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO RETURN LEVER 47 TO DANGER", 1.5 );
            continue;
        }
        q.lever47 = "danger";
        self rotateto( self.iwz_base, 0.5 );
        self makeunusable();
        q2_sound( self, "trap_waterfall_valve" );
        q2_log( "LEVER47 danger by=" + p.name );
        q2_minute( "23:51", "Returned lever 47 to danger in the Signal Cabin and closed the signal road behind Run 047.", "LEVER 47: SET TO DANGER", p );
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
            q2_msg( p, "HOLD USE TO TURN IN THE SKATE KEY", 1.5 );
            continue;
        }
        q.key = "handed";
        self makeunusable();
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "HATCH key handed in by=" + p.name );
        q2_minute( "23:50", "Turned in the Roller's tagged skate key at Heel & Key's hatch to close the 23:47 lost property ledger.", "LOST PROPERTY: ACCOUNTED", p );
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
            q2_msg( p, "HOLD USE TO PUNCH THE ZERO TOKEN", 1.5 );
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
        q2_msg_all( "NOTE UNDER PUNCH: NOT HERE. PUNCH IT YOURSELF. - H. PELL", 4 );
        q2_minute( "23:52", "Punched the Zero token with Night Inspector Horace Pell's brass punch to validate the first automated fare.", "FIRST FARE: VALIDATED", p );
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
    e sethintstring( "Hold Use to answer the foreman's phone" );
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
        e sethintstring( q2_hint( "Hold Use to answer the foreman's phone" ) );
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
            q2_msg_all( "THE LINE HISSES: CALL BACK. CALL BACK THE NIGHT FOREMAN.", 3 );
            if ( !q2_listen( p, self, 3 ) )
            {
                q.phone = "silent";
                self moveto( self.iwz_base, 0.3 );
                q2_log( "PHONE dropped: the listener left" );
                continue;
            }
            q.phone = "heard";
            q.listened = 1;
            self sethintstring( "Hold Use to hang up the foreman's phone" );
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
            q2_minute( "23:53", "Answered, heard out, and hung up the foreman's pay phone, ending the Car Barn's last night-shift call.", "NIGHT FOREMAN: CALL CLOSED", p );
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
            q2_msg( p, "HOLD USE TO REMOVE THE TAG FROM G-2", 1.5 );
            continue;
        }
        q.tag = "carried";
        self makeunusable();
        self hide();
        q2_local_sound( p, "zmb_item_pickup" );
        // PLACEHOLDER COPY (Neon)
        q2_msg_all( "G-2 TAG: DO NOT RESTART. BYPASS FEED REMAINS BRIDGED.", 4 );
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
            q2_refuse( p, "notag", "BREAKER REQUIRES A TAG: REMOVE IT FROM G-2" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            q2_msg( p, "HOLD USE TO TAG THE BYPASS FEED BREAKER", 1.5 );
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
        q2_minute( "23:54", "Moved the DO NOT RESTART tag from Generator G-2 to the bypass breaker and cut Lodestar's shortcut feed.", "BYPASS FEED: DE-ENERGIZED", p );
    }
}

// ---------------------------------------------------------------------------------------------- slice 3 (Q4): 23:56 Shelter 7, the warden's log and the desk drawer

// a minute's object is used before the token: the same refusal for all of slice 3
q2_need_token( p )
{
    if ( level.iwz_q2.token == "taken" )
        return 0;
    q2_refuse( p, "token", "YOU NEED THE ZERO TOKEN" );
    return 1;
}

q2_spawn_log()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_log" );
    if ( !isdefined( m ) )
        return;
    // the marker is the warden's desk, on its floor; the 1961 ledger lies on the steel top (z +31), the signed page is a loose sheet that appears over it after the signing.
    // The drawer is a tray under the top that slides out toward the chair; the core card lies in it (hidden until the drawer is open).
    l = q2_usable( "com_office_book_red_flat", m[3] + ( 6, 6, 32 ), m[4], "iwz_q2_log", "Needs the Zero token (Fare Hall token booth)" );
    q.logent = l;
    pg = q2_prop( "office_paper_piece01_iw6", m[3] + ( 6, 6, 33.5 ), ( 0, m[4] + 20, 0 ), "iwz_q2_log_page" );
    pg hide();
    q.paperent = pg;
    d = q2_prop( "metal_serving_tray_01", m[3] + ( 12, -10, 22 ), ( 0, m[4], 0 ), "iwz_q2_drawer" );
    d.iwz_shut = d.origin;
    d.iwz_open = d.origin + anglestoforward( ( 0, m[4], 0 ) ) * 26;
    q.drawerent = d;
    c = q2_usable( "zombies_clipboard_wpaper", d.origin + ( 0, 0, 3 ), m[4], "iwz_q2_corecard", "Needs the Zero token (Fare Hall token booth)" );
    c.iwz_shut = c.origin;
    c.iwz_open = c.origin + anglestoforward( ( 0, m[4], 0 ) ) * 26;
    c makeunusable();
    c hide();
    q.cardent = c;
    l thread q2_log_use();
    c thread q2_card_use();
}

q2_log_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:56"] == 1 || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "HOLD USE TO SIGN THE WARDEN'S LOG: ALL CLEAR", 1.5 );
            continue;
        }
        q.log = "clear";
        self makeunusable();
        q.paperent show();
        q.pagevis = 1;
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "LOG signed ALL CLEAR by=" + p.name );
        q2_minute( "23:56", "Signed ALL CLEAR in the 1961 warden's log, ending Shelter 7's watch. Recovered ZERO's core card from the desk drawer.", "SHELTER 7: ALL CLEAR", p );
        level thread q2_drawer_open();
    }
}

// the drawer slides out and the card lies in it: a carried item once taken
q2_drawer_open()
{
    q = level.iwz_q2;
    q.drawer = "open";
    q.drawerent moveto( q.drawerent.iwz_open, 0.7, 0.2, 0.2 );
    q.cardent show();
    q.cardvis = 1;
    q.cardent moveto( q.cardent.iwz_open, 0.7, 0.2, 0.2 );
    wait 0.8;
    q.card = "found";
    q.cardent makeusable();
    q.cardent sethintstring( "Hold Use to take ZERO's core card" );
    q2_log( "DRAWER open: the core card lies in it" );
}

q2_card_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.card != "found" || q2_downed( p ) )
            continue;
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 1 );
        self.iwz_busy = undefined;
        if ( !ok || q.card != "found" )
            continue;
        q.card = "carried";
        self makeunusable();
        self hide();
        q2_local_sound( p, "zmb_item_pickup" );
        q2_items();
        // PLACEHOLDER COPY (Neon)
        q2_msg_all( "CORE CARD TAKEN: SEATS IN ZERO'S EMPTY BAY", 3 );
        q2_log( "CARD taken by=" + p.name );
    }
}

// ---------------------------------------------------------------------------------------------- 23:55 the Exchange: the core card seated, the manifest torn

q2_spawn_core()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_core" );
    mp = q2_marker( "egg_printer" );
    if ( isdefined( m ) )
    {
        // the empty ZERO CORE bay of the rack (its front faces the marker's yaw): the use point is the bay's middle (z +48); the card seats into it
        b = q2_usable( "tag_origin", m[3] + ( 0, 0, 48 ), m[4], "iwz_q2_core", "Needs the Zero token (Fare Hall token booth)" );
        q.coreent = b;
        s = q2_prop( "zombies_clipboard_wpaper", m[3] + anglestoforward( ( 0, m[4], 0 ) ) * -4 + ( 0, 0, 48 ), ( 0, m[4], 0 ), "iwz_q2_core_card" );
        s hide();
        q.seatent = s;
        b thread q2_core_use();
    }
    if ( isdefined( mp ) )
    {
        // the fan-fold manifest: three sheets come out of the printer's front slot when it tears off and fall in folds to the floor
        for ( k = 0; k < 3; k++ )
        {
            e = q2_prop( "vfx_debris_paper_torn_a_01", mp[3] + ( -14 + 14 * k, -2, 29 ), ( 0, mp[4] + 90, 0 ), "iwz_q2_manifest" );
            e.iwz_start = e.origin;
            e hide();
            q.sheets[q.sheets.size] = e;
        }
    }
}

q2_core_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:55"] == 1 || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( q.card != "carried" )
        {
            // PLACEHOLDER COPY (Neon)
            q2_refuse( p, "nocard", "RACK BAY EMPTY. ZERO'S CORE CARD REQUIRED" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "HOLD USE TO SEAT ZERO'S CORE CARD", 1.5 );
            continue;
        }
        q.core = "seated";
        q.card = "seated";
        self makeunusable();
        q.seatent show();
        q.seatvis = 1;
        q2_items();
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "CORE seated by=" + p.name );
        level thread q2_manifest_tear();
        q2_minute( "23:55", "Seated the core card from Shelter 7 into ZERO's empty bay. The line printer tore off the manifest, though run 047 remained open.", "CORE SEATED: MANIFEST TORN", p );
    }
}

// the printer tears the manifest: sheets appear at the slot and drop to the floor, one after the other
q2_manifest_tear()
{
    q = level.iwz_q2;
    wait 0.5;
    q.manifest = "torn";
    foreach ( e in q.sheets )
    {
        e show();
        // out of the slot and onto the heap of fan-fold that lies round the printer (21 to 24 high there: the sheets end on top of it, not under it)
        e moveto( ( e.origin[0], e.origin[1] - 30 - randomint( 8 ), e.origin[2] - 3 ), 0.6 + randomfloat( 0.3 ), 0.1, 0.3 );
        e rotateroll( -30 + randomint( 60 ), 0.7 );
        wait 0.4;
    }
    q2_log( "MANIFEST torn: " + q.sheets.size + " sheets dropped at the printer" );
}

// ---------------------------------------------------------------------------------------------- 23:57 the Boneyard: the Kings' can, the crown on car 6

q2_spawn_can()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_can" );
    mc = q2_marker( "egg_crown" );
    if ( isdefined( m ) )
    {
        // the Kings' cyan can stands on the stash's footlocker (z +21; the film's baked can is gone: this model is the one that leaves). The authored can (iwz_post_cyan_can,
        // station_zero/post/post_models.py) is used only when the map links it into the zone as the parked entity iwz_egg_park_cyan_can (sz_post_place.overlay, when the post port
        // root holds the model); a model name the zone lacks never reaches setmodel. Otherwise the STAND-IN soda can.
        c = q2_parked_can( m );
        if ( !isdefined( c ) )
            c = q2_usable( "food_trash_can_soda_01", m[3] + ( 0, 0, 21 ), m[4], "iwz_q2_can", "Needs the Zero token (Fare Hall token booth)" );
        q.canent = c;
        c thread q2_can_use();
    }
    if ( !isdefined( mc ) )
        return;
    // the crown on car 6's door side: the use point is the stencil's middle; the finished crown is three painted pieces (STAND-IN: a loose sheet model each) that appear one by one
    u = q2_usable( "tag_origin", mc[3], mc[4], "iwz_q2_crown", "Needs the Zero token (Fare Hall token booth)" );
    q.crownent = u;
    fwd = anglestoforward( ( 0, mc[4], 0 ) );
    run = anglestoforward( ( 0, mc[4] + 90, 0 ) );
    for ( k = 0; k < 3; k++ )
    {
        e = q2_prop( "office_paper_piece01_iw6", mc[3] + run * ( -16 + 16 * k ) + fwd * 1.5 + ( 0, 0, 8 - 6 * ( k % 2 ) ), ( 90, mc[4], 0 ), "iwz_q2_crown_part" );
        e hide();
        q.crownparts[q.crownparts.size] = e;
    }
    u thread q2_crown_use();
}

// the parked authored can, moved onto the footlocker and made usable (the parked entity is the script model itself: its model is in the zone because the map places it)
q2_parked_can( m )
{
    e = getent( "iwz_egg_park_cyan_can", "targetname" );
    if ( !isdefined( e ) )
        return undefined;
    e.origin = m[3] + ( 0, 0, 21 );
    e.angles = ( 0, m[4], 0 );
    e.targetname = "iwz_q2_can";
    e makeusable();
    e sethintstring( "Needs the Zero token (Fare Hall token booth)" );
    level.iwz_q2.canmodel = "iwz_post_cyan_can";
    return e;
}

q2_can_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.can != "stash" || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 1 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "HOLD USE TO TAKE THE PAINT CAN", 1.5 );
            continue;
        }
        q.can = "carried";
        self makeunusable();
        self hide();
        q2_local_sound( p, "zmb_item_pickup" );
        q2_items();
        q2_log( "CAN taken by=" + p.name );
        // PLACEHOLDER COPY (Neon)
        q2_msg_all( "CYAN PAINT TAKEN: ZERO KINGS' LAST CAN", 3 );
        q2_refresh_hints();
    }
}

q2_crown_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:57"] == 1 || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( q.can != "carried" )
        {
            // PLACEHOLDER COPY (Neon)
            q2_refuse( p, "nocan", "STENCIL NEEDS PAINT. KINGS' LAST CAN: BONEYARD STASH" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 3 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "HOLD USE UNTIL THE CROWN STENCIL IS COMPLETE", 1.5 );
            continue;
        }
        q.crown = "done";
        q.can = "used";
        self makeunusable();
        q2_items();
        q2_local_sound( p, "zmb_wheel_spin_tick" );
        foreach ( e in q.crownparts )
        {
            e show();
            q.crownshown++;
            wait 0.4;
        }
        q2_sound( self, "zmb_shooting_gal_bell" );
        q2_log( "CROWN finished on car 6 by=" + p.name + " parts=" + q.crownparts.size );
        q2_minute( "23:57", "With the Kings' last cyan can from mural 5, the crown stencil was completed on car 6. The sacked livery painters finally signed the last clean train.", "LIVERY MARKING COMPLETE", p );
    }
}

// ---------------------------------------------------------------------------------------------- 23:58 Bellows Vault: the six stops, the Departure Note

q2_spawn_organ()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_organ" );
    mb = q2_marker( "egg_blower" );
    if ( isdefined( m ) )
    {
        // the marker is the console's clip face (y 3408 less 2, on the floor, facing the player): the six stops' use points are invisible, in front of the clip (a use point behind it draws no
        // prompt), at z +66; the knobs are six props (the stock panel switch model of the levers) on the keyboard 16 behind them. A knob pulls out toward the player when its stop is set;
        // an indicator lamp on the back housing over each lights with it
        fwd = anglestoforward( ( 0, m[4], 0 ) );
        run = anglestoforward( ( 0, m[4] + 90, 0 ) );
        for ( k = 0; k < 6; k++ )
        {
            o = m[3] + run * ( -45 + 15 * k ) + ( 0, 0, 66 );
            e = q2_usable( "tag_origin", o, m[4], "iwz_q2_stop" + ( k + 1 ), "Needs the Zero token (Fare Hall token booth)" );
            e.iwz_k = k;
            kn = q2_prop( "icbm_electricpanel_switch_02", o - fwd * 16, ( 0, m[4], 0 ), "iwz_q2_stopknob" );
            kn.iwz_base = kn.origin;
            kn.iwz_pull = kn.origin + fwd * 6;
            q.knobs[q.knobs.size] = kn;
            q.stopents[q.stopents.size] = e;
            l = q2_prop( "mp_dart_lightfluo", m[3] + run * ( -45 + 15 * k ) - fwd * 44 + ( 0, 0, 112 ), ( 0, m[4], 0 ), "iwz_q2_stoplamp" );
            q.stoplamps[q.stoplamps.size] = l;
            e thread q2_stop_use();
        }
        pk = q2_usable( "tag_origin", m[3] + run * 45 + ( 0, 0, 66 ), m[4], "iwz_q2_play", "Needs the Zero token (Fare Hall token booth)" );
        q.playent = pk;
        pk thread q2_play_use();
    }
    if ( !isdefined( mb ) )
        return;
    // the blower's three lamps (the film has no switched light group: models, dark until the Note, as the bypass lamps)
    for ( k = 0; k < 3; k++ )
    {
        l = q2_prop( "mp_dart_lightfluo", mb[3] + ( 0, -18 + 18 * k, 0 ), ( 0, mb[4], 0 ), "iwz_q2_blowlamp" );
        q.blowlamps[q.blowlamps.size] = l;
    }
}

q2_stop_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:58"] == 1 || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( !q2_power_on() )
        {
            // PLACEHOLDER COPY (Neon)
            q2_refuse( p, "nopower", "BELLOWS CONSOLE DEAD. NO POWER TO THE VAULT" );
            continue;
        }
        if ( q.stopset[self.iwz_k] == 1 || q.stops >= 6 )
            continue;
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 0.5 );
        self.iwz_busy = undefined;
        if ( !ok )
            continue;
        want = q.stopseq[q.stops] - 1;
        if ( self.iwz_k != want )
        {
            q.stopfails++;
            q2_stops_reset( "wrong stop " + ( self.iwz_k + 1 ) + " (wanted " + ( want + 1 ) + ")" );
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "STOP KNOBS SLIP BACK. WRONG ORDER", 2.5 );
            q2_local_sound( p, "purchase_deny" );
            continue;
        }
        q.stopset[self.iwz_k] = 1;
        q.stops++;
        q.knobs[self.iwz_k] moveto( q.knobs[self.iwz_k].iwz_pull, 0.25 );
        q.stoplamps[self.iwz_k] setmodel( "mp_dart_lightfluo_on" );
        q2_sound( self, "zmb_wheel_spin_tick" );
        q2_log( "STOP " + ( self.iwz_k + 1 ) + " set (" + q.stops + "/6)" );
    }
}

// a wrong stop: every knob goes back in and every indicator is dark
q2_stops_reset( why )
{
    q = level.iwz_q2;
    for ( i = 0; i < 6; i++ )
    {
        if ( q.stopset[i] == 1 )
            q.knobs[i] moveto( q.knobs[i].iwz_base, 0.25 );
        q.stopset[i] = 0;
        q.stoplamps[i] setmodel( "mp_dart_lightfluo" );
    }
    q.stops = 0;
    q2_log( "STOPS reset: " + why );
}

q2_play_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:58"] == 1 || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( !q2_power_on() )
        {
            q2_refuse( p, "nopower", "BELLOWS CONSOLE DEAD. NO POWER TO THE VAULT" );
            continue;
        }
        if ( q.stops < 6 )
        {
            // PLACEHOLDER COPY (Neon)
            q2_refuse( p, "stops", "SET ALL SIX STOP KNOBS TO SOUND THE NOTE" );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 1.5 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "HOLD USE TO SOUND THE DEPARTURE NOTE", 1.5 );
            continue;
        }
        q.note = "played";
        self makeunusable();
        q2_sound( self, "trap_waterfall_valve" );
        q2_log( "NOTE the Departure Note plays by=" + p.name );
        // the blower breathes: its lamps light one after another, flicker once and hold
        foreach ( l in q.blowlamps )
        {
            l setmodel( "mp_dart_lightfluo_on" );
            q.blowlit++;
            wait 0.4;
        }
        q.blower = "breathing";
        q2_log( "BLOWER lamps lit (" + q.blowlit + ")" );
        q2_minute( "23:58", "With power restored, the six stops matched Vayle's notebook and the Departure Note sounded. The Bellows finished the breath Vayle held since 1897.", "BELLOWS PRESSURE RELEASED", p );
    }
}

// ---------------------------------------------------------------------------------------------- 23:59 the Parlour: capsule No. 12

q2_spawn_capsule()
{
    q = level.iwz_q2;
    m = q2_marker( "egg_capsule" );
    if ( !isdefined( m ) )
        return;
    // capsule No. 12 on its cradle (the baked copper pill; its middle is the use point, z +56, on the room side of the marker). The lid is a script model on the pill's top (STAND-IN: a brass tray),
    // hinged along the capsule's axis: it turns up when every living player has claimed a number; Strand's eighth tape (a film can, STAND-IN) lies where the lid was (the baked pill is
    // solid, a tape inside it would be buried), shown when the lid is open.
    c = q2_usable( "tag_origin", m[3] + ( 0, 0, 56 ), m[4], "iwz_q2_capsule", "Needs the Zero token (Fare Hall token booth)" );
    q.capent = c;
    // the lid is hinged: an invisible pivot on the pill's far edge (the hinge line along the capsule's axis, 30 behind the use point's line, on top), the tray linked to it 30 out
    pv = q2_prop( "tag_origin", m[3] + anglestoforward( ( 0, m[4], 0 ) ) * -60 + ( 0, 0, 84 ), ( 0, m[4], 0 ), "iwz_q2_lid" );
    lid = q2_prop( "metal_serving_tray_01", pv.origin + anglestoforward( ( 0, m[4], 0 ) ) * 30 + ( 0, 0, 2 ), ( 0, m[4], 0 ), "iwz_q2_lidtray" );
    lid linkto( pv );
    q.lident = pv;
    t = q2_usable( "cp_rave_projector_reel", m[3] + anglestoforward( ( 0, m[4], 0 ) ) * -30 + ( 0, 0, 90 ), m[4], "iwz_q2_tape", "Needs the Zero token (Fare Hall token booth)" );
    t makeunusable();
    t hide();
    q.tapeent = t;
    c thread q2_capsule_use();
    t thread q2_tape_use();
}

// every living, standing player has claimed his number
q2_all_claimed()
{
    q = level.iwz_q2;
    n = 0;
    foreach ( p in level.players )
    {
        if ( !isdefined( p ) || !isalive( p ) || q2_downed( p ) )
            continue;
        n++;
        if ( !isdefined( q.claims[p.name] ) )
            return 0;
    }
    return n > 0;
}

q2_capsule_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.done["23:59"] == 1 || q2_downed( p ) )
            continue;
        if ( q2_need_token( p ) )
            continue;
        if ( isdefined( q.claims[p.name] ) )
        {
            // a player who claimed and uses it again: if the others have left or fallen since, the lid opens now
            if ( q2_all_claimed() )
            {
                q2_capsule_open( self, p );
                continue;
            }
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "YOUR PASSENGER NUMBER IS ALREADY ON THE GLASS", 2 );
            continue;
        }
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 2 );
        self.iwz_busy = undefined;
        if ( !ok )
        {
            // PLACEHOLDER COPY (Neon)
            q2_msg( p, "HOLD USE TO CLAIM YOUR PASSENGER NUMBER", 1.5 );
            continue;
        }
        q.claims[p.name] = 1;
        q.claimed++;
        q2_local_sound( p, "zmb_item_pickup" );
        // PLACEHOLDER COPY (Neon)
        q2_msg( p, "YOUR PASSENGER NUMBER IS MARKED ON THE GLASS", 3 );
        q2_log( "CLAIM by=" + p.name + " claimed=" + q.claimed );
        if ( !q2_all_claimed() )
            continue;
        q2_capsule_open( self, p );
    }
}

q2_capsule_open( ent, p )
{
    q = level.iwz_q2;
    if ( q.capsule == "open" )
        return;
    q.capsule = "open";
    q.lid = "open";
    ent makeunusable();
    q.lident rotatepitch( -105, 1.4 );
    q2_sound( ent, "trap_waterfall_valve" );
    q2_log( "LID opens: every living player claimed (" + q.claimed + ")" );
    wait 1.5;
    q.tapeent show();
    q.tapevis = 1;
    q.tape = "inside";
    q.tapeent makeusable();
    q.tapeent sethintstring( "Hold Use to take Dr. Strand's Tape 8" );
    q2_minute( "23:59", "Each rider claimed their number on the inside glass of Capsule No. 12. The lid opened to reveal Dr. Imogen Strand's eighth tape.", "CAPSULE NO. 12 OPENED", p );
}

q2_tape_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q.tape != "inside" || q2_downed( p ) )
            continue;
        if ( isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 1 );
        self.iwz_busy = undefined;
        if ( !ok || q.tape != "inside" )
            continue;
        q.tape = "taken";
        self makeunusable();
        self hide();
        q2_local_sound( p, "zmb_item_pickup" );
        q2_items();
        q2_log( "TAPE Strand's eighth tape taken by=" + p.name );
        level thread q2_tape_subtitles();
    }
}

// ---------------------------------------------------------------------------------------------- 00:00 Terminus: run 047

q2_ending_phase( phase )
{
    q = level.iwz_q2;
    q.ending = phase;
    q.ending_order += "," + phase;
    q2_log( "ENDING " + phase );
    q2_mt_build();
}

q2_in_terminus( p )
{
    q = level.iwz_q2;
    at = p.origin;
    return at[0] >= q.term_lo[0] && at[0] <= q.term_hi[0] && at[1] >= q.term_lo[1] && at[1] <= q.term_hi[1]
        && at[2] >= q.term_lo[2] && at[2] <= q.term_hi[2];
}

q2_ending_watch()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    while ( q.ending == "locked" )
        wait 0.25;

    term = level.iwz_terminus;
    if ( !isdefined( term ) )
        term = level.iwz_q1;
    if ( !isdefined( term ) || !isdefined( term.term_lo ) || !isdefined( term.term_hi ) )
    {
        q2_log( "ENDING missing Terminus bounds" );
        return;
    }
    q.term_lo = term.term_lo;
    q.term_hi = term.term_hi;
    foreach ( pap in scripts\engine\utility::getstructarray( "weapon_upgrade", "script_noteworthy" ) )
    {
        if ( !q2_in_terminus( pap ) )
            continue;
        // Put the fare use point on the slot side of the machine. The stock upgrade stays available on the other side.
        yaw = pap.angles[1];
        slot = pap.origin + anglestoforward( ( 0, yaw + 90, 0 ) ) * 48 + ( 0, 0, 34 );
        q.fareent = q2_usable( "tag_origin", slot, yaw + 90, "iwz_q2_fare", "Hold Use to surrender upgraded weapon" );
        q.fareent makeunusable();
        q.fareent thread q2_fare_use();
        break;
    }
    if ( !isdefined( q.fareent ) )
    {
        q2_log( "ENDING missing Terminus Pack-a-Punch" );
        return;
    }

    while ( q.ending == "armed" )
    {
        foreach ( p in level.players )
        {
            if ( !isdefined( p ) || !isalive( p ) || !q2_in_terminus( p ) )
                continue;
            q2_ending_phase( "boarding" );
            q2_board( "047 - TERMINUS", "FARE VALIDATION REQUIRED" );
            q.fareent makeusable();
            q2_sound( q.fareent, "iwz_terminus_boarding" );
            q2_msg_all( "The 23:47 Zero Line service is now boarding. The time is 23:47. The time is 23:47.", 5 );
            break;
        }
        wait 0.25;
    }

    // Re-evaluate the live roster even without another use (disconnect or revive after the last payment).
    while ( q.ending == "boarding" )
    {
        q.fares = 0;
        foreach ( p in level.players )
        {
            if ( !isdefined( p ) || !isdefined( p.iwz_q2_fare ) )
                continue;
            if ( isalive( p ) && !q2_downed( p ) && !q2_in_terminus( p ) )
                q2_return_fare( p, 0 );
            if ( isdefined( p.iwz_q2_fare ) )
                q.fares++;
        }
        if ( q.fares > 0 && q2_fare_ready() == "" && q2_all_paid() )
            break;
        wait 0.25;
    }
    q2_arrive();
}

q2_fare_ready()
{
    outside = 0;
    foreach ( p in level.players )
    {
        if ( !isdefined( p ) )
            continue;
        if ( q2_downed( p ) )
            return "Fare validation paused: revive the downed passenger to close the doors.";
        if ( isalive( p ) && !q2_in_terminus( p ) )
            outside = 1;
    }
    if ( outside )
        return "All living passengers must stand at the Terminus before fare validation.";
    return "";
}

q2_all_paid()
{
    living = 0;
    foreach ( p in level.players )
    {
        if ( !isdefined( p ) || !isalive( p ) )
            continue;
        if ( !isdefined( p.iwz_q2_fare ) )
            return 0;
        living++;
    }
    return living > 0;
}

q2_fare_base( weapon )
{
    base = getweaponbasename( weapon );
    // Standard PaP uses attachments. The wonder weapons with separate assets use _pap1 / _pap2.
    if ( base.size > 5 )
    {
        tail = getsubstr( base, base.size - 5, base.size );
        if ( tail == "_pap1" || tail == "_pap2" )
        {
            base = getsubstr( base, 0, base.size - 5 );
            key = scripts\cp\utility::getrawbaseweaponname( base );
            if ( !isdefined( level.pap ) || !isdefined( level.pap[key] ) )
                return undefined;
        }
    }
    return base;
}

q2_fare_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( q.ending != "boarding" || !isplayer( p ) || !isalive( p ) || !q2_in_terminus( p ) || isdefined( p.iwz_q2_fare ) )
            continue;
        why = q2_fare_ready();
        if ( why != "" )
        {
            q2_refuse( p, "fare_roster", why );
            continue;
        }
        weapon = p getcurrentweapon();
        if ( weapon == "none" || !isdefined( p.pap ) || p scripts\cp\cp_weapon::get_weapon_level( weapon ) <= 1 )
        {
            q2_refuse( p, "fare_weapon", "Hold Use to surrender upgraded weapon" );
            continue;
        }
        base = q2_fare_base( weapon );
        if ( !isdefined( base ) || !q2_hold( p, self, 1 ) || !isdefined( p ) || !q2_in_terminus( p ) || p getcurrentweapon() != weapon )
            continue;
        why = q2_fare_ready();
        if ( why != "" )
        {
            q2_refuse( p, "fare_roster", why );
            continue;
        }
        fare = spawnstruct();
        fare.weapon = weapon;
        fare.base = base;
        fare.stock = p getweaponammostock( weapon );
        fare.clip = p getweaponammoclip( weapon );
        fare.key = scripts\cp\utility::getrawbaseweaponname( weapon );
        p.iwz_q2_fare = fare;
        p takeweapon( weapon );
        q2_local_sound( p, "zmb_wheel_spin_tick" );
        q2_msg( p, "FARE VALIDATED", 3 );
        q2_log( "FARE VALIDATED" );
    }
}

q2_return_fare( p, unpack )
{
    fare = p.iwz_q2_fare;
    p.iwz_q2_fare = undefined;
    if ( unpack )
    {
        if ( isdefined( p.pap[fare.key] ) )
            p.pap[fare.key].lvl = 1;
        if ( isdefined( p.pap[fare.weapon] ) )
            p.pap[fare.weapon].lvl = 1;
        p scripts\cp\utility::_giveweapon( fare.base );
        p givemaxammo( fare.base );
        p switchtoweapon( fare.base );
        p notify( "weapon_level_changed" );
        level.iwz_q2.returned_fares++;
        return;
    }
    p scripts\cp\utility::_giveweapon( fare.weapon );
    p setweaponammoclip( fare.weapon, fare.clip );
    p setweaponammostock( fare.weapon, fare.stock );
}

q2_arrive()
{
    q = level.iwz_q2;
    q2_ending_phase( "doors_closed" );
    q.fareent makeunusable();
    q2_board( "047 - DOORS CLOSED" );
    level notify( "iwz_q2_doors_closed" );
    q2_sound( q.fareent, "zmb_packapunch_machine_on" );
    wait 2;
    q2_sound( q.fareent, "iwz_terminus_departure_note" );
    wait 2;

    q2_ending_phase( "arrived" );
    q2_board( "047 - ARRIVED 00:00" );
    q.clock = "00:00:00";
    if ( isdefined( level.iwz_q1 ) && isdefined( level.iwz_q1.term_clock ) )
        level.iwz_q1.term_clock sethintstring( q.clock );
    q.tab_terminus = "00:00 - SERVICE ARRIVED";
    q2_tab();
    level thread q2_midnight_clocks( q.fareent.origin );
    level notify( "iwz_q2_arrived" );
    q2_sound( q.fareent, "iwz_terminus_arrived" );
    q2_msg_all( "This service has now arrived.", 4 );
    wait 4;

    q2_quiet_arm();
    foreach ( p in level.players )
    {
        if ( !isdefined( p ) || !isdefined( p.iwz_q2_fare ) )
            continue;
        p.iwz_q2_arrived = 1;
        p thread q2_arrival_reward();
    }
    q2_ending_phase( "quiet" );
    q2_board( "047 - PLATFORM CLEAR" );
    level notify( "iwz_q2_platform_clear" );
    machine = getent( "pap_machine", "targetname" );
    if ( isdefined( machine ) )
        machine setscriptablepartstate( "reels", "neutral" );
    q.card_title = "ARRIVED";
    q.card_subtitle = "Run 047 logged at Halcyon Plaza, 00:00.";
    q.complete = 1;
    foreach ( p in level.players )
    {
        if ( isdefined( p ) && isdefined( p.iwz_q2_arrived ) )
            q2_msg( p, q.card_title + "\n" + q.card_subtitle, 6 );
    }
}

q2_arrival_reward()
{
    self endon( "disconnect" );
    level endon( "game_ended" );
    while ( !isalive( self ) || q2_downed( self ) )
        wait 0.25;
    q2_return_fare( self, 1 );
    if ( isdefined( level.coop_perk_callbacks ) )
    {
        foreach ( perk, callbacks in level.coop_perk_callbacks )
        {
            if ( isdefined( callbacks.set ) )
                self scripts\cp\zombies\zombies_perk_machines::give_zombies_perk_immediate( perk, 1 );
        }
    }
}

q2_midnight_clocks( start )
{
    level endon( "game_ended" );
    if ( !isdefined( level.iwz_zstud ) || !isdefined( level.iwz_zstud.clocks ) || level.iwz_zstud.alias == "" )
        return;
    foreach ( at in level.iwz_zstud.clocks )
        level thread q2_midnight_tick( at, distance( start, at ) / 4000, level.iwz_zstud.alias );
}

q2_midnight_tick( at, delay, alias )
{
    if ( delay > 0 )
        wait delay;
    playsoundatpos( at, alias );
}

q2_quiet_arm()
{
    q = level.iwz_q2;
    if ( !isdefined( level.wave_num ) )
        return;
    // Let an active event finish normally. In a regular wave, retire only ordinary wave enemies and consume its remaining spawn budget.
    if ( !scripts\engine\utility::is_true( level.spawn_event_running ) && isdefined( level.current_enemy_deaths ) )
    {
        level.desired_enemy_deaths_this_wave = level.current_enemy_deaths;
        if ( isdefined( level.spawned_enemies ) )
        {
            foreach ( z in level.spawned_enemies )
            {
                if ( !isdefined( z ) || !isalive( z ) || isdefined( z.dont_scriptkill ) || !isdefined( z.agent_type ) || z.agent_type != "generic_zombie" )
                    continue;
                z.died_poorly = 1;
                z dodamage( z.health + 970, z.origin, z, z, "MOD_SUICIDE" );
            }
        }
    }
    // The next native wave is the empty wave. Select the regular path once, then restore the stock event selector.
    q.quiet_wave = level.wave_num + 1;
    q.previous_event_selector = level.should_run_event_func;
    level.should_run_event_func = ::q2_quiet_event;
}

q2_quiet_event( wave )
{
    q = level.iwz_q2;
    level.should_run_event_func = q.previous_event_selector;
    q.previous_event_selector = undefined;
    if ( wave == q.quiet_wave )
        level thread q2_quiet_round();
    return 0;
}

q2_quiet_round()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    // This runs before stock initializes its regular-wave budget. Hold the spawner for the first frame.
    owned = !scripts\engine\utility::is_true( level.zombies_paused );
    if ( owned )
        level.zombies_paused = 1;
    wait 0.05;
    level.desired_enemy_deaths_this_wave = 0;
    if ( owned )
        level.zombies_paused = 0;
    q.quiet_peak = 0;
    while ( level.wave_num == q.quiet_wave )
    {
        if ( isdefined( level.current_num_spawned_enemies ) && level.current_num_spawned_enemies > q.quiet_peak )
            q.quiet_peak = level.current_num_spawned_enemies;
        wait 0.05;
    }
    q2_ending_phase( "closed" );
    q2_board( "NEXT SERVICE: NONE SCHEDULED" );
    level notify( "iwz_q2_closed" );
}

q2_tape_subtitles()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    lines = [ "Dr. Imogen Strand. Tape eight. Cab of run 047. I rode up front to keep a hand on it.",
        "In October 1983 I sent a memo to Lodestar. The old Atmospheric tube lies directly beneath the Zero Line.",
        "When we put the Carrier on the track, the tube answered it at Ambrose Vayle's Departure Note, low C, felt rather than heard.",
        "I logged the fault. Lodestar kept the bypass to save eleven months on the schedule.",
        "ZERO cannot record a failed run. There is no code for one.",
        "Until the train logs an arrival, ZERO keeps re-issuing the 23:47 departure and holds the station on boarding.",
        "Every layer here refused to let something end. Vayle would not let death close his line.",
        "Dellinger insisted on a railway that is never late. Lodestar would not move its schedule.",
        "And I climbed into this cab because I would not give up control.",
        "The run cannot complete while anyone on board is still holding on.",
        "ZERO needs a fare surrendered at the gate before it can clear the run.",
        "Whoever finds this tape, put down what you are carrying, because the doors are closing and I-" ];
    foreach ( p in level.players )
    {
        if ( isdefined( p ) )
            p thread q2_tape_player( lines );
    }
    foreach ( line in lines )
    {
        q.tape_segment++;
        wait ( 2 + line.size / 16.0 );
    }
}

q2_tape_player( lines )
{
    self endon( "disconnect" );
    level endon( "game_ended" );
    q2_local_sound( self, "iwz_strand_tape_08" );
    sub = newclienthudelem( self );
    sub.x = 0;
    sub.y = -62;
    sub.alignx = "center";
    sub.aligny = "middle";
    sub.horzalign = "center";
    sub.vertalign = "bottom";
    sub.fontscale = 0.9;
    sub.alpha = 1;
    sub.hidewheninmenu = 1;
    foreach ( line in lines )
    {
        sub settext( line );
        wait ( 2 + line.size / 16.0 );
    }
    sub destroy();
}

// ---------------------------------------------------------------------------------------------- Vayle's six notebook pages (lore pickups, no quest)

q2_roman( n )
{
    r = [ "I", "II", "III", "IV", "V", "VI" ];
    return r[n - 1];
}

// one use point per page marker (kind vayle_page, name vayle_page_1..6; the marker is the read point in front of the leaf); a second marker of the same page is ignored
q2_spawn_pages()
{
    q = level.iwz_q2;
    foreach ( m in q.markers )
    {
        if ( m[0] != "vayle_page" )
            continue;
        n = 0;
        for ( k = 1; k <= 6; k++ )
        {
            if ( m[1] == "vayle_page_" + k )
                n = k;
        }
        if ( n == 0 || isdefined( q.pageents[n - 1] ) )
            continue;
        // PLACEHOLDER COPY (Neon)
        e = q2_usable( "tag_origin", m[3], m[4], "iwz_q2_page" + n, "Hold Use to read Vayle's notebook page" );
        e.iwz_n = n;
        q.pageents[n - 1] = e;
        q.pageplaced++;
        e thread q2_page_use();
    }
}

q2_page_use()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        self waittill( "trigger", p );
        if ( !isplayer( p ) || q2_downed( p ) || isdefined( self.iwz_busy ) )
            continue;
        self.iwz_busy = 1;
        ok = q2_hold( p, self, 0.5 );
        self.iwz_busy = undefined;
        if ( ok )
            q2_page_read( p, self.iwz_n );
    }
}

// a page is read: the team's journal keeps it (once), the reader sees the page and its margin mark (the knob's place in the stop order)
q2_page_read( p, n )
{
    q = level.iwz_q2;
    q.pagereads++;
    mark = q2_roman( q.pagemark[n - 1] );
    if ( q.pages[n - 1] == 0 )
    {
        q.pages[n - 1] = 1;
        q.pagecount++;
        if ( q.pageorder != "" )
            q.pageorder += ",";
        q.pageorder += n;
        q.found = "PAGES " + q.pagecount + "/6";
        q2_log( "PAGE " + n + " read by=" + p.name + " pages=" + q.pagecount + "/6 mark=" + mark );
        q2_mt_build();
    }
    if ( isdefined( q.sounds["iwz_notebook_page"] ) && q.sounds["iwz_notebook_page"] )
        q2_local_sound( p, "iwz_notebook_page" );
    else
        q2_local_sound( p, "zmb_item_pickup" );
    // PLACEHOLDER COPY (Neon)
    q2_msg( p, "VAYLE'S NOTEBOOK - PAGE " + n + " - MARGIN MARK " + mark + " - PAGES " + q.pagecount + "/6", 4 );
}

// ---------------------------------------------------------------------------------------------- the Tab channel maxis_t (09-TAB-AND-HUD.md section 2 and the client data row)

// the payload body, rebuilt on every change of the Tab, the items, the ending or the pages (the stamp gettime() + "|" is put in front at the write):
//   t1|seq|token|minutes 12 bits (23:48..23:59)|count|now|ending|terminus line|clock|pages 6 bits|marks of the read pages (digit or -)|items
// No field ticks: the station time is the last minute done (23:47 + the minutes, NOW), the clock changes once (00:00:00 at the arrival); the client animates.
q2_mt_build()
{
    q = level.iwz_q2;
    if ( !isdefined( q.pages ) )
        return;
    bits = "";
    foreach ( l in q.labels )
        bits += q.done[l];
    pb = "";
    pm = "";
    for ( i = 0; i < 6; i++ )
    {
        pb += q.pages[i];
        if ( q.pages[i] == 1 )
            pm += q.pagemark[i];
        else
            pm += "-";
    }
    tok = 0;
    if ( q.token == "taken" )
        tok = 1;
    head = tok + "|" + bits + "|" + q.count + "|" + q.now + "|" + q.ending + "|" + q.tab_terminus + "|" + q.clock + "|" + pb + "|" + pm + "|";
    core = head + q.items;
    if ( core.size > 880 )
        core = head;
    if ( q.mt_seq > 0 && core == q.mt_core )
        return;
    q.mt_seq++;
    q.mt_core = core;
    q.mt_body = "t1|" + q.mt_seq + "|" + core;
}

// one writer: every second, each handshaken player whose last write is older than 5 s and differs gets the current body
q2_maxis_t()
{
    level endon( "game_ended" );
    q = level.iwz_q2;
    for ( ;; )
    {
        wait 1;
        if ( getdvarint( "iwz_maxis_t" ) != 1 || q.mt_body == "" )
            continue;
        now = gettime();
        foreach ( p in level.players )
        {
            if ( !isdefined( p ) || !isdefined( p.paris_ui_observed ) || p.paris_ui_observed != 2 )
                continue;
            if ( isdefined( p.iwz_mt_sent ) && p.iwz_mt_sent == q.mt_body )
                continue;
            if ( isdefined( p.iwz_mt_at ) && now - p.iwz_mt_at < 5000 )
                continue;
            p.iwz_mt_sent = q.mt_body;
            p.iwz_mt_at = now;
            q.mt_writes++;
            p setclientdvar( "maxis_t", now + "|" + q.mt_body );
        }
    }
}
