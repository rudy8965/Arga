"""Buat voice over dari naskah video dengan edge-tts (suara neural bahasa Indonesia).

Dijalankan di GitHub Actions (lihat .github/workflows/voice-over.yml) karena butuh internet.
Satu file MP3 per baris naskah, per suara, ditambah durasi tiap baris di durasi.json.

Contoh:
  python scripts/vo.py kerupuk_terakhir --suara id-ID-GadisNeural id-ID-ArdiNeural
"""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

AKAR = Path(__file__).resolve().parents[1]


def baca_naskah(video):
    p = AKAR / "video" / video / "naskah.txt"
    return [b.strip() for b in p.read_text(encoding="utf-8").splitlines() if b.strip() and not b.startswith("#")]


def durasi(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


async def buat(video, suara, kecepatan, nada, keluar):
    baris = baca_naskah(video)
    info = {}
    for s in suara:
        folder = keluar / s
        folder.mkdir(parents=True, exist_ok=True)
        info[s] = []
        for i, teks in enumerate(baris, 1):
            p = folder / f"{i:02d}.mp3"
            await edge_tts.Communicate(teks, s, rate=kecepatan, pitch=nada).save(str(p))
            info[s].append({"baris": i, "teks": teks, "detik": round(durasi(p), 3)})
            print(s, i, info[s][-1]["detik"], teks)
    (keluar / "durasi.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--suara", nargs="+", default=["id-ID-GadisNeural", "id-ID-ArdiNeural"])
    ap.add_argument("--kecepatan", default="-5%")
    ap.add_argument("--nada", default="+0Hz")
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()
    keluar = Path(a.keluar) if a.keluar else AKAR / "build" / a.video / "vo"
    asyncio.run(buat(a.video, a.suara, a.kecepatan, a.nada, keluar))


if __name__ == "__main__":
    main()
