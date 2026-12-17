"""Render frame video dengan Blender (bpy).

Contoh:
  python scripts/render.py kerupuk_terakhir --mutu pratinjau
  python scripts/render.py kerupuk_terakhir --mutu cepat --frame 1,73,145,217
  python scripts/render.py kerupuk_terakhir --mutu akhir --dari 1 --sampai 150
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--mutu", default="pratinjau", choices=["cepat", "video", "pratinjau", "akhir"])
    ap.add_argument("--frame", help="daftar frame dipisah koma (untuk cek cepat)")
    ap.add_argument("--dari", type=int)
    ap.add_argument("--sampai", type=int)
    ap.add_argument("--langkah", type=int, default=1)
    ap.add_argument("--keluar", default=None)
    ap.add_argument("--simpan-blend", action="store_true")
    a = ap.parse_args()

    import bpy
    mod = importlib.import_module(f"video.{a.video}.adegan")
    kerja = AKAR / "build" / a.video
    keluar = Path(a.keluar) if a.keluar else kerja / f"frame_{a.mutu}"
    keluar.mkdir(parents=True, exist_ok=True)
    sc = mod.bangun(kerja, a.mutu)
    if a.simpan_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(kerja / f"{a.video}.blend"))
    if a.frame:
        frames = [int(x) for x in a.frame.split(",")]
    else:
        frames = list(range(a.dari or sc.frame_start, (a.sampai or sc.frame_end) + 1, a.langkah))
    for f in frames:
        t0 = time.time()
        sc.frame_set(f)
        sc.render.filepath = str(keluar / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} selesai dalam {time.time() - t0:.1f} detik", flush=True)


if __name__ == "__main__":
    main()
