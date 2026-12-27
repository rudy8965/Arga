"""Gabungkan VO per kalimat (vo/vo_NN.mp3) jadi satu jalur vo.wav sepanjang video, tiap kalimat di detik mulainya.

Lomba Masak bagian 2. Dipakai adegan.py (mulut sinkron) dan rakit.py (suara akhir). File dibuat ulang kalau belum ada.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

from . import waktu as W

SR = 48000


def _baca(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def buat(keluar=None, paksa=False):
    keluar = Path(keluar or W.VO_GABUNG)
    if keluar.exists() and not paksa:
        return keluar
    n = int((W.AKHIR / W.FPS + 1.0) * SR)
    buf = np.zeros(n, dtype=np.float32)
    for k, p, t in W.SHOT:
        if k not in W.KATA:
            continue
        x = _baca(W.FOLDER_VO / W.KATA[k]["file"])
        a = int(W.mulai_vo(k) * SR)
        m = min(len(x), n - a)
        buf[a:a + m] += x[:m]
    puncak = max(1e-6, float(np.abs(buf).max()))
    buf = buf * min(1.0, 0.95 / puncak)
    with wave.open(str(keluar), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    return keluar


if __name__ == "__main__":
    print(buat(paksa=True))
