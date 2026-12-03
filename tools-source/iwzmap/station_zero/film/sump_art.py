r"""sump_art: the Sump's pictures of its own (S1, 3 Dec 2026): a tileable murky-water colour, gloss and normal picture for a world material (B.material).

The stock water materials draw as a blend over a dark base and read black in a lit room (the blend carries no colour of its own: it only mirrors the probe), so the pool surface is a
material of the document's own on the stock concrete technique: an olive-brown dirty water with scum streaks and oil sheen in the colour, a high gloss that drops under the scum
(the reflection of the work lights breaks up there) and a soft ripple in the normal. Pictures are tileable (the noise is made in the Fourier domain), 512 px, written once.
"""
import os

import numpy as np
from PIL import Image

DATA = os.environ.get('SZ_TERMINUS_DERIVED') or r'C:\studio-data\sz\film\sump1\art'
SIZE = 512


def _noise(seed, size, power, cutoff=None):
    """tileable noise 0..1 with a 1/f^power spectrum"""
    r = np.random.RandomState(seed)
    f = np.fft.fft2(r.randn(size, size))
    fy = np.fft.fftfreq(size)[:, None]
    fx = np.fft.fftfreq(size)[None, :]
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1.0
    spec = 1.0 / (k ** power)
    spec[0, 0] = 0.0
    if cutoff:
        spec *= np.exp(-(k / cutoff) ** 2)
    n = np.real(np.fft.ifft2(f * spec))
    n -= n.min()
    return n / max(n.max(), 1e-9)


def water(name='sump_water', gain=1.0, seed=11):
    """-> (colour path, gloss path, normal path)"""
    os.makedirs(DATA, exist_ok=True)
    pc, pg, pn = [os.path.join(DATA, '%s_%s.png' % (name, k)) for k in ('c', 'g', 'n')]
    if all(os.path.isfile(p) for p in (pc, pg, pn)):
        return pc, pg, pn
    big = _noise(seed, SIZE, 1.6)
    mid = _noise(seed + 1, SIZE, 1.1, cutoff=0.18)
    fine = _noise(seed + 2, SIZE, 0.8, cutoff=0.35)
    # scum: thin streaks where a ridged band of the big noise is narrow
    ridge = 1.0 - np.abs(big - 0.5) * 2.0
    scum = np.clip((ridge - 0.78) / 0.22, 0.0, 1.0) * (0.5 + 0.5 * mid)
    deep = np.array([20.0, 25.0, 21.0])
    olive = np.array([50.0, 56.0, 38.0])
    film = np.array([78.0, 80.0, 62.0])
    t = np.clip(0.25 + 0.75 * mid, 0.0, 1.0)[..., None]
    col = deep * (1.0 - t) + olive * t
    col = col * (0.85 + 0.3 * fine[..., None])
    col = col * (1.0 - scum[..., None] * 0.7) + film * scum[..., None] * 0.7
    # a faint oil sheen: a slow hue drift toward blue-violet in the lows
    sheen = np.clip(_noise(seed + 3, SIZE, 1.3, cutoff=0.12) - 0.6, 0.0, 1.0)[..., None] * np.array([10.0, 4.0, 22.0])
    col = np.clip((col + sheen) * gain, 0, 255).astype(np.uint8)
    Image.fromarray(col, 'RGB').save(pc)
    gl = np.clip(0.98 - 0.3 * scum - 0.08 * fine, 0.05, 1.0)
    Image.fromarray((gl * 255).astype(np.uint8), 'L').save(pg)
    h = _noise(seed + 4, SIZE, 1.4, cutoff=0.25)
    gx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
    gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    nx, ny = -gx * 14.0, gy * 14.0
    nz = np.ones_like(nx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrm = np.stack([nx / ln, ny / ln, nz / ln], -1)
    Image.fromarray(((nrm * 0.5 + 0.5) * 255).astype(np.uint8), 'RGB').save(pn)
    return pc, pg, pn


if __name__ == '__main__':
    for nm, g in (('sump_water', 1.0), ('sump_water_hi', 1.9)):
        print(water(nm, g))
