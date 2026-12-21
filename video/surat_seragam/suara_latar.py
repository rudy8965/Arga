"""Suara latar buatan sendiri (numpy) untuk 'Surat di Saku Seragam', sinkron dengan shot di adegan.py.

Isi: narasi VO (rekaman ElevenLabs milik pemilik repo), dengung ruangan, burung pagi dari luar jendela,
desir kain seragam, derit pintu lemari, sikat gigi, dengung dan kecipak mesin cuci, kertas jatuh dan dibuka,
langkah kaki di keramik, kertas direbut, detak jam saat semua terdiam, denting lembut kilas balik dan goresan
pulpen, nada pipi memerah, derit pintu depan, kantong plastik jatuh, tomat menggelinding, bunyi menelan ludah,
dan tiga nada "bersambung". Tanpa bunyi api. Latar mengecil saat narasi terdengar.
Hasilnya WAV 48 kHz stereo.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000


def _s(f, fps):
    return int((f - 1) / fps * SR)


def _rata(x, ks=(64, 32)):
    for k in ks:
        x = np.convolve(x, np.ones(k) / k, mode="same")
    return x


def _taruh(out, a, k, kanan=None):
    """Tambahkan k ke out (stereo) mulai sampel a. kanan = posisi kiri-kanan -1..1."""
    if a >= out.shape[0] or a < 0:
        return
    n = min(len(k), out.shape[0] - a)
    p = 0.0 if kanan is None else kanan
    out[a:a + n, 0] += k[:n] * (1 - max(0, p) * 0.6)
    out[a:a + n, 1] += k[:n] * (1 + min(0, p) * 0.6)


def _amplop(n, naik, turun):
    e = np.ones(n)
    a, b = min(n, int(naik * SR)), min(n, int(turun * SR))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


def _desis(rng, detik, rendah=3, tinggi=None):
    n = max(1, int(round(SR * detik)))
    x = rng.standard_normal(n)
    if tinggi:
        x = x - _rata(x, (tinggi,))
    return _rata(x, (rendah,))


def _nada(frek, detik, luruh, harmoni=(1.0, 0.35, 0.15)):
    t = np.arange(int(SR * detik)) / SR
    y = sum(a * np.sin(2 * np.pi * frek * (i + 1) * t) for i, a in enumerate(harmoni))
    return y * np.exp(-t * luruh)


def _sapu(f0, f1, detik, kuat=1.0):
    t = np.arange(int(SR * detik)) / SR
    fr = np.linspace(f0, f1, len(t))
    fase = 2 * np.pi * np.cumsum(fr) / SR
    return kuat * np.sin(fase) * _amplop(len(t), 0.01, detik * 0.6)


def _kicau(rng):
    """Satu kicau burung kecil: dua sampai empat sapuan nada tinggi cepat."""
    bag = []
    for _ in range(rng.integers(2, 5)):
        f0 = rng.uniform(2800, 4200)
        bag.append(_sapu(f0, f0 * rng.uniform(1.1, 1.5), rng.uniform(0.05, 0.11), 0.5))
        bag.append(np.zeros(int(SR * rng.uniform(0.03, 0.08))))
    return np.concatenate(bag)


def _langkah(rng, keras=0.5):
    n = int(SR * 0.09)
    x = _desis(rng, 0.09, rendah=6) * np.exp(-np.arange(n) / SR * 45)
    x += 0.6 * _nada(rng.uniform(90, 130), 0.09, 50, (1.0,))
    return x * keras


def _kertas(rng, detik=0.25, keras=0.25):
    x = _desis(rng, detik, rendah=2, tinggi=8)
    mod = 0.5 + 0.5 * np.abs(np.sin(np.linspace(0, rng.uniform(10, 22), len(x))))
    return x * mod * _amplop(len(x), 0.01, detik * 0.5) * keras


def _derit(rng, detik=0.7, dasar=180, keras=0.15):
    t = np.arange(int(SR * detik)) / SR
    fr = dasar + 60 * np.sin(2 * np.pi * 3.0 * t) + rng.standard_normal(len(t)) * 8
    fase = 2 * np.pi * np.cumsum(fr) / SR
    y = np.sign(np.sin(fase)) * 0.3 + np.sin(fase * 2) * 0.4
    return _rata(y, (8,)) * _amplop(len(t), 0.05, detik * 0.5) * keras


def _baca_vo(path):
    if not path or not Path(path).exists():
        print("VO tidak ditemukan, suara latar dibuat tanpa narasi")
        return None
    hasil = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                           capture_output=True, check=True).stdout
    return np.frombuffer(hasil, dtype=np.int16).astype(np.float32) / 32768.0


def buat(keluar, A, vo_path=None):
    """A = modul adegan (untuk waktu shot dan kejadian)."""
    fps = A.FPS
    n = int(getattr(A, "AKHIR_VIDEO", A.AKHIR) / fps * SR) + SR
    out = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(1998)
    S, E, SR_ = A.S, A.E, A.SR
    tempat = {sid: tp for sid, _, tp in A.SHOT}

    def rentang(jenis):
        return [(SR_[sid][0], SR_[sid][1]) for sid in SR_ if tempat[sid] == jenis]

    # ---- dengung ruangan dan suasana tiap tempat
    dengung = _desis(rng, n / SR, rendah=200) * 0.6
    out[:, 0] += dengung * 0.05
    out[:, 1] += dengung * 0.05
    for jenis, kuat in (("kamar", 0.5), ("cuci", 0.35), ("tengah", 0.4)):
        for f0, f1 in rentang(jenis):
            a, b = _s(f0, fps), _s(f1 + 1, fps)
            t = a
            while t < b:
                k = _kicau(rng) * 0.06 * kuat
                _taruh(out, t, k, kanan=rng.uniform(-0.8, 0.8))
                t += int(SR * rng.uniform(0.7, 2.2))
    # mesin cuci: dengung motor dan air berputar selama di ruang cuci
    for f0, f1 in rentang("cuci"):
        a, b = _s(f0, fps), _s(f1 + 1, fps)
        m = b - a
        t = np.arange(m) / SR
        motor = 0.025 * np.sin(2 * np.pi * 52 * t) + 0.012 * np.sin(2 * np.pi * 104 * t)
        air = _desis(rng, m / SR, rendah=40) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t)) * 0.08
        _taruh(out, a, (motor + air) * _amplop(m, 0.08, 0.08), kanan=0.3)
    # mesin cuci dari dalam: air bergema lebih keras
    f0, f1 = SR_["14b"]
    a, b = _s(f0, fps), _s(f1 + 1, fps)
    gema = _desis(rng, (b - a) / SR, rendah=25) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.2 * np.arange(b - a) / SR)) * 0.22
    _taruh(out, a, gema * _amplop(b - a, 0.1, 0.2))

    # ---- kejadian
    _taruh(out, _s(S("1b") + 2, fps), _kertas(rng, 0.5, 0.18))                 # seragam robek dibentangkan
    _taruh(out, _s(A.F(2.4), fps), _derit(rng, 0.8, 170, 0.12), kanan=-0.4)     # pintu lemari
    _taruh(out, _s(A.F(3.7), fps), _kertas(rng, 0.4, 0.15))                     # seragam diambil
    sikat = _desis(rng, 0.9, rendah=2, tinggi=6) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * np.arange(int(SR * 0.9)) / SR))) * 0.07
    _taruh(out, _s(S("7") - 20, fps), sikat * _amplop(len(sikat), 0.02, 0.05))
    _taruh(out, _s(S("7") + 6, fps), _nada(1568, 0.5, 7, (1.0, 0.2)) * 0.09)    # "ting" kaget
    _taruh(out, _s(S("3b") + 6, fps), _kertas(rng, 0.6, 0.12))                  # merogoh saku
    fj = A.F(A.TITIK["jatuh_4"])
    for k in range(4):
        _taruh(out, _s(fj + k * 6, fps), _kertas(rng, 0.12, 0.08))              # kertas melayang
    _taruh(out, _s(fj + 24, fps), _desis(rng, 0.05, rendah=3) * np.exp(-np.arange(int(SR * 0.05)) / SR * 80) * 0.25)  # mendarat
    _taruh(out, _s(S("5") - 4, fps), _kertas(rng, 0.45, 0.22))                  # surat dibuka
    for jalan_f0, jumlah, keras, kanan in ((S("8") - 75, 9, 0.35, -0.5), (S("8") + 4, 6, 0.4, -0.2),
                                          (S("12") + 2, 3, 0.4, 0.0), (S("21a") + 14, 9, 0.55, -0.6)):
        for k in range(jumlah):
            _taruh(out, _s(jalan_f0 + int(k * 0.46 * fps), fps), _langkah(rng, keras * 0.5), kanan=kanan)
    _taruh(out, _s(S("9a") + 2, fps), _kertas(rng, 0.35, 0.18))                 # kertas diangkat
    _taruh(out, _s(A.F(A.T(12, 0.45)), fps), _sapu(900, 300, 0.18, 0.12) + _kertas(rng, 0.18, 0.3)[:int(SR * 0.18)])  # direbut
    _taruh(out, _s(S("10b") + 3, fps), _nada(523, 0.3, 9, (1.0, 0.4)) * 0.06)
    # detak jam saat semua terdiam
    for f in range(S("17"), E("17") + 1, fps):
        _taruh(out, _s(f, fps), _desis(rng, 0.02, rendah=1, tinggi=4) * np.exp(-np.arange(int(SR * 0.02)) / SR * 220) * 0.35)
    # kilas balik: denting lembut naik dan goresan pulpen
    for sid in ("19b",):
        f0, f1 = SR_[sid]
        a = _s(f0, fps)
        for k, fr in enumerate((784, 988, 1175, 1568)):
            _taruh(out, a + int(k * 0.11 * SR), _nada(fr, 1.4, 2.5, (1.0, 0.25)) * 0.05, kanan=-0.3 + 0.2 * k)
        m = _s(f1 + 1, fps) - a
        gores = _desis(rng, m / SR, rendah=1, tinggi=3) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3.5 * np.arange(m) / SR))) * 0.05
        _taruh(out, a, gores * _amplop(m, 0.1, 0.2))
    _taruh(out, _s(S("20a") + 4, fps), (_nada(1047, 0.9, 3, (1.0, 0.3)) + _nada(1319, 0.9, 3, (1.0, 0.3))) * 0.04)  # pipi memerah
    # pintu depan dan suasana luar
    _taruh(out, _s(S("21a") + 8, fps), _derit(rng, 0.9, 140, 0.14), kanan=-0.7)
    # kantong jatuh dan tomat menggelinding
    fl = A.F(A.TITIK["jatuh_23"]) - 9
    jatuh = _desis(rng, 0.25, rendah=4) * np.exp(-np.arange(int(SR * 0.25)) / SR * 18) * 0.5 + _nada(80, 0.25, 20, (1.0,)) * 0.4
    _taruh(out, _s(fl + 9, fps), jatuh, kanan=-0.4)
    _taruh(out, _s(fl + 9, fps), _kertas(rng, 0.5, 0.25), kanan=-0.4)
    f_g0, f_g1 = fl + 16, E("23b") - 6
    m = _s(f_g1 + 10, fps) - _s(f_g0, fps)
    t = np.arange(m) / SR
    gulir = _desis(rng, m / SR, rendah=30) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.linspace(0.35, 0.05, m)
    _taruh(out, _s(f_g0, fps), gulir, kanan=0.2)
    _taruh(out, _s(f_g1 + 2, fps), _nada(160, 0.12, 40, (1.0,)) * 0.12, kanan=0.5)
    # menelan ludah
    glk = _sapu(320, 140, 0.16, 0.18) * np.exp(-np.arange(int(SR * 0.16)) / SR * 14)
    _taruh(out, _s(S("25b") + 10, fps), glk)
    # tiga nada bersambung
    a = _s(A.F(A.T(28, 1.0)) + 6, fps)
    for k, fr in enumerate((392, 330, 262)):
        _taruh(out, a + int(k * 0.32 * SR), _nada(fr, 0.6, 4, (1.0, 0.45, 0.2)) * 0.1)

    # ---- narasi: latar mengecil saat VO terdengar
    vo = _baca_vo(vo_path)
    if vo is not None:
        vo = vo[:n]
        env = np.abs(vo)
        env = _rata(env, (int(SR * 0.05), int(SR * 0.05)))
        duk = 1.0 - 0.45 * np.clip(env / (env.max() * 0.2 + 1e-9), 0, 1)
        out[:len(duk)] *= duk[:, None]
        out[:len(vo), 0] += vo * 0.95
        out[:len(vo), 1] += vo * 0.95
    # akhir: semua suara mengecil pelan di layar hitam "Bersambung"
    if hasattr(A, "AKHIR_VIDEO"):
        a0, a1 = _s(A.PUDAR1 + 40, fps), _s(A.AKHIR_VIDEO, fps)
        if a0 < n:
            env = np.ones(n)
            env[a0:min(n, a1)] = np.linspace(1, 0, min(n, a1) - a0)
            env[min(n, a1):] = 0
            out *= env[:, None]
    puncak = np.abs(out).max()
    if puncak > 0.98:
        out *= 0.98 / puncak
    data = (out * 32767).astype(np.int16)
    keluar = Path(keluar)
    with wave.open(str(keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return keluar
