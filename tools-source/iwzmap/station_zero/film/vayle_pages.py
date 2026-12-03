r"""vayle_pages: Ambrose Vayle's six notebook pages in the map (docs/station-zero/wiki/vayle-notebook.md), the leaf pictures and their places.

    python -B vayle_pages.py [out folder]        write the six pictures (default C:\studio-data\sz\film\art\vayle) and print their places

Words: every date and every line of a page is read from wiki/vayle-notebook.md at run time, never typed here. The one thing a page carries that is not
in the wiki is a drawn mark in its margin: a ring with a Roman numeral (I..VI), the knob's place in the organ's stop order (zones/vault.md: the knobs are
labelled 1 to 6 for the pages; 15-THIRTEEN-MINUTES.md 23:58: the pages give the stops). Page n's mark is MARKS[n]: the inverse of modules/egg.gsc q.stopseq
[4, 2, 6, 1, 5, 3] (its own inverse). Page 1 is framed with the two words of the wiki, "station history".
Art: drawn with PIL, deterministic (every noise seeded: Studio names a picture's material by the file's hash), aged paper, ruled lines, the text in a
handwriting face (Lucida Handwriting, Windows). Places: each zone file calls place(m, n, layer) in its build; the decal is the leaf, the marker
vayle_page / vayle_page_<n> is the read point 12 in front of it (modules/egg.gsc q2_spawn_pages), its yaw the leaf's normal (where a reader stands).
"""
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WIKI = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'docs', 'station-zero', 'wiki', 'vayle-notebook.md'))
ART = r'C:\studio-data\sz\film\art\vayle'
FONTS = r'C:\Windows\Fonts'
STOPSEQ = [4, 2, 6, 1, 5, 3]                     # modules/egg.gsc q.stopseq, sz_egg_plans.STOPSEQ
MARKS = {p: STOPSEQ.index(p) + 1 for p in range(1, 7)}
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI']
W, H = 512, 704                                  # a leaf, 11 x 15 units in the map (about 46 px a unit)

# n: zone, film file, leaf centre on its surface, surface normal (into the room), size (w, h), rotation, framed
PLACES = {
    # the leaf sits 0.5 to 2.5 in front of the real render face (the decal stands 0.4 more in front), at eye height (the read point is 12 out from it, at its height)
    1: dict(zone='fare_hall', file='fare_hall.py', at=(-724.0, 4581.0, 62.0), normal=(0.0, -1.0, 0.0), size=(22.0, 28.0), rot=0.0, framed=True),      # north wall (face YN - 0.5, the dado up to 2.4 out), between Lost Property and the west booth
    2: dict(zone='shelter7', file='boneyard_shelter.py', at=(-3799.5, 4392.0, -32.0), normal=(1.0, 0.0, 0.0), size=(11.0, 15.0), rot=2.0, framed=False),  # west wall (the posters' plane), under and beside the 1961 poster that quotes it
    3: dict(zone='breach', file='west_breach.py', at=(-2010.0, 3001.2, -312.0), normal=(0.0, 1.0, 0.0), size=(11.0, 15.0), rot=-3.0, framed=False),      # south strata face (Y0 + 0.5) at the stair foot (floor -373), on the 1893 glazed brick (under z -250)
    4: dict(zone='parlour', file='west_parlour.py', at=(-2770.0, 3042.0, -344.8), normal=(0.0, 0.0, 1.0), size=(11.0, 15.0), rot=8.0, framed=False),      # the dispatch desk's leather top (F + 39.2), between lamp a and the books
    5: dict(zone='parlour', file='west_parlour.py', at=(-2812.0, 3399.0, -314.0), normal=(0.0, -1.0, 0.0), size=(11.0, 15.0), rot=-4.0, framed=False),   # north face (Y1 - 0.5) beside Vayle's long-case clock (x -2863..-2837)
    6: dict(zone='vault', file='west_vault.py', at=(-4130.0, 3432.0, -344.0), normal=(1.0, 0.0, 0.0), size=(11.0, 15.0), rot=0.0, framed=False),          # the organ console's east side panel (F + 40)
}
READ_OUT = 12.0


def pages(path=WIKI):
    """{n: (date, text)} from the wiki page: '**Page n · date** (...)' then the quoted paragraph"""
    src = open(path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'\*\*Page (\d) \u00b7 ([^*]+)\*\*[^\n]*\n"([^\n]+)"', src):
        out[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
    if sorted(out) != [1, 2, 3, 4, 5, 6]:
        raise SystemExit('vayle_pages: %s does not hold pages 1 to 6 (found %s)' % (path, sorted(out)))
    return out


def yaw_of(normal):
    return round(math.degrees(math.atan2(normal[1], normal[0])) % 360.0, 1)


def read_point(n):
    p = PLACES[n]
    nz = p['normal']
    lift = 6.0 if nz[2] > 0.5 else 0.0                       # a leaf on a desk: the read point stands over it
    return tuple(round(p['at'][i] + nz[i] * (READ_OUT if nz[2] < 0.5 else 0.0) + (lift if i == 2 else 0.0), 2) for i in range(3))


def marker_yaw(n):
    """the yaw the reader stands along (the module's lab go puts the player 56 along it): the normal, or for a desk leaf the side a chair is on (south, 270)"""
    nz = PLACES[n]['normal']
    return 270.0 if nz[2] > 0.5 else yaw_of(nz)


def _font(name, px):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTS, name), px)


def _wrap(d, text, font, width):
    words, lines, line = text.split(), [], ''
    for w in words:
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) <= width:
            line = t
        else:
            lines.append(line)
            line = w
    return lines + [line]


def leaf(n, date, text):
    """the picture of page n: an RGBA image W x H"""
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(1897 * 31 + n)
    paper = Image.new('RGB', (W, H), (226, 212, 176))
    px = paper.load()
    for y in range(H):                                         # a warm gradient, darker toward the edges
        for x in range(W):
            e = min(x, W - 1 - x, y, H - 1 - y) / 60.0
            k = 0.86 + 0.14 * min(1.0, e)
            r, g, b = px[x, y]
            px[x, y] = (int(r * k), int(g * k), int(b * k * 0.98))
    stain = Image.new('L', (W, H), 0)
    sd = ImageDraw.Draw(stain)
    for _ in range(14):                                        # foxing
        cx, cy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(4, 26)
        sd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=int(rnd.uniform(20, 70)))
    stain = stain.filter(ImageFilter.GaussianBlur(6))
    paper = Image.composite(Image.new('RGB', (W, H), (168, 130, 80)), paper, stain)
    d = ImageDraw.Draw(paper)
    for y in range(110, H - 30, 32):                           # faint ruled lines and the margin rule
        d.line([(30, y), (W - 24, y)], fill=(176, 186, 196), width=1)
    d.line([(84, 20), (84, H - 20)], fill=(196, 140, 130), width=2)
    ink = (38, 30, 46)
    hand = _font('LHANDW.TTF', 19)
    d.text((100, 48), date, font=_font('LHANDW.TTF', 22), fill=ink)
    y = 104
    for ln in _wrap(d, text, hand, W - 100 - 34):
        d.text((100, y), ln, font=hand, fill=ink)
        y += 32
    # the margin mark: a ring and the numeral, in red-brown ink, slightly off round
    mk = ROMAN[MARKS[n] - 1]
    cx, cy, r = 46, 64, 26
    pts = [(cx + (r + rnd.uniform(-1.5, 1.5)) * math.cos(a / 24.0 * math.tau), cy + (r + rnd.uniform(-1.5, 1.5)) * math.sin(a / 24.0 * math.tau)) for a in range(25)]
    d.line(pts, fill=(122, 38, 26), width=3)
    f = _font('georgiab.ttf', 22 if len(mk) < 3 else 17)
    d.text((cx - d.textlength(mk, font=f) / 2.0, cy - 13), mk, font=f, fill=(122, 38, 26))
    img = paper.convert('RGBA')
    a = Image.new('L', (W, H), 255)                            # a soft torn edge on the binding side
    ad = ImageDraw.Draw(a)
    for y in range(0, H, 4):
        ad.rectangle([0, y, int(rnd.uniform(0, 5)), y + 4], fill=0)
    img.putalpha(a)
    return img


def framed(img):
    """page 1: the leaf under a cream mat in a walnut frame with a brass plate, STATION HISTORY"""
    from PIL import Image, ImageDraw
    fw, fh = 616, 784
    out = Image.new('RGBA', (fw, fh), (64, 38, 22, 255))
    d = ImageDraw.Draw(out)
    d.rectangle([14, 14, fw - 15, fh - 15], outline=(92, 58, 34), width=6)
    d.rectangle([30, 30, fw - 31, fh - 31], fill=(232, 224, 204))
    lf = img.resize((440, 605))
    out.alpha_composite(lf, ((fw - 440) // 2, 48))
    d.rectangle([fw // 2 - 120, fh - 92, fw // 2 + 120, fh - 54], fill=(176, 142, 70), outline=(120, 92, 40), width=2)
    f = _font('georgiab.ttf', 20)
    t = 'STATION HISTORY'
    d.text((fw / 2.0 - d.textlength(t, font=f) / 2.0, fh - 85), t, font=f, fill=(48, 32, 12))
    return out


def page_png(n, out=ART):
    date, text = pages()[n]
    img = leaf(n, date, text)
    if PLACES[n]['framed']:
        img = framed(img)
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, 'vayle_page_%d.png' % n)
    img.save(dst)
    return dst


def place(m, n, layer, B, zone=None):
    """the leaf (a picture decal) and its read point (marker vayle_page / vayle_page_<n>)"""
    p = PLACES[n]
    B.decal(m, image=page_png(n), at=p['at'], normal=p['normal'], size=p['size'], rot=p['rot'], feather=0.0, layer=layer, id='vayle_page_%d' % n)
    B.marker(m, 'vayle_page', read_point(n), name='vayle_page_%d' % n, yaw=marker_yaw(n), layer=layer, id='marker_vayle_page_%d' % n)
    return {'page': n, 'zone': p['zone'], 'leaf': list(p['at']), 'read': list(read_point(n)), 'yaw': marker_yaw(n), 'mark': ROMAN[MARKS[n] - 1]}


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else ART
    for k in range(1, 7):
        print(page_png(k, o), PLACES[k]['zone'], read_point(k), marker_yaw(k), ROMAN[MARKS[k] - 1])
