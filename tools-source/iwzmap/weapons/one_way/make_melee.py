"""Make ONE WAY's own melee-slot weapon (offline, stdlib only).

    python -B make_melee.py --dump <IW7-Runtime>/iwz-map-ref-a/dump --zone <zone dir> [--template iw7_knife_zm_rapper]

The engine's quick melee switches to the weapon in the MELEE slot (weapon field `slot` 3), the character's knife, so
`iw7_szoneway_zm` never plays its own melee clip. This writes `iw7_szoneway_melee_zm`: the stock knife (melee identity kept:
slot, inventoryType, meleeOnly, meleeOverrideValues, supportsAlternateMelee, ranges, damage, impact type, playerAnimType)
wearing ONE WAY's view model, world model, anim package, sound package, notetrack sound map and name.

Reads   <zone>/zonetool/mod/weapons/iw7_szoneway_zm.json   (our values)
Writes  <zone>/zonetool/mod/weapons/iw7_szoneway_melee_zm.json
        <zone>/zone_source/mod.csv      row `weapon,iw7_szoneway_melee_zm` after the `weapon,iw7_szoneway_zm` row
        <zone>/make_melee_report.json   changed fields, kept melee fields, references that are neither ours nor stock
"""
import argparse
import glob
import json
import os
import sys

OURS = "iw7_szoneway_zm"
MELEE = "iw7_szoneway_melee_zm"
DEFAULT_TEMPLATE = "iw7_knife_zm_rapper"
DEFAULT_TEMPLATE_ZONE = "patch_cp_zmb"
# weapDef fields copied from ONE WAY's weapDef
FROM_OURS = ("gunXModel", "defaultViewModel", "worldModel", "defaultWorldModel", "szXAnims", "sfxPackage")
EMPTIED = ("knifeModel", "worldKnifeModel")
# top level fields copied from ONE WAY (the notetrack map: an animation note plays the alias of the same name)
TOP_FROM_OURS = ("szDisplayName", "notetrackSoundMapKeys", "notetrackSoundMapValues")
KEPT = ("slot", "inventoryType", "meleeOnly", "meleeOverrideValues", "supportsAlternateMelee", "meleeDamage",
        "playerMeleeRangeStanding", "playerMeleeRangeCrouched", "playerMeleeRangeProne", "playerMeleeRangeChargeStanding",
        "playerMeleeRangeChargeCrouched", "playerMeleeChargeHeightTolerance", "player_meleeHeight", "player_meleeWidth",
        "meleeImpactRumble", "playerAnimType", "weapType", "weapClass", "fireType")
KEPT_TOP = ("meleeImpactType",)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def find_template(dump, name, zone):
    path = os.path.join(dump, zone, "weapons", name + ".json")
    if os.path.isfile(path):
        return path
    hits = sorted(glob.glob(os.path.join(dump, "*", "weapons", name + ".json")))
    if not hits:
        sys.exit("stock weapon %s not found under %s/*/weapons" % (name, dump))
    return hits[0]


def strings(node):
    if isinstance(node, str):
        if node:
            yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from strings(v)


def csv_names(path):
    out = set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("//"):
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 2:
                    out.add(parts[-1])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dump", required=True, help="stock dump root (one folder per zone)")
    ap.add_argument("--zone", required=True, help="zone folder (zonetool/mod, zone_source/mod.csv)")
    ap.add_argument("--template", default=DEFAULT_TEMPLATE, help="stock knife the melee weapon is cloned from")
    ap.add_argument("--template-zone", default=DEFAULT_TEMPLATE_ZONE)
    args = ap.parse_args(argv)

    wdir = os.path.join(args.zone, "zonetool", "mod", "weapons")
    ours = load(os.path.join(wdir, OURS + ".json"))
    tpath = find_template(args.dump, args.template, args.template_zone)
    w = load(tpath)
    d, od = w["weapDef"], ours["weapDef"]
    changes = []

    def put(holder, key, value, label):
        before = holder.get(key)
        holder[key] = value
        if before != value:
            changes.append({"field": label, "old": before, "new": value})

    if d.get("slot") != 3 or d.get("meleeOnly") is not True:
        sys.exit("template %s is not a melee-slot knife (slot %r, meleeOnly %r)" % (args.template, d.get("slot"), d.get("meleeOnly")))

    # every field that holds the knife's own internal name
    own = w["szInternalName"]
    put(w, "szInternalName", MELEE, "szInternalName")
    for key, val in list(d.items()):
        if val == own:
            put(d, key, MELEE, "weapDef." + key)
    for key, val in list(w.items()):
        if key != "weapDef" and val == own:
            put(w, key, MELEE, key)

    knife_pkg_name = d.get("szXAnims")
    for key in FROM_OURS:
        if key not in od:
            sys.exit("%s has no weapDef.%s" % (OURS, key))
        put(d, key, od[key], "weapDef." + key)

    # Its own animation package (29 Nov 2026): with ONE WAY's package the swing ended after about 0.1 s and the frames
    # showed no strike (melee-4). A melee-slot knife takes its timing and its ALT_MELEE clips from its package
    # (supportsAlternateMelee); ONE WAY's package has the alt slots empty and the alt timers 0. So: the knife's package
    # (its melee timers), every MELEE and ALT_MELEE slot our bell strike, every other slot ONE WAY's clip or empty (no
    # knife-rig clip on our model), the melee times our clip's length.
    adir = os.path.join(args.zone, "zonetool", "mod", "animpkg")
    kp_hits = sorted(glob.glob(os.path.join(args.dump, "*", "animpkg", knife_pkg_name + ".json")))
    if not kp_hits:
        sys.exit("knife package %s not found under %s/*/animpkg" % (knife_pkg_name, args.dump))
    kp = load(kp_hits[0])
    op = load(os.path.join(adir, od["szXAnims"] + ".json"))
    pkg_name = MELEE + "_package"
    for k, v in list(kp.items()):
        if v == knife_pkg_name:
            kp[k] = pkg_name
    clip = op["anims"].get("WEAP_ANIM_MELEE_HIT") or "vm_szoneway_melee"
    for slot, v in list(kp["anims"].items()):
        if "MELEE" in slot and v:
            kp["anims"][slot] = clip
        else:
            kp["anims"][slot] = op["anims"].get(slot, "") or ""
    for t in ("iMeleeTime", "altMeleeTime"):
        kp["timers"][t] = op["timers"].get("iMeleeTime", 700) or 700
    with open(os.path.join(adir, pkg_name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(kp, f, indent=1)
    put(d, "szXAnims", pkg_name, "weapDef.szXAnims")
    for key in EMPTIED:
        put(d, key, "", "weapDef." + key)
    for key in TOP_FROM_OURS:
        if key in ours:
            put(w, key, json.loads(json.dumps(ours[key])), key)

    kept = {k: d.get(k) for k in KEPT if k in d}
    kept.update({k: w.get(k) for k in KEPT_TOP if k in w})

    out = os.path.join(wdir, MELEE + ".json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(w, f, indent=1)

    # csv row after the weapon row, line endings kept
    csv_path = os.path.join(args.zone, "zone_source", "mod.csv")
    with open(csv_path, encoding="utf-8", newline="") as f:
        text = f.read()
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(eol)
    row = "weapon," + MELEE
    prow = "animpkg," + pkg_name
    if row in lines and prow in lines:
        csv_state = "present"
    else:
        if "weapon," + OURS not in lines:
            sys.exit("mod.csv has no row weapon," + OURS)
        if prow not in lines:
            lines.insert(lines.index("weapon," + OURS), prow)          # the package before the weapons that use it
        if row not in lines:
            lines.insert(lines.index("weapon," + OURS) + 1, row)
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            f.write(eol.join(lines))
        csv_state = "added"

    # references that are neither ours (embedded in the zone csv) nor in a stock list the csv ignores
    zs = os.path.join(args.zone, "zone_source")
    ours_set = csv_names(csv_path)
    stock = set()
    ignored = [ln.split(",", 1)[1].strip() for ln in lines if ln.startswith("ignore,")]
    for z in ignored:
        p = os.path.join(zs, z + ".csv")
        if os.path.isfile(p):
            stock |= csv_names(p)
    unresolved = sorted({s for s in strings(w) if s not in ours_set and s not in stock})

    report = {"weapon": MELEE, "template": args.template, "template_path": tpath, "changed_fields": changes,
              "kept_melee_fields": kept, "csv_row": row, "csv_state": csv_state,
              "references_not_ours_and_not_stock": unresolved,
              "note": "the unresolved list holds every non-empty string the stock lists do not name as an asset: "
                      "tag names and table keys are expected there; the preflight judges the real references"}
    with open(os.path.join(args.zone, "make_melee_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1)
    for c in changes:
        new = c["new"] if not isinstance(c["new"], list) else "[%d entries]" % len(c["new"])
        print("  %s: %r -> %r" % (c["field"], c["old"], new))
    print("make_melee: %s from %s, %d fields changed, csv %s" % (MELEE, args.template, len(changes), csv_state))
    return 0


if __name__ == "__main__":
    sys.exit(main())
