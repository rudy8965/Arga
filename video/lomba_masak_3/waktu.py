"""Waktu tiap shot Lomba Masak bagian 3 (30 fps, tamat).

Kalau vo/vo_kata.json sudah ada (VO per tokoh ElevenLabs), panjang shot = jeda awal + panjang VO + jeda akhir, paling
pendek 4 detik. Sebelum VO jadi (untuk still), panjang diperkirakan dari jumlah kata.
Narator dan Arga: Angkasa. Kak Nayla: Shamalia. Abah: Dewasko. Bunda: Dhea. Pak RT: Si Ulik.
"""
import json
from pathlib import Path

FPS = 30
FOLDER_VO = Path(__file__).resolve().parent / "vo"
VO_GABUNG = Path(__file__).resolve().parent / "vo.wav"

# (kode, penutur, teks VO) ; penutur None = narator Arga, "-" = tanpa suara
SHOT = [
    ("1", None, "Kak Nayla memegang selembar kertas kusam dengan gambar bintang di pojoknya."),
    ("2", "nayla", "Surat dari kamu, tujuh tahun lalu. Untuk kamu yang sekarang."),
    ("3", None, "Waktu kelas dua SD, guruku menyuruh kami menulis surat untuk diri sendiri tujuh tahun lagi."),
    ("4", "nayla", "Arga yang sudah besar, kompor Bunda sering mati. Kamu harus ikut lomba masak, terus menang, terus kompornya buat Bunda."),
    ("5", "nayla", "Uangnya pakai celengan ayam. Jangan lupa. Janji."),
    ("6", None, "Di bawahnya, aku kecil menggambar formulir lomba sendiri. Itu halaman yang sobek dari buku tulisku."),
    ("7", "nayla", "Yang janji kamu. Aku cuma jadi tukang pos."),
    ("8", None, "Malam tahun baru, lapangan RT penuh warga dan lampu warna-warni."),
    ("9", "pak_rt", "Peserta nomor tujuh, waktunya tiga puluh menit!"),
    ("10", None, "Aku memasak satu-satunya menu yang kulatih: nasi goreng."),
    ("11", "abah", "Garamnya sedikit saja, Ga!"),
    ("12", None, "Bagian bawahnya tetap sedikit gosong."),
    ("13", "pak_rt", "Juara satu... Bu Wati, dengan rendangnya!"),
    ("14", None, "Aku tidak menang. Kompornya tidak jadi pulang ke rumah kami."),
    ("15", None, "Aku membawa piring nasi gorengku pulang, pelan-pelan."),
    ("16", None, "Bunda sedang menunggu di teras."),
    ("17", "arga", "Maaf, Bun. Kompornya nggak dapat."),
    ("18", None, "Bunda mengambil sendok dan makan nasi goreng gosong itu sampai habis."),
    ("19", "bunda", "Ini masakan pertama yang kamu buat untuk Bunda."),
    ("20", "bunda", "Enak."),
    ("21", None, "Tepat tengah malam, kembang api pecah di atas rumah kami."),
    ("22", None, "Aku mengambil kertas baru dan menulis surat lagi."),
    ("23", None, "Untuk Arga satu tahun lagi."),
    ("24", None, "Kompornya belum. Tahun depan, latihan lebih lama."),
    ("akhir", "-", ""),
]
LAMA_KHUSUS = {"akhir": 4.0}
JEDA_AWAL = 0.35
JEDA_AKHIR = {"5": 1.0, "7": 1.0, "13": 1.2, "14": 1.2, "17": 1.0, "19": 0.8, "20": 1.8, "21": 1.6, "24": 2.0}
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
                # jangan lebih dari 16 huruf sebaris, supaya subtitle tidak terpotong di tepi layar
                if len(" ".join(w["text"] for w in grup + [kata[i + len(grup)]])) > 16:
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
