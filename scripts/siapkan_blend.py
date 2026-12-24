"""Bangun adegan sekali lalu simpan jadi .blend (file baru, 24 Des 2026), untuk render cepat di GitHub:
runner render tinggal membuka .blend ini, tidak membangun adegan lagi (menghemat sekitar 15 menit per runner).

- Gambar biasa dikemas ke dalam .blend.
- Layar HP berurutan (daftar _URUTAN di adegan.py yang diganti lewat handler Python) diubah jadi urutan gambar
  bawaan Blender, karena handler Python tidak ikut tersimpan. File urutannya tetap di folder build/<video>,
  jadi folder itu ikut diunggah bersama .blend.

Pakai: python scripts/siapkan_blend.py <video> --mutu akhir [--keluar build/<video>/adegan.blend]
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))


def _urutan_bawaan(mod):
    import bpy
    urutan = getattr(mod, "_URUTAN", [])
    for img, folder, f0, f1 in urutan:
        img.filepath = str(Path(folder) / f"{f0:04d}.png")
        img.source = "SEQUENCE"
        for m in bpy.data.materials:
            if not m.node_tree:
                continue
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image == img:
                    iu = n.image_user
                    iu.frame_start, iu.frame_offset, iu.frame_duration = 1, 0, f1 + 1
                    iu.use_auto_refresh = True
                    iu.use_cyclic = False
    fn = getattr(mod, "_ganti_layar", None)
    for daftar in (bpy.app.handlers.frame_change_pre, bpy.app.handlers.frame_change_post):
        if fn in daftar:
            daftar.remove(fn)
    sisa = [h for d in (bpy.app.handlers.frame_change_pre, bpy.app.handlers.frame_change_post) for h in d]
    if sisa:
        print("PERINGATAN: handler Python ini tidak ikut tersimpan:", sisa, flush=True)
    return len(urutan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--mutu", default="akhir", choices=["cepat", "video", "pratinjau", "akhir"])
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()
    import bpy
    t0 = time.time()
    mod = importlib.import_module(f"video.{a.video}.adegan")
    kerja = AKAR / "build" / a.video
    kerja.mkdir(parents=True, exist_ok=True)
    sc = mod.bangun(kerja, a.mutu)
    print(f"adegan dibangun dalam {time.time() - t0:.0f} detik", flush=True)
    n = _urutan_bawaan(mod)
    for img in bpy.data.images:
        if img.source == "FILE" and img.filepath and not img.packed_file:
            try:
                img.pack()
            except RuntimeError as e:
                print("tidak bisa dikemas:", img.name, e, flush=True)
    keluar = Path(a.keluar) if a.keluar else kerja / "adegan.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(keluar), compress=True)
    print(f"tersimpan {keluar} ({keluar.stat().st_size / 1e6:.0f} MB), {n} urutan layar, frame {sc.frame_start}-{sc.frame_end}", flush=True)


if __name__ == "__main__":
    main()
