"""Gambar barisan pemeran keluarga Arga (lembar tokoh) untuk dicek.

  python scripts/barisan.py --mutu pratinjau
"""
import argparse
import math
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="pratinjau")
    ap.add_argument("--keluar", default=str(AKAR / "build" / "barisan_keluarga.png"))
    a = ap.parse_args()
    import bpy
    from arga import render as R, bentuk as B, bahan as M, gerak as G
    from tokoh import keluarga

    sc = R.kosongkan()
    R.atur(sc, a.mutu)
    sc.render.resolution_x, sc.render.resolution_y = (1600, 900) if a.mutu != "cepat" else (960, 540)
    kol = bpy.data.collections.new("bergaris")
    kol_tg = bpy.data.collections.new("tanpa_garis")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.garis_tepi(sc, kol)
    R.dunia(sc, "#2a2238", 0.6)
    lantai = B.lantai("panggung", 12, 8, (0, 2, 0), bahan=M.polos("panggung", "#e7d2ae", 0.7), koleksi=kol_tg)
    latar = B.bidang("dinding", 12, 6, (0, 3.2, 3), bahan=M.polos("dinding", "#e9c38a", 0.9), koleksi=kol_tg)
    kel = keluarga.buat(str(AKAR / "build" / "keluarga"), kol, kol_tg)
    xs = {"bunda": -1.35, "abah": -0.45, "arga": 0.45, "nayla": 1.35}
    eks = {"bunda": ("senang", "senyum"), "abah": ("buka", "miring"), "arga": ("kaget", "o"), "nayla": ("buka", "senyum")}
    for n, t in kel.items():
        t.taruh(xs[n], 0, putar_z=math.radians(-xs[n] * 6), skala=1.12 if n in ("abah", "bunda") else 1.0)
        G.ekspresi(t, 1, *eks[n])
        G.terapkan(t)
    G.putar(kel["arga"].bahu["R"], 1, (-30, 0, 30))
    G.putar(kel["nayla"].kepala, 1, (0, -8, 0))
    G.putar(kel["abah"].bahu["L"], 1, (-40, 0, -10))
    R.lampu_bidang("utama", (-2, -3, 3.5), (0, 0, 0.8), "#fff1dc", 700, 3)
    R.lampu_bidang("isi", (3, -2.5, 1.5), (0, 0, 0.8), "#ffd7b0", 250, 3)
    R.lampu_bidang("belakang", (0, 2.0, 3.0), (0, 0, 1.0), "#ffe6c0", 250, 2)
    k = R.Kamera("kam", (0, -5.4, 1.15), (0, 0, 0.82), lensa=50, fstop=8)
    sc.camera = k.ob
    sc.frame_set(1)
    sc.render.filepath = a.keluar
    bpy.ops.render.render(write_still=True)
    beri_nama(a.keluar)




def beri_nama(path):
    """Tulis nama tokoh di bawah masing-masing (font Oswald)."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(AKAR / "font" / "Oswald-Bold.woff"), int(h * 0.055))
    for nama, x in (("BUNDA", 0.145), ("ABAH", 0.385), ("ARGA", 0.615), ("KAK NAYLA", 0.855)):
        tw = d.textlength(nama, font=f)
        d.text((w * x - tw / 2, h * 0.9), nama, font=f, fill=(255, 255, 255), stroke_width=int(h * 0.006), stroke_fill=(40, 24, 16))
    im.save(path)


if __name__ == "__main__":
    main()
