r"""make_price_card: the small printed card hung on the felt of a wall buy (R8, 29 Nov 2026): a cream shelf-edge card, a red head band, two ruled lines, a barcode.
No words (the price is the game's). 144 x 90 px for a 9 x 5.6 unit quad.   python make_price_card.py [out folder]"""
import os
import random
import sys

from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else r'C:\studio-data\sz\film\art\arcade'
W, H = 144, 90
im = Image.new('RGB', (W, H), (226, 216, 190))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, W - 1, H - 1], outline=(170, 158, 130), width=2)
d.rectangle([2, 2, W - 3, 20], fill=(150, 36, 30))
d.rectangle([10, 7, 58, 15], fill=(226, 216, 190))
d.line([10, 34, W - 12, 34], fill=(70, 62, 52), width=2)
d.line([10, 46, W - 40, 46], fill=(120, 108, 92), width=2)
rnd = random.Random(7)
x = 14
while x < W - 16:
    w = rnd.choice((1, 1, 2, 3))
    d.rectangle([x, 58, x + w - 1, 80], fill=(40, 36, 30))
    x += w + rnd.choice((1, 2, 2, 3))
for _ in range(260):                      # paper grain and a coffee-ring stain
    px, py = rnd.randrange(W), rnd.randrange(H)
    c = im.getpixel((px, py))
    k = rnd.randrange(-9, 4)
    im.putpixel((px, py), tuple(max(0, min(255, v + k)) for v in c))
d.arc([96, 36, 134, 74], 20, 300, fill=(190, 170, 130), width=2)
p = os.path.join(OUT, 'wallbuy_price_card.png')
im.save(p)
print(p)
