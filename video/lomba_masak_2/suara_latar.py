"""Suara latar buatan sendiri (numpy) untuk "Lomba Masak" bagian 2, sinkron dengan shot di waktu.py.

Kamar sore (1): jam dinding berdetak, burung sore. Dapur sore (2-12): dengung kulkas, klik kenop dan desis gas halus
(tanpa derak api), desis wajan dan spatula mengikis (3-4), batuk kecil Abah (4), butir garam dan klik kompor (5),
seruput air dan ombak kecil lucu (6), satu denting ingatan (7), koin jatuh ke celengan (8, kilas balik hangat), piring
dan keran menetes (9-10), jeda sunyi (10), air mengalir dan gosok piring (11-12). Halaman malam (13): jangkrik,
kucing mengeong pelan, angin pelan. Gudang (14-22): dengung bohlam, kardus berderak, guncangan celengan yang sunyi,
kertas dan halaman dibalik, nada tegang naik, detak jantung (19-20), kotak musik satu nada (21), pintu berderit dan
dentum lembut (22). Akhir: satu lonceng. Musik petikan pelan di bagian dapur yang santai.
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


def buat(path_keluar, vo_path, detik_total):
    S = W.S
    m = Mix(detik_total + 0.2, benih=11)
    rng = m.rng
    d = lambda k: W.detik(S[k][0])          # noqa: E731
    e = lambda k: W.detik(S[k][1] + 1)      # noqa: E731
    # ---------- 1 kamar sore: jam dinding dan burung sore
    tt = d("1") + 0.2
    while tt < e("1"):
        m.taruh(tt, m.ketuk(2200, 0.02, 0.8) * 0.5, 0.05, pan=0.4)
        tt += 1.0
    for i in range(3):
        m.taruh(d("1") + 0.8 + i * 1.4, m.kicau(), 0.025, pan=0.7)
    # ---------- dapur sore 2-12: dengung kulkas tipis
    for k in ("2", "3", "4", "5", "6", "7", "9", "10", "11", "12"):
        m.bentang(d(k), e(k), m.derau(e(k) - d(k) + 0.1, 40), 0.025)
        m.bentang(d(k), e(k), _sin(110, e(k) - d(k)), 0.005)
    m.taruh(d("2") + 0.4, m.gesek(0.5, 4), 0.1)
    m.taruh(d("3") + 0.3, m.klik_kenop(), 0.2, pan=0.2)
    m.bentang(d("3") + 0.4, e("4"), m.desis_gas(e("4") - d("3")), 0.02, naik=0.2)
    m.bentang(d("4"), e("4"), m.derau(e("4") - d("4") + 0.1, 2, 20), 0.04)
    for i in range(4):
        m.taruh(d("4") + 0.5 + i * 0.35, m.gesek(0.18, 2), 0.1, pan=0.2)
    for i in range(2):
        m.taruh(d("4") + 3.6 + i * 0.3, m.ketuk(320, 0.12, 0.9) * 0.6, 0.12, pan=-0.3)
    m.taruh(d("3") + 0.2, m.denting(), 0.05, pan=-0.3)
    m.taruh(d("5") + 1.2, m.derau(0.6, 1, 4)[:_s(0.6)] * np.linspace(1, 0, _s(0.6)), 0.04)
    m.taruh(d("5") + 0.3, m.klik_kenop(), 0.15)
    m.bentang(d("5") + 0.4, e("7"), m.desis_gas(e("7") - d("5")), 0.02, naik=0.2)
    m.taruh(d("6") + 0.2, m.gesek(0.4, 8), 0.08)
    for i in range(3):
        m.taruh(d("6") + 2.4 + i * 0.5, m.derau(0.6, 30, 200)[:_s(0.6)] * np.sin(np.linspace(0, np.pi, _s(0.6))), 0.05, pan=0.3 - i * 0.3)
    m.taruh(d("7") + 0.6, m.nada(1568, 1.2, 0.5), 0.05)
    # ---------- 8 kilas balik: koin jatuh ke celengan, petikan hangat
    m.taruh(d("8") + 52 / W.FPS, m.ketuk(1900, 0.18, 0.2), 0.2)
    m.taruh(d("8") + 52 / W.FPS + 0.08, m.koin(0.25), 0.08)
    for i, f in enumerate((523, 659, 784, 659)):
        m.taruh(d("8") + 0.3 + i * 0.7, m.petik(f, 0.9), 0.04)
    # ---------- 9-12 piring, keran, jeda sunyi, air dan gosok
    for i in range(3):
        m.taruh(d("9") + 0.4 + i * 0.9, m.ketuk(2400, 0.06, 0.4) * 0.5, 0.06, pan=0.3)
    tt = d("9") + 0.3
    while tt < e("10"):
        m.taruh(tt, m.ketuk(1300, 0.04, 0.1), 0.04, pan=0.5)
        tt += 0.9
    for k in ("11", "12"):
        m.bentang(d(k), e(k), m.semprot(e(k) - d(k) + 0.1), 0.035, pan=0.4, naik=0.3)
        tt = d(k) + 0.3
        while tt < e(k) - 0.2:
            m.taruh(tt, m.gesek(0.15, 3), 0.06, pan=0.4)
            tt += 0.3
    # ---------- 13 halaman malam: jangkrik, kucing, angin
    malam = [str(i) for i in range(13, 23)]
    for k in ("13",):
        m.bentang(d(k), e(k), m.derau(e(k) - d(k) + 0.1, 60, 600), 0.05, naik=0.3)
    tt = d("13")
    while tt < e("13"):
        m.taruh(tt, m.ketuk(4600, 0.03, 0.0) * 0.5, 0.04, pan=rng.uniform(-0.8, 0.8))
        tt += rng.uniform(0.15, 0.35)
    n = _s(0.5)
    t = np.arange(n) / SR
    meong = np.sin(2 * np.pi * np.cumsum(500 + 250 * np.sin(np.pi * t / t[-1])) / SR) * np.sin(np.pi * t / t[-1]) ** 2
    m.taruh(d("13") + 1.4, meong, 0.04, pan=-0.6)
    # ---------- gudang 14-22: dengung bohlam, jangkrik jauh
    for k in malam[1:]:
        m.bentang(d(k), e(k), _sin(100, e(k) - d(k)) + 0.4 * _sin(200, e(k) - d(k)), 0.006)
        tt = d(k) + rng.uniform(0, 0.5)
        while tt < e(k):
            m.taruh(tt, m.ketuk(4400, 0.03, 0.0) * 0.4, 0.015, pan=rng.uniform(-0.8, 0.8))
            tt += rng.uniform(0.4, 0.9)
    m.taruh(d("14") + 0.4, m.gesek(0.5, 10), 0.12)
    m.taruh(d("15") + 1.5, m.gesek(0.2, 20), 0.05)
    m.taruh(d("16") + 0.5, m.gesek(0.35, 3), 0.1)
    m.taruh(d("17") + 0.4, m.gesek(0.3, 2), 0.1)
    m.taruh(d("18") + 0.3, m.gesek(0.45, 3), 0.12)
    # nada tegang pelan naik dari 15 sampai 21
    for i, k in enumerate(("15", "16", "17", "18", "19", "20")):
        m.taruh(d(k) + 0.1, m.nada(196 + i * 12, e(k) - d(k) + 0.6, 1.5), 0.02)
    for k in ("19", "20"):
        tt = d(k) + 0.2
        while tt < e(k) - 0.2:
            m.taruh(tt, m.dentum(52, 0.18), 0.12)
            m.taruh(tt + 0.22, m.dentum(48, 0.16), 0.09)
            tt += 0.85
    m.taruh(d("21") + 0.9, m.nada(1319, 2.0, 0.9), 0.05)
    m.taruh(d("22") + 0.05, m.engsel(), 0.25, pan=-0.3)
    m.taruh(d("22") + 0.5, m.dentum(55, 0.9), 0.3)
    m.taruh(d("akhir") + 0.8, m.nada(784, 2.0, 0.8), 0.08)
    # ---------- musik petikan pelan di dapur santai (2-7, 9-12), berhenti sebelum malam
    nada_musik = [392, 440, 523, 587, 659, 587, 523, 440]
    tt, i = d("2") + 0.2, 0
    while tt < d("13") - 0.4:
        if not (d("8") <= tt < e("8")):
            m.taruh(tt, m.petik(nada_musik[i % 8], 0.45), 0.03, pan=-0.2 if i % 2 else 0.2)
            if i % 4 == 0:
                m.taruh(tt, m.petik(nada_musik[i % 8] / 2, 0.8), 0.025)
        tt += 0.44
        i += 1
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
