"""Suara latar buatan sendiri (numpy) untuk "Lomba Masak" bagian 3 (tamat), sinkron dengan shot di waktu.py.

Gudang malam (1-2, 4-5, 7): dengung bohlam, jangkrik jauh, kertas bergesek, kotak musik pelan saat surat dibaca (4-5),
pintu berderit (7). Kilas balik kelas (3, 6): pensil menggores, bisik anak-anak jauh, kertas disobek pelan (6).
Lapangan RT (8-14): riuh warga, musik dangdut pelan dari jauh, dengung toa dan tepuk tangan (9), desis wajan dan
spatula (10-12), satu nada lucu (12), tabuhan drum dan sorak (13), sorak menjauh (14). Gang (15): jangkrik dan riuh
lapangan jauh. Teras (16-21): jangkrik, sendok menyentuh piring (18), piano lembut (19-24), kembang api meletus jauh dan
sorak warga (21-24). Kamar (22-24): pensil dan krayon menggores. Akhir: lonceng penutup.
Tanpa bunyi langkah kaki dan tanpa derak api (permintaan Xb). Latar mengecil otomatis saat VO terdengar.
Alat pembuat bunyi (kelas Mix) dipakai ulang dari video/lomba_masak_1/suara_latar.py.
"""
import wave
from pathlib import Path

import numpy as np

from video.lomba_masak_1.suara_latar import Mix, _s, _rata, _baca_vo, SR

from . import waktu as W


def _sin(frek, lama):
    return np.sin(2 * np.pi * frek * np.arange(_s(lama)) / SR)


def _riuh(m, lama, rng):
    """Riuh warga: derau tengah yang naik turun pelan."""
    x = m.derau(lama + 0.1, 25, 250)
    n = len(x)
    t = np.arange(n) / SR
    return x * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * t + rng.uniform(0, 6)))


def _tepuk(m, lama, rng, rapat=14):
    out = np.zeros(_s(lama))
    tt = 0.0
    while tt < lama - 0.05:
        k = m.derau(0.03, 1)[:_s(0.03)] * np.exp(-np.linspace(0, 6, _s(0.03)))
        i = _s(tt)
        out[i:i + len(k)] += k[:len(out) - i]
        tt += rng.uniform(0.3, 1.0) / rapat
    return out


def _letus(m, rng):
    """Kembang api jauh: dentum rendah lalu derai percik."""
    a = m.dentum(rng.uniform(55, 75), 0.9)
    b = m.derau(1.4, 2, 1500)[:_s(1.4)] * np.exp(-np.linspace(0, 4, _s(1.4)))
    out = np.zeros(max(len(a), _s(0.15) + len(b)))
    out[:len(a)] += a
    out[_s(0.15):_s(0.15) + len(b)] += b * 0.5
    return out


def buat(path_keluar, vo_path, detik_total):
    S = W.S
    m = Mix(detik_total + 0.2, benih=13)
    rng = m.rng
    d = lambda k: W.detik(S[k][0])          # noqa: E731
    e = lambda k: W.detik(S[k][1] + 1)      # noqa: E731
    # ---------- gudang malam 1-2, 4-5, 7
    for k in ("1", "2", "4", "5", "7"):
        m.bentang(d(k), e(k), _sin(100, e(k) - d(k)) + 0.4 * _sin(200, e(k) - d(k)), 0.006)
        tt = d(k) + rng.uniform(0, 0.5)
        while tt < e(k):
            m.taruh(tt, m.ketuk(4400, 0.03, 0.0) * 0.4, 0.015, pan=rng.uniform(-0.8, 0.8))
            tt += rng.uniform(0.4, 0.9)
    m.taruh(d("1") + 0.6, m.gesek(0.4, 3), 0.08)
    m.taruh(d("2") + 0.8, m.gesek(0.5, 3), 0.1)
    kotak = [1047, 1175, 1319, 1175, 1047, 880, 988, 1047]
    for k in ("4", "5"):
        tt, i = d(k) + 0.3, 0
        while tt < e(k) - 0.3:
            m.taruh(tt, m.nada(kotak[i % 8], 1.0, 0.6), 0.018, pan=0.2)
            tt += 0.6
            i += 1
    m.taruh(d("7") + (e("7") - d("7")) * 0.7, m.engsel(), 0.18, pan=-0.4)
    # ---------- kilas balik kelas 3, 6: pensil, bisik anak jauh, kertas disobek
    for k in ("3", "6"):
        m.bentang(d(k), e(k), m.derau(e(k) - d(k) + 0.1, 30, 300), 0.012, naik=0.4)
        tt = d(k) + 0.4
        while tt < e(k) - 0.3:
            m.taruh(tt, m.gesek(0.12, 30), 0.05, pan=0.2)
            tt += rng.uniform(0.18, 0.35)
    m.taruh(d("6") + (e("6") - d("6")) * 0.35, m.gesek(0.9, 2), 0.12)
    for i, f in enumerate((523, 659, 784)):
        m.taruh(d("3") + 0.4 + i * 0.8, m.petik(f, 0.9), 0.03)
    # ---------- lapangan RT 8-14: riuh warga, dangdut pelan jauh
    for k in ("8", "9", "10", "11", "12", "13", "14"):
        m.bentang(d(k), e(k), _riuh(m, e(k) - d(k), rng), 0.05 if k != "14" else 0.035)
    tt, i = d("8") + 0.2, 0
    bas = [110, 110, 147, 131]
    while tt < e("14") - 0.2:
        m.taruh(tt, m.dentum(bas[(i // 4) % 4], 0.22), 0.05)
        if i % 2:
            m.taruh(tt, m.ketuk(1800, 0.05, 0.6) * 0.5, 0.02, pan=0.5)
        if i % 4 == 2:
            m.taruh(tt, m.petik(bas[(i // 4) % 4] * 4, 0.4), 0.015, pan=-0.4)
        tt += 0.32
        i += 1
    m.bentang(d("9"), d("9") + 0.5, _sin(1400, 0.5), 0.01)
    m.taruh(e("9") - 1.2, _tepuk(m, 1.2, rng), 0.25)
    for k in ("10", "11", "12"):
        m.bentang(d(k), e(k), m.derau(e(k) - d(k) + 0.1, 2, 20), 0.04)
        tt = d(k) + 0.4
        while tt < e(k) - 0.3:
            m.taruh(tt, m.gesek(0.18, 2), 0.08, pan=0.2)
            tt += 0.5
    m.taruh(d("12") + 1.2, m.nada(220, 0.5, 2.0), 0.06)
    m.taruh(d("12") + 1.5, m.nada(196, 0.6, 2.0), 0.06)
    tt = d("13") + 0.1
    while tt < d("13") + 1.4:
        m.taruh(tt, m.dentum(90, 0.12), 0.25)
        tt += 0.09
    m.taruh(d("13") + 2.0, _tepuk(m, e("13") - d("13") - 2.0, rng, rapat=22), 0.35)
    m.bentang(d("13") + 2.0, e("13"), m.derau(e("13") - d("13"), 8, 400), 0.08, naik=0.2)
    m.bentang(d("14"), e("14"), m.derau(e("14") - d("14") + 0.1, 8, 400), 0.04, turun=1.2)
    # ---------- gang 15, teras 16-21, kamar 22-24: jangkrik
    for k in [str(i) for i in range(15, 25)]:
        tt = d(k) + rng.uniform(0, 0.4)
        while tt < e(k):
            m.taruh(tt, m.ketuk(4600, 0.03, 0.0) * 0.5, 0.02, pan=rng.uniform(-0.8, 0.8))
            tt += rng.uniform(0.2, 0.5)
    m.bentang(d("15"), e("15"), _riuh(m, e("15") - d("15"), rng), 0.012)
    tt = d("18") + 0.6
    while tt < e("18") - 0.4:
        m.taruh(tt, m.ketuk(2600, 0.05, 0.3) * 0.5, 0.05, pan=-0.2)
        tt += rng.uniform(0.9, 1.4)
    # piano lembut mulai shot 19 sampai akhir
    piano = [523, 659, 784, 659, 587, 698, 880, 698, 523, 659, 784, 1047]
    tt, i = d("19") + 0.3, 0
    while tt < d("akhir") + 1.5:
        m.taruh(tt, m.nada(piano[i % 12], 1.6, 0.9), 0.035, pan=-0.15 if i % 2 else 0.15)
        if i % 4 == 0:
            m.taruh(tt, m.nada(piano[i % 12] / 2, 2.4, 0.7), 0.03)
        tt += 0.62
        i += 1
    # kembang api meletus jauh dan sorak warga (21-24)
    tt = d("21") + 0.6
    while tt < d("akhir"):
        jauh = 1.0 if tt < d("22") else 0.55
        m.taruh(tt, _letus(m, rng), 0.12 * jauh, pan=rng.uniform(-0.6, 0.6))
        tt += rng.uniform(1.4, 2.6)
    m.bentang(d("21"), e("21"), m.derau(e("21") - d("21") + 0.1, 8, 400), 0.035, naik=0.6)
    for k in ("22", "23"):
        tt = d(k) + 0.5
        while tt < e(k) - 0.3:
            m.taruh(tt, m.gesek(0.12, 30), 0.05, pan=0.2)
            tt += rng.uniform(0.2, 0.35)
    m.taruh(d("24") + 0.6, m.gesek(0.5, 3), 0.08)
    m.taruh(d("24") + (e("24") - d("24")) * 0.6, m.ketuk(1900, 0.15, 0.2), 0.12)
    m.taruh(d("akhir") + 0.6, m.nada(784, 2.6, 0.8), 0.08)
    m.taruh(d("akhir") + 0.6, m.nada(1175, 2.6, 0.8), 0.04)
    # ---------- latar mengecil saat VO, lalu VO di tengah
    vo = _baca_vo(vo_path, m.n)
    amplop = _rata(np.abs(vo), _s(0.25))
    amplop = np.clip(amplop / max(1e-6, np.percentile(amplop, 98)), 0, 1)
    latar = m.buf * (1.0 - 0.55 * amplop)[:, None]
    akhir = latar + np.stack([vo, vo], axis=1) * 0.9
    puncak = max(1e-6, float(np.abs(akhir).max()))
    akhir = akhir * min(1.0, 0.95 / puncak)
    path_keluar = Path(path_keluar)
    with wave.open(str(path_keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((akhir * 32767).astype(np.int16).tobytes())
    return path_keluar
