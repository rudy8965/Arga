"""Waktu "Mukaku Jadi Stiker WA" Bagian 2, dari VO ElevenLabs Xb (100,5 detik).

Waktu tiap kata diambil dari transkrip otomatis (faster-whisper, GitHub Actions, cabang claude/stiker-wa-2-video,
transkrip_vo.json). Kata naskah dicocokkan per huruf dengan transkrip (angka ditulis sebagai kata dulu), jadi
"keempat puluh delapan" = "ke 48", "WA RT" = "WART", "Nayla" = "Nailah" dan seterusnya tetap mendapat waktunya.
"""
import difflib
import json
import re
from pathlib import Path

FPS = 30
VO_DETIK = 100.5
FOLDER = Path(__file__).resolve().parent


def F(detik):
    """Detik video -> nomor frame (mulai 1)."""
    return int(round(detik * FPS)) + 1


NASKAH = [b.strip() for b in (FOLDER / "naskah_vo.txt").read_text(encoding="utf-8").splitlines() if b.strip()]

# siapa yang mengucapkan bagian berkutip di tiap kalimat (kutipan di kalimat 2, 9 dan 24 hanya tulisan, dibaca narator)
PEMBICARA = {3: "nayla", 4: "abah", 15: "abah", 21: "arga", 22: "bunda", 27: "bunda", 28: "bunda"}

ANGKA = {"3000": "tiga ribu", "2900": "dua ribu sembilan ratus", "1978": "seribu sembilan ratus tujuh puluh delapan",
         "48": "empat puluh delapan", " 1.": " satu.", "gak": "nggak"}


def _norm(s):
    s = " " + s.lower()
    for a, b in ANGKA.items():
        s = s.replace(a, b)
    return re.sub(r"[^a-z]", "", s.replace("nailah", "nayla"))


def _kata():
    mentah = json.loads((FOLDER / "transkrip_vo.json").read_text(encoding="utf-8"))["kata"]
    # aliran huruf transkrip, tiap huruf diberi waktu (dibagi rata di dalam katanya)
    huruf, waktu = [], []
    for k in mentah:
        n = _norm(k["kata"])
        a, b = k["mulai"], k["selesai"]
        # whisper sering menempelkan jeda di depan kata pertama sesudah diam: kata dibatasi paling lama 0,09 dtk/huruf
        a = max(a, b - max(0.25, 0.09 * len(n)))
        for i, c in enumerate(n):
            huruf.append(c)
            waktu.append((a + (b - a) * i / len(n), a + (b - a) * (i + 1) / len(n)))
    tr = "".join(huruf)
    nas_kata = []
    for n, kal in enumerate(NASKAH, 1):
        kutip = False
        for t in kal.split():
            if t.startswith('"'):
                kutip = True
            siapa = PEMBICARA.get(n) if kutip else None
            if t.rstrip(".,?!:").endswith('"'):
                kutip = False
            nas_kata.append((n, t.replace('"', ""), siapa))
    ns = "".join(_norm(t) for _, t, _ in nas_kata)
    peta = {}
    sm = difflib.SequenceMatcher(None, ns, tr, autojunk=False)
    for a, b, size in sm.get_matching_blocks():
        for i in range(size):
            peta[a + i] = b + i
    hasil = [[] for _ in NASKAH]
    pos = 0
    for n, t, siapa in nas_kata:
        m = len(_norm(t))
        idx = [peta[i] for i in range(pos, pos + m) if i in peta]
        pos += m
        if idx:
            a, b = waktu[min(idx)][0], waktu[max(idx)][1]
        else:
            a = b = None
        hasil[n - 1].append([t, a, b, siapa])
    # kata tanpa pasangan: diisi di antara tetangganya
    datar = [k for d in hasil for k in d]
    for i, k in enumerate(datar):
        if k[1] is None:
            kiri = next((datar[j][2] for j in range(i - 1, -1, -1) if datar[j][2] is not None), 0.0)
            kanan = next((datar[j][1] for j in range(i + 1, len(datar)) if datar[j][1] is not None), kiri + 0.3)
            k[1], k[2] = kiri, max(kiri + 0.05, min(kanan, kiri + 0.3))
    return [[tuple(k) for k in d] for d in hasil]


KATA = _kata()                    # KATA[n-1] = kata kalimat n: (kata, mulai, selesai, pembicara)
KALIMAT = [(d[0][1], d[-1][2]) for d in KATA]


def mulai(n):
    return KALIMAT[n - 1][0]


def kata(n, urutan):
    """(mulai, selesai) kata ke-urutan (mulai 0) di kalimat n."""
    k = KATA[n - 1][urutan]
    return k[1], k[2]


def ucapan():
    """Bagian berkutip yang diucapkan tokoh: (tokoh, detik mulai, detik selesai, teks) untuk sinkron bibir."""
    out = []
    for daftar in KATA:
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
    """Subtitle gaya kacaurus (sama dengan video Arga sebelumnya): potongan maks 3 kata (20 huruf), berganti mengikuti
    kata yang diucapkan. (frame mulai, frame akhir, teks, pembicara)."""
    pot = []
    for daftar in KATA:
        kini = []
        for k in daftar:
            teks = " ".join(x[0] for x in kini + [k])
            putus = kini and (len(kini) >= 3 or len(teks) > 20 or kini[-1][3] != k[3]
                              or kini[-1][0][-1] in ".?!:" or (kini[-1][0][-1] == "," and len(kini) >= 2))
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
        teks = " ".join(k[0] for k in p).rstrip(",:")
        out.append((F(a), F(b) - 1, teks.upper(), p[0][3]))
    return out


def _t(n, urutan=0, maju=0.12):
    return round(max(0.0, kata(n, urutan)[0] - maju), 2)


# daftar shot sesuai storyboard (kode, detik mulai). Setiap frasa narasi punya shot sendiri.
SHOT = [
    ("1a", 0.0), ("1b", _t(1, 1)), ("2a", _t(2, 0)), ("2b", _t(2, 5)), ("3", _t(3, 0)), ("4a", _t(4, 0)), ("4b", _t(4, 3)),
    ("5", _t(5, 0)), ("6a", _t(6, 0)), ("6b", _t(6, 4)), ("7", _t(7, 0)), ("8", _t(8, 0)), ("9a", _t(9, 0)), ("9b", _t(9, 4)),
    ("10a", _t(10, 0)), ("10b", _t(10, 4)), ("10c", round(kata(10, 11)[0] + 0.15, 2)), ("11", _t(11, 0)),
    ("12a", _t(12, 0)), ("12b", _t(12, 5)), ("13", _t(13, 0)), ("14", _t(14, 0)), ("15a", _t(15, 0)), ("15b", _t(15, 4)),
    ("16", _t(16, 0)), ("17a", _t(17, 0)), ("17b", _t(17, 8)), ("18a", _t(18, 0)), ("18b", _t(18, 5)), ("19", _t(19, 0)),
    ("20a", _t(20, 0)), ("20b", _t(20, 4)), ("21", _t(21, 0)), ("22a", _t(22, 0)), ("22b", _t(22, 3)), ("23a", _t(23, 0)),
    ("23b", _t(23, 5)), ("24", _t(24, 0)), ("25", _t(25, 0)), ("26a", _t(26, 0)), ("26b", _t(26, 3)), ("27", _t(27, 0)),
    ("28", _t(28, 0)),
]

# akhir: Bunda menahan senyum licik sebentar, layar memudar hitam, lalu tulisan "Bersambung" di layar hitam
# (ditambahkan saat perakitan, tidak dirender)
PUDAR0 = F(VO_DETIK + 1.2)
PUDAR1 = PUDAR0 + 30
AKHIR = PUDAR1                 # frame terakhir yang dirender
AKHIR_VIDEO = PUDAR1 + 81      # + 2,7 detik "Bersambung"

S = {}
for _i, (_k, _t0) in enumerate(SHOT):
    S[_k] = (F(_t0), (F(SHOT[_i + 1][1]) - 1) if _i + 1 < len(SHOT) else AKHIR)

if __name__ == "__main__":
    for n, d in enumerate(KATA, 1):
        print(n, " ".join(f"{k[0]}@{k[1]:.2f}" + (f"[{k[3]}]" if k[3] else "") for k in d))
    print(len(SHOT), "shot, akhir frame", AKHIR, "video", AKHIR_VIDEO)
    for k, (a, b) in S.items():
        print(k, a, b, round((b - a + 1) / FPS, 2))
    for u in UCAPAN:
        print(u)
