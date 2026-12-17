"""Suara latar buatan sendiri (numpy) untuk Kerupuk Terakhir versi 1 menit, sinkron dengan kejadian di adegan.py.

Isi: dengung kulkas dan ruangan (berhenti saat listrik padam), jangkrik dari jendela, detak jam tiap detik
(sama dengan jarum detik, lebih keras saat close-up jam), geser badan, dengung dan klik lampu berkedip,
bunyi padam, klik lampu menyala, nada kaget, dan tiga nada "bersambung". Tanpa suara api.
Hasilnya WAV 48 kHz stereo.
"""
import wave
import numpy as np

SR = 48000


def _f2s(f, fps):
    return int((f - 1) / fps * SR)


def _saring_rendah(x, ks=(64, 32)):
    for k in ks:
        x = np.convolve(x, np.ones(k) / k, mode="same")
    return x


def _taruh(out, a, k):
    if a >= len(out):
        return
    n = min(len(k), len(out) - a)
    out[a:a + n] += k[:n]


def _amplop(n, naik, turun):
    e = np.ones(n)
    a, b = int(naik * SR), int(turun * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


def buat(path, mod):
    fps = mod.FPS
    K = mod.KEJADIAN
    n = int(mod.FRAME_AKHIR / fps * SR)
    rng = np.random.default_rng(11)
    t = np.arange(n) / SR
    L = np.zeros(n)
    Rk = np.zeros(n)

    # dengung ruangan + kulkas 50 Hz pelan, mati saat padam lalu hidup lagi
    dengung = _saring_rendah(rng.standard_normal(n))
    dengung = dengung / (np.abs(dengung).max() + 1e-9) * 0.035
    kulkas = (np.sin(2 * np.pi * 50 * t) * 0.6 + np.sin(2 * np.pi * 100 * t) * 0.3) * 0.012
    listrik = np.ones(n)
    a, b = _f2s(K["padam"], fps), _f2s(K["nyala"], fps)
    listrik[a:b] = 0.0
    m = int(0.25 * SR)
    listrik[b:b + m] = np.linspace(0, 1, m)
    L += dengung * (0.35 + 0.65 * listrik) + kulkas * listrik
    Rk += dengung[::-1] * (0.35 + 0.65 * listrik) + kulkas * listrik * 1.1

    # jangkrik dari jendela kiri, terus berbunyi (lebih terasa saat gelap)
    tp = np.arange(int(SR * 0.012)) / SR
    pulsa = np.sin(2 * np.pi * 4600 * tp) * np.hanning(len(tp))
    d = 0.6
    while d < n / SR - 0.5:
        for j in range(3):
            _taruh(L, int((d + j * 0.03) * SR), pulsa * 0.02)
            _taruh(Rk, int((d + j * 0.03) * SR), pulsa * 0.008)
        d += rng.uniform(0.7, 1.5)

    # detak jam: tepat saat jarum detik melompat (frame 1 + k*fps), lebih keras saat close-up jam
    tk = np.arange(int(SR * 0.035)) / SR
    a0, a1 = K["jam_dekat"]
    for k in range(int(n / SR) + 1):
        f = 1 + k * fps
        frek = 2600 if k % 2 == 0 else 2100
        klik = np.sin(2 * np.pi * frek * tk) * np.exp(-tk * 240)
        kuat = 0.16 if a0 <= f <= a1 else 0.045
        _taruh(L, _f2s(f, fps), klik * kuat * 0.8)
        _taruh(Rk, _f2s(f, fps), klik * kuat)

    # geser badan: desis kain dan gesekan pelan
    for f0, f1 in K["geser"]:
        m = _f2s(f1, fps) - _f2s(f0, fps)
        x = rng.standard_normal(m)
        x = x - _saring_rendah(x, (8,))
        x = _saring_rendah(x, (3,)) * _amplop(m, 0.1, 0.25) * 0.05
        gerak = 0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 2 * np.pi, m)))
        _taruh(L, _f2s(f0, fps), x * gerak)
        _taruh(Rk, _f2s(f0, fps), x * gerak * 0.8)

    # lampu berkedip: dengung listrik 120 Hz dengan klik kecil di tiap kedip
    f_mulai = K["kedip"][0] - 3
    a, b = _f2s(f_mulai, fps), _f2s(K["padam"], fps)
    tb = np.arange(b - a) / SR
    dengung_lampu = (np.sin(2 * np.pi * 120 * tb) + 0.5 * np.sin(2 * np.pi * 240 * tb) + 0.25 * np.sin(2 * np.pi * 360 * tb))
    dengung_lampu *= _amplop(b - a, 0.2, 0.02) * 0.03
    L[a:b] += dengung_lampu
    Rk[a:b] += dengung_lampu
    tc = np.arange(int(SR * 0.02)) / SR
    for f in K["kedip"]:
        klik = rng.standard_normal(len(tc)) * np.exp(-tc * 300) * 0.12
        _taruh(L, _f2s(f, fps), klik)
        _taruh(Rk, _f2s(f, fps), klik)

    # padam: klik saklar dan dentum rendah
    tp = np.arange(int(SR * 0.6)) / SR
    dentum = np.sin(2 * np.pi * 55 * tp) * np.exp(-tp * 9) * 0.22
    klik = np.zeros_like(tp)
    klik[: len(tc)] = rng.standard_normal(len(tc)) * np.exp(-tc * 250) * 0.2
    _taruh(L, _f2s(K["padam"], fps), dentum + klik)
    _taruh(Rk, _f2s(K["padam"], fps), dentum + klik)

    # nyala: klik lalu dengung lampu sebentar
    tn = np.arange(int(SR * 0.5)) / SR
    nyala = rng.standard_normal(len(tn)) * np.exp(-tn * 200) * 0.18
    nyala += np.sin(2 * np.pi * 120 * tn) * np.exp(-tn * 5) * 0.03
    _taruh(L, _f2s(K["nyala"], fps), nyala)
    _taruh(Rk, _f2s(K["nyala"], fps), nyala)

    # kaget: dua nada turun yang lucu (seperti "dang-dong")
    for i, (frek, jeda) in enumerate(((523.25, 0.0), (392.0, 0.28))):
        tg = np.arange(int(SR * 0.7)) / SR
        nada = (np.sin(2 * np.pi * frek * tg) + 0.35 * np.sin(2 * np.pi * frek * 2 * tg) + 0.15 * np.sin(2 * np.pi * frek * 3 * tg))
        nada *= np.exp(-tg * 4.5) * 0.1
        _taruh(L, _f2s(K["kaget"], fps) + int(jeda * SR), nada)
        _taruh(Rk, _f2s(K["kaget"], fps) + int(jeda * SR), nada)

    # bersambung: tiga nada naik pelan di akhir
    f_akhir = mod.SUBTITLE[-1][0]
    for i, frek in enumerate((392.0, 493.88, 587.33)):
        tg = np.arange(int(SR * 0.9)) / SR
        nada = (np.sin(2 * np.pi * frek * tg) + 0.3 * np.sin(2 * np.pi * frek * 2 * tg)) * np.exp(-tg * 3.5) * 0.07
        _taruh(L, _f2s(f_akhir, fps) + int(i * 0.22 * SR), nada)
        _taruh(Rk, _f2s(f_akhir, fps) + int(i * 0.22 * SR), nada)

    st = np.stack([L, Rk], axis=1)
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
