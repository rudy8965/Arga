"""Olah frame hasil render satu bagian: warna kilas balik/kenangan/khayalan, subtitle, penutup "Tamat".
Pakai: python -m video.surat_seragam_3.olah_bagian <folder frame> <folder keluar>
"""
import sys
from pathlib import Path

from .rakit import olah


def main(sumber, keluar):
    keluar = Path(keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    for p in sorted(Path(sumber).glob("*.png")):
        f = int(p.stem)
        olah(p, f).save(keluar / f"{f:04d}.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
