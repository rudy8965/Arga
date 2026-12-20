"""Transkrip otomatis VO dengan waktu per kata (faster-whisper), untuk menaruh tiap kalimat naskah di waktunya.

Pakai: python scripts/transkrip.py video/surat_seragam/vo.mp3 video/surat_seragam/transkrip_vo.json [--model medium]
Hasil JSON: {"segmen": [{"mulai", "selesai", "teks"}], "kata": [{"kata", "mulai", "selesai", "yakin"}]}.
"""
import argparse
import json
import subprocess

import numpy as np

from faster_whisper import WhisperModel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vo")
    ap.add_argument("keluar")
    ap.add_argument("--model", default="medium")
    a = ap.parse_args()
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    # suara dibaca lewat ffmpeg (bukan PyAV), mono 16 kHz
    mentah = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", a.vo, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                            capture_output=True, check=True).stdout
    suara = np.frombuffer(mentah, dtype=np.int16).astype(np.float32) / 32768.0
    segmen, info = m.transcribe(suara, language="id", word_timestamps=True, beam_size=5, vad_filter=False)
    hasil = {"model": a.model, "segmen": [], "kata": []}
    for s in segmen:
        hasil["segmen"].append({"mulai": round(s.start, 2), "selesai": round(s.end, 2), "teks": s.text.strip()})
        for w in s.words:
            hasil["kata"].append({"kata": w.word.strip(), "mulai": round(w.start, 2), "selesai": round(w.end, 2),
                                  "yakin": round(w.probability, 2)})
        print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}", flush=True)
    with open(a.keluar, "w", encoding="utf-8") as f:
        json.dump(hasil, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
