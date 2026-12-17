"""Suara latar sederhana buatan sendiri (numpy), tanpa sampel dari luar.

Isi: dengung ruangan malam yang pelan, detak jam dinding tiap detik, jangkrik pelan dari jendela,
dan nada "ting" kecil di setiap pergantian shot. Hasilnya WAV 48 kHz stereo.
"""
import wave
import numpy as np

SR = 48000


def _dengung(n, rng):
    x = rng.standard_normal(n)
    # saring rendah sederhana (rata-rata bergerak berulang) supaya jadi dengung lembut
    for k in (64, 32):
        x = np.convolve(x, np.ones(k) / k, mode="same")
    return x / (np.abs(x).max() + 1e-9) * 0.05


def _detak(n, rng, mulai=0.3):
    out = np.zeros(n)
    t = np.arange(int(SR * 0.03)) / SR
    for i, d in enumerate(np.arange(mulai, n / SR, 1.0)):
        f = 2400 if i % 2 == 0 else 2000
        k = np.sin(2 * np.pi * f * t) * np.exp(-t * 260) * 0.08
        a = int(d * SR)
        out[a:a + len(k)] += k[: max(0, n - a)]
    return out


def _jangkrik(n, rng):
    out = np.zeros(n)
    t = np.arange(int(SR * 0.012)) / SR
    pulsa = np.sin(2 * np.pi * 4600 * t) * np.hanning(len(t))
    d = 0.5
    while d < n / SR - 1:
        for j in range(3):
            a = int((d + j * 0.03) * SR)
            out[a:a + len(pulsa)] += pulsa * 0.018
        d += rng.uniform(0.7, 1.6)
    return out


def _ting(n, frame_potong, fps):
    out = np.zeros(n)
    t = np.arange(int(SR * 0.6)) / SR
    k = (np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t * 7) * 0.05
    for f in frame_potong:
        a = int((f - 1) / fps * SR)
        out[a:a + len(k)] += k[: max(0, n - a)]
    return out


def buat(path, detik, fps, frame_potong=()):
    rng = np.random.default_rng(7)
    n = int(detik * SR)
    kiri = _dengung(n, rng) + _detak(n, rng) * 0.9 + _jangkrik(n, rng) * 1.2 + _ting(n, frame_potong, fps)
    kanan = _dengung(n, rng) + _detak(n, rng) * 1.1 + _jangkrik(n, rng) * 0.6 + _ting(n, frame_potong, fps)
    st = np.stack([kiri, kanan], axis=1)
    # masuk dan keluar halus
    m = int(SR * 0.4)
    st[:m] *= np.linspace(0, 1, m)[:, None]
    st[-m:] *= np.linspace(1, 0, m)[:, None]
    data = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path
