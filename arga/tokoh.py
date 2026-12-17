"""Perakit tokoh mainan balok: kepala kotak besar, badan kotak, tangan bulat.

Bentuk rambut, baju dan aksesori diberikan oleh file tokoh di folder video,
jadi setiap video punya tokoh buatan baru. Hierarki:
  akar (di lantai) > pinggul > badan > leher > kepala (wajah, rambut)
                              badan > bahu_L / bahu_R > tangan
"""
from pathlib import Path
import bpy
from . import bentuk as B
from . import bahan as M
from . import wajah as W


def _rgb(hex_, a=255):
    h = hex_.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class Tokoh:
    def __init__(self, nama, spek, folder_wajah, koleksi_garis, koleksi_tanpa_garis):
        self.nama = nama
        self.spek = spek
        self.kol = koleksi_garis
        self.kol_tg = koleksi_tanpa_garis
        s = spek
        kulit_hex = s["kulit"]
        self.bahan_kulit = M.polos(f"{nama}_kulit", kulit_hex, kasar=0.5, sss=0.04)
        kw, kd, kh = s.get("kepala", (0.56, 0.48, 0.5))
        self.ukuran_kepala = (kw, kd, kh)
        tinggi_kaki = s.get("tinggi_kaki", 0.32)
        bw, bd, bh = s.get("badan", (0.5, 0.32, 0.44))
        self.ukuran_badan = (bw, bd, bh)

        self.akar = B.kosong(f"{nama}_akar", koleksi=self.kol)
        self.pinggul = B.kosong(f"{nama}_pinggul", (0, 0, tinggi_kaki), self.akar, self.kol)
        self.badan = B.kosong(f"{nama}_badan", (0, 0, 0), self.pinggul, self.kol)
        self.leher = B.kosong(f"{nama}_leher", (0, 0, bh + 0.02), self.badan, self.kol)
        self.kepala = B.kosong(f"{nama}_kepala", (0, 0, 0.0), self.leher, self.kol)

        # badan & celana
        bahan_baju = s["baju"](self) if callable(s["baju"]) else M.polos(f"{nama}_baju", s["baju"], 0.75)
        self.bahan_baju = bahan_baju
        self.dada = B.kotak_uv(f"{nama}_dada", (bw, bd, bh), (0, 0, bh / 2 + 0.02), bahan_baju, self.badan, self.kol, tumpul=0.07)
        if s.get("lancip_badan"):
            for v in self.dada.data.vertices:
                if v.co.z > 0:
                    v.co.x *= s["lancip_badan"]
        bahan_celana = s["celana"](self) if callable(s["celana"]) else M.polos(f"{nama}_celana", s["celana"], 0.8)
        self.bahan_celana = bahan_celana
        if s.get("sarung"):
            # sarung / rok panjang menutup kaki
            B.kotak_uv(f"{nama}_sarung", (bw * 0.96, bd * 0.98, tinggi_kaki + 0.08), (0, 0, -tinggi_kaki / 2 + 0.03),
                       bahan_celana, self.pinggul, self.kol, tumpul=0.06)
        else:
            B.kotak(f"{nama}_celana_atas", (bw * 0.94, bd * 0.94, 0.12), (0, 0, 0.0), 0.05, bahan=bahan_celana, induk=self.pinggul, koleksi=self.kol)
            for sisi in (-1, 1):
                B.kotak(f"{nama}_paha_{sisi}", (bw * 0.36, bd * 0.8, tinggi_kaki * 0.62), (sisi * bw * 0.22, 0, -tinggi_kaki * 0.34), 0.045,
                        bahan=bahan_celana, induk=self.pinggul, koleksi=self.kol)
                B.kotak(f"{nama}_betis_{sisi}", (bw * 0.28, bd * 0.6, tinggi_kaki * 0.3), (sisi * bw * 0.22, 0, -tinggi_kaki * 0.72), 0.04,
                        bahan=bahan_celana if s.get("celana_panjang") else self.bahan_kulit, induk=self.pinggul, koleksi=self.kol)
        bahan_sepatu = M.polos(f"{nama}_sepatu", s.get("sepatu", "#f2f2ee"), 0.5)
        for sisi in (-1, 1):
            B.kotak(f"{nama}_sepatu_{sisi}", (bw * 0.36, bd * 0.95, 0.09), (sisi * bw * 0.22, -0.04, -tinggi_kaki + 0.045), 0.04,
                    bahan=bahan_sepatu, induk=self.pinggul, koleksi=self.kol)

        # lengan
        lengan_baju = s.get("lengan_panjang", False)
        self.bahu = {}
        for sisi, kode in ((-1, "L"), (1, "R")):
            bahu = B.kosong(f"{nama}_bahu_{kode}", (sisi * (bw / 2 + 0.065), 0, bh - 0.05), self.badan, self.kol)
            self.bahu[kode] = bahu
            B.kotak(f"{nama}_lengan_baju_{kode}", (0.15, 0.15, 0.17 if not lengan_baju else 0.27),
                    (0, 0, -0.06 if not lengan_baju else -0.11), 0.05, bahan=bahan_baju, induk=bahu, koleksi=self.kol)
            if not lengan_baju:
                B.kotak(f"{nama}_lengan_{kode}", (0.11, 0.11, 0.14), (0, 0, -0.19), 0.04, bahan=self.bahan_kulit, induk=bahu, koleksi=self.kol)
            tangan = B.bola(f"{nama}_tangan_{kode}", 0.085, (0, -0.01, -0.3), (1.05, 0.95, 1.1), self.bahan_kulit, bahu, self.kol)
            B.bola(f"{nama}_jempol_{kode}", 0.035, (-sisi * 0.07, -0.05, -0.27), (1, 1, 1.3), self.bahan_kulit, bahu, self.kol)

        # kepala
        B.kotak(f"{nama}_kepala_bentuk", (kw, kd, kh), (0, 0, kh / 2 + 0.02), s.get("tumpul_kepala", 0.1), 6,
                bahan=self.bahan_kulit, induk=self.kepala, koleksi=self.kol, lancip=s.get("lancip_kepala", 1.04))
        self.pusat_wajah = (0, -kd / 2, kh / 2 + 0.02)

        # wajah
        gaya = dict(s.get("wajah", {}))
        gaya["kulit_rgb"] = _rgb(kulit_hex)
        gambar = W.buat_semua(Path(folder_wajah), nama, gaya)
        self.ukuran_wajah = kw * 0.98
        lapis = self.tempel_wajah
        self.pipi = lapis("pipi", gambar["pipi"], 0.002)
        self.lapis_mata = {k: lapis(f"mata_{k}", p, 0.005) for k, p in gambar["mata"].items()}
        self.lapis_mulut = {k: lapis(f"mulut_{k}", p, 0.004) for k, p in gambar["mulut"].items()}

        # rambut dan aksesori khas tokoh (dari file video)
        if s.get("rambut"):
            s["rambut"](self)
        if s.get("aksesori"):
            s["aksesori"](self)

        self.jadwal_mata = {}
        self.jadwal_mulut = {}

    def tempel_wajah(self, label, path, dy=0.006):
        """Lapisan wajah harus berbeda jarak (pipi 2 mm, mulut 4 mm, mata 5 mm, kacamata 8 mm),
        karena dua bidang transparan yang berimpit membuat salah satunya hilang di Cycles.

        Tempel gambar (PNG transparan, 1024 persegi, tata letak sama dengan wajah) di depan kepala."""
        kw, kd, kh = self.ukuran_kepala
        m = M.gambar(f"{self.nama}_{label}", path, kasar=0.6, alpha=True)
        ob = B.bidang(f"{self.nama}_{label}", self.ukuran_wajah, self.ukuran_wajah,
                      (0, -kd / 2 - dy, kh / 2 + 0.02), (0, 0, 0), m, self.kepala, self.kol_tg)
        ob.visible_shadow = False
        return ob

    # bantuan untuk file tokoh di folder video
    def bagian(self, nama, ukuran, lokasi, bahan, tumpul=0.04, induk=None, lancip=1.0):
        return B.kotak(f"{self.nama}_{nama}", ukuran, lokasi, tumpul, 5, bahan=bahan,
                       induk=induk or self.kepala, koleksi=self.kol, lancip=lancip)

    def bulat(self, nama, jari, lokasi, bahan, skala=(1, 1, 1), induk=None):
        return B.bola(f"{self.nama}_{nama}", jari, lokasi, skala, bahan, induk or self.kepala, self.kol)

    def taruh(self, x, y, z=0.0, putar_z=0.0, skala=1.0):
        self.akar.location = (x, y, z)
        self.akar.rotation_euler = (0, 0, putar_z)
        self.akar.scale = (skala, skala, skala)
        return self
