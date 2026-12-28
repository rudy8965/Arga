"""Analisis suara untuk mulut tokoh kotak. Cara yang sama dengan arga/sinkron_bibir.py
(waktu dari kerasnya suara, vokal dari teks), disalin di sini supaya tidak bergantung pada tokoh lama."""
import math, subprocess
import numpy as np
SR = 16000
VOKAL = "aiueo"; LABIAL = set("mbp")
KECIL = {"a": "a_kecil", "buka": "a_kecil", "a_kecil": "m", "o": "u", "e": "i"}

def baca_suara(path, mulai=0.0, selesai=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(mulai)]
    if selesai is not None: cmd += ["-t", str(selesai - mulai)]
    cmd += ["-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def _pita(x, lo=250.0, hi=3500.0):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1.0 / SR); X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x))

def keras(sinyal, fps=30):
    b = _pita(sinyal); n = int(len(sinyal) / SR * fps) + 1; jw = int(0.032 * SR); k = np.zeros(n)
    for i in range(n):
        c = int((i + 0.5) / fps * SR); s = b[max(0, c - jw // 2):c + jw // 2]
        if len(s) >= jw // 2: k[i] = math.sqrt(float(np.mean(s * s)))
    p = np.percentile(k[k > 0], 95) if np.any(k > 0) else 1.0
    return np.clip(k / max(p, 1e-6), 0, 1.2)

def suku_kata(teks):
    hasil = []
    for kata in teks.lower().replace("-", " ").split():
        kata = "".join(c for c in kata if c.isalpha())
        kata = kata.replace("ng", "N").replace("ny", "Y").replace("kh", "K").replace("sy", "S")
        i, n = 0, len(kata); bagian = []
        while i < n:
            j = i
            while j < n and kata[j] not in VOKAL: j += 1
            if j >= n:
                if bagian:
                    a, v, e = bagian[-1]; bagian[-1] = (a, v, e + kata[i:])
                break
            awal, v = kata[i:j], kata[j]; k = j + 1
            if k < n and kata[j:k + 1] in ("ai", "au", "oi") and (k + 1 >= n or kata[k + 1] not in VOKAL): k += 1
            bagian.append((awal, v, "")); i = k
        for b in range(len(bagian) - 1):
            a2 = bagian[b + 1][0]
            if len(a2) > 1:
                a, v, e = bagian[b]; bagian[b] = (a, v, e + a2[:-1]); bagian[b + 1] = (a2[-1], bagian[b + 1][1], bagian[b + 1][2])
        hasil.extend(bagian)
    return hasil

def jadwal_dari_teks(kr, teks, ambang=0.12):
    n = len(kr); sk = suku_kata(teks)
    h = np.convolve(kr, [0.25, 0.5, 0.25], "same"); bersuara = h >= ambang
    massa = np.cumsum(np.where(bersuara, h, 0.0))
    if massa[-1] <= 0 or not sk: return [None] * n
    puncak = [i for i in range(1, n - 1) if bersuara[i] and h[i] >= h[i - 1] and h[i] >= h[i + 1]]
    pusat = []
    for q in range(len(sk)):
        target = (q + 0.5) / len(sk) * massa[-1]; c = int(np.searchsorted(massa, target))
        dekat = [p for p in puncak if abs(p - c) <= 3]
        if dekat: c = min(dekat, key=lambda p: abs(p - c))
        if pusat and c <= pusat[-1]: c = pusat[-1] + 1
        pusat.append(min(c, n - 1))
    bentuk = [None] * n
    for q, (awal, v, akhir) in enumerate(sk):
        c = pusat[q]
        kiri = (pusat[q - 1] + c) // 2 + 1 if q else c - 3
        kanan = (c + pusat[q + 1]) // 2 if q + 1 < len(sk) else c + 3
        if v == "a": rupa = "a" if h[c] > 0.6 else ("buka" if h[c] > 0.33 else "a_kecil")
        elif v == "o": rupa = "o" if h[c] > 0.35 else "u"
        else: rupa = v
        for f in range(max(0, kiri), min(n, kanan + 1)):
            if bersuara[f] or abs(f - c) <= 1: bentuk[f] = rupa
        if awal and awal[-1] not in LABIAL and q and 0 <= kiri < n: bentuk[kiri] = KECIL.get(rupa, rupa)
        if awal and awal[-1] in LABIAL:
            f = max(0, kiri); bentuk[f] = "m"
            if kanan - kiri >= 5 and f + 1 < n: bentuk[f + 1] = "m"
    for i in range(n):
        if bentuk[i] is None:
            if any(b is not None for b in bentuk[max(0, i - 4):i]) and any(b is not None for b in bentuk[i + 1:i + 5]): bentuk[i] = "m"
    return bentuk
