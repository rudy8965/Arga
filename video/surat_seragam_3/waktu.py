"""Waktu video "Surat di Saku Seragam" bagian 3 (tamat): kalimat, kata, shot dan segmen.

Waktu kalimat dan kata dihitung dari VO Xb (ElevenLabs, 121 detik) oleh buat_waktu.py, disimpan di waktu.json.
Setiap shot dimulai tepat sebelum kata pertamanya terdengar. Satu segmen = beberapa shot berurutan di satu latar;
setiap segmen dibangun sebagai adegan Blender sendiri (lihat adegan.py).
"""
import json
from pathlib import Path

DIR = Path(__file__).resolve().parent
FPS = 30
DATA = json.loads((DIR / "waktu.json").read_text())
KALIMAT = DATA["kalimat"]
DURASI_VO = DATA["durasi"]
EKOR = 3.2                      # detik setelah VO: hening, memudar hitam, lalu "Tamat"
FRAME_AKHIR = int(round((DURASI_VO + EKOR) * FPS))
MAJU_POTONG = 0.10              # potongan shot sedikit mendahului kata


def F(detik):
    return int(round(detik * FPS)) + 1


def kata(no, i):
    """Detik mulai kata ke-i di kalimat no (1..28)."""
    return KALIMAT[no - 1]["kata"][i][1]


def kalimat(no):
    k = KALIMAT[no - 1]
    return k["mulai"], k["selesai"]


def rentang_kata(no, i0, i1=None):
    """(detik mulai kata i0, detik selesai kata i1) di kalimat no. i1=None: sampai akhir kalimat."""
    k = KALIMAT[no - 1]
    a = k["kata"][i0][1]
    if i1 is None or i1 >= len(k["kata"]) - 1:
        return a, k["selesai"]
    return a, k["kata"][i1 + 1][1] - 0.04


# (kode shot, latar, kalimat, indeks kata pembuka)
_SHOT = [
    ("1a", "makan", 1, 0), ("1b", "makan", 1, 5),
    ("2a", "makan", 2, 0), ("2b", "makan", 2, 3),
    ("3a", "makan", 3, 0), ("3b", "makan", 3, 3),
    ("4a", "kilas", 4, 0), ("4b", "kilas", 4, 6),
    ("5a", "makan", 5, 0), ("5b", "makan", 5, 2),
    ("6a", "kilas", 6, 0), ("6b", "kilas", 6, 3),
    ("7", "kilas", 7, 0),
    ("8a", "makan", 8, 0), ("8b", "makan", 8, 6),
    ("9a", "makan", 9, 0), ("9b", "montase", 9, 5),
    ("10a", "kantin", 10, 0), ("10b", "kantin", 10, 5), ("10c", "kantin", 10, 9),
    ("11a", "makan", 11, 0), ("11b", "makan", 11, 3),
    ("12a", "makan", 12, 0), ("12b", "makan", 12, 3),
    ("13a", "makan", 13, 0), ("13b", "makan", 13, 4),
    ("14a", "makan", 14, 0), ("14b", "makan", 14, 3),
    ("15a", "makan", 15, 0), ("15b", "makan", 15, 4),
    ("16a", "makan", 16, 0), ("16b", "makan", 16, 6),
    ("17", "makan", 17, 0),
    ("18a", "makan", 18, 0), ("18b", "makan", 18, 3),
    ("19a", "makan", 19, 0), ("19b", "kelas", 19, 8),
    ("20a", "makan", 20, 0), ("20b", "makan", 20, 5), ("20c", "makan", 20, 10),
    ("21a", "guru", 21, 0), ("21b", "guru", 21, 1),
    ("22a", "guru", 22, 0), ("22b", "guru", 22, 5),
    ("23a", "guru", 23, 0), ("23b", "guru", 23, 5), ("23c", "guru", 23, 11),
    ("24a", "guru", 24, 0), ("24b", "guru", 24, 8),
    ("25a", "halaman", 25, 0), ("25b", "halaman", 25, 1),
    ("26a", "halaman", 26, 0), ("26b", "halaman", 26, 8),
    ("27a", "halaman", 27, 0), ("27b", "halaman", 27, 7),
    ("28a", "halaman", 28, 0), ("28b", "makan", 28, 2),
]

SHOT = {}       # kode -> (frame mulai, frame akhir, latar)
URUTAN = []
for _i, (_k, _lt, _no, _w) in enumerate(_SHOT):
    _t = 0.0 if _i == 0 else kata(_no, _w) - MAJU_POTONG
    URUTAN.append((_k, F(_t), _lt))
for _i, (_k, _f, _lt) in enumerate(URUTAN):
    _akhir = URUTAN[_i + 1][1] - 1 if _i + 1 < len(URUTAN) else FRAME_AKHIR
    SHOT[_k] = (_f, _akhir, _lt)

# segmen: shot berurutan dengan latar sama
SEGMEN = []     # (nama, latar, frame mulai, frame akhir, [kode shot])
for _k, _f, _lt in URUTAN:
    if SEGMEN and SEGMEN[-1][1] == _lt:
        SEGMEN[-1][3] = SHOT[_k][1]
        SEGMEN[-1][4].append(_k)
    else:
        SEGMEN.append([f"{_lt}_{sum(1 for s in SEGMEN if s[1] == _lt) + 1}", _lt, _f, SHOT[_k][1], [_k]])
SEGMEN = [tuple(s) for s in SEGMEN]

# rentang frame yang diwarnai saat perakitan
SEPIA = [(s[2], s[3]) for s in SEGMEN if s[1] in ("kilas", "montase")]
KENANGAN = [(s[2], s[3]) for s in SEGMEN if s[1] == "kantin"]      # warna pudar hangat
KHAYALAN = [(s[2], s[3]) for s in SEGMEN if s[1] == "kelas"]        # tepi buram
F_PUDAR = F(DURASI_VO + 0.6)        # mulai memudar hitam
F_TAMAT = F(DURASI_VO + 1.4)        # tulisan Tamat muncul

# kalimat berkutip: (kalimat, indeks kata awal, indeks kata akhir, siapa)
UCAPAN = [
    (2, 3, None, "abah"),
    (3, 0, 0, "bunda"),
    (4, 0, None, "bunda"),
    (6, 0, None, "bunda"),
    (7, 0, None, "bunda"),
    (9, 0, None, "bunda"),
    (10, 0, None, "bunda"),
    (11, 3, None, "abah"),
    (12, 0, 0, "bunda"),
    (12, 3, None, "bunda"),
    (13, 4, None, "nayla"),
    (15, 4, None, "bunda"),
    (16, 6, None, "nayla"),
    (18, 3, None, "abah"),
    (20, 10, None, "bunda"),
    (23, 0, 4, "ratih"),
    (23, 11, None, "ratih"),
    (24, 8, None, "ratih"),
]

LABEL = {"abah": "ABAH", "bunda": "BUNDA", "nayla": "KAK NAYLA", "arga": "ARGA", "ratih": "BU RATIH"}


def ucapan_di(latar_frame0, latar_frame1):
    """Ucapan yang terdengar di rentang frame ini: [(siapa, detik0, detik1, teks)]."""
    out = []
    for no, i0, i1, siapa in UCAPAN:
        t0, t1 = rentang_kata(no, i0, i1)
        if F(t1) >= latar_frame0 and F(t0) <= latar_frame1:
            k = KALIMAT[no - 1]["kata"]
            akhir = len(k) - 1 if i1 is None else i1
            teks = " ".join(w for w, _ in k[i0:akhir + 1])
            out.append((siapa, t0, t1, teks))
    return out


if __name__ == "__main__":
    for s in SEGMEN:
        print(s[0], s[2], s[3], round((s[3] - s[2] + 1) / FPS, 2), s[4])
    print("akhir", FRAME_AKHIR)
