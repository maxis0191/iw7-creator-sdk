"""light_rules: the lighting rules of the Station Zero rebuild that more than one builder uses (worker L1, 28 Nov 2026; LIGHTING-GAP W2).

LIT_VISION: the keys set over the `--lit` vision of the darkness recipe, the PROPOSED lit vision for the whole map (the Arcade uses it; other
zones are their owners'). Chosen from a sweep of one-document sessions at five fixed cameras (docs/station-zero/redesign/L1-LIGHTING.md, W2):
  exposure -2.5 (as before)  p5 0.005, up to 18.7 % of pixels under 0.03, p99 0.56
  -1.5                        p5 0.031, up to 6.9 %, p99 0.72
  -1.0                        p5 0.040, up to 3.2 %, p99 0.78, clipping 0.15 % (the fronts start to read bright: a showroom risk)
  -1.25 is taken between them. Fog at -1.25: 0.5 / density 150 moved nothing; 0.95 / 30 lifts the blacks (p5 0.037 to 0.066, 0 to 2.1 %
  under 0.03, p99 0.70 to 0.87, clipping 0.11 %); 0.95 / 3000 lowers them (a lower density is a denser fog). Taken: 0.95 / 30. Veil 0.04 is stock cp_disco's measured bloom (LIGHTING-GAP C3). Fog 0.5 at density 150 and the volumetric keys
  changed the frames by less than the sweep's noise with these lights (no haze seen with the key lights at 27,000 a unit); they are kept low.
"""
LIT_VISION = {
    'veilStrength': '0.04',
    'fogMaxOpacity': '0.65',   # R7: 0.95 -> 0.65 (R7-LOOK: fog was the haze; 0.65 puts all_ps 43 and floor_ps 12.7 at stock's 37-40 / 9-12)
    'fogDensity': '30',
    # W5 (3 Dec 2026): exposure LOCKED (finding X1: auto exposure re-exposes every view to the same mean, p50 0.17-0.18, so a lighting pass cannot show; locked at -2 the
    # Arcade's bright and dim views split to 0.128 / 0.070, no clipping). The old auto adjust -1.5 (R7: lum 0.068) is inert once tonemapAuto is 0 and is dropped.
    'tonemapAuto': '0',
    'tonemapExposureAdjust': '-2.0',
    'tonemapGrainStrength': '0',           # R7: cp_zmb's 0.08 doubled the frame's high-frequency noise (grain_hp 0.0076 against stock 0.0035); stock cp_disco is 0
    'volumetricAmbientBrightness': '0.2',
    'volumetricAirDensity': '0.02',
    'volumetricSpotBrightness': '0.15',
    # L2 (28 Nov): stock cp_disco's colour cast (R2-PARITY section 15: the fog colour and the sky terms are what turned our floor blue-green). The hue and the sky
    # terms are stock's; the fog colour's intensity is NOT stock's 0.1: our fog (opacity 0.95, density 30) is what lifts the blacks (L1 W2), and 0.1 of a warm
    # fog is 2.7 times less light than the 1.25 of the blue-green one, so the intensity is set to give the SAME fog luminance (0.147 x 1.25 = 0.67 x 0.27).
    'fogColor': '0.7490196 0.6509804 0.5215687',
    'fogColorIntensity': '0.27',
    'fogSkyIntensity': '1',
    'fogSkyMinAngle': '0',
    'fogSkyMaxAngle': '80',
    'r_hdrSkyIntensity': '0.15',
}


# X2 (3 Dec 2026): the light level of each zone, in stops (a light's intensity x 2^k). Source: C:/studio-data/sz/film/station/integ12/proof/k_choose.py + LEVELS.md, the W5
# model (integ11/proof/exposure.py: pooled luma of the integ11 frames -> linear scene value through sRGB and iwz_tonemap's curve, x 2^k, back) at each zone's CURRENT locked
# section exposure. Priority: p5 >= 0.015 and share over 0.95 <= 0.5 % first, then p50 nearest 0.11. The original search used [-4, +3] in 1/8 steps.
# Lighting polish refines that table against the measured integ12 histograms (proof/exposure_integ12.json); Parlour goes below the search floor to -4.5.
# Studio applies these stops directly. Per-zone exposure is impossible (no
# spare stock vision name is left), so one exposure family fits all and the lights are balanced at the source, like sets lit by a crew.
# platform_a: k = 0 (its clipping is lamps in the frame, not a level). boneyard and exchange: p5 and the clip cannot both be met (fire / lamps in frame): the black floor is kept,
# a small k takes the clip down. terminus: k = 0 on purpose: its vision is AUTO exposure (terminus.py, tonemapAutoExposureAdjust -0.8, mean 0.45 by design), which would undo any
# change of light; a zone in no entry (and light in no zone) is k = 0. Applied by Studio (Doc.expand -> expand.scale_lights_by_zone): only lights, never emissive surfaces,
# lit models, fx, sun or sky.
# integ13 (3 Dec 2026, LEVELS.md: 14/22 pass) -> integ14: only the six real misses move, the 14 passing zones keep their k. arcade +0.5 (3.0 -> 3.5) and sump +0.5 (2.625 ->
# 3.125), each with motivated fixture fill for the black floor (arcade_shell.py column lamps, sump_hall.py / sump_furnish.py pool reach); boneyard -0.375 (p50 0.146, clip
# 0.77 %), exchange -0.875 (p50 0.215, clip 0.57 %), converter_hall -0.625 (p50 0.162), parlour -0.75 (p50 0.166). LEVELS.md's model suggested larger cuts (exchange -1.75,
# converter_hall -0.875, parlour -1.0): these are the lead's smaller steps, to land near p50 0.115 without overshooting with the 4th bounce added in the same build.
# integ15: lift the Arcade shadows and cut the Boneyard highlights and the median in Exchange, Converter Hall and Parlour.
# Sump keeps its level. Only the hoist and bench lanterns are dimmed in sump_furnish.py.
# integ16 (3 Dec 2026, integ15 LEVELS.md: 17/22): the last three misses get a small nudge and the 17 passing zones keep their k.
# exchange +0.125 (-1.75 -> -1.625) lifts p5 0.0148 to at least 0.015 (p50 0.126). boneyard -0.125 (-1.25 -> -1.375) brings clip 0.514 % down
# to at most 0.45 % (p50 0.112). sump -0.25 (3.125 -> 2.875) brings clip 0.756 % down to at most 0.45 % (p50 0.104, p5 0.019).
# integ17 (3 Dec 2026, integ16 LEVELS.md: 19/22): boneyard only. -0.125 gave p50 0.0887 (floor 0.09) with clip 0.463 %: the k step cannot meet both while the fires clip
# the near frames, so the level rises +0.5 (-1.375 -> -0.875) and the two fires next to the cameras are dimmed at the source (boneyard_yard.lights FIRE_I).
ZONE_LIGHT_LEVEL = {
    'arcade': 3.75, 'boneyard': -0.875, 'breach': -3.75, 'car_barn': 2.875, 'converter_hall': -3.875, 'cordon': 1.5, 'esc_east': 0.75,
    'exchange': -1.625, 'fare_annex': 0.875, 'parlour': -5.5, 'platform_a': 0.0, 'police_post': 1.0, 'shelter7': 2.0, 'signal_cabin': 0.875,
    'staff_stair': -3.25, 'stair_a': 1.5, 'sump': 2.875, 'terminus': 0.0, 'ticket_hall': 0.75, 'tunnel_e': 0.75, 'vault': -2.625,
}

# integ14 (3 Dec 2026): indirect bounces of the station's bake, 3 -> 4. The bounces that reach lmbake are the BUILD RECIPE's (the base's build.json `bake.bounces`, 3; Studio's
# bake.recipe_job puts it in the job and lmbake takes it over layout.json `lighting.bounces`), so the document sets settings['build']['bake']['bounces'] (Studio emit.write_recipe
# merges settings.build over the base's build.json key by key: rays 256, denoise 1 and lights 'dark' stay). Cost: the gather/indirect stage was 1153 s of integ13's 1462 s bake.
BAKE_BOUNCES = 4
# integ16 (3 Dec 2026): 512 rays per texel instead of the base's 256. The RTX 3080 CuPy/NVRTC backend (IWZ_RT_BACKEND=gpu) makes the doubled gather affordable.
BAKE_RAYS = 512


def apply_zone_levels(settings, levels=None):
    """put the zone light levels in the document's settings (light_rules.zone_level, read by Studio's Doc.expand); only non-zero entries -> the dict"""
    try:
        from studio import expand as _X
        ok = hasattr(_X, 'scale_lights_by_zone')
    except ImportError:
        ok = True                      # Studio not importable here (a unit run); the build's Studio is checked by the layout.json read-back
    if not ok:
        raise SystemExit('light_rules.apply_zone_levels: this Studio has no expand.scale_lights_by_zone (use the claude/sz-integ12 Studio): the levels would be ignored')
    zl = {z: float(k) for z, k in (levels if levels is not None else ZONE_LIGHT_LEVEL).items() if k}
    settings.setdefault('light_rules', {})['zone_level'] = zl
    return zl


def apply_bake_bounces(settings, bounces=BAKE_BOUNCES, rays=BAKE_RAYS):
    """set the bake's indirect bounces and rays in the document's build recipe (settings['build']['bake'], merged over the base's build.json) -> the bake section"""
    b = settings.setdefault('build', {})
    bk = b.setdefault('bake', {})
    bk['bounces'] = int(bounces)
    bk['rays'] = int(rays)
    return bk


def apply_lit(settings, keys=None):
    """set `keys` (default LIT_VISION) over the `--lit` argument of settings['build']['darkness']['args'] -> the new argument"""
    args = settings['build']['darkness']['args']
    i = args.index('--lit') + 1
    kv = dict(x.split('=', 1) for x in args[i].split(';') if x)
    kv.update(keys or LIT_VISION)
    args[i] = ';'.join('%s=%s' % (k, v) for k, v in kv.items())
    return args[i]
