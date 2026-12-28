"""Data wajah untuk mesin game: gambar wajah per keadaan (tokoh/kotak/wajah.py) dan jadwalnya per frame.

Folder video berisi wajah_game.py dengan fungsi jadwal() -> dict id_tokoh: Jadwal (atau (nama, Jadwal) bila id beda dari nama).
Hasil: build/<video>/wajah.json + build/<video>/wajah/*.png, dibaca oleh mesin_game/utama.js.
Pakai: python mesin_game/wajah_game.py <video>
"""
import importlib, json, os, random, shutil, sys
from pathlib import Path
import numpy as np

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "tokoh" / "kotak")); sys.path.insert(0, str(AKAR))
import wajah as WJ            # noqa: E402
import sinkron_kotak as SK    # noqa: E402


class Jadwal:
    """Ekspresi, kedip otomatis dan mulut per frame untuk satu tokoh (sama dengan gerak_kotak.Jadwal)."""
    def __init__(self, f0, f1, ekspresi="netral", seed=0):
        self.f0, self.f1 = f0, f1; n = f1 - f0 + 1
        self.eks = [ekspresi] * n; self.kedip = [False] * n; self.mulut = [None] * n; self.puncak = []
        rnd = random.Random(seed); f = f0 + rnd.randint(10, 40)
        while f < f1:
            for k in range(3):
                if f + k <= f1: self.kedip[f + k - f0] = True
            f += rnd.randint(70, 110)

    def ekspresi(self, f, nama):
        for j in range(max(0, f - self.f0), len(self.eks)): self.eks[j] = nama

    def kedip_di(self, f):
        for k in range(3):
            if 0 <= f + k - self.f0 < len(self.kedip): self.kedip[f + k - self.f0] = True

    def bicara(self, path_suara, f_mulai, teks, fps=30, maju=1):
        """Mulut dari suara + teks. Mengembalikan (puncak suara untuk angguk/gestur, panjang dalam frame)."""
        keras = SK.keras(SK.baca_suara(path_suara), fps)
        bentuk = SK.jadwal_dari_teks(keras, teks)
        for i, b in enumerate(bentuk):
            f = f_mulai + i - maju
            if self.f0 <= f <= self.f1: self.mulut[f - self.f0] = b or None
        h = np.convolve(keras, np.ones(3) / 3, "same"); puncak = []; akhir = -99
        for i in range(1, len(h) - 1):
            if h[i] > 0.75 and h[i] >= h[i - 1] and h[i] >= h[i + 1] and i - akhir > 9:
                puncak.append(f_mulai + i); akhir = i
        self.puncak += puncak
        return puncak, len(bentuk)


def tulis(video):
    mod = importlib.import_module(f"video.{video}.wajah_game")
    jadwal = mod.jadwal()
    keluar = AKAR / "build" / video; (keluar / "wajah").mkdir(parents=True, exist_ok=True)
    data = {"wajah": {}, "letak": {}, "puncak": {}}
    for id_, j in jadwal.items():
        nama, j = (j if isinstance(j, tuple) else (id_, j))
        data["letak"][nama] = WJ.letak(nama); data["puncak"][id_] = j.puncak
        for netral in ("netral",):
            shutil.copy(WJ.buat(nama, netral), keluar / "wajah" / f"{nama}_netral_0_diam.png")
        for i in range(len(j.eks)):
            m = j.mulut[i]; k = (nama, j.eks[i], j.kedip[i], m)
            kunci = f"{nama}_{k[1]}_{int(k[2])}_{m or 'diam'}"
            if not (keluar / "wajah" / f"{kunci}.png").exists():
                shutil.copy(WJ.buat(*k), keluar / "wajah" / f"{kunci}.png")
            data["wajah"].setdefault(str(j.f0 + i), {})[id_] = kunci
    (keluar / "wajah.json").write_text(json.dumps(data))
    print("wajah:", len(os.listdir(keluar / "wajah")), "gambar ->", keluar)


if __name__ == "__main__":
    tulis(sys.argv[1])
