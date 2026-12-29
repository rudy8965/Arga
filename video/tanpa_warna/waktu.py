"""Aku Lahir TANPA Sihir di Dunia Penyihir (29 Des 2026): 47 shot per frasa narasi, 30 fps.
VO satu narator (rekaman Xb, vo/narator.wav, 2:53) mulai di detik OFFSET. shot.json: [kode, awal, akhir] dipakai juga
oleh adegan_game.js. vo/kata.json: waktu tiap kata (dari jeda suara + suku kata per frasa) untuk subtitle."""
import json
from pathlib import Path

D = Path(__file__).parent
FPS = 30
OFFSET = json.loads((D / "vo" / "kalimat.json").read_text())["offset"]
SHOT = [tuple(s) for s in json.loads((D / "shot.json").read_text())]
AKHIR = SHOT[-1][2]
PENUTUP = 3.5          # detik kartu TAMAT
KATA = json.loads((D / "vo" / "kata.json").read_text())
VO = D / "vo" / "narator.wav"
KHUSUS = {"s02": 0.85, "s03": 0.8, "s04": 0.85, "s05": 0.75, "s23": 0.8, "s24": 0.55, "s26": 0.8, "s27": 0.85, "s28": 0.7,
          "s31": 0.8, "s32": 0.8, "s34": 0.9, "s36": 0.8, "s37": 0.8, "s38": 0.8, "s42": 0.85, "s43": 0.7, "s44": 0.75, "s46": 0.6}
STILL = {k: int(a + (b - a) * KHUSUS.get(k, 0.6)) for k, a, b in SHOT}
MAKS_HURUF = 17   # subtitle dipotong supaya tidak keluar tepi layar


def shot_di(f):
    for s in SHOT:
        if s[1] <= f <= s[2]: return s[0]
    return SHOT[-1][0]


def potongan_subtitle(maks=3):
    """Subtitle 1-3 kata, paling banyak MAKS_HURUF huruf, berhenti di akhir frasa: [(f0, f1, teks)]."""
    hasil, buf = [], []
    def keluar():
        a = round((buf[0]["start"] + OFFSET) * FPS) + 1; b = round((buf[-1]["end"] + OFFSET) * FPS) + 1
        hasil.append((a, b, " ".join(x["text"] for x in buf).rstrip(",.!?")))
    for k in KATA:
        if buf and len(" ".join(x["text"] for x in buf + [k]).rstrip(",.!?")) > MAKS_HURUF:
            keluar(); buf = []
        buf.append(k)
        if len(buf) == maks or k["text"][-1] in ",.!?":
            keluar(); buf = []
    if buf: keluar()
    return hasil
