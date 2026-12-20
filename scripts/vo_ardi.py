"""Voice over satu file dari naskah, suara edge-tts (bawaan id-ID-ArdiNeural).

Tiap baris naskah disintesis sendiri, lalu disambung dengan jeda pendek,
sehingga waktu mulai tiap kalimat diketahui pasti (disimpan di waktu.json).
Dijalankan di GitHub Actions (lihat .github/workflows/vo-surat-seragam-2.yml).

Contoh:
  python scripts/vo_ardi.py video/surat_seragam_2/naskah_vo.txt video/surat_seragam_2/vo vo-surat-seragam-2-ardi
"""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path


def durasi(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


# Buang hening bawaan edge-tts di awal/akhir tiap kalimat, dan pendekkan jeda di dalam kalimat
# yang lebih dari 0,45 detik menjadi 0,4 detik, supaya tempo narasi tetap rapat.
RAPIKAN = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
           "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
           "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-45dB:stop_silence=0.4")


def ke_wav(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", RAPIKAN,
                    "-ar", "44100", "-ac", "1", str(dst)], check=True)


def hening(dst, detik):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", f"{detik:.3f}", str(dst)], check=True)


async def sintesis(baris, suara, rate, pitch, folder):
    import edge_tts
    for i, teks in enumerate(baris, 1):
        await edge_tts.Communicate(teks, suara, rate=rate, pitch=pitch).save(str(folder / f"{i:02d}.mp3"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("naskah")
    ap.add_argument("keluar")
    ap.add_argument("nama")
    ap.add_argument("--suara", default="id-ID-ArdiNeural")
    ap.add_argument("--rate", default="+10%")
    ap.add_argument("--pitch", default="+0Hz")
    ap.add_argument("--awal", type=float, default=0.4, help="hening di awal (detik)")
    ap.add_argument("--jeda", type=float, default=0.5, help="jeda antar kalimat (detik)")
    a = ap.parse_args()

    baris = [b.strip() for b in Path(a.naskah).read_text(encoding="utf-8").splitlines() if b.strip()]
    keluar = Path(a.keluar)
    potong = keluar / "per_kalimat"
    potong.mkdir(parents=True, exist_ok=True)
    asyncio.run(sintesis(baris, a.suara, a.rate, a.pitch, potong))

    tmp = keluar / "_tmp"
    tmp.mkdir(exist_ok=True)
    hening(tmp / "awal.wav", a.awal)
    hening(tmp / "jeda.wav", a.jeda)
    daftar, waktu, t = [tmp / "awal.wav"], [], a.awal
    for i, teks in enumerate(baris, 1):
        w = tmp / f"{i:02d}.wav"
        ke_wav(potong / f"{i:02d}.mp3", w)
        d = durasi(w)
        waktu.append({"kalimat": i, "teks": teks, "mulai": round(t, 3), "selesai": round(t + d, 3)})
        t += d
        daftar.append(w)
        if i < len(baris):
            daftar.append(tmp / "jeda.wav")
            t += a.jeda
    daftar.append(tmp / "jeda.wav")
    (tmp / "daftar.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in daftar))
    hasil = keluar / f"{a.nama}.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "daftar.txt"),
                    "-c:a", "libmp3lame", "-b:a", "192k", str(hasil)], check=True)
    (keluar / "waktu.json").write_text(json.dumps({"suara": a.suara, "rate": a.rate, "pitch": a.pitch,
                                                   "total": round(durasi(hasil), 3), "kalimat": waktu},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    for p in tmp.iterdir():
        p.unlink()
    tmp.rmdir()
    print("Selesai:", hasil, round(durasi(hasil), 2), "detik")


if __name__ == "__main__":
    main()
