// Test boot of ONE WAY's effects (forge run --file boot/szoneway_fxboot.gsc=iw7-mod/custom_scripts/cp/szoneway_fxboot.gsc).
// loadfx after the level has loaded returns nothing (measured 28 Nov 2026: defined=0). A custom script's init() runs at load,
// like GameLab's gl_precache(), so the weapon's effects are loaded here and szoneway_driver (owt_fxmap, owt_fx) hands them to
// the mechanic. A plan "fx" step would do the same but makes Forge start a plain client instead of the joined pair (the step
// needs a client: gamelab.py steps), which never reached its match with the mod (28 Nov 2026, twice at 240 s).
// The map module calls ow_init() at load and needs none of this.

init()
{
    names = [];
    names[names.size] = "ow_ticket_2";
    names[names.size] = "ow_ticket_1";
    names[names.size] = "ow_ticket_r";
    names[names.size] = "ow_door";
    names[names.size] = "ow_door_full";
    names[names.size] = "ow_taken";
    names[names.size] = "ow_probe_glow";
    names[names.size] = "ow_probe_light";
    names[names.size] = "ow_probe_leaf";
    names[names.size] = "ow_probe_axes";
    names[names.size] = "ow_probe_tk5";
    names[names.size] = "ow_probe_tk10";
    names[names.size] = "ow_probe_tk14";
    names[names.size] = "ow_probe_da";
    names[names.size] = "ow_probe_db";
    names[names.size] = "ow_probe_dc";
    names[names.size] = "ow_probe_dd";
    names[names.size] = "ow_probe_de";
    level.owb_fx = [];
    n = 0;
    for ( i = 0; i < names.size; i++ )
    {
        level.owb_fx[names[i]] = loadfx( "vfx/iwz/oneway/" + names[i] );
        if ( isdefined( level.owb_fx[names[i]] ) )
            n++;
    }
    // ONE WAY's melee-slot weapon is given by script, never by a plan step, so nothing else precaches it; given without
    // a precache it never entered the weapon list (getweaponslistall, plans/sz-oneway-meleeswap.json, 29 Nov 2026)
    precacheitem( "iw7_szoneway_melee_zm" );
    print( "[IWZ local] SZONEWAY fxboot loaded=" + n + "/" + names.size + " melee precached" );
}
