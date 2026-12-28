"""Waktu tiap shot Lomba Masak bagian 2 (30 fps).

Kalau vo/vo_kata.json sudah ada (VO per tokoh ElevenLabs), panjang shot = jeda awal + panjang VO + jeda akhir, paling
pendek 4 detik. Sebelum VO jadi (untuk still), panjang diperkirakan dari jumlah kata.
Narator dan Arga: Angkasa. Kak Nayla: Shamalia. Abah: Dewasko. Bunda: Dhea.
"""
import json
from pathlib import Path

FPS = 30
FOLDER_VO = Path(__file__).resolve().parent / "vo"
VO_GABUNG = Path(__file__).resolve().parent / "vo.wav"

# (kode, penutur, teks VO) ; penutur None = narator Arga, "-" = tanpa suara
SHOT = [
    ("1", None, "Tiga hari sebelum lomba, aku masih belum tahu kapan aku menulis formulir itu."),
    ("2", None, "Jadi aku memutuskan latihan dulu, sambil menyelidiki."),
    ("3", "abah", "Latihan pertama: telur ceplok. Paling gampang."),
    ("4", None, "Telurnya menempel di wajan. Abah tetap memakannya. Abah tersedak."),
    ("5", "nayla", "Latihan kedua: nasi goreng. Garamnya sedikit saja."),
    ("6", "abah", "Ini nasi goreng atau air laut, Ga?"),
    ("7", None, "Di tengah latihan, aku teringat koin lima ratusan itu."),
    ("8", None, "Dulu aku punya celengan ayam, isinya cuma koin lima ratusan."),
    ("9", "bunda", "Celenganmu? Bunda simpan di gudang, di kardus barang-barangmu waktu SD."),
    ("10", "bunda", "Minggu lalu Kak Nayla yang membereskan gudang."),
    ("11", None, "Aku menatap Kak Nayla. Kak Nayla tiba-tiba sibuk mencuci piring yang sudah bersih."),
    ("12", "nayla", "Aku cuma beres-beres. Nggak buka apa-apa."),
    ("13", None, "Malam itu aku menyelinap ke gudang."),
    ("14", None, "Kardus bertuliskan Barang Arga SD sudah terbuka."),
    ("15", None, "Celengan ayamku ada di dalamnya. Lubang bawahnya terbuka, dan isinya kosong."),
    ("16", None, "Di bawah celengan, ada buku tulis kelas dua."),
    ("17", None, "Satu halamannya sobek rapi, tepat di tengah."),
    ("18", None, "Lalu aku menemukan sebuah amplop cokelat."),
    ("19", None, "Di depannya tertulis, dengan huruf R terbalik: Dibuka tujuh tahun lagi."),
    ("20", None, "Amplop itu sudah dibuka."),
    ("21", None, "Dan isinya hilang."),
    ("22", "nayla", "Kamu nyari ini, Ga?"),
    ("akhir", "-", ""),
]
LAMA_KHUSUS = {"akhir": 3.0}
JEDA_AWAL = 0.35
JEDA_AKHIR = {"4": 1.0, "6": 1.0, "12": 1.0, "21": 1.4, "22": 1.6}
MIN_SHOT = 4.0

KATA = json.loads((FOLDER_VO / "vo_kata.json").read_text()) if (FOLDER_VO / "vo_kata.json").exists() else {}


def _lama(kode, teks):
    if kode in LAMA_KHUSUS:
        return LAMA_KHUSUS[kode]
    if kode in KATA:
        d = KATA[kode]["durasi"]
    else:
        d = len(teks.split()) / 2.5 + 0.3
    return max(MIN_SHOT, JEDA_AWAL + d + JEDA_AKHIR.get(kode, 0.6))


S = {}
_f = 1
for _k, _p, _t in SHOT:
    _n = int(round(_lama(_k, _t) * FPS))
    S[_k] = (_f, _f + _n - 1)
    _f += _n
AKHIR = _f - 1
PENUTUR = {k: p for k, p, _ in SHOT}
TEKS = {k: t for k, _, t in SHOT}
PUDAR0 = S["akhir"][0]
PUDAR1 = PUDAR0 + 20


def detik(f):
    return (f - 1) / FPS


def mulai_vo(kode):
    """Detik video saat VO kalimat ini mulai."""
    return detik(S[kode][0]) + JEDA_AWAL


# ucapan tokoh di layar (untuk mulut sinkron): (siapa, t0, t1, teks) dalam detik video
UCAPAN = [(p, mulai_vo(k), mulai_vo(k) + KATA[k]["durasi"], t) for k, p, t in SHOT if p not in (None, "-") and k in KATA]


def _lebar_subtitle(teks):
    """Lebar subtitle (huruf besar, termasuk garis tepi) dibanding lebar layar, dengan huruf yang sama seperti hamparan.py."""
    from PIL import ImageFont
    w = 1080
    uk = int(w * 0.085)
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "font" / "Oswald-Bold.woff"), uk)
    return (f.getlength(teks.upper()) + 2 * max(3, uk // 8)) / w


def potongan_subtitle(maks_kata=3):
    """[(f0, f1, teks, penutur)]: subtitle 1-3 kata mengikuti waktu kata VO. penutur None = narator."""
    hasil = []
    for k, p, t in SHOT:
        if k not in KATA:
            continue
        kata = [w for w in KATA[k]["kata"] if w.get("type", "word") == "word"]
        t0 = mulai_vo(k)
        i = 0
        while i < len(kata):
            grup = [kata[i]]
            while len(grup) < maks_kata and i + len(grup) < len(kata):
                if grup[-1]["text"].rstrip().endswith((".", ",", "?", "!", "...")):
                    break
                # jangan sampai lebih lebar dari layar, supaya subtitle tidak terpotong di tepi
                if _lebar_subtitle(" ".join(w["text"] for w in grup + [kata[i + len(grup)]])) > 0.9:
                    break
                grup.append(kata[i + len(grup)])
            f0 = int(round((t0 + grup[0]["start"]) * FPS)) + 1
            f1 = int(round((t0 + grup[-1]["end"]) * FPS)) + 1
            teks = " ".join(w["text"] for w in grup).rstrip(",.")
            hasil.append([f0, min(f1, S[k][1]), teks, None if p is None else p, S[k][1]])
            i += len(grup)
    # tiap potongan bertahan sampai potongan berikutnya (paling lama 0,6 detik setelah kata terakhir), tidak lewat shot
    for j, h in enumerate(hasil):
        nxt = hasil[j + 1][0] - 1 if j + 1 < len(hasil) else h[1] + 18
        h[1] = min(max(h[1], min(nxt, h[1] + 18)), h[4])
    return [tuple(h[:4]) for h in hasil]


def tengah(kode, x=0.6):
    f0, f1 = S[kode]
    return int(f0 + (f1 - f0) * x)
