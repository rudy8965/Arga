"""Suara latar buatan sendiri (numpy) untuk "Surat di Saku Seragam" bagian 3, sinkron dengan shot di waktu.py.

Isi: VO Xb (vo.mp3) di waktu aslinya, lalu di bawahnya suara tiap tempat dan kejadian:
- ruang makan pagi: dengung ruangan, burung pagi di luar jendela, detak jam dinding tiap detik, tetes kuning telur,
  batuk Kak Nayla dan remah kerupuk, kertas surat diangkat dan dilipat, tepukan di saku dan di tangan Abah;
- kilas balik 1998 dan montase: desir masuk kilas balik, angin sore pelan, daun berdesir, burung sore,
  riuh anak sekolah samar di kejauhan;
- kantin kampus: riuh mahasiswa samar, dengung kipas angin, langkah Abah muda, gelas plastik jatuh, es batu, teh tumpah;
- kelas (khayalan) dan ruang guru: dengung lampu neon, langkah di lantai, kertas, buku dibuka dan ditutup,
  bel sekolah di kejauhan;
- halaman sekolah sore: angin pelan, daun, burung sore, langkah sepatu Arga di paving, Kak Nayla berlari,
  kantong plastik berkeresek;
- penutup: satu tetes kuning telur, hening, dua nada lembut saat tulisan "Tamat".
Tidak ada bunyi derak api. Suara latar dibuat pelan supaya narasi tetap jelas.
"""
import subprocess
import wave

import numpy as np

from . import waktu as W

SR = 48000


def _s(f):
    return (f - 1) / W.FPS


def _rendah(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


def _amp(n, naik, turun):
    e = np.ones(n)
    a, b = min(n, int(naik * SR)), min(n, int(turun * SR))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


def _derau(rng, detik, rendah=3, buang_bas=None):
    n = int(SR * detik)
    x = rng.standard_normal(n)
    if buang_bas:
        x = x - _rendah(x, buang_bas)
    return _rendah(x, rendah)


def _taruh(buf, x, detik, kiri=1.0, kanan=1.0):
    i = int(detik * SR)
    if i < 0 or i >= len(buf):
        return
    m = min(len(x), len(buf) - i)
    buf[i:i + m, 0] += x[:m] * kiri
    buf[i:i + m, 1] += x[:m] * kanan


def _rentang(buf, x, t0, t1, kuat, naik=0.3, turun=0.3, kiri=1.0, kanan=1.0):
    """Taruh suara latar panjang (diulang bila perlu) dari t0 sampai t1."""
    n = int((t1 - t0) * SR)
    if n <= 0:
        return
    rep = np.tile(x, n // len(x) + 1)[:n] * _amp(n, naik, turun) * kuat
    _taruh(buf, rep, t0, kiri, kanan)


def _ketuk(rng, frek=200, lama=0.1, kuat=0.2):
    n = int(lama * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * frek * t * (1 - 0.3 * t / lama)) + 0.4 * rng.standard_normal(n) * np.exp(-t / 0.008)
    return kuat * s * np.exp(-t / (lama / 4))


def _detak(rng, kuat=0.05):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    return kuat * (np.sin(2 * np.pi * 2900 * t) + 0.5 * rng.standard_normal(n)) * np.exp(-t / 0.004)


def _tetes(kuat=0.12):
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = 900 + 1400 * np.exp(-t / 0.02)
    return kuat * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.04)


def _cuit(rng, kuat=0.03):
    bag = []
    for _ in range(rng.integers(2, 5)):
        n = int(rng.uniform(0.05, 0.09) * SR)
        t = np.arange(n) / SR
        f = rng.uniform(3000, 4300) + 900 * np.sin(np.pi * t / t[-1]) * rng.choice((1, -1))
        bag.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
        bag.append(np.zeros(int(rng.uniform(0.03, 0.07) * SR)))
    return kuat * np.concatenate(bag)


def _kertas(rng, lama=0.35, kuat=0.06):
    x = _derau(rng, lama, 2, 40)
    n = len(x)
    gelombang = np.abs(np.sin(np.linspace(0, np.pi * rng.integers(3, 6), n))) ** 2
    return kuat * x * gelombang * _amp(n, 0.02, 0.1) / (np.abs(x).max() + 1e-9)


def _batuk(rng, kuat=0.09):
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    x = _rendah(rng.standard_normal(n), 6) * np.exp(-t / 0.06)
    x += 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.05)
    return kuat * x / (np.abs(x).max() + 1e-9)


def _renyah(rng, kuat=0.05):
    out = np.zeros(int(0.25 * SR))
    for _ in range(9):
        k = _ketuk(rng, rng.uniform(1500, 3500), 0.02, 1.0)
        i = rng.integers(0, len(out) - len(k))
        out[i:i + len(k)] += k
    return kuat * out / (np.abs(out).max() + 1e-9)


def _langkah(rng, kuat=0.07, keras=True):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    x = _rendah(rng.standard_normal(n), 3 if keras else 12) * np.exp(-t / 0.02)
    x += 0.5 * np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.03)
    return kuat * x / (np.abs(x).max() + 1e-9)


def _desir(rng, lama=0.9, kuat=0.06):
    x = _derau(rng, lama, 8, 80)
    n = len(x)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return kuat * x * e / (np.abs(x).max() + 1e-9)


def _denting(rng, frek=2600, lama=0.4, kuat=0.05):
    n = int(lama * SR)
    t = np.arange(n) / SR
    s = sum(np.exp(-k * 0.7) * np.sin(2 * np.pi * frek * r * t + rng.uniform(0, 6)) for k, r in enumerate((1, 2.31, 3.9)))
    return kuat * s * np.exp(-t / (lama / 6))


def _bel(kuat=0.05, lama=1.6):
    n = int(lama * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(12):
        a = int(k * 0.12 * SR)
        m = n - a
        tt = np.arange(m) / SR
        s[a:] += np.sin(2 * np.pi * 1250 * tt) * np.exp(-tt / 0.05)
    return kuat * s * _amp(n, 0.01, 0.4)


def _nada(frek, lama, kuat):
    n = int(lama * SR)
    t = np.arange(n) / SR
    return kuat * (np.sin(2 * np.pi * frek * t) + 0.3 * np.sin(4 * np.pi * frek * t)) * np.exp(-t / (lama / 3)) * _amp(n, 0.01, 0.2)


def _vo(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def buat(keluar):
    rng = np.random.default_rng(33)
    durasi = W.FRAME_AKHIR / W.FPS + 0.2
    buf = np.zeros((int(durasi * SR), 2))
    S = W.SHOT
    dengung = _derau(rng, 4.0, 300) * 0.5
    dengung /= np.abs(dengung).max()
    angin = _derau(rng, 6.0, 60, None)
    angin /= np.abs(angin).max()
    riuh = _derau(rng, 5.0, 10, 120) * (0.6 + 0.4 * np.sin(np.linspace(0, 40, int(5 * SR))))
    riuh /= np.abs(riuh).max()
    neon = (np.sin(2 * np.pi * 100 * np.arange(int(2 * SR)) / SR) + 0.3 * _derau(rng, 2.0, 50)) * 0.5
    kipas = _derau(rng, 3.0, 40) + 0.3 * np.sin(2 * np.pi * 62 * np.arange(int(3 * SR)) / SR)
    kipas /= np.abs(kipas).max()
    for nama, latar, f0, f1, shot in W.SEGMEN:
        t0, t1 = _s(f0), _s(f1 + 1)
        if latar == "makan":
            _rentang(buf, dengung, t0, t1, 0.02, 0.1, 0.1)
            t = t0 + 0.3
            while t < t1 - 0.3:
                _taruh(buf, _cuit(rng, 0.016), t, 0.4, 0.9)
                t += rng.uniform(1.4, 3.2)
            for detik in np.arange(np.ceil(t0), t1):
                _taruh(buf, _detak(rng, 0.03), detik, 0.8, 0.5)
        elif latar in ("kilas", "montase"):
            _taruh(buf, _desir(rng, 1.0, 0.07), max(0, t0 - 0.45))
            _rentang(buf, angin, t0, t1, 0.03, 0.4, 0.3)
            _rentang(buf, riuh, t0, t1, 0.012, 0.4, 0.3, 0.7, 0.4)
            t = t0 + 0.5
            while t < t1 - 0.4:
                _taruh(buf, _cuit(rng, 0.014), t, 0.9, 0.5)
                t += rng.uniform(1.0, 2.2)
        elif latar == "kantin":
            _taruh(buf, _desir(rng, 1.0, 0.06), max(0, t0 - 0.45))
            _rentang(buf, riuh, t0, t1, 0.03, 0.3, 0.3)
            _rentang(buf, kipas, t0, t1, 0.015, 0.3, 0.3, 0.5, 0.8)
        elif latar in ("kelas", "guru"):
            _rentang(buf, neon, t0, t1, 0.008, 0.2, 0.2)
            _rentang(buf, riuh, t0, t1, 0.006, 0.3, 0.3, 0.3, 0.6)
        elif latar == "halaman":
            _rentang(buf, angin, t0, t1, 0.03, 0.5, 0.5)
            t = t0 + 0.4
            while t < t1 - 0.4:
                _taruh(buf, _cuit(rng, 0.018), t, 0.6, 0.9)
                t += rng.uniform(0.9, 2.0)
    # ---- kejadian
    a = _s(S["1a"][0])
    for i in range(4):
        _taruh(buf, _tetes(0.05), a + 0.6 + i * 0.9)
    fk = _s(W.F(W.kata(3, 5)))
    for i in range(3):
        _taruh(buf, _batuk(rng, 0.07), fk + 0.07 + i * 0.36, 0.6, 0.8)
    _taruh(buf, _renyah(rng, 0.04), fk - 0.1, 0.6, 0.8)
    _taruh(buf, _ketuk(rng, 140, 0.1, 0.05), _s(S["11a"][0]) + 0.1)
    for k in ("14a", "14b"):
        _taruh(buf, _kertas(rng, 0.25, 0.025), _s(S[k][0]) + 0.4)
    b = _s(S["15b"][0])
    for i in range(3):
        _taruh(buf, _ketuk(rng, 260, 0.06, 0.05), b + 0.9 + i * 0.4, 0.8, 0.6)
    _taruh(buf, _kertas(rng, 0.4, 0.05), _s(S["16a"][0]) + 0.2)
    _taruh(buf, _desir(rng, 0.4, 0.04), _s(S["19a"][0]) + 0.1)
    a, b, _ = S["20a"]
    _taruh(buf, _kertas(rng, 0.5, 0.06), _s(a) + 0.3)
    _taruh(buf, _kertas(rng, 0.5, 0.06), _s(a + (b - a) // 3))
    c = _s(S["20b"][0])
    _taruh(buf, _kertas(rng, 0.3, 0.05), c + 0.5)
    for i in range(2):
        _taruh(buf, _ketuk(rng, 220, 0.06, 0.05), c + 1.45 + i * 0.4)
    # kantin
    a10 = _s(S["10a"][0])
    for i in range(int((_s(S["10c"][0]) - a10 - 0.6) / 0.5)):
        _taruh(buf, _langkah(rng, 0.04), a10 + 0.5 + i * 0.5, 0.7, 0.5)
    c = _s(S["10c"][0])
    _taruh(buf, _ketuk(rng, 320, 0.12, 0.12), c + 0.42)
    _taruh(buf, _denting(rng, 2800, 0.4, 0.05), c + 0.45)
    _taruh(buf, _denting(rng, 3400, 0.3, 0.04), c + 0.55)
    _taruh(buf, _derau(rng, 0.8, 4, 40) * _amp(int(0.8 * SR), 0.02, 0.6) * 0.04, c + 0.45)
    # ruang guru
    a21 = _s(S["21a"][0])
    for i in range(4):
        _taruh(buf, _langkah(rng, 0.035), a21 + 0.1 + i * 0.45, 0.5, 0.7)
    _taruh(buf, _bel(0.025), a21 + 0.3, 0.4, 0.6)
    _taruh(buf, _kertas(rng, 0.5, 0.06), _s(S["22a"][0]) + 0.45)
    a24, b24, _ = S["24a"]
    _taruh(buf, _ketuk(rng, 120, 0.12, 0.06), _s(a24) + 0.35)
    _taruh(buf, _kertas(rng, 0.3, 0.04), _s(a24) + 0.7)
    _taruh(buf, _ketuk(rng, 110, 0.14, 0.08), _s(b24) - 0.12)
    # halaman: langkah Arga, Nayla berlari, kantong plastik
    a25 = _s(S["25a"][0])
    for i in range(int((_s(S["26a"][0]) - a25 - 0.3) / 0.5)):
        _taruh(buf, _langkah(rng, 0.05), a25 + 0.35 + i * 0.5, 0.7, 0.7)
    a27 = _s(S["27b"][0])
    for i in range(10):
        _taruh(buf, _langkah(rng, 0.05), a27 - 0.3 + i * 0.28, 0.6, 0.8)
    _taruh(buf, _kertas(rng, 0.6, 0.05), _s(S["28a"][0]) + 0.1)
    # penutup
    a28 = _s(S["28b"][0])
    _taruh(buf, _tetes(0.07), a28 + 0.6)
    tt = _s(W.F_TAMAT)
    _taruh(buf, _nada(523.25, 1.6, 0.05), tt)
    _taruh(buf, _nada(783.99, 2.0, 0.04), tt + 0.45)
    # VO
    vo = _vo(W.DIR / "vo.mp3")
    m = min(len(vo), len(buf))
    buf[:m] += vo[:m]
    puncak = np.abs(buf).max()
    if puncak > 0.97:
        buf *= 0.97 / puncak
    data = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    with wave.open(str(keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return keluar


if __name__ == "__main__":
    import sys
    print(buat(sys.argv[1] if len(sys.argv) > 1 else "/tmp/suara_surat3.wav"))
