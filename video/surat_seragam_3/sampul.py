"""Sampul "Surat di Saku Seragam" bagian 3: ilustrasi dari kamera sampul sendiri (bukan potongan adegan),
keluarga Arga dan Bu Ratih di bawah pohon jambu sore, Abah memiringkan peci, tokoh bergaris tepi putih tipis
bercahaya, label BAGIAN 3 (TAMAT) dan judul putih-kuning (Oswald Bold), sama seperti sampul Arga sebelumnya.

Pakai: python -m video.surat_seragam_3.sampul [--mutu akhir] [--sampel 64] [--keluar build/surat_seragam_3/sampul.png]
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="akhir")
    ap.add_argument("--sampel", type=int, default=64)
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()
    import bpy
    from video.surat_seragam_3 import adegan as A
    from video.remot_hilang.sampul import garis_cahaya, tulis
    kerja = AKAR / "build" / "surat_seragam_3"
    sc = A.bangun_sampul(kerja, a.mutu)
    sc.cycles.samples = a.sampel
    sc.frame_set(20)
    keluar = Path(a.keluar) if a.keluar else kerja / "sampul.png"
    keluar.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(keluar)
    bpy.ops.render.render(write_still=True)
    simpan = {}
    for ob in sc.objects:
        if ob.type not in {"MESH", "CURVE"}:
            continue
        simpan[ob.name] = ob.is_holdout
        ob.is_holdout = not any(ob.name.lower().startswith(n) for n in A.NAMA_TOKOH)
    sc.render.film_transparent = True
    sc.cycles.samples = 8
    topeng = keluar.with_name(keluar.stem + "_topeng.png")
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = str(topeng)
    bpy.ops.render.render(write_still=True)
    im = Image.open(keluar).convert("RGB")
    alpha = Image.open(topeng).split()[-1].point(lambda v: 255 if v > 110 else 0)
    im = garis_cahaya(im, alpha)
    im = tulis(im, A.JUDUL)
    im.save(keluar)
    topeng.unlink()
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
