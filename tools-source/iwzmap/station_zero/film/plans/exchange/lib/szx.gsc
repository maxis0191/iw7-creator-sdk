// S-X (2 Dec 2026): mark the plan's zombies of one tag so the stock zombie cleanup leaves them alone ("libraries": ["szx"]).
// The retail zombie manager removes a generic zombie that has stayed far from every player for a while unless it carries dont_cleanup (the boss scripts set it for the zombies they make);
// a lab zombie that walks the whole east loop (Platform A to the Post door, about 3,300 units) is such a zombie. One line per zombie marked.
szx_nocleanup( tag )
{
    n = 0;
    foreach ( z in level.gl_z )
    {
        if ( isdefined( z ) && isalive( z ) && isdefined( z.gl_tag ) && z.gl_tag == tag )
        {
            z.dont_cleanup = 1;
            n++;
        }
    }
    print( "[IWZ local] GL SZX nocleanup tag=" + tag + " marked=" + n );
}
