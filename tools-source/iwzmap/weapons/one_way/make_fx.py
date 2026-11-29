"""ONE WAY's own effects (DESIGN.md section 7), built as IW7 particle systems from stock emitters.

Every system here is ours: its emitters are cloned from stock cp_zmb systems (the only way this engine's particle
format is authored today: iw7_vfx.py decodes and re-encodes ZoneTool's stream byte-identically) and rewritten:
life, counts, sizes, velocities, colours, materials. No stock system is referenced at run time; the materials,
models and light definitions they link are stock assets of cp_zmb.

    python -B make_fx.py --dump <IW7-Runtime>/iwz-map-ref-a/dump --vfx-tool <x64-zt-extensions>/tools-source/asset-bridge/t7-weapons --out <fx dir>

Writes <out>/particlesystem/vfx/iwz/oneway/*.iw7VFX, <out>/tracer/szoneway_ticket.json,
<out>/vfxpkg/iw7_szoneway_zm_vfxpackage.json and <out>/fx.json (zone rows, what each effect is made of).

| effect | where it plays | look |
|---|---|---|
| ow_issue_v, ow_issue_v_ads, ow_issue_w | tag_flash (the weapon's flash slots) | card dust puff, three to six card chips, a press spark and a short warm light; no flame |
| szoneway_ticket (tracer) | every shot | a short pale card streak that wobbles as it flies |
| ow_ticket_2 / ow_ticket_1 / ow_ticket_r | on the booked zombie (script, playfxontag) | a card stuck to the chest: buff, buff with red (first class), pale green (upgraded) |
| ow_door | at the bell, at each zombie taken, carried or put back (script, playfx) | two leaves of warm carriage light 76 high opening and closing in 1.6 s with a halo behind, a pool of light on the floor and a warm light (v4, 29 Nov 2026) |
| ow_door_full | the full train | the same, whiter and brighter |
| ow_taken | the zombie taken through its door | two or three cards left turning in the air |
"""
import argparse
import copy
import json
import os
import sys

PREFIX = "vfx/iwz/oneway/"
SRC = {
    "atom_v": "vfx/iw7/core/muzflash/atomizer/vfx_muz_atom_v_a",
    "atom_w": "vfx/iw7/core/muzflash/atomizer/vfx_muz_atom_w_a",
    "kickup": "vfx/iw7/_requests/coop/vfx_trp_escvel_dust_kickup",
    "spark": "vfx/core/expl/spark_death",
    "eye": "vfx/iw7/core/zombie/vfx_zombie_yellow_eye",     # its INIT_RELATIVE_VELOCITY ties a particle to the bone it is played on
}
DUST_UNLIT = "eq/vfx_vol_smk_wispy_swirl_lg_unlit"      # unlit: lit particles read black in a dark map
PAPER = "eq/vfx_debris_paper_torn_a_atl"
GLOW = "eq/vfx_vol_light_glow_abstract_03"
# A starburst: as door leaves it read as flares, "no two-leaf structure" (independent review of fx-5, 28 Nov 2026). Leaves
# take a vertical beam of the stock zombies effects (loaded in cp_zmb), the card a stock UI square.
BEAM = "eq/gfx_zmbmgcwheel_beam_no_cull_z100"     # vfx_magicwheel_beam
GODRAY = "eq/gfx_godray_dtl_z40"                    # vfx_magicwheel_beam
SQUARE = "eq/vfx_ui_square"                         # vfx_zmb_pillage_box (a thin outline: read as a HUD marker, z12)
# Our own (make_fx_materials.py, zone mod): a printed 1986 ticket card, unlit alpha blend, the card 344 x 480 of a 512
# square; a carriage-door leaf of light, additive, the leaf 200 x 464 of a 512 square. Neither feathers by depth.
OW_CARD = "eq/iwz_ow_card"
OW_DOOR = "eq/iwz_ow_door"
OW_DOORB = "eq/iwz_ow_doorb"                        # the same leaf, alpha blended: overlapping doors cover each other (fx-16)
OW_POOL = "eq/iwz_ow_pool"                          # additive soft ellipse of light, lies flat on the floor
OW_HALO = "eq/iwz_ow_halo"                          # additive soft vertical oval glow
CARD_Q = 512.0 / 480.0                              # quad half-size per card half-height
CARD = (1.0, 0.95, 0.84)            # ticket card, buff
CARD_RED = (0.95, 0.32, 0.25)
CARD_GREEN = (0.72, 0.95, 0.74)
WARM = (1.0, 0.78, 0.48)           # lit carriage, 1986 tungsten
WHITE = (1.0, 0.95, 0.88)

vfx = None


def load(dump, name):
    p = os.path.join(dump, "cp_zmb", "particlesystem", *name.split("/")) + ".iw7VFX"
    with open(p, "rb") as f:
        return vfx.decode(f.read())


def emitter(model, index):
    return copy.deepcopy(model["system"]["emitterDefs"][index])


def modules(e):
    for g in e["stateDefs"][0]["moduleGroupDefs"]:
        for m in g.get("moduleDefs") or []:
            yield g, m


def mod(e, kind):
    for _, m in modules(e):
        if m["moduleType"] == "PARTICLE_MODULE_" + kind:
            return vfx.module_data(m)
    return None


def drop(e, *kinds):
    names = {"PARTICLE_MODULE_" + k for k in kinds}
    for g in e["stateDefs"][0]["moduleGroupDefs"]:
        if g.get("moduleDefs"):
            g["moduleDefs"] = [m for m in g["moduleDefs"] if m["moduleType"] not in names]
            g["numModules"] = len(g["moduleDefs"])


def material_of(e):
    d = mod(e, "INIT_MATERIAL")
    if not d:
        return None
    return [a.get("material") for a in d["m_linkedAssetList"]["assetList"]]


def find_by_material(model, name, element=None):
    for i, e in enumerate(model["system"]["emitterDefs"]):
        if name in (material_of(e) or []) and (element is None or e["stateDefs"][0]["elementType"].endswith(element)):
            return i
    raise SystemExit("no emitter with material %s in %s" % (name, model["system"]["name"]))


def find_by_element(model, element):
    for i, e in enumerate(model["system"]["emitterDefs"]):
        if e["stateDefs"][0]["elementType"].endswith(element):
            return i
    raise SystemExit("no %s emitter in %s" % (element, model["system"]["name"]))


def set_material(e, name):
    d = mod(e, "INIT_MATERIAL")
    d["m_linkedAssetList"]["assetList"] = [vfx.new_linked_asset("PARTICLE_MODULE_INIT_MATERIAL", material=name)]
    d["m_linkedAssetList"]["numAssets"] = 1


def one_shot(e, burst, life, delay=(0.0, 0.0)):
    """A burst at the start: no emitter life, `burst` particles, each living `life` seconds."""
    e["emitterLife"] = {"min": 0.0, "max": 0.0}
    e["emitterDelay"] = {"min": 0.0, "max": 0.0}
    e["particleSpawnRate"] = {"min": 1.0, "max": 1.0}
    e["particleBurstCount"] = {"min": int(burst[0]), "max": int(burst[1])}
    e["particleLife"] = {"min": float(life[0]), "max": float(life[1])}
    e["particleDelay"] = {"min": float(delay[0]), "max": float(delay[1])}
    e["particleCountMax"] = max(int(burst[1]), 1)
    # emitter flag 0x2 = one burst (the stock muzzle emitters carry it). Without it an emitter cloned from the continuous
    # kickup dust kept spawning one particle a second for ever: the floor pool stayed lit after every door, and the
    # taken cards piled up on the ground (look-3, 29 Nov 2026)
    e["flags"] = int(e.get("flags", 0)) | 0x2
    sp = mod(e, "INIT_SPAWN")
    if sp:   # spawn curve flat at 1 (the stock kickup fades its emission out)
        sp["m_curves"][0]["controlPoints"] = vfx.new_curve_points([(0.0, 1.0), (1.0, 1.0)])
        sp["m_curves"][0]["numControlPoints"] = 2


# Size, measured in game (28 Nov 2026, plans/sz-oneway-fxprobe.json and sz-oneway-ticketprobe.json): with a SIZE_GRAPH
# the drawn half-size is the curve's value x its `scale`, times INIT_ATTRIBUTES' m_sizeMin..Max when
# m_useNonUniformInterpolationForSize is false (a billboard card, sizes 0.035-0.175, curves 3.5, drew about 0.6 units),
# not when it is true (a leaf, sizes 40 x 76, curves of scale 1, drew about 1 unit). An effect whose size the graph sets
# gets sizes 1.0 (`graph_sized`), right under either rule. The graph's six curves are two sets (min, max) of x, y, z; a
# sprite uses x (width) and y (height), z stays 0.
X, Y, Z = {0, 3}, {1, 4}, {2, 5}
XY = X | Y


def curve_peak(c):
    pts = c.get("controlPoints") or []
    return max([p["value"] for p in pts] or [1.0]) * (c.get("scale") or 0.0)


def nominal_size(e):
    lerp = mod(e, "SIZE_LERP")
    if lerp:
        return max(lerp["m_sizeEnd"][0], lerp["m_sizeBegin"][0])
    g = mod(e, "SIZE_GRAPH")
    a = mod(e, "INIT_ATTRIBUTES")
    if g:
        k = 1.0
        if a is not None and not a.get("m_useNonUniformInterpolationForSize"):
            k = max(a["m_sizeMax"][0], a["m_sizeMin"][0]) or 1.0
        return (curve_peak(g["m_curves"][0]) or 1.0) * k
    return max(a["m_sizeMax"][0], a["m_sizeMin"][0]) or 1.0


def graph_sized(e):
    """Sizes 1.0: the SIZE_GRAPH alone sets the drawn size."""
    a = mod(e, "INIT_ATTRIBUTES")
    if a is not None:
        a["m_sizeMin"] = [1.0, 1.0, 1.0, 0.0]
        a["m_sizeMax"] = [1.0, 1.0, 1.0, 0.0]


def resize(e, target):
    """Scale every size of the emitter so its nominal size becomes `target` units."""
    k = target / nominal_size(e)
    g = mod(e, "SIZE_GRAPH")
    a = mod(e, "INIT_ATTRIBUTES")
    if g:       # the graph's scale (the sizes, when they multiply, keep the stock spread)
        for c in g["m_curves"]:
            c["scale"] = c["scale"] * k
    elif a is not None:
        a["m_sizeMin"] = [x * k for x in a["m_sizeMin"]]
        a["m_sizeMax"] = [x * k for x in a["m_sizeMax"]]
    lerp = mod(e, "SIZE_LERP")
    if lerp:
        lerp["m_sizeBegin"] = [x * k for x in lerp["m_sizeBegin"]]
        lerp["m_sizeEnd"] = [x * k for x in lerp["m_sizeEnd"]]
    box = mod(e, "INIT_SPAWN_SHAPE_BOX")
    if box:
        box["m_dimensionsMin"] = [x * k for x in box["m_dimensionsMin"]]
        box["m_dimensionsMax"] = [x * k for x in box["m_dimensionsMax"]]
    return k


def velocity(e, vmin, vmax, turbulence=None):
    a = mod(e, "INIT_ATTRIBUTES")
    if a is None:
        return
    a["m_velocityMin"] = [float(vmin[0]), float(vmin[1]), float(vmin[2]), 0.0]
    a["m_velocityMax"] = [float(vmax[0]), float(vmax[1]), float(vmax[2]), 0.0]
    vg = mod(e, "VELOCITY_GRAPH")
    if vg is not None:
        if turbulence is None:
            drop(e, "VELOCITY_GRAPH")
        else:
            for c in vg["m_curves"]:
                if c["scale"]:
                    c["scale"] = float(turbulence)


def colour(e, cmin, cmax, alpha=(1.0, 1.0)):
    a = mod(e, "INIT_ATTRIBUTES")
    if a is None:       # colour carried by the graph alone: rgb of both sets made constant, alpha curves kept
        g = mod(e, "COLOR_GRAPH")
        for i, c in enumerate(g["m_curves"]):
            if i % 4 < 3:
                c["controlPoints"] = vfx.new_curve_points([(0.0, (cmin, cmax)[i // 4][i % 4]), (1.0, (cmin, cmax)[i // 4][i % 4])])
                c["numControlPoints"] = 2
                c["scale"] = 1.0
        return
    a["m_colorMin"] = [cmin[0], cmin[1], cmin[2], alpha[0]]
    a["m_colorMax"] = [cmax[0], cmax[1], cmax[2], alpha[1]]
    drop(e, "COLOR_GRAPH", "COLOR_LERP")    # the stock curves would retint our card colour


def light(e, rgb, radius, intensity, life):
    a = mod(e, "INIT_ATTRIBUTES")
    # light emitters keep their radius in size x and their intensity in size y (stock atomizer: 130 / 5.92)
    a["m_sizeMin"][0], a["m_sizeMax"][0] = radius * 0.85, radius
    a["m_sizeMin"][1], a["m_sizeMax"][1] = intensity * 0.85, intensity
    a["m_colorMin"] = [rgb[0], rgb[1], rgb[2], 1.0]
    a["m_colorMax"] = [rgb[0], rgb[1], rgb[2], 1.0]
    drop(e, "COLOR_GRAPH", "COLOR_LERP")
    e["particleLife"] = {"min": float(life[0]), "max": float(life[1])}
    e["particleBurstCount"] = {"min": 1, "max": 1}
    e["particleSpawnRate"] = {"min": 1.0, "max": 1.0}
    e["emitterLife"] = {"min": 0.0, "max": 0.0}


def graph(e, kind, pairs, scale=1.0, curves=None):
    """Replace every curve of a SIZE_GRAPH / INTENSITY_GRAPH with `pairs` (time, value); scale None keeps each curve's scale."""
    g = mod(e, kind)
    if g is None:
        return False
    for i, c in enumerate(g["m_curves"]):
        if curves is not None and i not in curves:
            continue
        c["controlPoints"] = vfx.new_curve_points(pairs)
        c["numControlPoints"] = len(pairs)
        if scale is not None:
            c["scale"] = float(scale)
    return True


# State flags that say a module is there (structs.hpp PARTICLE_STATE_DEF_FLAG). `drop` removed modules and left these
# set: the ticket claimed a rotation init and three velocity curves it no longer had (29 Nov 2026, against the stock
# zombie eye glow, which follows its bone), and the cards drifted off the body and outlived the effect.
FLAG_OF_MODULE = (
    (0x40, ("INIT_ROTATION",)),
    (0x80, ("INIT_ROTATION_3D",)),
    (0x10, ("ROTATION_GRAPH",)),
    (0x20, ("ROTATION_GRAPH_3D",)),
    (0x300 | 0xC00, ("VELOCITY_GRAPH",)),
    (0x1E000, ("INIT_MIRROR_TEXTURE",)),
    (0x2000000, ("EMISSIVE_GRAPH",)),
    (0x4000000, ("INTENSITY_GRAPH",)),
)


def fix_state_flags(e):
    have = {m["moduleType"][len("PARTICLE_MODULE_"):] for _, m in modules(e)}
    st = e["stateDefs"][0]
    flags = int(st["flags"])
    for bits, kinds in FLAG_OF_MODULE:
        if not any(k in have for k in kinds):
            flags &= ~bits
    st["flags"] = flags


def follow_bone(e, S):
    """Tie the particle to the bone the effect is played on (playfxontag): the stock zombie eye glow's module
    INIT_RELATIVE_VELOCITY, velocity type 3 with bolt info. Without it a card stayed in the world where the zombie was
    hit (third independent review and ticket-10 tk_zombie_b, 29 Nov 2026)."""
    src = None
    for _, m in modules(S["eye"]["system"]["emitterDefs"][0]):
        if m["moduleType"] == "PARTICLE_MODULE_INIT_RELATIVE_VELOCITY":
            src = m
    drop(e, "INIT_RELATIVE_VELOCITY")
    for g in e["stateDefs"][0]["moduleGroupDefs"]:
        mods = g.get("moduleDefs") or []
        if any(m["moduleType"] == "PARTICLE_MODULE_INIT_MATERIAL" for m in mods):
            i = [m["moduleType"] for m in mods].index("PARTICLE_MODULE_INIT_MATERIAL")
            mods.insert(i + 1, copy.deepcopy(src))
            g["moduleDefs"] = mods
            g["numModules"] = len(mods)
            return
    raise SystemExit("no init group to hold INIT_RELATIVE_VELOCITY")


def system(name, template, emitters):
    # the client finds an effect by its lowercased name: ow_probe_dA was loaded on the server (defined=1) and drew
    # nothing on the client, every lowercase effect drew (look-2, 29 Nov 2026)
    if name != name.lower():
        raise SystemExit("effect name %s has capitals: the client looks effects up in lowercase" % name)
    for e in emitters:
        fix_state_flags(e)
    m = copy.deepcopy(template)
    m["system"]["name"] = PREFIX + name
    m["system"]["emitterDefs"] = emitters
    m["system"]["numEmitters"] = len(emitters)
    m["system"]["flags"] = vfx.system_flags(m)
    m["system"]["preRollMSec"] = 0
    return m


# ---- the effects --------------------------------------------------------------------------------------------

def issue(S, scale, world):
    """The press: card dust, card chips, a spark, a short warm light. `scale` 1 = first person (inches at tag_flash)."""
    kick, spark, atom = S["kickup"], S["spark"], S["atom_w" if world else "atom_v"]
    out = []
    # card dust: two soft unlit puffs drifting forward and up, pale card colour, half transparent
    d = emitter(kick, find_by_material(kick, "eq/vfx_vol_smk_wispy_swirl_lg"))
    set_material(d, DUST_UNLIT)
    one_shot(d, (2, 3), (0.35, 0.6))
    resize(d, 6.5 * scale)          # 4.5 read as a grey smudge (review of z13)
    lerp = mod(d, "SIZE_LERP")
    if lerp:
        lerp["m_sizeBegin"] = [x * 0.45 for x in lerp["m_sizeEnd"]]
    velocity(d, (25 * scale, -6 * scale, 3 * scale), (55 * scale, 6 * scale, 12 * scale), turbulence=8 * scale)
    colour(d, CARD, (0.86, 0.80, 0.70), alpha=(0.75, 0.5))     # 0.5 / 0.32 read as a faint grey haze (review of fx-5)
    box = mod(d, "INIT_SPAWN_SHAPE_BOX")
    if box:
        box["m_dimensionsMin"] = [0.0, 0.0, 0.0, 0.0]
        box["m_dimensionsMax"] = [0.5 * scale, 0.5 * scale, 0.5 * scale, 0.0]
    out.append(d)
    # card chips: tumbling oriented paper bits flicked out of the slot
    c = emitter(kick, find_by_material(kick, PAPER, "ORIENTED_SPRITE"))
    set_material(c, OW_CARD)         # small printed cards (the lit paper atlas read dark at night)
    drop(c, "INIT_ATLAS")
    one_shot(c, (5, 8), (0.45, 0.75))      # 3-6 read as one card (review of z13)
    resize(c, 0.9 * scale)
    velocity(c, (60 * scale, -30 * scale, 8 * scale), (130 * scale, 30 * scale, 45 * scale), turbulence=25 * scale)
    colour(c, CARD, (0.88, 0.83, 0.72))
    out.append(c)
    # press spark: one bright flash sprite, very short
    s = emitter(spark, 0)
    one_shot(s, (1, 1), (0.05, 0.08))
    resize(s, 2.2 * scale)
    velocity(s, (0, 0, 0), (0, 0, 0))
    colour(s, (1.0, 0.86, 0.55), (1.0, 0.78, 0.42))
    out.append(s)
    # a warm light for 30 ms: the slot lit by the press, never a muzzle flame
    li = emitter(atom, find_by_element(atom, "LIGHT_OMNI"))
    light(li, (1.0, 0.80, 0.52), radius=(55 if not world else 90), intensity=(3.0 if not world else 6.0), life=(0.025, 0.04))
    out.append(li)
    return system("ow_issue_" + ("w" if world else "v"), S["atom_w" if world else "atom_v"], out)


def ticket(S, name, rgb, band=None, out=(1.0, -10.0, 0.5)):
    """A card stuck to the booked zombie's chest, held for the rest of the departure (up to 6.5 s)."""
    kick = S["kickup"]
    # a camera-facing card: the kickup's oriented paper (identity orientation) lies flat and was never seen, in the world or
    # on a zombie's chest (28 Nov 2026, plans/sz-oneway-ticketprobe.json)
    c = emitter(kick, find_by_material(kick, PAPER, "BILLBOARD_SPRITE"))
    # the stock UI square: unlit paper hardly read at night and its atlas gave torn bits, a glow behind it read as an orb
    # (independent review of fx-5 / ticket-4)
    set_material(c, OW_CARD)
    one_shot(c, (1, 1), (6.5, 6.5))
    drop(c, "SIZE_LERP", "INIT_ATLAS", "INIT_ROTATION")
    graph_sized(c)
    velocity(c, (0, 0, 0), (0, 0, 0))
    colour(c, rgb, rgb)
    # a portrait card 5 x 7 units (half 2.5 x 3.5), a 15% pop as it sticks, gone at the end
    card = [(0.0, 0.0), (0.02, 1.15), (0.04, 1.0), (0.97, 1.0), (1.0, 0.0)]
    mod(c, "INIT_ATTRIBUTES")["m_useNonUniformInterpolationForSize"] = True
    graph(c, "SIZE_GRAPH", [(0.0, 1.0), (1.0, 1.0)], scale=5.5 * CARD_Q, curves=XY)     # the printed card 8 x 11 units (5 x 7 read as a speck at range, review of z13)
    # held until the bell kills it, and following the bone: a finite-life card stayed in the world where the zombie was
    # hit and outlived killfxontag (z14-z16); the stock eye glow, which follows its bone, is burst + infinite life
    c["flags"] = int(c.get("flags", 0)) | 0x2 | 0x8
    follow_bone(c, S)
    graph(c, "SIZE_GRAPH", [(0.0, 0.0), (1.0, 0.0)], scale=0.0, curves=Z)
    # out of the chest, in the bone's frame (playfxontag): j_spine4's -y axis faces out of the chest (right_dot 0.93-0.98, x
    # 0.19-0.28, measured 29 Nov 2026); the old (3.5, -3.5, 0.5) put the card centre ~4 units out of the bone, mostly
    # inside the torso (depth test): a speck. `out` is tested at -10 and -14.
    box = mod(c, "INIT_SPAWN_SHAPE_BOX")
    if box:
        box["m_dimensionsMin"] = [float(out[0]), float(out[1]), float(out[2]), 0.0]
        box["m_dimensionsMax"] = [float(out[0]), float(out[1]), float(out[2]), 0.0]
    out = [c]
    if band:      # first class: a red band across the card
        b = copy.deepcopy(c)
        graph(b, "SIZE_GRAPH", card, scale=2.5, curves=X)
        graph(b, "SIZE_GRAPH", card, scale=0.9, curves=Y)
        colour(b, band, band)
        out.append(b)
    return system(name, kick, out)


def door(S, name, rgb, brightness, material=OW_DOORB, leaf_k=1.4, halo_k=0.25, pool_k=0.8, light_i=3.5, life=1.6, hdr=1.0,
         parts=("leaves", "halo", "pool", "light")):    # BEAM drew nothing (fxprobe-5, pr_leaf); the god ray drew a soft vertical glow (pr_glow)
    """v4 (29 Nov 2026): a lit carriage doorway. Two leaves of light 76 high opening and shutting in `life` seconds, a soft
    halo behind them, a pool of light on the floor and a light on the floor and bodies. `parts` picks what is emitted."""
    atom = S["atom_w"]
    out = []
    shape = [(0.0, 0.05), (0.19, 1.0), (0.81, 1.0), (1.0, 0.05)]          # open / shut in normalised time
    inten = [(0.0, 0.2), (0.15, 1.0), (0.85, 1.0), (1.0, 0.0)]
    leaves = []
    for side in (-1, 1):
        leaf = emitter(atom, find_by_material(atom, GLOW))
        set_material(leaf, material)
        one_shot(leaf, (1, 1), (life, life))
        velocity(leaf, (0, 0, 0), (0, 0, 0))
        drop(leaf, "INIT_ROTATION", "INIT_MIRROR_TEXTURE", "INIT_ATLAS", "SIZE_LERP")
        graph_sized(leaf)
        mod(leaf, "INIT_ATTRIBUTES")["m_useNonUniformInterpolationForSize"] = True
        # the drawn size is the graph's (curve_peak): width 40 (half 20) opens, holds, shuts; height 76 (half 38) stays
        graph(leaf, "SIZE_GRAPH", shape, scale=20.0 * 512.0 / 200.0, curves=X)
        graph(leaf, "SIZE_GRAPH", [(0.0, 1.0), (1.0, 1.0)], scale=38.0 * 512.0 / 464.0, curves=Y)
        graph(leaf, "SIZE_GRAPH", [(0.0, 0.0), (1.0, 0.0)], scale=0.0, curves=Z)
        graph(leaf, "INTENSITY_GRAPH", inten, scale=brightness * hdr)
        # additive material: the brightness is the colour. No clamp at 1.0 (leaf_k 2.0 probes colour above 1); the image
        # carries its own light levels (dim body 0.22, rim 0.95)
        k = min(2.0, leaf_k * brightness)
        tint = tuple(x * k for x in rgb)
        # blended leaves at 0.85 hid the whole scene behind six doors at a bell (fx-17): 0.65 lets the street show through
        a_leaf = 0.65 if material == OW_DOORB else 0.85
        colour(leaf, tint, tint, alpha=(a_leaf, a_leaf))
        box = mod(leaf, "INIT_SPAWN_SHAPE_BOX")
        if box is None:
            raise SystemExit("door leaf template has no spawn box")
        box["m_dimensionsMin"] = [0.0, side * 21.0, 38.0, 0.0]
        box["m_dimensionsMax"] = [0.0, side * 21.0, 38.0, 0.0]
        leaves.append(leaf)
    if "leaves" in parts:
        out += leaves
    if "halo" in parts:
        h = copy.deepcopy(leaves[0])      # cloned the same way as a leaf, one sprite centred
        set_material(h, OW_HALO)
        graph(h, "SIZE_GRAPH", shape, scale=46.0, curves=X)
        graph(h, "SIZE_GRAPH", [(0.0, 1.0), (1.0, 1.0)], scale=58.0, curves=Y)
        graph(h, "SIZE_GRAPH", [(0.0, 0.0), (1.0, 0.0)], scale=0.0, curves=Z)
        tint = tuple(x * halo_k * brightness for x in rgb)
        colour(h, tint, tint, alpha=(0.85, 0.85))
        box = mod(h, "INIT_SPAWN_SHAPE_BOX")
        box["m_dimensionsMin"] = [0.0, 0.0, 38.0, 0.0]
        box["m_dimensionsMax"] = [0.0, 0.0, 38.0, 0.0]
        out.append(h)
    if "pool" in parts:
        # an oriented sprite with identity orientation lies flat on the ground (measured): a pool of light on the floor
        kick = S["kickup"]
        p = emitter(kick, find_by_material(kick, PAPER, "ORIENTED_SPRITE"))
        set_material(p, OW_POOL)
        drop(p, "INIT_ATLAS", "SIZE_LERP", "INIT_ROTATION", "INIT_ROTATION_3D", "ROTATION_GRAPH", "ROTATION_GRAPH_3D",
             "INIT_MIRROR_TEXTURE", "VELOCITY_GRAPH")
        one_shot(p, (1, 1), (life, life))
        velocity(p, (0, 0, 0), (0, 0, 0))
        graph_sized(p)
        mod(p, "INIT_ATTRIBUTES")["m_useNonUniformInterpolationForSize"] = True
        graph(p, "SIZE_GRAPH", [(0.0, 1.0), (1.0, 1.0)], scale=60.0, curves=XY)
        graph(p, "SIZE_GRAPH", [(0.0, 0.0), (1.0, 0.0)], scale=0.0, curves=Z)
        graph(p, "INTENSITY_GRAPH", inten, scale=brightness * hdr)     # False when the template has none
        tint = tuple(x * pool_k * brightness for x in rgb)
        colour(p, tint, tint, alpha=(0.85, 0.85))
        box = mod(p, "INIT_SPAWN_SHAPE_BOX")
        if box is None:
            raise SystemExit("pool template has no spawn box")
        box["m_dimensionsMin"] = [0.0, 0.0, 1.5, 0.0]
        box["m_dimensionsMax"] = [0.0, 0.0, 1.5, 0.0]
        out.append(p)
    if "light" in parts:
        li = emitter(atom, find_by_element(atom, "LIGHT_OMNI"))
        light(li, rgb, radius=180.0, intensity=light_i * brightness, life=(life, life))
        graph(li, "INTENSITY_GRAPH", [(0.0, 0.0), (0.15, 1.0), (0.85, 1.0), (1.0, 0.0)])
        box = mod(li, "INIT_SPAWN_SHAPE_BOX")
        if box:
            box["m_dimensionsMin"] = [0.0, 0.0, 24.0, 0.0]
            box["m_dimensionsMax"] = [0.0, 0.0, 24.0, 0.0]
        out.append(li)
    return system(name, atom, out)


def probes(S):
    """Door parts alone, for the in-game A/B (plans/sz-oneway-fxprobe.json): the stock glow with only its life
    changed, the light alone, one leaf alone."""
    atom = S["atom_w"]
    # ow_probe_glow: one leaf of the god-ray material (the A/B against the beam leaf, ow_probe_leaf)
    g = door(S, "x", WARM, 1.0, material=GODRAY)["system"]["emitterDefs"][0]
    g["particleLife"] = {"min": 1.5, "max": 1.5}
    li = emitter(atom, find_by_element(atom, "LIGHT_OMNI"))
    light(li, WARM, radius=190.0, intensity=14.0, life=(1.5, 1.5))
    leaf = door(S, "x", WARM, 1.0)["system"]["emitterDefs"][0]
    leaf["particleLife"] = {"min": 1.5, "max": 1.5}
    out = [system("ow_probe_glow", atom, [g]), system("ow_probe_light", atom, [li]), system("ow_probe_leaf", atom, [leaf])]
    # which axis of a chest bone faces out (plans/sz-oneway-ticketprobe.json): six cards in one effect, 7 units out along
    # +x red, -x cyan, +y green, -y magenta, +z blue, -z yellow, played on the bone with playfxontag
    base = ticket(S, "x", CARD)["system"]["emitterDefs"][0]
    cards = []
    for off, rgb in (((7, 0, 0), (1, 0.1, 0.1)), ((-7, 0, 0), (0.1, 1, 1)), ((0, 7, 0), (0.1, 1, 0.1)),
                     ((0, -7, 0), (1, 0.1, 1)), ((0, 0, 7), (0.2, 0.3, 1)), ((0, 0, -7), (1, 1, 0.1))):
        c = copy.deepcopy(base)
        graph(c, "SIZE_GRAPH", [(0.0, 1.0), (1.0, 1.0)], scale=2.5, curves=XY)
        colour(c, rgb, rgb)
        box = mod(c, "INIT_SPAWN_SHAPE_BOX")
        box["m_dimensionsMin"] = [float(off[0]), float(off[1]), float(off[2]), 0.0]
        box["m_dimensionsMax"] = [float(off[0]), float(off[1]), float(off[2]), 0.0]
        cards.append(c)
    out.append(system("ow_probe_axes", S["kickup"], cards))
    # v4 A/B (plans/sz-oneway-look.json): the ticket further out of the chest, and door variants
    tk = (0.80, 0.72, 0.56)
    out.append(ticket(S, "ow_probe_tk5", tk, out=(3.5, -3.5, 0.5)))
    out.append(ticket(S, "ow_probe_tk10", tk, out=(1.0, -10.0, 0.5)))
    out.append(ticket(S, "ow_probe_tk14", tk, out=(1.0, -14.0, 0.5)))
    # v5 leaves (filled), floor of dB (look-4, fifth review); six additive doors at a bell washed into one wall (fx-16):
    # blended leaves (OW_DOORB) against the additive control
    out.append(door(S, "ow_probe_da", WARM, 1.0))                                     # default: blended, leaf_k 1.4
    out.append(door(S, "ow_probe_db", WARM, 1.0, leaf_k=1.9))
    out.append(door(S, "ow_probe_dc", WARM, 1.0, material=OW_DOOR, leaf_k=1.0))      # additive control
    out.append(door(S, "ow_probe_dd", WHITE, 1.6))                                    # as ow_door_full
    out.append(door(S, "ow_probe_de", WARM, 1.0, parts=("leaves", "halo")))     # without floor pool and light
    return out


def taken(S):
    kick = S["kickup"]
    c = emitter(kick, find_by_material(kick, PAPER, "ORIENTED_SPRITE"))
    set_material(c, OW_CARD)         # the cards of the taken (lit paper read dark at night)
    drop(c, "INIT_ATLAS")
    one_shot(c, (3, 4), (0.8, 1.1))
    resize(c, 1.6 * CARD_Q)          # cards 3 units high (4.5 lay on the ground as big outlines, z12)
    velocity(c, (-30, -30, -40), (30, 30, -10), turbulence=20)     # falling (they rose and hung in the air, review of z13)
    colour(c, CARD, (0.9, 0.85, 0.74))
    box = mod(c, "INIT_SPAWN_SHAPE_BOX")
    if box:
        box["m_dimensionsMin"] = [-8.0, -8.0, 30.0, 0.0]
        box["m_dimensionsMax"] = [8.0, 8.0, 60.0, 0.0]
    return system("ow_taken", kick, [c])


def tracer():
    # gfx_tracer_new, the stock rifles' tracer material, tinted by the colour stops; slower and wider than a bullet's
    # streak, with a screw wobble so it reads as a card turning in flight
    c = list(CARD)
    return {"material": "gfx_tracer_new", "fadeOverTime": True, "fadeTime": 0.06, "speed": 2600.0,
            "beamLength": 22.0, "beamWidth": 2.4, "screwRadius": 0.9, "screwDist": 26.0,
            "colors": [c + [0.0], c + [0.95], c + [1.0], c + [0.8], c + [0.0]]}


def main():
    global vfx
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dump", required=True)
    ap.add_argument("--vfx-tool", required=True, help="folder of iw7_vfx.py (x64-zt-extensions t7-weapons)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--probe", action="store_true", help="also build the door-part probes (ow_probe_*)")
    a = ap.parse_args()
    sys.path.insert(0, a.vfx_tool)
    import iw7_vfx
    vfx = iw7_vfx
    S = {k: load(a.dump, v) for k, v in SRC.items()}
    systems = [
        issue(S, 1.0, world=False),
        issue(S, 1.0, world=True),
        ticket(S, "ow_ticket_2", (0.80, 0.72, 0.56)),     # dimmer buff: the unlit card read stark white at night (third review)
        ticket(S, "ow_ticket_1", (0.86, 0.50, 0.44)),     # first class: a rose card (a band drawn over the printed card hid it)
        ticket(S, "ow_ticket_r", (0.55, 0.78, 0.58)),
        door(S, "ow_door", WARM, 1.0),
        door(S, "ow_door_full", WHITE, 1.6),
        taken(S),
    ]
    if a.probe:
        systems += probes(S)
    v_ads = copy.deepcopy(systems[0])
    v_ads["system"]["name"] = PREFIX + "ow_issue_v_ads"
    systems.insert(1, v_ads)
    rows, report = [], []
    for m in systems:
        name = m["system"]["name"]
        data = vfx.encode(m)
        back = vfx.decode(data)        # the written stream must read back
        if back["system"]["numEmitters"] != len(m["system"]["emitterDefs"]):
            raise SystemExit("%s: read back %d emitters" % (name, back["system"]["numEmitters"]))
        p = os.path.join(a.out, "particlesystem", *name.split("/")) + ".iw7VFX"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(data)
        rows.append("vfx," + name)
        report.append({"name": name, "bytes": len(data), "summary": vfx.summary(back)})
    os.makedirs(os.path.join(a.out, "tracer"), exist_ok=True)
    with open(os.path.join(a.out, "tracer", "szoneway_ticket.json"), "w") as f:
        json.dump(tracer(), f, indent=4)
    rows.append("tracer,szoneway_ticket")
    fx = lambda n: {"type": 1, "fx": PREFIX + n}   # noqa: E731
    pkg = {"vfx": {"viewFlashEffect": fx("ow_issue_v"), "worldFlashEffect": fx("ow_issue_w"),
                   "viewFlashADSEffect": fx("ow_issue_v_ads")}}
    for k in ("viewFlashOverchargeEffect", "viewFlashOverchargeADSEffect", "worldFlashOverchargeEffect",
              "viewShellEjectEffect", "worldShellEjectEffect", "viewLastShotEjectEffect", "worldLastShotEjectEffect",
              "viewMagEjectEffect"):
        pkg["vfx"][k] = None
    os.makedirs(os.path.join(a.out, "vfxpkg"), exist_ok=True)
    with open(os.path.join(a.out, "vfxpkg", "iw7_szoneway_zm_vfxpackage.json"), "w") as f:
        json.dump(pkg, f, indent=4)
    rows.append("vfxpkg,iw7_szoneway_zm_vfxpackage")
    with open(os.path.join(a.out, "fx.json"), "w") as f:
        json.dump({"rows": rows, "vfxPackage": "iw7_szoneway_zm_vfxpackage", "tracerType": "szoneway_ticket",
                   "systems": report}, f, indent=1)
    for r in report:
        print("%-36s %6d B  %s" % (r["name"], r["bytes"], r["summary"].get("elements")))
    print("rows:", len(rows))


if __name__ == "__main__":
    main()
