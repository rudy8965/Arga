"""Buat voice over dari naskah video.

Mesin:
- supertonic (bawaan): Supertonic-3 dari Voice Studio, model ONNX, bahasa Indonesia, suara F1-F5 dan M1-M5.
- edge: suara neural edge-tts (id-ID-GadisNeural, id-ID-ArdiNeural).

Butuh internet untuk mengunduh model, jadi dijalankan di GitHub Actions
(lihat .github/workflows/voice-over.yml). Satu file per baris naskah per suara,
ditambah durasi tiap baris di durasi.json.

Contoh:
  python scripts/vo.py kerupuk_terakhir --suara F1 F2 F3 F4 F5
  python scripts/vo.py kerupuk_terakhir --mesin edge --suara id-ID-GadisNeural
"""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]


def baca_naskah(video):
    p = AKAR / "video" / video / "naskah.txt"
    return [b.strip() for b in p.read_text(encoding="utf-8").splitlines() if b.strip() and not b.startswith("#")]


def durasi(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def pakai_supertonic(baris, suara, keluar, kecepatan, langkah):
    from supertonic import TTS
    tts = TTS(model="supertonic-3")
    info = {}
    for s in suara:
        gaya = tts.get_voice_style(s)
        folder = keluar / f"supertonic_{s}"
        folder.mkdir(parents=True, exist_ok=True)
        info[f"supertonic_{s}"] = []
        for i, teks in enumerate(baris, 1):
            wav, _ = tts.synthesize(teks, voice_style=gaya, lang="id", total_steps=langkah, speed=kecepatan)
            p = folder / f"{i:02d}.wav"
            tts.save_audio(wav, str(p))
            info[f"supertonic_{s}"].append({"baris": i, "teks": teks, "detik": round(durasi(p), 3)})
            print(s, i, info[f"supertonic_{s}"][-1]["detik"], teks)
    return info


def pakai_edge(baris, suara, keluar, kecepatan):
    import edge_tts
    persen = f"{round((kecepatan - 1) * 100):+d}%"

    async def jalan():
        info = {}
        for s in suara:
            folder = keluar / f"edge_{s}"
            folder.mkdir(parents=True, exist_ok=True)
            info[f"edge_{s}"] = []
            for i, teks in enumerate(baris, 1):
                p = folder / f"{i:02d}.mp3"
                await edge_tts.Communicate(teks, s, rate=persen).save(str(p))
                info[f"edge_{s}"].append({"baris": i, "teks": teks, "detik": round(durasi(p), 3)})
                print(s, i, info[f"edge_{s}"][-1]["detik"], teks)
        return info

    return asyncio.run(jalan())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--mesin", choices=["supertonic", "edge"], default="supertonic")
    ap.add_argument("--suara", nargs="+", default=None)
    ap.add_argument("--kecepatan", type=float, default=1.0)
    ap.add_argument("--langkah", type=int, default=16, help="langkah sintesis Supertonic (lebih banyak = lebih halus)")
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()
    keluar = Path(a.keluar) if a.keluar else AKAR / "build" / a.video / "vo"
    baris = baca_naskah(a.video)
    if a.mesin == "supertonic":
        info = pakai_supertonic(baris, a.suara or ["F1", "F2", "F3", "F4", "F5", "M1", "M2", "M3", "M4", "M5"], keluar, a.kecepatan, a.langkah)
    else:
        info = pakai_edge(baris, a.suara or ["id-ID-GadisNeural", "id-ID-ArdiNeural"], keluar, a.kecepatan)
    lama = keluar / "durasi.json"
    gabung = json.loads(lama.read_text(encoding="utf-8")) if lama.exists() else {}
    gabung.update(info)
    lama.write_text(json.dumps(gabung, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
