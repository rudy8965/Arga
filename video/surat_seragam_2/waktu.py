"""Waktu "Surat di Saku Seragam" Bagian 2, dari VO ElevenLabs Xb (suara Angkasa, 103,39 detik).

Waktu tiap kata diambil dari transkrip otomatis (faster-whisper, GitHub Actions, cabang claude/vo-surat-seragam-2)
yang disimpan di kata_vo.json. Kata di naskah dicocokkan satu per satu dengan kata transkrip (239 kata, semua cocok;
"5" = "Lima", "28" = "dua puluh delapan", "Nailah" = "Nayla", "gabis" = "gadis").
"""
import json
import re
from pathlib import Path

FPS = 30
VO_DETIK = 103.39
FOLDER = Path(__file__).resolve().parent


def F(detik):
    """Detik video -> nomor frame (mulai 1)."""
    return int(round(detik * FPS)) + 1


# akhir: setelah VO selesai, adegan telur ditahan sebentar lalu layar memudar hitam (permintaan Xb),
# kemudian tulisan "Bersambung" di layar hitam (ditambahkan saat perakitan, tidak dirender)
PUDAR0 = F(103.55)
PUDAR1 = PUDAR0 + 30
AKHIR = PUDAR1                 # frame terakhir yang dirender
AKHIR_VIDEO = PUDAR1 + 81      # + 2,7 detik "Bersambung"

# naskah_vo.txt, bukan naskah.txt, supaya push tidak memicu workflow voice-over
NASKAH = [b.strip() for b in (FOLDER / "naskah_vo.txt").read_text(encoding="utf-8").splitlines() if b.strip()]

# siapa yang mengucapkan bagian berkutip di tiap kalimat
PEMBICARA = {3: "abah", 5: "abah", 7: "bunda", 8: "abah", 13: "abah", 14: "nayla", 15: "abah", 19: "bunda",
             20: "abah", 22: "bunda", 23: "bunda", 24: "abah", 25: "bunda"}


def _kata():
    mentah = json.loads((FOLDER / "kata_vo.json").read_text(encoding="utf-8"))
    gabung = []
    for k, a, b in mentah:
        if k.startswith("-") and gabung:
            gabung[-1] = (gabung[-1][0] + k, gabung[-1][1], b)
        else:
            gabung.append((k, a, b))
    hasil = []   # per kalimat: daftar (kata, mulai, selesai, pembicara atau None)
    i = 0
    for n, kal in enumerate(NASKAH, 1):
        s = kal.replace("dua puluh delapan", "dua_puluh_delapan").replace("...", " ")
        tok = [t for t in re.split(r"\s+", s) if t and t != '"']
        daftar = []
        kutip = False
        for t, (_, a, b) in zip(tok, gabung[i:i + len(tok)]):
            buka = t.startswith('"')
            if buka:
                kutip = True
            siapa = PEMBICARA.get(n) if kutip else None
            if t.rstrip(".,?!").endswith('"') or t.endswith('"'):
                kutip = False
            bersih = t.replace('"', "").replace("_", " ")
            daftar.append((bersih, a, b, siapa))
        i += len(tok)
        hasil.append(daftar)
    return hasil


KATA = _kata()                    # KATA[n-1] = kata kalimat n
KALIMAT = [(d[0][1], d[-1][2]) for d in KATA]


def mulai(n):
    return KALIMAT[n - 1][0]


def kata(n, urutan):
    """(mulai, selesai) kata ke-urutan (mulai 0) di kalimat n."""
    k = KATA[n - 1][urutan]
    return k[1], k[2]


def ucapan():
    """Bagian berkutip: (tokoh, detik mulai, detik selesai, teks) untuk sinkron bibir."""
    out = []
    for n, daftar in enumerate(KATA, 1):
        blok = []
        for k in daftar + [(None, 0, 0, None)]:
            if k[3] and (not blok or blok[-1][3] == k[3]) and not (blok and k[1] - blok[-1][2] > 0.45):
                blok.append(k)
                continue
            if blok:
                out.append((blok[0][3], blok[0][1], blok[-1][2], " ".join(b[0] for b in blok)))
                blok = []
            if k[3]:
                blok.append(k)
    return out


UCAPAN = ucapan()


def potongan_subtitle():
    """Subtitle gaya kacaurus: potongan maks 3 kata (20 huruf), berganti mengikuti kata yang diucapkan.
    (frame mulai, frame akhir, teks, pembicara)."""
    pot = []
    for daftar in KATA:
        kini = []
        for k in daftar:
            teks = " ".join(x[0] for x in kini + [k])
            putus = kini and (len(kini) >= 3 or len(teks) > 20 or kini[-1][3] != k[3]
                              or kini[-1][0][-1] in ".?!" or (kini[-1][0][-1] == "," and len(kini) >= 2))
            if putus:
                pot.append(kini)
                kini = []
            kini.append(k)
        if kini:
            pot.append(kini)
    out = []
    for i, p in enumerate(pot):
        a = p[0][1]
        b = p[-1][2] + 0.45
        if i + 1 < len(pot):
            b = min(b, pot[i + 1][0][1]) if pot[i + 1][0][1] - p[-1][2] < 0.8 else b
        teks = " ".join(k[0] for k in p).rstrip(",")
        out.append((F(a), F(b) - 1, teks.upper(), p[0][3]))
    return out


# daftar shot sesuai storyboard (kode, detik mulai). Setiap frasa narasi punya shot sendiri.
SHOT = [
    ("1a", 0.0), ("1b", 2.10), ("2a", 4.16), ("2b", 6.32), ("3a", 8.08), ("3b", 9.90), ("4a", 14.18), ("4b", 15.72),
    ("5a", 17.78), ("5b", 20.30), ("6a", 22.66), ("6b", 24.74), ("7", 25.82), ("8a", 28.54), ("8b", 30.64),
    ("9a", 32.08), ("9b", 34.60), ("10a", 36.66), ("10b", 38.34), ("11a", 40.28), ("11b", 42.54), ("12a", 43.66),
    ("12b", 44.96), ("13a", 46.94), ("13b", 50.26), ("14a", 53.28), ("14b", 54.82), ("15a", 57.24), ("15b", 59.56),
    ("15c", 61.64), ("16a", 63.26), ("16b", 64.84), ("17a", 67.24), ("17b", 68.46), ("17c", 70.42), ("18", 71.86),
    ("19a", 73.84), ("19b", 76.26), ("20a", 77.72), ("20b", 79.24), ("21a", 81.28), ("21b", 83.18), ("22a", 84.20),
    ("22b", 85.84), ("23a", 87.24), ("23b", 88.42), ("24a", 90.52), ("24b", 91.94), ("25a", 93.50), ("25b", 95.00),
    ("25c", 96.64), ("26a", 97.92), ("26b", 99.68), ("27a", 101.38), ("27b", 102.26),
]
S = {}
for _i, (_k, _t) in enumerate(SHOT):
    S[_k] = (F(_t), (F(SHOT[_i + 1][1]) - 1) if _i + 1 < len(SHOT) else AKHIR)

# shot kilas balik 1998: diwarnai sepia saat perakitan (8b memudar ke sepia di ujungnya)
KILAS_BALIK = ["9a", "9b", "10a", "10b", "11a", "11b", "12a", "12b", "13a", "13b", "15a", "15b", "23a", "23b", "25b"]
KHAYALAN = ["16b"]   # bayangan Arga di sekolah: tepi gambar buram dan terang

if __name__ == "__main__":
    print(len(SHOT), "shot, akhir frame", AKHIR, "video", AKHIR_VIDEO)
    for u in UCAPAN:
        print(u)
    for p in potongan_subtitle()[:12]:
        print(p)
