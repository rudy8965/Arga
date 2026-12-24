"""Render frame dari .blend hasil scripts/siapkan_blend.py (file baru, 24 Des 2026).

Pakai: python scripts/render_blend.py build/<video>/adegan.blend --dari 1 --sampai 75 --keluar /tmp/frame
"""
import argparse
import time
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("--dari", type=int, required=True)
    ap.add_argument("--sampai", type=int, required=True)
    ap.add_argument("--keluar", required=True)
    a = ap.parse_args()
    import bpy
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    sc = bpy.context.scene
    keluar = Path(a.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    mulai = time.time()
    for f in range(a.dari, min(a.sampai, sc.frame_end) + 1):
        t0 = time.time()
        sc.frame_set(f)
        sc.render.filepath = str(keluar / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} selesai dalam {time.time() - t0:.1f} detik", flush=True)
    print(f"semua frame selesai dalam {time.time() - mulai:.0f} detik", flush=True)


if __name__ == "__main__":
    main()
