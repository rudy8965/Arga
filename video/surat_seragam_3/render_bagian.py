"""Render frame "Surat di Saku Seragam" bagian 3. Setiap segmen dibangun sendiri lalu frame-nya dirender.

Pakai:
  python -m video.surat_seragam_3.render_bagian --mutu video --dari 1 --sampai 300 [--keluar folder]
  python -m video.surat_seragam_3.render_bagian --mutu cepat --frame 40,200,1300
  python -m video.surat_seragam_3.render_bagian --mutu cepat --tengah-shot   (satu frame di tengah tiap shot)
"""
import argparse
import sys
import time
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="video")
    ap.add_argument("--dari", type=int)
    ap.add_argument("--sampai", type=int)
    ap.add_argument("--frame")
    ap.add_argument("--tengah-shot", action="store_true")
    ap.add_argument("--segmen")
    ap.add_argument("--keluar")
    ap.add_argument("--sampel", type=int)
    ap.add_argument("--kecil", action="store_true", help="cek cepat: setengah ukuran, sampel sedikit")
    a = ap.parse_args()
    import bpy
    from video.surat_seragam_3 import adegan as A, waktu as W
    kerja = AKAR / "build" / "surat_seragam_3"
    keluar = Path(a.keluar) if a.keluar else kerja / f"frame_{a.mutu}"
    keluar.mkdir(parents=True, exist_ok=True)
    if a.tengah_shot:
        frames = sorted((W.SHOT[k][0] + W.SHOT[k][1]) // 2 for k in W.SHOT)
    elif a.frame:
        frames = sorted(int(x) for x in a.frame.split(","))
    else:
        frames = list(range(a.dari or 1, (a.sampai or W.FRAME_AKHIR) + 1))
    for nama, latar, f0, f1, shot in W.SEGMEN:
        if a.segmen and nama not in a.segmen.split(","):
            continue
        fr = [f for f in frames if f0 <= f <= f1]
        if not fr:
            continue
        t0 = time.time()
        sc = A.bangun(kerja, a.mutu, nama)
        if a.sampel:
            sc.cycles.samples = a.sampel
        if a.kecil:
            sc.render.resolution_percentage = 50
            sc.cycles.samples = 6
        print(f"segmen {nama} dibangun dalam {time.time() - t0:.1f} detik", flush=True)
        for f in fr:
            t0 = time.time()
            sc.frame_set(f)
            sc.render.filepath = str(keluar / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"frame {f} selesai dalam {time.time() - t0:.1f} detik", flush=True)


if __name__ == "__main__":
    main()
