// Platform A plans: the zero stud (modules/zero_stud.gsc). Its test entry: dvar iwz_test_zstud 1 counts as the melee button held (lab sessions only).
// szs_press: one press of 0.3 s, then the module's state as a probe (module, knifes, ticks, clocks, alias).
szs_press( name )
{
    setdvar( "iwz_test_zstud", 1 );
    wait 0.3;
    setdvar( "iwz_test_zstud", 0 );
    wait 2;
    z = level.iwz_zstud;
    eye = self geteye();
    ang = self getplayerangles();
    print( "[IWZ local] GL PROBE name=" + name + "_aim eye=" + eye + " angles=" + ang + " origin=" + self.origin );
    if ( !isdefined( z ) )
    {
        print( "[IWZ local] GL PROBE name=" + name + " module=0" );
        return;
    }
    print( "[IWZ local] GL PROBE name=" + name + " module=1 knifes=" + z.knifes + " ticks=" + z.ticks + " clocks=" + z.clocks.size + " studs=" + z.studs.size );
}
