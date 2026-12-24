"""Wajah ekspresif untuk keluarga Arga (file baru, 24 Des 2026), supaya ekspresi terbaca jelas seperti
video acuan 3D balok: mata lebih besar dengan kilau putih yang lebih lebar, alis lebih tebal, mulut lebih lebar
(nyengir bergigi dan kaget jadi jelas dari jauh).

Hanya ukuran yang berbeda; bentuk dan cara kerja sama dengan tokoh/wajah_hidup.py. tokoh/wajah_hidup.py,
tokoh/keluarga_cerah.py dan tokoh/wajah_cerah.py tidak diubah.

Contoh:
    kel = KC.buat(folder, kol, kol_tg)
    for t in kel.values():
        WE.pasang(t, folder)          # menggantikan WH.pasang(t, folder)
"""
from pathlib import Path

from . import keluarga_cerah as KC
from . import wajah_hidup as WH

SKALA = {"rx": 1.45, "ry": 1.4, "jarak": 1.06, "tebal_alis": 1.2, "lebar_mulut": 1.3}
GESER_Y = {"y": 0.01, "y_mulut": 0.01}


def gaya(nama):
    g = dict(KC.WAJAH[nama])
    for k, s in SKALA.items():
        g[k] = g[k] * s
    for k, d in GESER_Y.items():
        g[k] = g[k] + d
    return g


def pasang(t, folder):
    return WH.pasang(t, Path(folder) / "ekspresif", gaya(t.nama))
