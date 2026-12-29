"""Raja Kegelapan Akan Mematikan Matahari, bagian 1 (29 Des 2026): daftar shot per kalimat, 30 fps.
VO satu narator (rekaman Xb, vo/narator.wav, 68,4 dtk) mulai di detik OFFSET. Shot berganti di jeda antar frasa.
shot.json: [kode, frame awal, frame akhir, kalimat ke-] dipakai juga oleh adegan_game.js. vo/kata.json: waktu tiap kata
(dari jeda suara + jumlah suku kata per frasa) untuk subtitle."""
import json
from pathlib import Path

D = Path(__file__).parent
FPS = 30
OFFSET = json.loads((D / "vo" / "kalimat.json").read_text())["offset"]
SHOT = [tuple(s) for s in json.loads((D / "shot.json").read_text())]
AKHIR = SHOT[-1][2]
PENUTUP = 3.5          # detik kartu BERSAMBUNG setelah frame terakhir
KATA = json.loads((D / "vo" / "kata.json").read_text())
VO = D / "vo" / "narator.wav"
# frame still per shot (untuk pratinjau)
KHUSUS = {"k1b": 0.75, "k2a": 0.6, "k7b": 0.8, "k9a": 0.9, "k13b": 0.8}
STILL = {k: int(a + (b - a) * KHUSUS.get(k, 0.6)) for k, a, b, _ in SHOT}


def shot_di(f):
    for s in SHOT:
        if s[1] <= f <= s[2]: return s[0]
    return SHOT[-1][0]


def potongan_subtitle(maks=3):
    """Subtitle 1-3 kata mengikuti waktu kata VO, berhenti di akhir frasa: [(f0, f1, teks)]."""
    hasil, buf = [], []
    for k in KATA:
        buf.append(k)
        if len(buf) == maks or k["text"][-1] in ",.!?":
            a = round((buf[0]["start"] + OFFSET) * FPS) + 1; b = round((buf[-1]["end"] + OFFSET) * FPS) + 1
            hasil.append((a, b, " ".join(x["text"] for x in buf).rstrip(",.")))
            buf = []
    return hasil
