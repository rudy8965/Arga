"""Latar baru Lomba Masak bagian 2: kamar Arga sore, dapur latihan sore, meja kilas balik celengan, halaman belakang
malam dan gudang kayu malam.

Semua model dibuat baru di file ini (tidak diambil dari video sebelumnya). Pembuat tekstur dan tulisan tangan anak
dipakai ulang dari video/lomba_masak_1/latar.py (hanya alat gambar, bukan adegan). Tiap latar berjauhan di sumbu X:
  kamar x=0, dapur x=40, kilas balik x=80, halaman belakang x=120, gudang x=160.
Tokoh tanpa putaran menghadap -Y; kamera umumnya di -Y menghadap +Y.
"""
import math
import random
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFilter

from arga import bentuk as B, bahan as M, render as R
from arga import prop_tulisan as PT
from video.lomba_masak_1 import latar as L1

r = math.radians
KAMAR_X, DAPUR_X, KILAS_X, HALAMAN_X, GUDANG_X = 0.0, 40.0, 80.0, 120.0, 160.0
tekstur_kayu, tekstur_ubin, tekstur_langit, tulisan_anak = L1.tekstur_kayu, L1.tekstur_ubin, L1.tekstur_langit, L1.tulisan_anak


def _tembok(nama, x0, kol, warna, lebar=6.0, dalam=5.0, tinggi=2.9, y_belakang=2.0, plafon=True):
    m = M.polos(f"{nama}_dinding", warna, kasar=0.85)
    B.kotak(f"{nama}_belakang", (lebar, 0.15, tinggi), (x0, y_belakang, tinggi / 2), 0.0, bahan=m, koleksi=kol)
    B.kotak(f"{nama}_kiri", (0.15, dalam, tinggi), (x0 - lebar / 2 + 0.3, y_belakang - dalam / 2, tinggi / 2), 0.0, bahan=m, koleksi=kol)
    B.kotak(f"{nama}_kanan", (0.15, dalam, tinggi), (x0 + lebar / 2 - 0.3, y_belakang - dalam / 2, tinggi / 2), 0.0, bahan=m, koleksi=kol)
    if plafon:
        B.kotak(f"{nama}_plafon", (lebar, dalam, 0.08), (x0, y_belakang - dalam / 2, tinggi + 0.02), 0.0,
                bahan=M.polos(f"{nama}_plafon", "#f4f1ea"), koleksi=kol)


def tekstur_seprai(folder):
    p = Path(folder) / "seprai_roket.png"
    im = Image.new("RGB", (512, 512), (70, 120, 190))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    for _ in range(40):
        x, y = rnd.randint(0, 512), rnd.randint(0, 512)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(250, 236, 140))
    for i in range(0, 512, 128):
        d.polygon([(i + 60, 40 + i // 3), (i + 80, 90 + i // 3), (i + 40, 90 + i // 3)], fill=(240, 90, 70))
    im.save(p)
    return p


# ------------------------------------------------------------------ 1. kamar Arga sore
def kamar(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = KAMAR_X
    L = {"goyang": []}
    lantai = M.gambar("lantai_kamar2", tekstur_kayu(folder, "lantai_kamar2", "#b58758"), kasar=0.6, ulang=(4, 4))
    B.lantai("lantai_kamar2", 6, 5, (x0, 0.5, 0), bahan=lantai, koleksi=kol_tg)
    _tembok("kamar2", x0, kol, "#bfe0d4")
    # kasur dengan seprai biru bintang, bantal, guling
    B.kotak("rangka_kasur2", (2.0, 1.1, 0.35), (x0 - 1.2, 1.35, 0.18), 0.04, bahan=M.polos("rangka_kasur2", "#8a5a34"), koleksi=kol)
    B.kotak("kasur2", (1.95, 1.05, 0.22), (x0 - 1.2, 1.35, 0.46), 0.08,
            bahan=M.gambar("seprai2", tekstur_seprai(folder), kasar=0.85, ulang=(2, 1)), koleksi=kol)
    B.kotak("bantal2", (0.55, 0.36, 0.14), (x0 - 1.9, 1.6, 0.64), 0.06, bahan=M.polos("bantal2", "#fbf6e8"), koleksi=kol)
    # meja belajar, lampu meja (sumber cahaya terlihat), poster, rak buku, jendela sore
    B.kotak("meja_belajar2", (1.2, 0.6, 0.06), (x0 + 1.3, 1.6, 0.76), 0.02, bahan=M.polos("meja_belajar2", "#e9d2a8"), koleksi=kol)
    for dx in (-0.55, 0.55):
        B.kotak(f"kaki_meja2_{dx}", (0.05, 0.55, 0.74), (x0 + 1.3 + dx, 1.6, 0.37), 0.01, bahan=M.polos("kaki_meja2", "#c9b088"), koleksi=kol)
    B.silinder("lampu_meja2_kaki", 0.07, 0.04, (x0 + 1.75, 1.7, 0.81), bahan=M.polos("lampu_meja2", "#f2c12e"), koleksi=kol, seg=16)
    B.silinder("lampu_meja2_tiang", 0.012, 0.35, (x0 + 1.75, 1.7, 0.98), bahan=M.polos("lampu_meja2", "#f2c12e"), koleksi=kol, seg=8)
    B.silinder("lampu_meja2_kap", 0.12, 0.12, (x0 + 1.7, 1.65, 1.18), jari_atas=0.05, bahan=M.polos("kap_meja2", "#f2c12e"), koleksi=kol, seg=16)
    B.bola("bohlam_meja2", 0.04, (x0 + 1.7, 1.65, 1.12), bahan=M.cahaya("bohlam_meja2", "#ffd89a", 10), koleksi=kol_tg, seg=12)
    R.lampu_titik("lampu_meja2", (x0 + 1.7, 1.6, 1.08), "#ffcf8a", watt=25, jari=0.05, koleksi=kol_tg)
    PT.kertas("poster_kamar2", "JADI\nASTRONOT!", folder / "prop", kol_tg, lokasi=(x0 + 0.1, 1.92, 1.75), lebar=0.55, tinggi=0.7,
              garis_buku=False, warna_kertas="#203a6a", tinta="#ffd84a")
    # kalender dinding: tanggal 31 dilingkari merah
    L["kalender"] = PT.kertas("kalender_kamar2", "DESEMBER\n31 (O)", folder / "prop", kol_tg, lokasi=(x0 + 1.3, 1.92, 1.6),
                              lebar=0.42, tinggi=0.5, garis_buku=False, warna_kertas="#ffffff", tinta="#c0262a")
    B.kotak("jendela_kamar2", (0.05, 1.0, 0.9), (x0 + 2.62, 0.3, 1.6), 0.01, bahan=M.cahaya("jendela_kamar2", "#ffd8a8", 2.6), koleksi=kol_tg)
    R.lampu_bidang("sinar_sore_kamar2", (x0 + 2.4, 0.3, 1.6), (x0, 0.8, 0.6), "#ffcf9a", watt=110, ukuran=1.0, koleksi=kol_tg)
    gorden = M.polos("gorden_kamar2", "#f28a5a", kasar=0.9)
    for dy in (-0.62, 0.62):
        ob = B.kotak(f"gorden_kamar2_{dy}", (0.04, 0.3, 1.2), (x0 + 2.55, 0.3 + dy, 1.55), 0.02, bahan=gorden, koleksi=kol)
        L["goyang"].append(ob)
    # tumpukan buku, bola di lantai
    for i, w in enumerate(("#d84a3a", "#3a8ad8", "#4ab06a")):
        B.kotak(f"buku_kamar2_{i}", (0.25, 0.18, 0.04), (x0 + 1.0, 1.55, 0.81 + i * 0.045), 0.005, bahan=M.polos(f"buku_kamar2_{i}", w), koleksi=kol)
    B.bola("bola_kamar2", 0.12, (x0 - 0.2, 0.9, 0.12), bahan=M.polos("bola_kamar2", "#f28a2a"), koleksi=kol, seg=20)
    return L


# ------------------------------------------------------------------ 2. dapur latihan sore
def dapur(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = DAPUR_X
    L = {"goyang": [], "api": [], "uap": []}
    ubin = M.gambar("ubin_dapur2", tekstur_ubin(folder, "ubin_dapur2", "#efe6d6", "#d8c8b0"), kasar=0.5, ulang=(5, 4))
    B.lantai("lantai_dapur2", 6, 5, (x0, 0.5, 0), bahan=ubin, koleksi=kol_tg)
    _tembok("dapur2", x0, kol, "#f6dcb0")
    keramik = M.gambar("keramik_dapur2", tekstur_ubin(folder, "keramik_dapur2", "#ffffff", "#f2d8c8", 12), kasar=0.3, ulang=(4, 1))
    B.kotak("keramik_dapur2", (4.4, 0.02, 0.7), (x0 - 0.2, 1.91, 1.25), 0.0, bahan=keramik, koleksi=kol_tg)
    B.kotak("meja_dapur2", (4.4, 0.7, 0.08), (x0 - 0.2, 1.55, 0.86), 0.02, bahan=M.polos("meja_dapur2", "#dcd4c4", kasar=0.4), koleksi=kol)
    B.kotak("lemari_dapur2", (4.4, 0.65, 0.82), (x0 - 0.2, 1.58, 0.41), 0.02, bahan=M.polos("lemari_dapur2", "#c86a4a", kasar=0.6), koleksi=kol)
    # kompor tua: tungku kiri RUSAK, tungku kanan menyala, wajan kecil
    kx, ky = x0 + 0.1, 1.5
    L["kompor_xy"] = (kx, ky)
    B.kotak("kompor2", (0.7, 0.42, 0.12), (kx, ky, 0.96), 0.02, bahan=M.polos("kompor2", "#303036", kasar=0.3, kilap=0.4), koleksi=kol)
    for i, dx in enumerate((-0.2, 0.2)):
        B.silinder(f"tungku2_{i}", 0.1, 0.03, (kx + dx, ky, 1.035), bahan=M.polos(f"tungku2_{i}", ["#7a4a2a", "#3a3a40"][i], kasar=0.6), koleksi=kol, seg=20)
        B.silinder(f"kenop2_{i}", 0.03, 0.03, (kx + dx, ky - 0.24, 0.96), bahan=M.polos("kenop2", "#1a1a1e"), koleksi=kol, seg=12).rotation_euler = (r(90), 0, 0)
    PT.papan("selotip_rusak2", "RUSAK", folder / "prop", kol_tg, lokasi=(kx - 0.2, ky - 0.02, 1.056), rotasi=(r(-90), 0, r(-6)),
             lebar=0.22, tinggi=0.07, warna_papan="#e9e0b8", cat="#c0262a", kayu=False)
    api = M.cahaya("api_biru2", "#4f86ff", 14.0)
    for k in range(10):
        a = k / 10 * 6.28
        L["api"].append(B.bola(f"api2_{k}", 0.018, (kx + 0.2 + math.cos(a) * 0.07, ky + math.sin(a) * 0.07, 1.07), (0.7, 0.7, 1.8),
                               bahan=api, koleksi=kol_tg, seg=10))
    R.lampu_titik("lampu_api2", (kx + 0.2, ky - 0.05, 1.12), "#6f9aff", watt=6, jari=0.05, koleksi=kol_tg)
    L["wajan"] = B.silinder("wajan2", 0.17, 0.05, (kx + 0.2, ky, 1.1), jari_atas=0.2, bahan=M.polos("wajan2", "#26262a", kasar=0.35, kilap=0.3), koleksi=kol, seg=24)
    B.kotak("gagang_wajan2", (0.24, 0.035, 0.03), (kx + 0.47, ky - 0.05, 1.12), 0.01, bahan=M.polos("gagang_wajan2", "#5a3a22"), induk=L["wajan"], koleksi=kol)
    L["uap"] = [B.bola(f"uap2_{i}", 0.05 + i * 0.015, (kx + 0.2, ky, 1.22 + i * 0.1), bahan=M.polos("uap2", "#ffffff", kasar=1.0), koleksi=kol_tg, seg=10)
                for i in range(3)]
    # rak bumbu berlabel tulisan tangan
    B.kotak("rak_bumbu2", (1.0, 0.18, 0.04), (x0 - 1.2, 1.85, 1.5), 0.01, bahan=M.polos("rak_bumbu2", "#8a5a34"), koleksi=kol)
    L["toples"] = {}
    for i, (nama, w) in enumerate((("GARAM", "#ffffff"), ("GULA", "#f6e6c8"), ("KECAP", "#3a2416"))):
        x = x0 - 1.55 + i * 0.35
        ob = B.silinder(f"toples2_{i}", 0.08, 0.2, (x, 1.83, 1.62), bahan=M.kaca(f"toples2_{i}", "#eef6fa"), koleksi=kol, seg=16)
        B.silinder(f"isi_toples2_{i}", 0.07, 0.13, (x, 1.83, 1.59), bahan=M.polos(f"isi_toples2_{i}", w, kasar=0.9), koleksi=kol, seg=14)
        PT.kertas(f"label_toples2_{i}", nama, folder / "prop", kol_tg, lokasi=(x, 1.745, 1.62), lebar=0.13, tinggi=0.06,
                  garis_buku=False, warna_kertas="#fff8d8", tinta="#c0262a")
        L["toples"][nama] = ob
    # meja makan kecil dan kursi untuk Abah si pencicip
    B.kotak("meja_makan2", (1.1, 0.8, 0.06), (x0 - 1.2, 0.1, 0.74), 0.02, bahan=M.polos("meja_makan2", "#b98a5a"), koleksi=kol)
    for dx in (-0.48, 0.48):
        for dy in (-0.33, 0.33):
            B.kotak(f"kaki_mm2_{dx}_{dy}", (0.05, 0.05, 0.72), (x0 - 1.2 + dx, 0.1 + dy, 0.36), 0.01, bahan=M.polos("kaki_mm2", "#8a5a34"), koleksi=kol)
    B.kotak("taplak2", (1.12, 0.82, 0.005), (x0 - 1.2, 0.1, 0.775), 0.0,
            bahan=M.gambar("taplak2", tekstur_ubin(folder, "taplak2", "#ffffff", "#e85a5a", 10), kasar=0.9), koleksi=kol_tg)
    L["piring"] = B.silinder("piring_abah2", 0.12, 0.015, (x0 - 1.05, -0.05, 0.79), bahan=M.polos("piring_abah2", "#ffffff", kilap=0.3), koleksi=kol, seg=24)
    L["gelas"] = B.silinder("gelas_abah2", 0.04, 0.12, (x0 - 0.8, 0.2, 0.84), bahan=M.kaca("gelas_abah2", "#e8f6ff"), koleksi=kol, seg=14)
    # bak cuci dan piring bersih untuk Kak Nayla
    B.silinder("bak_cuci2", 0.28, 0.12, (x0 + 1.4, 1.55, 0.86), bahan=M.polos("bak_cuci2", "#b9c2c9", kasar=0.2, kilap=0.6), koleksi=kol, seg=24)
    B.kotak("kran2", (0.04, 0.2, 0.04), (x0 + 1.4, 1.78, 1.12), 0.01, bahan=M.polos("kran2", "#d0d0d0", kilap=0.7), koleksi=kol)
    # jendela sore oranye dan lampu neon (sumber cahaya terlihat)
    B.kotak("jendela_dapur2", (0.05, 1.1, 0.9), (x0 - 2.62, 0.4, 1.75), 0.01, bahan=M.cahaya("jendela_dapur2", "#ffc88a", 2.4), koleksi=kol_tg)
    R.lampu_bidang("sinar_sore_dapur2", (x0 - 2.4, 0.4, 1.75), (x0, 0.8, 0.9), "#ffc488", watt=90, ukuran=1.0, koleksi=kol_tg)
    B.kotak("neon_dapur2", (1.1, 0.07, 0.05), (x0, 0.6, 2.85), 0.02, bahan=M.cahaya("neon_dapur2", "#f6faff", 5.0), koleksi=kol_tg)
    R.lampu_bidang("lampu_neon_dapur2", (x0, 0.6, 2.8), (x0, 0.6, 0), "#f6f0e6", watt=55, ukuran=1.2, koleksi=kol_tg)
    PT.kertas("kalender_dapur2", "DESEMBER\n31 (O)", folder / "prop", kol_tg, lokasi=(x0 + 2.0, 1.92, 1.9), lebar=0.4, tinggi=0.5,
              garis_buku=False, warna_kertas="#ffffff", tinta="#c0262a")
    # pintu belakang di dinding kanan, terbuka ke halaman
    B.kotak("pintu_belakang2", (0.06, 0.85, 1.95), (x0 + 2.62, 0.1, 0.98), 0.02, bahan=M.polos("pintu_belakang2", "#6e4528"), koleksi=kol)
    return L


# ------------------------------------------------------------------ 3. kilas balik: celengan ayam di meja kayu
def celengan(nama, kol, lokasi=(0, 0, 0), skala=1.0, induk=None):
    merah = M.polos(f"{nama}_tanah", "#c8402e", kasar=0.6, kilap=0.15)
    ob = B.bola(nama, 0.12 * skala, lokasi, (1.25, 0.95, 1.0), bahan=merah, induk=induk, koleksi=kol, seg=24)
    B.bola(f"{nama}_kepala", 0.065 * skala, (0.12 * skala, 0, 0.1 * skala), bahan=merah, induk=ob, koleksi=kol, seg=18)
    B.kotak(f"{nama}_jengger", (0.05 * skala, 0.015 * skala, 0.05 * skala), (0.13 * skala, 0, 0.17 * skala), 0.008,
            bahan=M.polos(f"{nama}_jengger", "#f2c12e"), induk=ob, koleksi=kol)
    B.kotak(f"{nama}_paruh", (0.04 * skala, 0.02 * skala, 0.02 * skala), (0.19 * skala, 0, 0.1 * skala), 0.005,
            bahan=M.polos(f"{nama}_paruh", "#f2a02e"), induk=ob, koleksi=kol)
    for s in (-1, 1):
        B.bola(f"{nama}_mata_{s}", 0.01 * skala, (0.165 * skala, s * 0.04 * skala, 0.12 * skala), bahan=M.polos("mata_celengan", "#141414"), induk=ob, koleksi=kol, seg=8)
    B.kotak(f"{nama}_ekor", (0.05 * skala, 0.02 * skala, 0.1 * skala), (-0.15 * skala, 0, 0.08 * skala), 0.01,
            bahan=M.polos(f"{nama}_ekor", "#2f7f4a"), induk=ob, koleksi=kol).rotation_euler = (0, r(-25), 0)
    B.kotak(f"{nama}_celah", (0.06 * skala, 0.012 * skala, 0.005 * skala), (0, 0, 0.118 * skala), 0.002,
            bahan=M.polos("celah_celengan", "#2a1a14"), induk=ob, koleksi=kol)
    return ob


def meja_kilas(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = KILAS_X
    L = {}
    kayu = M.gambar("kayu_kilas2", tekstur_kayu(folder, "kayu_kilas2", "#a87a4a"), kasar=0.7)
    B.kotak("meja_kilas2", (2.0, 1.2, 0.08), (x0, 0.4, 0.76), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("dinding_kilas2", (4.0, 0.1, 2.5), (x0, 1.2, 1.25), 0.0, bahan=M.polos("dinding_kilas2", "#f2d2a2"), koleksi=kol)
    B.lantai("lantai_kilas2", 6, 6, (x0, 0, 0), bahan=M.polos("lantai_kilas2", "#c9a77a"), koleksi=kol_tg)
    L["celengan"] = celengan("celengan_kilas", kol, (x0 + 0.05, 0.45, 0.92), 1.2)
    L["celengan"].rotation_euler = (0, 0, r(-20))
    emas = M.polos("koin_kilas", "#d8b45a", kasar=0.3, kilap=0.7)
    for i in range(6):
        B.silinder(f"koin_meja_{i}", 0.022, 0.004, (x0 - 0.3 + i * 0.03, 0.2 + (i % 2) * 0.03, 0.802 + i * 0.004), bahan=emas, koleksi=kol, seg=14)
    L["koin"] = B.silinder("koin_jatuh", 0.022, 0.004, (x0 + 0.05, 0.45, 1.12), bahan=emas, koleksi=kol, seg=14)
    L["koin"].rotation_euler = (r(90), 0, r(70))
    L["tangan"] = B.bola("tangan_anak2", 0.05, (x0 + 0.05, 0.42, 1.2), (1.1, 0.9, 0.8), bahan=M.polos("kulit_anak2", "#eda24e", sss=0.04), koleksi=kol)
    R.lampu_bidang("lampu_kilas2", (x0 - 0.8, -0.5, 2.0), (x0, 0.4, 0.8), "#ffe0b0", watt=110, ukuran=1.2, koleksi=kol_tg)
    B.bola("bohlam_kilas2", 0.06, (x0 - 0.7, 1.12, 1.9), bahan=M.cahaya("bohlam_kilas2", "#ffd79a", 8), koleksi=kol_tg)
    return L


# ------------------------------------------------------------------ 4. halaman belakang malam
def halaman(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = HALAMAN_X
    L = {"goyang": [], "jemuran": []}
    B.lantai("tanah_halaman2", 14, 12, (x0, 2, 0), bahan=M.polos("tanah_halaman2", "#5f6a3a", kasar=0.95), koleksi=kol_tg)
    B.kotak("setapak2", (0.8, 6, 0.02), (x0 + 0.5, 1.5, 0.01), 0.0, bahan=M.polos("setapak2", "#8a8070", kasar=0.9), koleksi=kol_tg)
    # dinding belakang rumah dengan pintu dan bohlam (sumber cahaya terlihat)
    B.kotak("rumah_belakang2", (7, 0.3, 3.0), (x0 - 1.0, -1.6, 1.5), 0.0, bahan=M.polos("rumah_belakang2", "#e8d4a8", kasar=0.85), koleksi=kol)
    B.kotak("pintu_rumah2", (0.85, 0.08, 1.95), (x0 + 0.5, -1.43, 0.98), 0.02, bahan=M.cahaya("pintu_rumah2", "#ffcf8a", 1.2), koleksi=kol_tg)
    B.bola("bohlam_pintu2", 0.06, (x0 + 0.5, -1.35, 2.25), bahan=M.cahaya("bohlam_pintu2", "#ffd08a", 14), koleksi=kol_tg, seg=12)
    R.lampu_titik("lampu_pintu2", (x0 + 0.5, -1.25, 2.2), "#ffc27a", watt=110, jari=0.06, koleksi=kol_tg)
    # tembok pagar, kucing, pohon jambu, bulan sabit
    B.kotak("pagar_bata2", (12, 0.2, 1.6), (x0, 6.5, 0.8), 0.0, bahan=M.polos("pagar_bata2", "#9a6a52", kasar=0.9), koleksi=kol)
    L["kucing"] = B.bola("kucing2", 0.12, (x0 - 1.6, 6.5, 1.72), (1.5, 0.8, 0.8), bahan=M.polos("kucing2", "#e8a04a"), koleksi=kol, seg=16)
    B.bola("kepala_kucing2", 0.08, (x0 - 1.42, 6.45, 1.82), bahan=M.polos("kucing2", "#e8a04a"), koleksi=kol, seg=14)
    for s in (-1, 1):
        B.bola(f"mata_kucing2_{s}", 0.012, (x0 - 1.38 + 0.01 * s, 6.38, 1.84), bahan=M.cahaya("mata_kucing2", "#d8ff6a", 4), koleksi=kol_tg, seg=8)
    L["ekor_kucing"] = B.kotak("ekor_kucing2", (0.03, 0.03, 0.25), (x0 - 1.82, 6.45, 1.68), 0.01, bahan=M.polos("kucing2", "#e8a04a"), koleksi=kol)
    L["daun"] = L1._pohon("jambu2", x0 - 3.2, 4.2, kol, kol_tg, tinggi=3.4, daun="#2f6a36", jari=1.4)
    L["goyang"] += L["daun"]
    B.bola("bulan_sabit2", 0.35, (x0 + 4.0, 12.0, 6.0), bahan=M.cahaya("bulan2", "#fff4cc", 6.0), koleksi=kol_tg, seg=20)
    B.bola("bulan_tutup2", 0.33, (x0 + 4.15, 11.9, 6.08), bahan=M.polos("langit_tutup2", "#0e1630", kasar=1.0), koleksi=kol_tg, seg=20)
    # tali jemuran dengan kain yang bergoyang pelan
    for dx in (-2.4, 0.0):
        B.silinder(f"tiang_jemur2_{dx}", 0.03, 1.9, (x0 + dx - 0.6, 1.0, 0.95), bahan=M.polos("tiang_jemur2", "#6b4a32"), koleksi=kol, seg=8)
    B.kotak("tali_jemur2", (2.4, 0.01, 0.01), (x0 - 1.8, 1.0, 1.85), 0.0, bahan=M.polos("tali_jemur2", "#e0e0e0"), koleksi=kol)
    for i, w in enumerate(("#f2c12e", "#5aa8e8", "#e85a7a", "#ffffff")):
        ob = B.kotak(f"kain_jemur2_{i}", (0.42, 0.02, 0.6), (x0 - 2.7 + i * 0.55, 1.0, 1.55), 0.01, bahan=M.polos(f"kain_jemur2_{i}", w, kasar=0.9), koleksi=kol)
        L["jemuran"].append(ob)
    B.silinder("ember2", 0.16, 0.24, (x0 - 0.3, 0.2, 0.12), jari_atas=0.18, bahan=M.polos("ember2", "#3a8ad8", kilap=0.2), koleksi=kol, seg=16)
    # gudang kayu di ujung setapak (dari luar)
    kayu = M.gambar("kayu_gudang_luar2", tekstur_kayu(folder, "kayu_gudang_luar2", "#7a5232"), kasar=0.8)
    B.kotak("gudang_luar2", (2.4, 2.0, 2.3), (x0 + 0.6, 5.0, 1.15), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("pintu_gudang_luar2", (0.8, 0.06, 1.8), (x0 + 0.5, 3.98, 0.9), 0.01, bahan=M.polos("pintu_gudang_luar2", "#4a3220"), koleksi=kol)
    B.kotak("atap_gudang_luar2", (2.8, 2.4, 0.08), (x0 + 0.6, 5.0, 2.36), 0.01, bahan=M.polos("seng_gudang2", "#8a9294", kilap=0.2), koleksi=kol)
    return L


# ------------------------------------------------------------------ 5. gudang kayu malam
def gudang(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = GUDANG_X
    L = {"debu": []}
    kayu = M.gambar("kayu_gudang2", tekstur_kayu(folder, "kayu_gudang2", "#6a4a30"), kasar=0.85, ulang=(2, 2))
    B.lantai("lantai_gudang2", 5, 5, (x0, 0.5, 0), bahan=M.polos("lantai_gudang2", "#5a4c40", kasar=0.95), koleksi=kol_tg)
    for nama, uk, lok in (("belakang", (4.6, 0.12, 2.6), (x0, 2.2, 1.3)), ("kiri", (0.12, 4.6, 2.6), (x0 - 2.2, 0.0, 1.3)),
                          ("kanan", (0.12, 4.6, 2.6), (x0 + 2.2, 0.0, 1.3)), ("plafon", (4.6, 4.6, 0.08), (x0, 0.0, 2.62))):
        B.kotak(f"gudang2_{nama}", uk, lok, 0.0, bahan=kayu, koleksi=kol)
    # dinding depan dengan pintu terbuka (dilihat dari dalam pada shot 22)
    for dx in (-1.45, 1.35):
        B.kotak(f"gudang2_depan_{dx}", (1.7, 0.12, 2.6), (x0 + dx, -2.2, 1.3), 0.0, bahan=kayu, koleksi=kol)
    B.kotak("gudang2_ambang", (0.9, 0.12, 0.6), (x0 - 0.15, -2.2, 2.3), 0.0, bahan=kayu, koleksi=kol)
    B.kotak("pintu_gudang2", (0.85, 0.05, 1.95), (x0 - 0.65, -2.55, 0.98), 0.01, bahan=M.polos("pintu_gudang2", "#4a3220"), koleksi=kol).rotation_euler = (0, 0, r(-70))
    B.kotak("luar_gudang2", (3.0, 0.05, 3.0), (x0 - 0.15, -4.5, 1.4), 0.0, bahan=M.cahaya("luar_gudang2", "#20305a", 0.6), koleksi=kol_tg)
    R.lampu_titik("lampu_luar_gudang2", (x0 - 0.15, -3.4, 2.0), "#ffc27a", watt=70, jari=0.1, koleksi=kol_tg)
    # rak kardus, sepeda roda tiga, kipas rusak, karung
    rak = M.polos("rak_gudang2", "#4a3424", kasar=0.9)
    for z in (0.05, 0.8, 1.55):
        B.kotak(f"rak_gudang2_{z}", (2.6, 0.5, 0.04), (x0 + 0.2, 1.85, z), 0.0, bahan=rak, koleksi=kol)
    kardus = M.polos("kardus2", "#c49a62", kasar=0.95)
    rnd = random.Random(12)
    for i in range(7):
        z = (0.07, 0.82, 1.57)[i % 3]
        x = x0 - 0.9 + (i // 3) * 0.9 + rnd.uniform(-0.1, 0.1)
        B.kotak(f"kardus_rak2_{i}", (0.6, 0.42, rnd.uniform(0.35, 0.55)), (x, 1.85, z + 0.22), 0.01, bahan=kardus, koleksi=kol)
    # kardus BARANG ARGA SD di lantai, tutup terbuka
    kx, ky = x0 + 0.3, 0.6
    L["kardus_xy"] = (kx, ky)
    B.kotak("kardus_arga_bawah", (0.62, 0.02, 0.02), (kx, ky, 0.01), 0.0, bahan=kardus, koleksi=kol)
    for nama, uk, lok in (("dasar", (0.62, 0.46, 0.02), (kx, ky, 0.02)), ("depan", (0.62, 0.02, 0.42), (kx, ky - 0.23, 0.22)),
                          ("belakang", (0.62, 0.02, 0.42), (kx, ky + 0.23, 0.22)), ("kiri", (0.02, 0.46, 0.42), (kx - 0.31, ky, 0.22)),
                          ("kanan", (0.02, 0.46, 0.42), (kx + 0.31, ky, 0.22))):
        B.kotak(f"kardus_arga_{nama}", uk, lok, 0.0, bahan=kardus, koleksi=kol)
    for s, rot in ((-1, -115), (1, 115)):
        ob = B.kotak(f"tutup_kardus_arga_{s}", (0.62, 0.23, 0.01), (kx, ky + s * 0.34, 0.44), 0.0, bahan=kardus, koleksi=kol)
        ob.rotation_euler = (r(rot * 0.3), 0, 0)
    L["label_kardus"] = PT.kertas("label_kardus_arga", "BARANG\nARGA SD", folder / "prop", kol_tg, lokasi=(kx, ky - 0.245, 0.24),
                                  lebar=0.44, tinggi=0.26, garis_buku=False, warna_kertas="#c9a06a", tinta="#1a1a1a")
    # sepeda roda tiga berdebu, kipas angin rusak, karung beras
    merah = M.polos("sepeda_tiga2", "#c8402e", kasar=0.7)
    for i, (dx, dy) in enumerate(((-0.25, 0.0), (0.25, 0.0), (0.0, -0.4))):
        B.silinder(f"roda_tiga2_{i}", 0.12, 0.04, (x0 - 1.4 + dx, -0.4 + dy, 0.12), bahan=M.polos("roda2", "#202020"), koleksi=kol, seg=18).rotation_euler = (0, r(90), 0)
    B.kotak("rangka_tiga2", (0.1, 0.5, 0.06), (x0 - 1.4, -0.55, 0.3), 0.02, bahan=merah, koleksi=kol)
    B.kotak("jok_tiga2", (0.2, 0.14, 0.05), (x0 - 1.4, -0.35, 0.38), 0.03, bahan=M.polos("jok2", "#202020"), koleksi=kol)
    B.silinder("kipas_tiang2", 0.02, 0.9, (x0 + 1.6, 0.9, 0.45), bahan=M.polos("kipas2", "#e8e8e8"), koleksi=kol, seg=8)
    B.silinder("kipas_kepala2", 0.2, 0.08, (x0 + 1.6, 0.85, 1.0), bahan=M.polos("kipas2", "#e8e8e8"), koleksi=kol, seg=20).rotation_euler = (r(80), 0, 0)
    B.kotak("karung2", (0.5, 0.35, 0.6), (x0 - 1.3, 1.3, 0.3), 0.12, bahan=M.polos("karung2", "#d8ccb0", kasar=1.0), koleksi=kol)
    # bohlam kuning menggantung (sumber cahaya utama, terlihat) yang berayun pelan
    L["ayun"] = B.kosong("ayun_bohlam2", (x0 + 0.2, 0.5, 2.6), koleksi=kol_tg)
    B.silinder("kabel_bohlam2", 0.006, 0.5, (0, 0, -0.25), bahan=M.polos("kabel2", "#111111"), induk=L["ayun"], koleksi=kol, seg=6)
    B.bola("bohlam_gudang2", 0.06, (0, 0, -0.55), (1, 1, 1.2), bahan=M.cahaya("bohlam_gudang2", "#ffd07a", 16), induk=L["ayun"], koleksi=kol_tg, seg=14)
    lp = R.lampu_titik("lampu_gudang2", (0, 0, -0.62), "#ffbf6a", watt=70, jari=0.05, koleksi=kol_tg)
    lp.parent = L["ayun"]
    # debu melayang
    debu = M.cahaya("debu2", "#fff0d0", 0.5)
    for i in range(24):
        L["debu"].append(B.bola(f"debu2_{i}", 0.006, (x0 + rnd.uniform(-1.6, 1.8), rnd.uniform(1.0, 2.0), rnd.uniform(0.4, 2.2)),
                                bahan=debu, koleksi=kol_tg, seg=6))
    return L
