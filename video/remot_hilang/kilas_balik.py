"""Warnai frame kilas balik (KILAS_BALIK di adegan.py) jadi sepia dengan pinggir gelap, sebelum dirakit.

Pakai: python -m video.remot_hilang.kilas_balik build/remot_hilang/frame_<mutu>
Frame di luar rentang tidak disentuh. Empat frame di awal dan akhir berganti pelan.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import adegan


def sepia(im, kuat):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    abu = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    s = np.stack([abu * 1.07 + 0.05, abu * 0.86 + 0.03, abu * 0.62], axis=-1)
    h, w = abu.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    pinggir = np.clip(1.0 - 0.45 * (r - 0.55).clip(0) ** 1.3, 0.45, 1)[..., None]
    s = s * pinggir
    hasil = a * (1 - kuat) + s * kuat
    return Image.fromarray((np.clip(hasil, 0, 1) * 255).astype(np.uint8))


def main(folder):
    f0, f1 = adegan.KILAS_BALIK
    folder = Path(folder)
    n = 0
    for f in range(f0, f1 + 1):
        p = folder / f"{f:04d}.png"
        if not p.exists():
            continue
        kuat = min(1.0, (f - f0 + 1) / 4, (f1 - f + 1) / 4)
        sepia(Image.open(p), kuat).save(p)
        n += 1
    print(f"{n} frame kilas balik diwarnai sepia ({f0}-{f1})")


if __name__ == "__main__":
    main(sys.argv[1])
