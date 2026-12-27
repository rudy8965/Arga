"""Latar baru Lomba Masak bagian 3 (malam tahun baru, tamat).

Gudang (shot 1-7) menyambung langsung dari akhir bagian 2, jadi dipakai dari video/lomba_masak_2/latar.py (x=160).
Latar lain dibuat baru di file ini. Pembuat tekstur dan tulisan tangan anak dipakai dari video/lomba_masak_1/latar.py
(hanya alat gambar). Tiap latar berjauhan di sumbu X:
  kelas kilas balik x=0, lapangan RT x=40, gang x=80, teras x=120, gudang x=160, kamar x=200.
Tokoh tanpa putaran menghadap -Y; kamera umumnya di -Y menghadap +Y.
"""
import math
import random
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFont

from arga import bentuk as B, bahan as M, render as R
from arga import prop_tulisan as PT
from video.lomba_masak_1 import latar as L1
from video.lomba_masak_2 import latar as L2

r = math.radians
KELAS_X, LAPANGAN_X, GANG_X, TERAS_X, GUDANG_X, KAMAR_X = 0.0, 40.0, 80.0, 120.0, L2.GUDANG_X, 200.0
tekstur_kayu, tulisan_anak, celengan, gudang = L1.tekstur_kayu, L1.tulisan_anak, L2.celengan, L2.gudang
AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"
FONT_TANGAN = AKAR / "font" / "PatrickHand-Regular.ttf"


def _font(uk, tangan=False):
    p = FONT_TANGAN if tangan and FONT_TANGAN.exists() else FONT
    return ImageFont.truetype(str(p), uk)


# ------------------------------------------------------------------ alat kecil
def kembang_api(nama, pusat, warna, kol, n=26, jari=1.4, kuat=10.0):
    """Satu ledakan kembang api: titik-titik menyala tersebar membulat dari pusat (empty induk).
    Mekar dengan menskalakan induk dari 0 ke 1 (dianimasikan di adegan)."""
    akar = B.kosong(nama, pusat, koleksi=kol)
    m = M.cahaya(f"{nama}_m", warna, kuat)
    m2 = M.cahaya(f"{nama}_m2", "#fff6d8", kuat * 0.8)
    rnd = random.Random(nama)
    for i in range(n):
        a = i / n * 6.283 + rnd.uniform(-0.08, 0.08)
        b = rnd.uniform(-0.9, 0.9)
        v = (math.cos(a) * math.cos(b), math.sin(b) * 0.4, math.sin(a) * math.cos(b))
        for j, (d, uk) in enumerate(((1.0, 0.07), (0.82, 0.05), (0.64, 0.035))):
            ob = B.bola(f"{nama}_{i}_{j}", uk, (v[0] * jari * d, v[1] * jari * d, v[2] * jari * d), bahan=m if j < 2 else m2,
                        induk=akar, koleksi=kol, seg=6)
    B.bola(f"{nama}_inti", 0.12, (0, 0, 0), bahan=m2, induk=akar, koleksi=kol, seg=8)
    akar.scale = (0.001, 0.001, 0.001)
    return akar


def tali_lampu(nama, a, b, kol, n=18, kendur=0.4):
    """Tali lampu warna-warni (bohlam kecil menyala) yang melengkung di antara dua titik."""
    warna = ["#ff4a4a", "#ffd23a", "#4ab0ff", "#5fe06a", "#ff8a3a", "#e070ff"]
    obs = []
    kabel = M.polos(f"{nama}_kabel", "#1a1a1a")
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - kendur * math.sin(t * math.pi)
        B.bola(f"{nama}_simpul_{i}", 0.012, (x, y, z), bahan=kabel, koleksi=kol, seg=6)
        if i < n:
            obs.append(B.bola(f"{nama}_{i}", 0.045, (x, y, z - 0.06), (1, 1, 1.3), bahan=M.cahaya(f"tali_lampu_{i % 6}", warna[i % 6], 9),
                              koleksi=kol, seg=10))
    return obs


def _rumah(nama, x, y, kol, warna, lebar=4.0, tinggi=2.8, atap="#a8452f", terang=True):
    """Rumah warga dilihat dari depan pada malam hari: jendela menyala kuning."""
    B.kotak(f"{nama}_dinding", (lebar, 3.0, tinggi), (x, y + 1.5, tinggi / 2), 0.03, bahan=M.polos(f"{nama}_dinding", warna, kasar=0.85), koleksi=kol)
    m_atap = M.polos(f"{nama}_atap", atap, kasar=0.7)
    for s in (-1, 1):
        ob = B.kotak(f"{nama}_atap_{s}", (lebar + 0.5, 1.9, 0.08), (x, y + 1.5 + s * 0.78, tinggi + 0.55), 0.01, bahan=m_atap, koleksi=kol)
        ob.rotation_euler = (r(-32 * s), 0, 0)
    B.kotak(f"{nama}_pintu", (0.85, 0.06, 1.9), (x - lebar * 0.2, y - 0.01, 0.95), 0.02, bahan=M.polos(f"{nama}_pintu", "#6e4528"), koleksi=kol)
    B.kotak(f"{nama}_jendela", (0.9, 0.06, 0.8), (x + lebar * 0.22, y - 0.01, 1.5), 0.02,
            bahan=M.cahaya(f"{nama}_jendela", "#ffcf7a", 1.6) if terang else M.polos(f"{nama}_kaca", "#2a3a5a"), koleksi=kol)


def tekstur_langit_malam(folder, nama="langit_malam3"):
    p = Path(folder) / f"{nama}.png"
    W, H = 1024, 512
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(10 + 30 * t), int(16 + 34 * t), int(44 + 50 * t)))
    rnd = random.Random(3)
    for _ in range(160):
        x, y = rnd.randint(0, W), rnd.randint(0, int(H * 0.8))
        s = rnd.choice((1, 1, 2))
        d.ellipse([x, y, x + s, y + s], fill=(250, 246, 220))
    im.save(p)
    return p


# ------------------------------------------------------------------ 1. kelas kilas balik (kelas 2 SD, siang, sepia)
def tekstur_papan_tulis(folder):
    p = Path(folder) / "papan_tulis3.png"
    W, H = 1800, 800
    im = Image.new("RGB", (W, H), (44, 82, 62))
    d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    for _ in range(40):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        d.line([(x, y), (x + rnd.randint(40, 200), y + rnd.randint(-10, 10))], fill=(64, 100, 80), width=8)
    f = _font(130, tangan=True)
    for i, teks in enumerate(("SURAT UNTUKKU", "7 TAHUN LAGI")):
        w = d.textlength(teks, font=f)
        d.text(((W - w) / 2, 150 + i * 220), teks, font=f, fill=(244, 244, 236))
    f2 = _font(70, tangan=True)
    d.text((80, 640), "Senin, 2 Desember", font=f2, fill=(240, 230, 200))
    im.save(p)
    return p


def kelas(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = KELAS_X
    L = {"meja": []}
    B.lantai("lantai_kelas3", 10, 10, (x0, 1, 0), bahan=M.gambar("ubin_kelas3", L1.tekstur_ubin(folder, "ubin_kelas3", "#e6d6b6", "#d2bf9a"), ulang=(6, 6)), koleksi=kol_tg)
    dinding = M.polos("dinding_kelas3", "#f2e2b8", kasar=0.9)
    B.kotak("kelas3_belakang", (8, 0.15, 3.0), (x0, 3.0, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("kelas3_kiri", (0.15, 6, 3.0), (x0 - 3.2, 0.5, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("kelas3_kanan", (0.15, 6, 3.0), (x0 + 3.2, 0.5, 1.5), 0.0, bahan=dinding, koleksi=kol)
    # papan tulis
    B.kotak("papan_tulis3_bingkai", (3.4, 0.06, 1.5), (x0, 2.9, 1.65), 0.02, bahan=M.polos("bingkai_papan3", "#8a5a30"), koleksi=kol)
    B.bidang("papan_tulis3", 3.2, 1.38, (x0, 2.86, 1.65), bahan=M.gambar("papan_tulis3", tekstur_papan_tulis(folder), kasar=0.9), koleksi=kol_tg)
    B.kotak("penghapus3", (0.2, 0.06, 0.06), (x0 + 1.2, 2.82, 0.95), 0.01, bahan=M.polos("penghapus3", "#3a3a6a"), koleksi=kol)
    # jendela kiri menyala hangat (sumber cahaya siang terlihat)
    for i, y in enumerate((-0.6, 1.4)):
        B.kotak(f"jendela_kelas3_{i}", (0.06, 1.2, 1.1), (x0 - 3.12, y, 1.7), 0.01, bahan=M.cahaya("jendela_kelas3", "#fff0c8", 3.0), koleksi=kol_tg)
        for dz in (-0.25, 0.25):
            B.kotak(f"teralis_kelas3_{i}_{dz}", (0.08, 1.22, 0.04), (x0 - 3.08, y, 1.7 + dz), 0.0, bahan=M.polos("teralis3", "#6a4a2a"), koleksi=kol)
    R.lampu_bidang("lampu_jendela_kelas3", (x0 - 2.8, 0.4, 2.0), (x0, 0.4, 0.75), "#ffe2b0", watt=260, ukuran=2.0, koleksi=kol_tg)
    # poster dan jam di dinding belakang
    PT.kertas("poster_kelas3", "AYO\nMEMBACA", folder / "prop", kol_tg, lokasi=(x0 - 2.2, 2.9, 1.8), rotasi=(0, 0, 0),
              lebar=0.6, tinggi=0.8, garis_buku=False, warna_kertas="#ffe08a", tinta="#c03030")
    B.silinder("jam_kelas3", 0.2, 0.04, (x0 + 2.2, 2.9, 2.3), bahan=M.polos("jam_kelas3", "#ffffff"), koleksi=kol, seg=24).rotation_euler = (r(90), 0, 0)
    # meja anak kayu dan kursi (meja utama di depan)
    kayu = M.gambar("kayu_kelas3", tekstur_kayu(folder, "kayu_kelas3", "#b88a52"), kasar=0.7)
    for i, (mx, my) in enumerate(((x0, 0.2), (x0 - 1.4, 0.9), (x0 + 1.4, 0.9), (x0 - 1.4, -0.8), (x0 + 1.4, -0.8))):
        B.kotak(f"meja_kelas3_{i}", (1.0, 0.6, 0.05), (mx, my, 0.66), 0.01, bahan=kayu, koleksi=kol)
        for sx in (-0.45, 0.45):
            for sy in (-0.25, 0.25):
                B.kotak(f"kaki_meja_kelas3_{i}_{sx}_{sy}", (0.05, 0.05, 0.64), (mx + sx, my + sy, 0.32), 0.01, bahan=kayu, koleksi=kol)
        B.kotak(f"kursi_kelas3_{i}", (0.42, 0.4, 0.04), (mx, my - 0.5, 0.38), 0.01, bahan=kayu, koleksi=kol)
        B.kotak(f"sandaran_kelas3_{i}", (0.42, 0.04, 0.35), (mx, my - 0.7, 0.58), 0.01, bahan=kayu, koleksi=kol)
        L["meja"].append((mx, my))
    # buku tulis terbuka di meja utama: halaman berisi surat anak
    p = tulisan_anak(folder, "surat_ditulis3", ["UNTUK ARGA", "YANG SUDAH", "BESAR"], 900, 1100, bintang=False)
    buku = B.kotak("buku_kelas3", (0.5, 0.36, 0.01), (x0, 0.2, 0.69), 0.003, bahan=M.polos("sampul_buku_kelas3", "#3a7ac8"), koleksi=kol)
    hal = B.lantai("halaman_kelas3", 0.23, 0.33, (0.12, 0, 0.007), bahan=M.gambar("halaman_kelas3", p, kasar=0.85), koleksi=kol)
    hal.parent = buku
    hal_k = B.lantai("halaman_kiri_kelas3", 0.23, 0.33, (-0.12, 0, 0.007), bahan=M.gambar("halaman_kiri_kelas3",
                     tulisan_anak(folder, "halaman_kiri3", ["NAMA: ARGA", "KELAS 2"], 900, 1100, bintang=False), kasar=0.85), koleksi=kol)
    hal_k.parent = buku
    L["buku"] = buku
    L["halaman"] = hal
    # halaman yang disobek (shot 6): formulir buatan sendiri, bergerak naik saat disobek
    pf = tulisan_anak(folder, "formulir_kecil3", ["FORMULIR", "LOMBA MASAK", "NAMA: ARGA"], 900, 1100, bintang=True)
    sob = B.kotak("halaman_sobek3", (0.23, 0.33, 0.004), (x0 + 0.12, 0.2, 0.703), 0.0, bahan=M.polos("sisi_sobek3", "#f4efe2"), koleksi=kol)
    B.lantai("halaman_sobek3_muka", 0.228, 0.328, (0, 0, 0.0025), bahan=M.gambar("formulir_kecil3", pf, kasar=0.85), koleksi=kol).parent = sob
    L["sobek"] = sob
    # krayon kuning, pensil, rautan
    L["krayon"] = B.silinder("krayon_kelas3", 0.012, 0.11, (x0 + 0.38, 0.05, 0.705), bahan=M.polos("krayon_kuning3", "#f6c81e", kasar=0.6), koleksi=kol, seg=10)
    L["krayon"].rotation_euler = (0, r(90), r(20))
    for i, w in enumerate(("#e84a3a", "#3a8ae8")):
        B.silinder(f"krayon_lain3_{i}", 0.012, 0.1, (x0 - 0.35 + i * 0.05, 0.38, 0.705), bahan=M.polos(f"krayon_lain3_{i}", w), koleksi=kol, seg=10).rotation_euler = (0, r(90), r(-10))
    # tangan kecil Arga kelas dua (lengan seragam putih + tangan) dan pensil
    L["lengan"] = B.kosong("lengan_kecil3", (x0 + 0.3, -0.25, 0.78), koleksi=kol)
    B.silinder("lengan_seragam3", 0.045, 0.12, (0, 0.04, 0), bahan=M.polos("seragam_kecil3", "#f6f6f2"), induk=L["lengan"], koleksi=kol, seg=14).rotation_euler = (r(90), 0, 0)
    B.silinder("lengan_bawah3", 0.032, 0.24, (0, 0.2, -0.01), bahan=M.polos("kulit_kecil3", "#eda24e", sss=0.04), induk=L["lengan"], koleksi=kol, seg=14).rotation_euler = (r(90), 0, 0)
    B.bola("tangan_kecil3", 0.05, (0, 0.36, -0.02), (1.1, 1.0, 0.8), bahan=M.polos("kulit_kecil3", "#eda24e", sss=0.04), induk=L["lengan"], koleksi=kol, seg=14)
    pensil = B.silinder("pensil_kecil3", 0.008, 0.16, (0.02, 0.42, -0.04), bahan=M.polos("pensil3", "#f2c12e"), induk=L["lengan"], koleksi=kol, seg=8)
    pensil.rotation_euler = (r(60), 0, r(-20))
    return L


# ------------------------------------------------------------------ 2. lapangan RT malam tahun baru
def tekstur_jam(folder, jam=23, menit=30):
    p = Path(folder) / "muka_jam3.png"
    S_ = 600
    im = Image.new("RGB", (S_, S_), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, S_ - 10, S_ - 10], outline=(30, 30, 40), width=16)
    f = _font(60)
    for h in range(1, 13):
        a = math.radians(h * 30 - 90)
        x, y = S_ / 2 + math.cos(a) * 225, S_ / 2 + math.sin(a) * 225
        t = str(h)
        w = d.textlength(t, font=f)
        d.text((x - w / 2, y - 38), t, font=f, fill=(30, 30, 40))
    for sudut, pj, tb in (((jam % 12) * 30 + menit * 0.5, 140, 16), (menit * 6, 210, 10)):
        a = math.radians(sudut - 90)
        d.line([(S_ / 2, S_ / 2), (S_ / 2 + math.cos(a) * pj, S_ / 2 + math.sin(a) * pj)], fill=(200, 40, 40), width=tb)
    im.save(p)
    return p


def tekstur_skor(folder):
    p = Path(folder) / "papan_skor3.png"
    W, H = 1400, 700
    im = Image.new("RGB", (W, H), (250, 248, 236))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], outline=(200, 40, 40), width=14)
    for teks, uk, y, c in (("JUARA 1", 170, 70, (200, 40, 40)), ("BU WATI", 150, 280, (30, 30, 50)), ("RENDANG", 110, 480, (60, 120, 60))):
        f = _font(uk)
        w = d.textlength(teks, font=f)
        d.text(((W - w) / 2, y), teks, font=f, fill=c)
    im.save(p)
    return p


def tekstur_spanduk3(folder):
    p = Path(folder) / "spanduk3.png"
    W, H = 2400, 520
    im = Image.new("RGB", (W, H), (30, 60, 150))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(255, 214, 80), width=12)
    for teks, uk, y, c in (("LOMBA MASAK MALAM TAHUN BARU", 150, 50, (255, 255, 255)), ("RT 07 - SELAMAT TAHUN BARU!", 118, 270, (255, 222, 90))):
        f = _font(uk)
        w = d.textlength(teks, font=f)
        d.text(((W - w) / 2, y), teks, font=f, fill=c, stroke_width=5, stroke_fill=(10, 20, 70))
    im.save(p)
    return p


def _kompor(nama, lokasi, kol, kecil=True):
    ob = B.kotak(nama, (0.5 if kecil else 0.7, 0.36, 0.1), lokasi, 0.02, bahan=M.polos(f"{nama}_m", "#2a2a2e", kilap=0.3), koleksi=kol)
    for i, dx in enumerate((-0.12, 0.12) if not kecil else (0.0,)):
        B.silinder(f"{nama}_tungku_{i}", 0.08, 0.02, (dx, 0, 0.06), bahan=M.polos("tungku3", "#555558"), induk=ob, koleksi=kol, seg=14)
    return ob


def lapangan(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = LAPANGAN_X
    L = {"goyang": [], "umbul": [], "meja_xy": {}, "api": [], "percik": []}
    B.lantai("tanah_lapangan3", 40, 40, (x0, 6, 0), bahan=M.polos("tanah_lapangan3", "#5a5a48", kasar=0.95), koleksi=kol_tg)
    B.lantai("rumput_lapangan3", 14, 10, (x0, 3, 0.005), bahan=M.polos("rumput_lapangan3", "#4a6a3a", kasar=0.95), koleksi=kol_tg)
    # panggung di belakang
    kayu = M.gambar("kayu_panggung3", tekstur_kayu(folder, "kayu_panggung3", "#7a5232"), kasar=0.8)
    py = 6.5
    B.kotak("panggung3", (5.0, 2.2, 0.6), (x0, py, 0.3), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("panggung3_tirai", (5.4, 0.1, 3.4), (x0, py + 1.15, 1.7), 0.0, bahan=M.polos("tirai3", "#8a1a2a", kasar=0.85), koleksi=kol)
    for i in range(4):
        B.kotak(f"anak_tangga3_{i}", (0.8, 0.3, 0.15 * (i + 1)), (x0 - 2.0, py - 1.25 - 0.3 * (3 - i), 0.075 * (i + 1)), 0.01, bahan=kayu, koleksi=kol)
    L["spanduk"] = B.bidang("spanduk3", 4.6, 1.0, (x0, py + 1.08, 2.75), bahan=M.gambar("spanduk3", tekstur_spanduk3(folder), kasar=0.8), koleksi=kol_tg)
    jam = B.silinder("jam_panggung3", 0.36, 0.06, (x0 + 1.9, py + 1.08, 1.65), bahan=M.polos("bingkai_jam3", "#202024"), koleksi=kol, seg=28)
    jam.rotation_euler = (r(90), 0, 0)
    B.bidang("muka_jam3", 0.6, 0.6, (x0 + 1.9, py + 1.04, 1.65), bahan=M.gambar("muka_jam3", tekstur_jam(folder), kasar=0.6), koleksi=kol_tg)
    L["papan_skor"] = B.bidang("papan_skor3", 1.6, 0.8, (x0 - 1.3, py + 1.05, 1.55), bahan=M.gambar("papan_skor3", tekstur_skor(folder), kasar=0.7), koleksi=kol_tg)
    # hadiah kompor dengan pita di meja panggung
    B.kotak("meja_hadiah3", (1.0, 0.5, 0.7), (x0 + 1.5, py - 0.4, 0.95), 0.02, bahan=M.polos("taplak_hadiah3", "#f4f0e6"), koleksi=kol)
    L["kompor_hadiah"] = _kompor("kompor_hadiah3", (x0 + 1.5, py - 0.4, 1.35), kol, kecil=False)
    B.kotak("pita_hadiah3", (0.72, 0.05, 0.14), (0, -0.19, 0.0), 0.01, bahan=M.polos("pita3", "#e8302e", kilap=0.3), induk=L["kompor_hadiah"], koleksi=kol)
    B.bola("simpul_pita3", 0.08, (0, -0.21, 0.08), (1.6, 0.6, 1), bahan=M.polos("pita3b", "#e8302e", kilap=0.3), induk=L["kompor_hadiah"], koleksi=kol, seg=10)
    # lampu sorot panggung (terlihat) dan tali lampu warna-warni
    for s in (-1, 1):
        B.silinder(f"tiang_sorot3_{s}", 0.05, 3.2, (x0 + s * 2.9, py - 1.0, 1.6), bahan=M.polos("tiang3", "#3a3a40"), koleksi=kol, seg=8)
        B.silinder(f"sorot3_{s}", 0.14, 0.2, (x0 + s * 2.8, py - 1.1, 3.1), bahan=M.cahaya("sorot3", "#fff2d0", 12), koleksi=kol_tg, seg=12)
        R.lampu_titik(f"lampu_sorot3_{s}", (x0 + s * 2.6, py - 1.4, 3.0), "#ffe2b0", watt=280, jari=0.12, koleksi=kol_tg)
    tiang = M.polos("bambu3", "#c9b064", kasar=0.6)
    for i, (tx, ty) in enumerate(((x0 - 5, -1.5), (x0 + 5, -1.5), (x0 - 5, 4.5), (x0 + 5, 4.5))):
        B.silinder(f"tiang_lampu3_{i}", 0.05, 3.6, (tx, ty, 1.8), bahan=tiang, koleksi=kol, seg=8)
    L["lampu"] = []
    for i, (a, b) in enumerate((((x0 - 5, -1.5, 3.5), (x0 + 5, -1.5, 3.5)), ((x0 - 5, 4.5, 3.5), (x0 + 5, 4.5, 3.5)),
                                ((x0 - 5, -1.5, 3.5), (x0 - 5, 4.5, 3.5)), ((x0 + 5, -1.5, 3.5), (x0 + 5, 4.5, 3.5)),
                                ((x0 - 5, -1.5, 3.4), (x0 + 5, 4.5, 3.4)))):
        L["lampu"] += tali_lampu(f"tali_lampu3_{i}", a, b, kol_tg, n=20, kendur=0.5)
    for i, (lx, ly) in enumerate(((x0 - 2.5, 0.5), (x0 + 2.5, 0.5), (x0, 3.0))):
        R.lampu_titik(f"lampu_lapangan3_{i}", (lx, ly, 3.0), "#ffd8a8", watt=160, jari=0.2, koleksi=kol_tg)
    # meja peserta bernomor, kompor kecil, wajan
    taplak = [M.polos(f"taplak3_{i}", w, kasar=0.85) for i, w in enumerate(("#f4f0e6", "#e8f0f8", "#f8e8e8", "#eef4e4"))]
    for i, no in enumerate((5, 6, 7, 8)):
        mx, my = x0 - 2.7 + i * 1.8, 1.6
        L["meja_xy"][no] = (mx, my)
        B.kotak(f"meja_peserta3_{no}", (1.3, 0.65, 0.76), (mx, my, 0.38), 0.02, bahan=taplak[i], koleksi=kol)
        PT.papan(f"nomor_meja3_{no}", f"NO. {no}", folder / "prop", kol_tg, lokasi=(mx, my - 0.335, 0.55), lebar=0.42, tinggi=0.22,
                 warna_papan="#ffffff", cat="#c0262a", kayu=False)
        _kompor(f"kompor_peserta3_{no}", (mx + 0.2, my, 0.81), kol)
        w = B.silinder(f"wajan3_{no}", 0.2, 0.06, (mx + 0.2, my, 0.89), jari_atas=0.24, bahan=M.polos("wajan3", "#2a2a2c", kilap=0.25), koleksi=kol, seg=22)
        L.setdefault("wajan", {})[no] = w
        api = B.silinder(f"api3_{no}", 0.07, 0.03, (mx + 0.2, my, 0.865), bahan=M.cahaya("api3", "#5aa0ff", 6), koleksi=kol_tg, seg=12)
        L["api"].append(api)
        for j, (bx, w_) in enumerate(((-0.35, "#e8d27a"), (-0.2, "#c84a2a"), (-0.45, "#4aa84a"))):
            B.silinder(f"bahan_meja3_{no}_{j}", 0.05, 0.08, (mx + bx, my - 0.15 + j * 0.12, 0.8), bahan=M.polos(f"bahan3_{j}", w_), koleksi=kol, seg=10)
    # umbul-umbul di kiri dan kanan
    for i, ux in enumerate((x0 - 6.2, x0 - 4.0, x0 + 4.0, x0 + 6.2)):
        B.silinder(f"tiang_umbul3_{i}", 0.04, 5.0, (ux, 5.5, 2.5), bahan=tiang, koleksi=kol, seg=8)
        kain = B.bidang(f"umbul3_{i}", 0.4, 2.2, (ux + 0.22, 5.5, 3.6), bahan=M.polos(f"umbul3_{i % 2}", ("#e8302e", "#f2c12e")[i % 2], kasar=0.8), koleksi=kol_tg)
        L["umbul"].append(kain)
    # rumah warga di belakang dan pohon
    for i, (rx, w_) in enumerate(((x0 - 9, "#e7d3a6"), (x0 - 4.5, "#b9d3c2"), (x0 + 4.8, "#f0c7b4"), (x0 + 9.2, "#cfd7e8"))):
        _rumah(f"rumah_lap3_{i}", rx, 9.5, kol, w_)
    L["goyang"] += L1._pohon("pohon_lap3_a", x0 - 7.0, 7.0, kol, kol_tg, tinggi=3.8, daun="#2f5a30", jari=1.5)
    L["goyang"] += L1._pohon("pohon_lap3_b", x0 + 7.2, 7.2, kol, kol_tg, tinggi=3.4, daun="#2f5a30", jari=1.4)
    langit = M.gambar("langit_lap3", tekstur_langit_malam(folder, "langit_lap3"), kasar=1.0, emisi=1.0)
    B.bidang("langit_lap3", 60, 24, (x0, 22, 10), bahan=langit, koleksi=kol_tg)
    # kursi plastik penonton di pinggir
    for i in range(6):
        B.kotak(f"kursi_penonton3_{i}", (0.42, 0.42, 0.42), (x0 - 4.8 + i * 0.5, -0.6, 0.21), 0.05,
                bahan=M.polos(f"kursi_plastik3_{i % 3}", ("#e83a3a", "#3a7ae8", "#2aa84a")[i % 3], kilap=0.2), koleksi=kol)
    return L


def kembang_lidi(nama, kol):
    """Kembang api lidi: batang kawat abu dengan percikan menyala di ujung."""
    ob = B.silinder(nama, 0.006, 0.36, (0, 0, 0), bahan=M.polos("kawat_lidi3", "#8a8a8a"), koleksi=kol, seg=6)
    perc = B.bola(f"{nama}_percik", 0.05, (0, 0, 0.18), bahan=M.cahaya("percik_lidi3", "#fff0b0", 25), induk=ob, koleksi=kol, seg=8)
    rnd = random.Random(nama)
    for i in range(10):
        a, b = rnd.uniform(0, 6.28), rnd.uniform(-1, 1)
        B.bola(f"{nama}_bunga_{i}", 0.01, (math.cos(a) * 0.09, math.sin(a) * 0.09, 0.18 + b * 0.07), bahan=M.cahaya("percik_lidi3b", "#ffd060", 30),
               induk=ob, koleksi=kol, seg=4)
    return ob, perc


# ------------------------------------------------------------------ 3. gang menuju rumah, malam
def gang(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = GANG_X
    L = {"goyang": []}
    B.lantai("jalan_gang3", 3.0, 30, (x0, 5, 0), bahan=M.gambar("paving_gang3", L1.tekstur_paving(folder), kasar=0.85, ulang=(2, 18)), koleksi=kol_tg)
    B.lantai("tanah_gang3", 30, 30, (x0, 5, -0.01), bahan=M.polos("tanah_gang3", "#3e4232", kasar=0.95), koleksi=kol_tg)
    for s in (-1, 1):
        for i in range(5):
            y = -2 + i * 4.2
            B.kotak(f"pagar_gang3_{s}_{i}", (0.12, 3.6, 1.1), (x0 + s * 1.7, y + 1.8, 0.55), 0.01,
                    bahan=M.polos(f"pagar_gang3_{(i + s) % 3}", ("#e8e2d0", "#9ac0b8", "#e8b8a0")[(i + s) % 3], kasar=0.85), koleksi=kol)
            _rumah(f"rumah_gang3_{s}_{i}", x0 + s * 4.2, y, kol, ("#e7d3a6", "#cfd7e8", "#f0c7b4", "#b9d3c2")[(i + (s > 0)) % 4], lebar=3.4, terang=(i + s) % 2 == 0)
            bpy.data.objects[f"rumah_gang3_{s}_{i}_dinding"].rotation_euler = (0, 0, r(-90 * s))
    # lampu jalan kuning (terlihat) di dua tiang
    for i, (lx, ly) in enumerate(((x0 - 1.4, 1.0), (x0 + 1.4, 7.0))):
        B.silinder(f"tiang_jalan3_{i}", 0.05, 3.0, (lx, ly, 1.5), bahan=M.polos("tiang_jalan3", "#4a4a50"), koleksi=kol, seg=8)
        B.kotak(f"lengan_jalan3_{i}", (0.6, 0.06, 0.06), (lx + (0.3 if lx < x0 else -0.3), ly, 3.0), 0.01, bahan=M.polos("tiang_jalan3", "#4a4a50"), koleksi=kol)
        B.bola(f"bohlam_jalan3_{i}", 0.09, (lx + (0.55 if lx < x0 else -0.55), ly, 2.92), (1, 1, 0.8), bahan=M.cahaya("bohlam_jalan3", "#ffcf7a", 18), koleksi=kol_tg, seg=12)
        R.lampu_titik(f"lampu_jalan3_{i}", (lx + (0.55 if lx < x0 else -0.55), ly, 2.8), "#ffc27a", watt=180, jari=0.08, koleksi=kol_tg)
    L["goyang"] += L1._pohon("pohon_gang3", x0 + 2.6, 9.0, kol, kol_tg, tinggi=3.4, daun="#2a4a2c", jari=1.3)
    for i in range(4):
        B.silinder(f"pot_gang3_{i}", 0.14, 0.25, (x0 + (-1.45 if i % 2 else 1.45), -0.5 + i * 2.4, 0.13), jari_atas=0.17,
                   bahan=M.polos("pot_gang3", "#b8643a"), koleksi=kol, seg=12)
        L["goyang"].append(B.bola(f"tanaman_gang3_{i}", 0.2, (x0 + (-1.45 if i % 2 else 1.45), -0.5 + i * 2.4, 0.42), bahan=M.polos("tanaman_gang3", "#3a7a3a"), koleksi=kol, seg=12))
    langit = M.gambar("langit_gang3", tekstur_langit_malam(folder, "langit_gang3"), kasar=1.0, emisi=1.0)
    B.bidang("langit_gang3", 40, 20, (x0, 26, 8), bahan=langit, koleksi=kol_tg)
    return L


# ------------------------------------------------------------------ 4. teras rumah Arga malam
def teras(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = TERAS_X
    L = {"goyang": [], "kembang": []}
    B.lantai("halaman_teras3", 30, 30, (x0, 0, -0.01), bahan=M.polos("halaman_teras3", "#3e4a32", kasar=0.95), koleksi=kol_tg)
    B.kotak("lantai_teras3", (6.0, 3.0, 0.12), (x0, 0.4, 0.06), 0.01, bahan=M.gambar("ubin_teras3", L1.tekstur_ubin(folder, "ubin_teras3", "#d8cfbe", "#c4b9a2"), ulang=(4, 2)), koleksi=kol)
    # dinding depan rumah, pintu terbuka bercahaya, jendela
    dind = M.polos("dinding_rumah3", "#f0dca8", kasar=0.85)
    B.kotak("rumah3_depan_a", (2.2, 0.2, 3.2), (x0 - 1.9, 2.0, 1.6), 0.0, bahan=dind, koleksi=kol)
    B.kotak("rumah3_depan_b", (2.6, 0.2, 3.2), (x0 + 1.7, 2.0, 1.6), 0.0, bahan=dind, koleksi=kol)
    B.kotak("rumah3_atas_pintu", (1.2, 0.2, 1.1), (x0 - 0.2, 2.0, 2.65), 0.0, bahan=dind, koleksi=kol)
    B.kotak("pintu_terang3", (1.0, 0.05, 2.1), (x0 - 0.2, 2.15, 1.05), 0.0, bahan=M.cahaya("pintu_terang3", "#ffd49a", 1.2), koleksi=kol_tg)
    B.kotak("daun_pintu3", (0.06, 0.9, 2.0), (x0 + 0.3, 2.5, 1.0), 0.01, bahan=M.polos("daun_pintu3", "#6e4528"), koleksi=kol)
    B.kotak("jendela_rumah3", (1.0, 0.06, 0.9), (x0 + 1.6, 1.88, 1.6), 0.01, bahan=M.cahaya("jendela_rumah3", "#ffcf8a", 1.4), koleksi=kol_tg)
    B.kotak("gorden_rumah3", (0.5, 0.04, 0.95), (x0 + 1.35, 1.85, 1.6), 0.01, bahan=M.polos("gorden3", "#c84a4a"), koleksi=kol)
    # atap dan kanopi teras
    B.kotak("atap_rumah3", (7.0, 3.5, 0.12), (x0, 2.4, 3.3), 0.01, bahan=M.polos("genteng3", "#a8452f", kasar=0.7), koleksi=kol).rotation_euler = (r(-18), 0, 0)
    B.kotak("kanopi3", (6.0, 2.4, 0.06), (x0, 0.55, 2.7), 0.01, bahan=M.polos("kanopi3", "#d8d8d0"), koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"tiang_teras3_{s}", (0.12, 0.12, 2.6), (x0 + s * 2.8, -0.55, 1.4), 0.01, bahan=M.polos("tiang_teras3", "#f4f0e6"), koleksi=kol)
    # lampu teras bohlam kuning (terlihat, sumber cahaya utama)
    B.silinder("fiting_teras3", 0.03, 0.1, (x0 - 0.9, 1.85, 2.4), bahan=M.polos("fiting3", "#f4f4f0"), koleksi=kol, seg=8).rotation_euler = (r(90), 0, 0)
    B.bola("bohlam_teras3", 0.07, (x0 - 0.9, 1.75, 2.38), (1, 1, 1.2), bahan=M.cahaya("bohlam_teras3", "#ffd07a", 16), koleksi=kol_tg, seg=12)
    R.lampu_titik("lampu_teras3", (x0 - 0.9, 1.6, 2.35), "#ffc27a", watt=150, jari=0.06, koleksi=kol_tg)
    # kursi plastik dan meja kecil
    L["kursi"] = {}
    for i, (kx, w_) in enumerate(((x0 - 0.9, "#2a8a5a"), (x0 + 0.6, "#2a8a5a"))):
        L["kursi"][i] = (kx, 1.15)
    B.kotak("meja_teras3", (0.5, 0.5, 0.5), (x0 - 0.15, 1.3, 0.37), 0.03, bahan=M.polos("meja_teras3", "#2a8a5a", kilap=0.2), koleksi=kol)
    B.silinder("gelas_teh3", 0.04, 0.1, (x0 - 0.05, 1.3, 0.67), bahan=M.kaca("gelas_teh3", "#c8803a"), koleksi=kol, seg=12)
    # pot bunga dan pagar rendah
    for i, px in enumerate((x0 - 2.5, x0 - 2.0, x0 + 2.2, x0 + 2.6)):
        B.silinder(f"pot_teras3_{i}", 0.15, 0.28, (px, -0.6, 0.26), jari_atas=0.18, bahan=M.polos("pot_teras3", "#b8643a"), koleksi=kol, seg=12)
        L["goyang"].append(B.bola(f"bunga_teras3_{i}", 0.22, (px, -0.6, 0.6), bahan=M.polos(f"daun_teras3", "#3a7a3a"), koleksi=kol, seg=12))
        B.bola(f"kuntum_teras3_{i}", 0.05, (px + 0.08, -0.7, 0.75), bahan=M.polos(f"kuntum3_{i % 2}", ("#e84a6a", "#f2c12e")[i % 2]), koleksi=kol, seg=8)
    for i in range(12):
        B.kotak(f"pagar_teras3_{i}", (0.06, 0.06, 0.9), (x0 - 4.4 + i * 0.8, -3.2, 0.45), 0.01, bahan=M.polos("pagar_teras3", "#e8e8e0"), koleksi=kol)
    B.kotak("pagar_teras3_atas", (9.6, 0.06, 0.08), (x0, -3.2, 0.88), 0.01, bahan=M.polos("pagar_teras3", "#e8e8e0"), koleksi=kol)
    L["goyang"] += L1._pohon("pohon_teras3", x0 - 4.0, 0.2, kol, kol_tg, tinggi=3.6, daun="#2a4a2c", jari=1.3)
    # rumah tetangga dan langit malam dengan kembang api di atas rumah
    _rumah("rumah_tetangga3", x0 + 6.5, 1.5, kol, "#cfd7e8", lebar=4.0)
    langit = M.gambar("langit_teras3", tekstur_langit_malam(folder, "langit_teras3"), kasar=1.0, emisi=1.0)
    B.bidang("langit_teras3", 60, 30, (x0, 24, 12), bahan=langit, koleksi=kol_tg)
    for i, (dx, z, w_) in enumerate(((-3.0, 9.0, "#ff5a5a"), (2.5, 10.5, "#5ab0ff"), (0.0, 12.0, "#ffd23a"), (5.0, 8.5, "#7aff8a"), (-5.5, 11.0, "#e070ff"))):
        L["kembang"].append(kembang_api(f"kembang_teras3_{i}", (x0 + dx * 1.2, 12.0, z + 1.5), w_, kol_tg, jari=2.6 + i * 0.3, kuat=14.0))
    return L


# ------------------------------------------------------------------ 5. kamar Arga tengah malam
def kamar(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = KAMAR_X
    L = {"kembang": [], "goyang": []}
    B.lantai("lantai_kamar3", 8, 8, (x0, 0, 0), bahan=M.gambar("ubin_kamar3", L1.tekstur_ubin(folder, "ubin_kamar3", "#d6cdb8", "#c4b9a2"), ulang=(5, 5)), koleksi=kol_tg)
    dind = M.polos("dinding_kamar3", "#9cc0dc", kasar=0.85)
    B.kotak("kamar3_kiri_jendela", (1.4, 0.15, 2.9), (x0 - 1.95, 2.0, 1.45), 0.0, bahan=dind, koleksi=kol)
    B.kotak("kamar3_kanan_jendela", (2.2, 0.15, 2.9), (x0 + 1.55, 2.0, 1.45), 0.0, bahan=dind, koleksi=kol)
    B.kotak("kamar3_bawah_jendela", (1.6, 0.15, 1.0), (x0 - 0.45, 2.0, 0.5), 0.0, bahan=dind, koleksi=kol)
    B.kotak("kamar3_atas_jendela", (1.6, 0.15, 0.7), (x0 - 0.45, 2.0, 2.55), 0.0, bahan=dind, koleksi=kol)
    B.kotak("kamar3_kiri", (0.15, 5, 2.9), (x0 - 2.6, -0.5, 1.45), 0.0, bahan=dind, koleksi=kol)
    B.kotak("kamar3_kanan", (0.15, 5, 2.9), (x0 + 2.6, -0.5, 1.45), 0.0, bahan=dind, koleksi=kol)
    B.kotak("kamar3_plafon", (5.4, 5, 0.08), (x0, -0.5, 2.92), 0.0, bahan=M.polos("plafon_kamar3", "#f4f1ea"), koleksi=kol)
    # jendela terbuka ke langit malam (kembang api di luar)
    for dx in (-1.25, 0.35):
        B.kotak(f"kusen_kamar3_{dx}", (0.06, 0.2, 1.2), (x0 + dx, 2.0, 1.6), 0.0, bahan=M.polos("kusen_kamar3", "#f4f0e6"), koleksi=kol)
    for dz in (1.0, 2.2):
        B.kotak(f"kusen_kamar3_h{dz}", (1.66, 0.2, 0.06), (x0 - 0.45, 2.0, dz), 0.0, bahan=M.polos("kusen_kamar3", "#f4f0e6"), koleksi=kol)
    gor = M.polos("gorden_kamar3", "#f2c12e", kasar=0.85)
    for s, dx in ((-1, -1.35), (1, 0.45)):
        L["goyang"].append(B.kotak(f"gorden_kamar3_{s}", (0.3, 0.05, 1.5), (x0 + dx, 1.88, 1.6), 0.01, bahan=gor, koleksi=kol))
    langit = M.gambar("langit_kamar3", tekstur_langit_malam(folder, "langit_kamar3"), kasar=1.0, emisi=1.0)
    B.bidang("langit_kamar3", 30, 16, (x0, 18, 6), bahan=langit, koleksi=kol_tg)
    for i, (rx, w_) in enumerate(((x0 - 3.5, "#e7d3a6"), (x0 + 1.5, "#f0c7b4"))):
        _rumah(f"rumah_jendela3_{i}", rx, 8.0, kol, w_, lebar=3.5)
    for i, (dx, z, w_) in enumerate(((-1.8, 5.2, "#ff5a5a"), (1.2, 6.2, "#5ab0ff"), (-0.4, 7.0, "#ffd23a"), (2.6, 4.8, "#7aff8a"))):
        L["kembang"].append(kembang_api(f"kembang_kamar3_{i}", (x0 + dx, 14.0, z), w_, kol_tg, jari=1.3 + 0.2 * i))
    # meja belajar di bawah jendela, kursi, lampu meja menyala (terlihat)
    kayu = M.gambar("kayu_kamar3", tekstur_kayu(folder, "kayu_kamar3", "#a87a4a"), kasar=0.7)
    mx, my = x0 - 0.45, 1.45
    L["meja_xy"] = (mx, my)
    B.kotak("meja_belajar3", (1.5, 0.7, 0.05), (mx, my, 0.76), 0.01, bahan=kayu, koleksi=kol)
    for sx in (-0.7, 0.7):
        B.kotak(f"kaki_belajar3_{sx}", (0.05, 0.65, 0.74), (mx + sx, my, 0.37), 0.01, bahan=kayu, koleksi=kol)
    B.kotak("kursi_belajar3", (0.45, 0.42, 0.05), (mx, my - 0.75, 0.44), 0.01, bahan=M.polos("kursi_belajar3", "#3a6ab8"), koleksi=kol)
    for sx in (-0.2, 0.2):
        for sy in (-0.18, 0.18):
            B.kotak(f"kaki_kursi3_{sx}_{sy}", (0.04, 0.04, 0.44), (mx + sx, my - 0.75 + sy, 0.22), 0.01, bahan=M.polos("kaki_kursi3", "#2a2a2e"), koleksi=kol)
    lx, ly = mx + 0.55, my + 0.15
    B.silinder("kaki_lampu_meja3", 0.08, 0.03, (lx, ly, 0.8), bahan=M.polos("lampu_meja3", "#e8473c", kilap=0.3), koleksi=kol, seg=14)
    B.silinder("batang_lampu_meja3", 0.012, 0.36, (lx, ly, 0.98), bahan=M.polos("lampu_meja3", "#e8473c", kilap=0.3), koleksi=kol, seg=8)
    B.silinder("kap_lampu_meja3", 0.06, 0.12, (lx - 0.06, ly, 1.15), jari_atas=0.11, bahan=M.polos("lampu_meja3", "#e8473c", kilap=0.3), koleksi=kol, seg=14).rotation_euler = (0, r(150), 0)
    B.bola("bohlam_meja3", 0.035, (lx - 0.1, ly, 1.11), bahan=M.cahaya("bohlam_meja3", "#fff0c0", 22), koleksi=kol_tg, seg=10)
    R.lampu_titik("lampu_meja3", (lx - 0.12, ly, 1.08), "#ffd49a", watt=45, jari=0.04, koleksi=kol_tg)
    L["celengan"] = celengan("celengan_kamar3", kol, (mx - 0.5, my + 0.15, 0.91), 1.0)
    L["celengan"].rotation_euler = (0, 0, r(-150))
    for i, w_ in enumerate(("#e84a3a", "#3a8ae8", "#2aa84a")):
        B.kotak(f"buku_rak3_{i}", (0.06, 0.2, 0.26), (mx - 0.65 + i * 0.07, my + 0.22, 0.92), 0.005, bahan=M.polos(f"buku_rak3_{i}", w_), koleksi=kol)
    L["krayon"] = B.silinder("krayon_kamar3", 0.012, 0.11, (mx + 0.25, my - 0.1, 0.795), bahan=M.polos("krayon_kuning_kamar3", "#f6c81e"), koleksi=kol, seg=10)
    L["krayon"].rotation_euler = (0, r(90), r(30))
    # kasur dan poster
    B.kotak("kasur_kamar3", (1.1, 2.0, 0.45), (x0 + 1.8, -0.4, 0.22), 0.06, bahan=M.polos("seprai_kamar3", "#e8f0f8"), koleksi=kol)
    B.kotak("bantal_kamar3", (0.6, 0.35, 0.14), (x0 + 1.8, 0.4, 0.52), 0.06, bahan=M.polos("bantal_kamar3", "#ffffff"), koleksi=kol)
    PT.kertas("poster_kamar3", "JUARA\nMASAK 2027?", folder / "prop", kol_tg, lokasi=(x0 + 1.6, 1.91, 1.8), lebar=0.6, tinggi=0.7,
              garis_buku=False, warna_kertas="#ffe08a", tinta="#2a2a6a")
    B.bola("lampu_plafon_mati3", 0.12, (x0, -0.5, 2.82), bahan=M.polos("lampu_mati3", "#e8e8e0"), koleksi=kol, seg=12)
    return L
