"""Klip uji mesin game: 280 frame 30 fps (9,3 detik)."""
import json
from pathlib import Path

FPS = 30
AKHIR = 280
VO = Path(__file__).parent / "vo"
# (frame mulai, file, tokoh, teks) — rekaman uji dari Lomba Masak bagian 1
UCAPAN = [(106, "vo_09.mp3", "arga", "Masak... air, Bu."),
          (170, "vo_16.mp3", "bunda", "Ikut saja, Ga. Siapa tahu kamu berbakat.")]
KATA = json.loads((Path(__file__).parent / "vo" / "vo_kata.json").read_text())


def potongan_subtitle(maks=3):
    """Subtitle 1-3 kata mengikuti waktu kata VO: [(f0, f1, teks, tokoh)]."""
    hasil = []
    for f0, file, siapa, _ in UCAPAN:
        kata = KATA[file]
        for i in range(0, len(kata), maks):
            k = kata[i:i + maks]
            a = f0 + int(k[0]["start"] * FPS); b = f0 + int(k[-1]["end"] * FPS)
            hasil.append((a, b, " ".join(x["text"] for x in k), siapa))
    return hasil
