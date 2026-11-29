"""Our own IW7 particle materials for ONE WAY: eq/iwz_ow_card (alpha-blended ticket card) and eq/iwz_ow_door
(additive carriage-door light), each on a procedurally drawn image of our own, staged into a zone copy.

Recipe (the map studio's fx_variant.py, `iwzmap/fx/fx_variant.py`, and the BO3 fx packer t7_fx_material_pack.py):
  * a material is a ZoneTool JSON `materials/eq/<name>.json` cloned from a STOCK material that already uses the wanted
    techset (the donor): same techniqueSet->name, materialType / stateFlags / renderFlags / cameraRegion, constant table
    in the donor's order (it is the constant-buffer layout), texture table with the colour map (semantic 2) replaced;
  * the techset itself is never copied (stock, loaded by cp_zmb), but the material needs its own state and constant
    buffer files, named after the NEW material, copied from the donor's:
      techsets/state/<techset>/eq/<name>.{statebits,statebitsmap,stateinfo}
      techsets/constantbuffer/<techset>/eq/<name>.{cbi,cbt}
    (ZoneTool stops with "statebits ... are missing" without them);
  * the colour map is `images/<image>.dds`, BC7_UNORM with a full mip chain (texconv -f BC7_UNORM -m 0), the format
    t7_fx_material_pack.py gives every packed BO3 fx image; no csv row (the material pulls its image in);
  * `material,eq/<name>` rows in zone_source/mod.csv.
Templates (chosen from the dump's techset names, which encode blend, lit/unlit and zfeather):
  card  eq_effectunlit_blend_lin_ndw_nocast_evc   donor eq/vfx_pyro_flash_ark_green_p
        unlit, alpha blend, no depth write, NO zfeather (no featherParms constant), colour from the emitter (evc)
  door  eq_effectunlit_add_lin_ndw_nocast_evc     donor eq/vfx_ui_square
        unlit, additive, no zfeather, evc. The feather is not a constant here: the techset has none.

usage: make_fx_materials.py --dump <dump root>[;<root>...] --zone <zone dir> --out-images <png preview folder> [--texconv <exe>]
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

SIZE = 512            # square canvas: a sprite quad is square, the drawing keeps its own proportions inside it
SS = 4                # supersampling of the drawn card
DEFAULT_TEXCONV = os.path.join(os.path.expanduser("~"), "Documents", "IW7-Tools", "texconv-may2026", "texconv.exe")

CARD_TECH, CARD_DONOR = "eq_effectunlit_blend_lin_ndw_nocast_evc", "vfx_pyro_flash_ark_green_p"
DOOR_TECH, DOOR_DONOR = "eq_effectunlit_add_lin_ndw_nocast_evc", "vfx_ui_square"
MATERIALS = (("iwz_ow_card", CARD_TECH, CARD_DONOR), ("iwz_ow_door", DOOR_TECH, DOOR_DONOR), ("iwz_ow_doorb", CARD_TECH, CARD_DONOR),
             ("iwz_ow_pool", DOOR_TECH, DOOR_DONOR), ("iwz_ow_halo", DOOR_TECH, DOOR_DONOR))


# ---------------------------------------------------------------- images
def draw_card():
    """1986 transit ticket, portrait 5:7 (344 x 480 of the 512 canvas), light neutral paper, printed border and bars,
    magnetic stripe, one punched hole (alpha 0). No letters. RGBA, alpha 0 outside the card."""
    s = SIZE * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cw, ch = 344, 480
    x0, y0 = (SIZE - cw) // 2, (SIZE - ch) // 2
    x1, y1 = x0 + cw, y0 + ch
    paper = (238, 235, 227, 255)
    ink = (96, 94, 90, 255)
    dark = (58, 57, 55, 255)

    def r(v):
        return int(round(v * SS))

    d.rounded_rectangle([r(x0), r(y0), r(x1), r(y1)], radius=r(20), fill=paper)
    d.rounded_rectangle([r(x0), r(y0), r(x1), r(y1)], radius=r(20), outline=(176, 172, 163, 255), width=r(2))
    m = 16                                           # printed border, inset
    d.rounded_rectangle([r(x0 + m), r(y0 + m), r(x1 - m), r(y1 - m)], radius=r(10), outline=ink, width=r(3))
    d.rectangle([r(x0 + m + 3), r(y0 + m + 3), r(x1 - m - 3), r(y0 + m + 46)], fill=dark)            # header band
    d.rectangle([r(x0 + m + 14), r(y0 + m + 17), r(x0 + m + 120), r(y0 + m + 32)], fill=paper)        # reversed bar (no text)
    d.ellipse([r(x1 - m - 46), r(y0 + m + 11), r(x1 - m - 20), r(y0 + m + 37)], outline=paper, width=r(3))
    ly = y0 + m + 70                                  # printed lines (fare table rows)
    for i, (a, b, th) in enumerate(((0, 230, 9), (0, 170, 9), (0, 250, 5), (0, 200, 5), (0, 120, 5))):
        d.rectangle([r(x0 + m + 16 + a), r(ly), r(x0 + m + 16 + b), r(ly + th)], fill=ink)
        ly += th + (12 if i < 1 else 9)
    for k in range(4):                                # four small print blocks in a row, a stamp square
        bx = x0 + m + 16 + k * 62
        d.rectangle([r(bx), r(ly + 14), r(bx + 48), r(ly + 44)], outline=ink, width=r(2))
    d.rectangle([r(x1 - m - 66), r(ly + 62), r(x1 - m - 16), r(ly + 112)], outline=ink, width=r(3))
    d.line([r(x1 - m - 66), r(ly + 62), r(x1 - m - 16), r(ly + 112)], fill=ink, width=r(3))
    for k in range(9):                                # code stripes, bottom left
        w = (3, 6, 3, 9, 3, 3, 6, 3, 9)[k]
        bx = x0 + m + 16 + sum((3, 6, 3, 9, 3, 3, 6, 3, 9)[:k]) * 2 + k * 5
        d.rectangle([r(bx), r(ly + 62), r(bx + w), r(ly + 112)], fill=ink)
    my = y1 - m - 92                                  # magnetic stripe
    d.rectangle([r(x0 + 3), r(my), r(x1 - 3), r(my + 40)], fill=(54, 50, 47, 255))
    hx, hy, hr = x0 + 60, y0 + ch - 36, 13            # punched hole
    d.ellipse([r(hx - hr - 4), r(hy - hr - 4), r(hx + hr + 4), r(hy + hr + 4)], fill=(206, 202, 192, 255))
    hole = Image.new("L", (s, s), 255)
    ImageDraw.Draw(hole).ellipse([r(hx - hr), r(hy - hr), r(hx + hr), r(hy + hr)], fill=0)
    a = np.asarray(img.getchannel("A"), np.uint8) & np.asarray(hole, np.uint8)
    img.putalpha(Image.fromarray(a))
    img = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)       # PIL resizes RGBA premultiplied
    px = np.asarray(img, np.uint8).copy()
    noise = np.random.RandomState(1986).randint(-3, 4, px.shape[:2]).astype(np.int16)    # paper grain
    inside = px[..., 3] > 0
    for c in range(3):
        px[..., c] = np.where(inside, np.clip(px[..., c].astype(np.int16) + noise, 0, 255), paper[c]).astype(np.uint8)
    return Image.fromarray(px, "RGBA")


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def draw_door():
    """v5 (29 Nov 2026). v4 (dim body 0.22, bright rim, pane 0.6) read as "two thin glowing wireframe rectangles", hollow,
    3-5/10 (fifth independent review, look-4); v3 (body 0.8-0.9 at a low tint) read as flat ochre. v5: a FILLED leaf of
    light, body 0.55 at the top rising to 0.72 at the floor, the rim along the stiles and top rail 1.0, the window pane
    (upper third) 1.0, soft sides 4 px, the top fading over 6%, the bottom cut where the light meets the floor; the
    brightness comes from the emitter colour above 1 (make_fx.py leaf_k; colour 2.0 read best in look-4).
    Grey scale, RGB = alpha = intensity, the leaf 200 x 464 of the 512 canvas."""
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) + 0.5
    cx, cy, hw, hh = SIZE / 2.0, SIZE / 2.0, 100.0, 232.0
    top, bot = cy - hh, cy + hh
    dx = hw - np.abs(xx - cx)
    dy = yy - top
    sides = smoothstep(0.0, 4.0, dx)
    vert = smoothstep(0.0, 0.06 * 2 * hh, dy) * (yy < bot + 0.5)
    body = 0.55 + 0.17 * np.clip(dy / (2 * hh), 0.0, 1.0)
    rim_x = np.exp(-((dx - 8.0) / 6.0) ** 2)
    rim_t = np.exp(-((dy - 22.0) / 6.0) ** 2)
    rim = np.maximum(rim_x, rim_t * smoothstep(0.0, 14.0, dx))
    wy0, wy1 = top + 0.16 * 2 * hh, top + 0.42 * 2 * hh
    pane = smoothstep(0.0, 14.0, (hw - 30.0) - np.abs(xx - cx)) * smoothstep(wy0, wy0 + 14.0, yy) * (1.0 - smoothstep(wy1 - 14.0, wy1, yy))
    inten = np.maximum.reduce([body, 1.0 * rim, 1.0 * pane])
    inten = np.clip(inten * sides * vert, 0.0, 1.0)
    inside = ((np.abs(xx - cx) <= hw) & (yy >= top) & (yy <= bot)).astype(np.float32)
    v = np.clip(inten * inside * 255.0 + 0.5, 0, 255).astype(np.uint8)
    px = np.stack([v, v, v, v], axis=-1)
    return Image.fromarray(px, "RGBA")


def draw_door_blend():
    """The v5 leaf for the alpha-blended material eq/iwz_ow_doorb: RGB white, alpha = the v5 intensity. Six additive doors
    at a bell overlapped into one overexposed wall (fx-16, 29 Nov 2026); blended leaves cover each other instead of adding
    up, and their brightness is the emitter colour (above 1)."""
    a = np.asarray(draw_door(), np.uint8)[..., 3]
    v = np.full_like(a, 255)
    return Image.fromarray(np.stack([v, v, v, a], axis=-1), "RGBA")


def draw_pool():
    """Additive floor pool of light: a soft ellipse falloff exp(-(r/0.5)^2.2), exactly 0 on the outer 8 px.
    Grey scale, RGB = alpha = intensity."""
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) + 0.5
    r = np.sqrt(((xx - SIZE / 2.0) / (SIZE / 2.0 - 8.0)) ** 2 + ((yy - SIZE / 2.0) / (SIZE / 2.0 - 8.0)) ** 2)
    inten = np.exp(-(r / 0.5) ** 2.2) * smoothstep(1.0, 0.8, r)       # 0 from r = 1 (8 px in from the border)
    v = np.clip(inten * 255.0 + 0.5, 0, 255).astype(np.uint8)
    v[:8, :] = v[-8:, :] = 0
    v[:, :8] = v[:, -8:] = 0
    return Image.fromarray(np.stack([v, v, v, v], axis=-1), "RGBA")


def draw_halo():
    """Soft vertical oval glow: gaussian, sigma_x 0.22 and sigma_y 0.34 of the canvas, peak 1.0, 0 at the border."""
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) + 0.5
    g = np.exp(-0.5 * (((xx - SIZE / 2.0) / (0.22 * SIZE)) ** 2 + ((yy - SIZE / 2.0) / (0.34 * SIZE)) ** 2))
    wd = np.minimum(np.minimum(xx, SIZE - xx), np.minimum(yy, SIZE - yy))
    inten = np.clip(g * smoothstep(0.0, 0.12 * SIZE, wd), 0.0, 1.0)     # window: exactly 0 at the border
    v = np.clip(inten * 255.0 + 0.5, 0, 255).astype(np.uint8)
    v[0, :] = v[-1, :] = 0
    v[:, 0] = v[:, -1] = 0
    return Image.fromarray(np.stack([v, v, v, v], axis=-1), "RGBA")


def preview(img, additive):
    """Composite over a dark blue-grey background (blend) or add to it (additive), tinted pale green / buff."""
    bg = np.full((SIZE, SIZE, 3), (14, 17, 20), np.float32)
    a = np.asarray(img, np.float32)
    tint = np.array((1.0, 0.96, 0.78) if not additive else (0.82, 1.0, 0.86), np.float32)
    rgb = a[..., :3] * tint
    if additive:
        out = bg + rgb
    else:
        al = a[..., 3:4] / 255.0
        out = bg * (1 - al) + rgb * al
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def encode_dds(texconv, png, out_dir):
    subprocess.run([texconv, "-nologo", "-y", "-m", "0", "-f", "BC7_UNORM", "-o", out_dir, png], check=True,
                   stdout=subprocess.DEVNULL)


# ---------------------------------------------------------------- materials
def find(roots, rel):
    for r in roots:
        p = os.path.join(r, rel)
        if os.path.isfile(p):
            return p
    return None


def donor_files(roots, tech, donor):
    """(material json, {state/cb relative file: path}) of the donor stock material; every file must exist."""
    mj = find(roots, os.path.join("materials", "eq", donor + ".json"))
    if not mj:
        sys.exit("donor material eq/%s not in the dump roots" % donor)
    with open(mj, encoding="utf-8") as f:
        dj = json.load(f)
    if dj["techniqueSet->name"] != tech:
        sys.exit("donor eq/%s uses %s, not %s" % (donor, dj["techniqueSet->name"], tech))
    files = {}
    for kind, exts in (("state", (".statebits", ".statebitsmap", ".stateinfo")), ("constantbuffer", (".cbi", ".cbt"))):
        for e in exts:
            p = find(roots, os.path.join("techsets", kind, tech, "eq", donor + e))
            if not p:
                sys.exit("donor eq/%s lacks techsets/%s/%s/eq/%s%s" % (donor, kind, tech, donor, e))
            files[(kind, e)] = p
    return dj, files


def make_material(dj, tech, name, image):
    m = json.loads(json.dumps(dj))
    m["techniqueSet->name"] = tech
    m["textureAtlasRowCount"] = m["textureAtlasColumnCount"] = 1
    m["textureAtlasFrameBlend"] = m["textureAtlasAsArray"] = 0
    for c in m["constantTable"]:
        if c["name"] == "textureAtlas":
            c["literal"] = [1.0, 1.0, 1.0, 1.0]
        elif c["name"] == "colorTint":
            c["literal"] = [1.0, 1.0, 1.0, 1.0]
        else:
            sys.exit("template %s has a constant (%s) the script does not set" % (tech, c["name"]))
    colour = [t for t in m["textureTable"] if t["semantic"] == 2]
    if len(m["textureTable"]) != 1 or len(colour) != 1:
        sys.exit("template %s: expected exactly one colour map" % tech)
    colour[0]["image"] = image
    return m


def add_csv_rows(path, rows):
    """Append `material,<name>` rows after the last material row, once each, in the file's own line ending."""
    with open(path, "rb") as f:
        data = f.read()
    lines = data.split(b"\n")                                  # keeps any \r at the end of a line
    have = {l.rstrip(b"\r") for l in lines}
    added = []
    at = max(i for i, l in enumerate(lines) if l.startswith(b"material,"))
    eol_cr = lines[at].endswith(b"\r")
    for row in rows:
        b = row.encode()
        if b in have:
            continue
        at += 1
        lines.insert(at, b + (b"\r" if eol_cr else b""))
        added.append(row)
    if added:
        with open(path, "wb") as f:
            f.write(b"\n".join(lines))
    return added


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dump", required=True, help="stock dump root(s) holding materials/ and techsets/, ';' separated")
    ap.add_argument("--zone", required=True, help="zone folder (zonetool/mod, zone_source/mod.csv)")
    ap.add_argument("--out-images", required=True, help="folder for the PNG sources and previews")
    ap.add_argument("--texconv", default=os.environ.get("IWZ_TEXCONV") or DEFAULT_TEXCONV)
    a = ap.parse_args(argv)
    roots = [r for r in a.dump.split(";") if r]
    mod = os.path.join(a.zone, "zonetool", "mod")
    csv_path = os.path.join(a.zone, "zone_source", "mod.csv")
    for p in (mod, csv_path, a.texconv):
        if not os.path.exists(p):
            sys.exit("missing " + p)
    os.makedirs(a.out_images, exist_ok=True)
    os.makedirs(os.path.join(mod, "images"), exist_ok=True)

    images = {"iwz_ow_card": draw_card(), "iwz_ow_door": draw_door(), "iwz_ow_doorb": draw_door_blend(), "iwz_ow_pool": draw_pool(), "iwz_ow_halo": draw_halo()}
    report = {}
    for name, tech, donor in MATERIALS:
        image = name + "_c"
        img = images[name]
        img.save(os.path.join(a.out_images, image + ".png"))
        preview(img, additive=(name not in ("iwz_ow_card", "iwz_ow_doorb"))).save(os.path.join(a.out_images, name + "_preview.png"))
        with tempfile.TemporaryDirectory() as tmp:
            png = os.path.join(tmp, image + ".png")
            img.save(png)
            encode_dds(a.texconv, png, os.path.join(mod, "images"))
        dj, files = donor_files(roots, tech, donor)
        mdir = os.path.join(mod, "materials", "eq")
        os.makedirs(mdir, exist_ok=True)
        with open(os.path.join(mdir, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(make_material(dj, tech, name, image), f, indent=4)
        for (kind, ext), src in sorted(files.items()):
            dst = os.path.join(mod, "techsets", kind, tech, "eq", name + ext)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
        report[name] = {"techset": tech, "donor": "eq/" + donor, "image": image + ".dds", "size": [SIZE, SIZE]}
    added = add_csv_rows(csv_path, ["material,eq/" + n for n, _, _ in MATERIALS])
    report["csv_rows_added"] = added
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
