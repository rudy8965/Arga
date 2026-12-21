"""Hitung waktu tiap kalimat dan tiap kata dari VO bagian 3 (tanpa model, cukup numpy dan ffmpeg).

1. Jeda di rekaman dicari dari kerasnya suara tiap 10 ms.
2. Ke-28 kalimat naskah dibagikan ke potongan bicara di antara jeda dengan pemrograman dinamis,
   supaya lama tiap kalimat paling cocok dengan panjang hurufnya.
3. Di dalam kalimat, suku kata ditaruh di puncak suara (arga/mulut_sinkron.Ucapan), lalu waktu
   mulai tiap kata diambil dari suku kata pertamanya.

Hasil: waktu.json (dipakai adegan, subtitle dan suara latar).
Pakai: python -m video.surat_seragam_3.buat_waktu
"""
import json
import re
from pathlib import Path

import numpy as np

from arga import mulut_sinkron as MS

DIR = Path(__file__).resolve().parent


def _jeda(suara, ambang_db=-36.0, minimal=0.30):
    rms = suara.rms
    db = 20 * np.log10(rms + 1e-9)
    db = np.convolve(db, np.ones(5) / 5, "same")
    hop = MS.HOP
    q = db < ambang_db
    out, i, n = [], 0, len(q)
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]:
                j += 1
            if (j - i) * hop >= minimal:
                out.append((i * hop, j * hop))
            i = j
        else:
            i += 1
    bicara = np.where(db >= ambang_db)[0]
    return out, bicara[0] * hop, bicara[-1] * hop


def _bobot(s):
    return len(re.sub(r"[^A-Za-z0-9]", "", s)) + 6 * len(re.findall(r"[.,?!]", s))


def main():
    teks = [l.strip() for l in (DIR / "naskah_vo.txt").read_text().splitlines() if l.strip()]
    suara = MS.Suara(DIR / "vo.mp3")
    jeda, awal, akhir = _jeda(suara)
    seg, kini = [], awal
    for a, b in jeda:
        if a <= kini:
            kini = max(kini, b)
            continue
        seg.append((kini, a))
        kini = b
    if kini < akhir:
        seg.append((kini, akhir))
    w = [_bobot(s) for s in teks]
    laju = (seg[-1][1] - seg[0][0]) / sum(w)
    N, S = len(teks), len(seg)
    C = np.full((N + 1, S + 1), 1e18)
    P = np.zeros((N + 1, S + 1), int)
    C[0, 0] = 0
    for k in range(1, N + 1):
        for j in range(1, S + 1):
            for i in range(k - 1, j):
                if C[k - 1, i] >= 1e18:
                    continue
                d = seg[j - 1][1] - seg[i][0]
                c = C[k - 1, i] + ((d - w[k - 1] * laju) / (w[k - 1] * laju)) ** 2
                if c < C[k, j]:
                    C[k, j], P[k, j] = c, i
    batas, j = [], S
    for k in range(N, 0, -1):
        i = P[k, j]
        batas.append((seg[i][0], seg[j - 1][1]))
        j = i
    batas.reverse()
    hasil = []
    for no, ((t0, t1), s) in enumerate(zip(batas, teks), 1):
        u = MS.Ucapan(suara, "x", t0 - 0.03, t1 + 0.05, s)
        kata = s.replace('"', "").split()
        mulai = {}
        for su in u.suku:
            mulai.setdefault(su["kata"], su["mulai"] * MS.HOP)
        tk = [round(mulai.get(i, t0), 3) for i in range(len(kata))]
        for i in range(1, len(tk)):           # jaga urutan
            tk[i] = max(tk[i], tk[i - 1] + 0.05)
        hasil.append({"no": no, "mulai": round(t0, 3), "selesai": round(t1, 3), "teks": s,
                      "kata": [[k, t] for k, t in zip(kata, tk)]})
        print(f"{no:2d} {t0:6.2f}-{t1:6.2f} {s[:50]}")
    (DIR / "waktu.json").write_text(json.dumps({"durasi": round(suara.durasi, 3), "kalimat": hasil},
                                               ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
