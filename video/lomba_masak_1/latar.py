"""Latar baru Lomba Masak bagian 1: pos ronda RT pagi, teras dan halaman rumah Arga, dapur Bunda, meja kilas balik.

Semua model dibuat baru di file ini (tidak diambil dari video sebelumnya). Tiap latar ditaruh berjauhan di sumbu X:
  pos ronda di x=0, teras di x=40, dapur di x=80, kilas balik buku SD di x=120.
Tokoh tanpa putaran menghadap -Y; kamera umumnya di -Y menghadap +Y.
"""
import math
import random
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from arga import bentuk as B, bahan as M, render as R
from arga import prop_tulisan as PT

r = math.radians
AKAR = Path(__file__).resolve().parents[2]
FONT_CAT = AKAR / "font" / "Oswald-Bold.woff"

POS_X, TERAS_X, DAPUR_X, KILAS_X = 0.0, 40.0, 80.0, 120.0


def _hex(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ------------------------------------------------------------------ tekstur
def tekstur_paving(folder):
    p = Path(folder) / "paving.png"
    if p.exists():
        return p
    im = Image.new("RGB", (1024, 1024), (152, 146, 138))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for y in range(0, 1024, 64):
        geser = 32 if (y // 64) % 2 else 0
        for x in range(-64, 1024, 64):
            g = rnd.randint(-14, 14)
            c = (150 + g, 144 + g, 134 + g)
            d.rectangle([x + geser + 3, y + 3, x + geser + 61, y + 61], fill=c)
    im.save(p)
    return p


def tekstur_seng(folder):
    p = Path(folder) / "seng.png"
    if p.exists():
        return p
    im = Image.new("RGB", (512, 512), (150, 158, 160))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 32):
        d.rectangle([x, 0, x + 12, 512], fill=(176, 182, 184))
    rnd = random.Random(3)
    for _ in range(40):
        x, y = rnd.randint(0, 512), rnd.randint(0, 512)
        d.ellipse([x, y, x + rnd.randint(10, 40), y + rnd.randint(8, 30)], fill=(146, 106, 70))
    im.filter(ImageFilter.GaussianBlur(1.5)).save(p)
    return p


def tekstur_kayu(folder, nama, warna="#8a5a34"):
    p = Path(folder) / f"{nama}.png"
    if p.exists():
        return p
    im = Image.new("RGB", (512, 512), _hex(warna)[:3])
    d = ImageDraw.Draw(im)
    rnd = random.Random(nama)
    for y in range(0, 512, 4):
        g = rnd.randint(-18, 18)
        c = tuple(max(0, min(255, v + g)) for v in _hex(warna)[:3])
        d.line([(0, y), (512, y + rnd.randint(-3, 3))], fill=c, width=4)
    im.filter(ImageFilter.GaussianBlur(1)).save(p)
    return p


def tekstur_ubin(folder, nama, a="#e9e2d2", b="#d6cdb8", n=8):
    p = Path(folder) / f"{nama}.png"
    if p.exists():
        return p
    im = Image.new("RGB", (512, 512), _hex(a)[:3])
    d = ImageDraw.Draw(im)
    s = 512 // n
    for i in range(n):
        for j in range(n):
            if (i + j) % 2:
                d.rectangle([i * s, j * s, i * s + s, j * s + s], fill=_hex(b)[:3])
            d.rectangle([i * s, j * s, i * s + s, j * s + s], outline=(190, 182, 166), width=3)
    im.save(p)
    return p


def tekstur_spanduk(folder):
    p = Path(folder) / "spanduk.png"
    W, H = 2400, 520
    im = Image.new("RGB", (W, H), (214, 46, 46))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(255, 214, 80), width=12)
    f1 = ImageFont.truetype(str(FONT_CAT), 150)
    f2 = ImageFont.truetype(str(FONT_CAT), 118)
    for teks, f, y, c in (("LOMBA MASAK MALAM TAHUN BARU", f1, 50, (255, 255, 255)),
                          ("HADIAH: KOMPOR GAS 2 TUNGKU", f2, 270, (255, 222, 90))):
        w = d.textlength(teks, font=f)
        d.text(((W - w) / 2, y), teks, font=f, fill=c, stroke_width=5, stroke_fill=(110, 20, 20))
    im.save(p)
    return p


def tekstur_daftar(folder):
    """Kertas pengumuman daftar peserta di papan gabus: nama Arga di nomor 7."""
    p = Path(folder) / "daftar_peserta.png"
    W, H = 1100, 1450
    im = Image.new("RGB", (W, H), (250, 247, 238))
    d = ImageDraw.Draw(im)
    fj = ImageFont.truetype(str(FONT_CAT), 84)
    fs = ImageFont.truetype(str(FONT_CAT), 56)
    fn = ImageFont.truetype(str(FONT_CAT), 74)
    for teks, f, y in (("LOMBA MASAK", fj, 50), ("MALAM TAHUN BARU - RT 07", fs, 150), ("DAFTAR PESERTA", fs, 230)):
        w = d.textlength(teks, font=f)
        d.text(((W - w) / 2, y), teks, font=f, fill=(40, 40, 60))
    d.line([(80, 315), (W - 80, 315)], fill=(200, 60, 60), width=6)
    nama = ["Bu Wati", "Bu Ningsih", "Pak Darto", "Mbak Rini", "Bu Sum", "Pak Kus", "ARGA", "Bu Endah"]
    for i, n in enumerate(nama):
        y = 360 + i * 128
        c = (190, 30, 30) if n == "ARGA" else (40, 40, 60)
        d.text((120, y), f"{i + 1}.  {n}", font=fn, fill=c)
        if n == "ARGA":
            d.rectangle([100, y - 6, 640, y + 104], outline=(230, 180, 40), width=8)
    im.save(p)
    return p


def tekstur_langit(folder, nama, atas="#7fb6e8", bawah="#d6ecfa"):
    p = Path(folder) / f"{nama}.png"
    im = Image.new("RGB", (512, 512))
    a, b = _hex(atas)[:3], _hex(bawah)[:3]
    d = ImageDraw.Draw(im)
    for y in range(512):
        t = y / 511
        d.line([(0, y), (512, y)], fill=tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)))
    rnd = random.Random(nama)
    for _ in range(9):
        x, y = rnd.randint(0, 512), rnd.randint(30, 260)
        for k in range(5):
            dx, dy = rnd.randint(-40, 40), rnd.randint(-10, 10)
            d.ellipse([x + dx - 40, y + dy - 18, x + dx + 40, y + dy + 18], fill=(250, 252, 255))
    im.filter(ImageFilter.GaussianBlur(4)).save(p)
    return p


# ------------------------------------------------------------------ alat kecil
def _pohon(nama, x, y, kol, kol_tg, tinggi=3.2, daun="#4f9a45", jari=1.3, rnd=None):
    rnd = rnd or random.Random(nama)
    batang = M.polos(f"{nama}_batang", "#6b4a32", kasar=0.9)
    B.silinder(f"{nama}_batang", 0.16, tinggi * 0.6, (x, y, tinggi * 0.3), jari_atas=0.11, bahan=batang, koleksi=kol)
    daun_m = M.polos(f"{nama}_daun", daun, kasar=0.8)
    obs = []
    for i in range(6):
        a = i / 6 * 6.28
        ob = B.bola(f"{nama}_daun_{i}", jari * rnd.uniform(0.55, 0.75),
                    (x + math.cos(a) * jari * 0.55, y + math.sin(a) * jari * 0.45, tinggi * 0.7 + rnd.uniform(-0.2, 0.4)),
                    bahan=daun_m, koleksi=kol_tg, seg=16)
        obs.append(ob)
    obs.append(B.bola(f"{nama}_daun_atas", jari * 0.8, (x, y, tinggi * 0.95), bahan=daun_m, koleksi=kol_tg, seg=16))
    return obs


def _rumah(nama, x, y, kol, warna, lebar=4.0, tinggi=2.8, atap="#a8452f", pintu=True, jendela=True):
    dinding = M.polos(f"{nama}_dinding", warna, kasar=0.85)
    B.kotak(f"{nama}_dinding", (lebar, 3.0, tinggi), (x, y + 1.5, tinggi / 2), 0.03, bahan=dinding, koleksi=kol)
    m_atap = M.polos(f"{nama}_atap", atap, kasar=0.7)
    for s in (-1, 1):
        ob = B.kotak(f"{nama}_atap_{s}", (lebar + 0.5, 1.9, 0.08), (x, y + 1.5 + s * 0.78, tinggi + 0.55), 0.01, bahan=m_atap, koleksi=kol)
        ob.rotation_euler = (r(-32 * s), 0, 0)
    if pintu:
        B.kotak(f"{nama}_pintu", (0.85, 0.06, 1.9), (x - lebar * 0.2, y - 0.01, 0.95), 0.02,
                bahan=M.polos(f"{nama}_pintu", "#6e4528", kasar=0.6), koleksi=kol)
    if jendela:
        B.kotak(f"{nama}_jendela", (0.9, 0.06, 0.8), (x + lebar * 0.22, y - 0.01, 1.5), 0.02,
                bahan=M.polos(f"{nama}_kaca", "#9cc6dc", kasar=0.15, kilap=0.3), koleksi=kol)
        B.kotak(f"{nama}_kusen", (1.0, 0.07, 0.08), (x + lebar * 0.22, y - 0.02, 1.08), 0.01,
                bahan=M.polos(f"{nama}_kusen", "#f2efe6"), koleksi=kol)


def _bendera_kertas(nama, a, b, kol_tg, n=14, kendur=0.35):
    warna = ["#e8473c", "#f2c12e", "#3f8fd2", "#5fb55a", "#f08a3c", "#c25bb8"]
    obs = []
    tali = M.polos(f"{nama}_tali", "#f4f0e6")
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - kendur * math.sin(t * math.pi)
        if i < n:
            ob = B.bidang(f"{nama}_{i}", 0.2, 0.26, (x, y, z - 0.14), (0, 0, 0),
                          bahan=M.polos(f"{nama}_w{i % 6}", warna[i % 6], kasar=0.7), koleksi=kol_tg)
            for v in ob.data.vertices:
                if v.co.z < 0:
                    v.co.x *= 0.05
            obs.append(ob)
        B.bola(f"{nama}_simpul_{i}", 0.015, (x, y, z), bahan=tali, koleksi=kol_tg, seg=8)
    return obs


# ------------------------------------------------------------------ 1. pos ronda RT pagi
def pos_ronda(kol, kol_tg, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    x0 = POS_X
    L = {"goyang": [], "bendera": []}
    jalan = M.gambar("paving_pos", tekstur_paving(folder), kasar=0.85, ulang=(10, 10))
    B.lantai("jalan_pos", 40, 40, (x0, 4, 0), bahan=jalan, koleksi=kol_tg)
    # gubuk pos ronda: bale kayu, 4 tiang, atap seng miring
    kayu = M.gambar("kayu_pos", tekstur_kayu(folder, "kayu_pos", "#8b5a33"), kasar=0.8)
    gx, gy = x0 - 0.2, 3.4
    for i, (dx, dy) in enumerate(((-1.4, -0.9), (1.4, -0.9), (-1.4, 0.9), (1.4, 0.9))):
        B.kotak(f"pos_tiang_{i}", (0.14, 0.14, 2.5), (gx + dx, gy + dy, 1.25), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("pos_bale", (3.0, 2.0, 0.12), (gx, gy, 0.55), 0.02, bahan=kayu, koleksi=kol)
    for i in range(5):
        B.kotak(f"pos_kaki_bale_{i}", (0.1, 0.1, 0.5), (gx - 1.3 + i * 0.65, gy - 0.9, 0.25), 0.01, bahan=kayu, koleksi=kol)
    B.kotak("pos_dinding_belakang", (2.9, 0.08, 1.2), (gx, gy + 0.95, 1.2), 0.01, bahan=kayu, koleksi=kol)
    seng = M.gambar("seng_pos", tekstur_seng(folder), kasar=0.45, ulang=(3, 2))
    ob = B.kotak("pos_atap", (3.6, 2.6, 0.05), (gx, gy, 2.62), 0.0, bahan=seng, koleksi=kol)
    ob.rotation_euler = (r(-9), 0, 0)
    # kentongan tergantung
    B.silinder("kentongan", 0.08, 0.55, (gx + 1.2, gy - 0.85, 1.85), bahan=M.polos("kentongan", "#a86a3a", kasar=0.7), koleksi=kol)
    # papan nama pos
    PT.papan("papan_pos", "POS RONDA\nRT 07", folder / "prop", kol, lokasi=(gx, gy - 1.02, 2.25), lebar=1.2, tinggi=0.42,
             warna_papan="#2f6fb0", cat="#ffffff", kayu=False)
    # papan pengumuman gabus di depan kanan pos, dengan daftar peserta
    px, py = x0 + 1.7, 1.9
    L["papan_xy"] = (px, py)
    B.kotak("papan_bingkai", (1.3, 0.08, 1.05), (px, py, 1.55), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("papan_gabus", (1.18, 0.04, 0.93), (px, py - 0.04, 1.55), 0.01, bahan=M.polos("gabus", "#c49a6c", kasar=0.95), koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"papan_kaki_{s}", (0.07, 0.07, 1.1), (px + s * 0.55, py + 0.02, 0.55), 0.01, bahan=kayu, koleksi=kol)
    daftar = M.gambar("daftar_peserta", tekstur_daftar(folder), kasar=0.7)
    ob = B.bidang("daftar_peserta", 0.5, 0.66, (px - 0.25, py - 0.07, 1.56), bahan=daftar, koleksi=kol_tg)
    L["daftar"] = ob
    # kertas lain di papan (jadwal ronda, kerja bakti)
    PT.kertas("kertas_ronda", "Jadwal Ronda\nSabtu: Pak Kus", folder / "prop", kol_tg, lokasi=(px + 0.3, py - 0.066, 1.7),
              rotasi=(r(90), 0, r(180)), lebar=0.4, tinggi=0.28, garis_buku=False)
    PT.kertas("kertas_kerjabakti", "Kerja Bakti\nMinggu 07.00", folder / "prop", kol_tg, lokasi=(px + 0.3, py - 0.066, 1.33),
              rotasi=(r(90), 0, r(178)), lebar=0.4, tinggi=0.28, garis_buku=False, warna_kertas="#f7e7a6")
    for i, (dx, dz) in enumerate(((-0.45, 0.85), (-0.05, 0.85), (0.15, 0.62), (0.47, 0.52))):
        B.bola(f"paku_{i}", 0.015, (px - 0.25 + dx * 0.5 + 0.2, py - 0.08, 1.2 + dz * 0.5), bahan=M.polos("paku", "#d83a3a", kilap=0.4), koleksi=kol_tg, seg=8)
    # kotak surat RT di tiang kiri depan pos
    kx, ky = x0 - 1.55, 2.35
    L["kotak_xy"] = (kx, ky)
    B.kotak("kotak_surat_tiang", (0.08, 0.08, 1.0), (kx, ky + 0.08, 0.5), 0.01, bahan=kayu, koleksi=kol)
    B.kotak("kotak_surat", (0.46, 0.3, 0.36), (kx, ky, 1.15), 0.03, bahan=M.polos("kotak_surat", "#2f7fbf", kasar=0.5), koleksi=kol)
    L["kotak_tutup"] = B.kotak("kotak_surat_tutup", (0.48, 0.33, 0.04), (kx, ky, 1.35), 0.01,
                               bahan=M.polos("kotak_tutup", "#25679c", kasar=0.5), koleksi=kol)
    PT.papan("label_kotak", "KOTAK SURAT RT", folder / "prop", kol_tg, lokasi=(kx, ky - 0.16, 1.17), lebar=0.42, tinggi=0.1,
             warna_papan="#ffffff", cat="#2f4f8f", kayu=False)
    # spanduk lomba di antara dua tiang bambu
    bambu = M.polos("bambu", "#c9b064", kasar=0.6)
    for s in (-1, 1):
        B.silinder(f"spanduk_tiang_{s}", 0.05, 3.6, (x0 + s * 2.45, 1.75, 1.8), bahan=bambu, koleksi=kol)
    sp = M.gambar("spanduk", tekstur_spanduk(folder), kasar=0.8)
    L["spanduk"] = B.bidang("spanduk", 4.7, 1.0, (x0, 1.72, 3.05), bahan=sp, koleksi=kol_tg)
    # meja catur dan bangku di kiri pos
    cx, cy = x0 - 3.0, 2.8
    L["catur_xy"] = (cx, cy)
    B.kotak("meja_catur", (0.8, 0.8, 0.07), (cx, cy, 0.72), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("meja_catur_kaki", (0.12, 0.12, 0.7), (cx, cy, 0.35), 0.01, bahan=kayu, koleksi=kol)
    papan_catur = Image.new("RGB", (512, 512), (240, 230, 210))
    dc = ImageDraw.Draw(papan_catur)
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                dc.rectangle([i * 64, j * 64, i * 64 + 64, j * 64 + 64], fill=(110, 70, 40))
    pc = folder / "papan_catur.png"
    papan_catur.save(pc)
    ob = B.bidang("papan_catur", 0.5, 0.5, (cx, cy, 0.762), (r(-90), 0, 0), bahan=M.gambar("papan_catur", pc), koleksi=kol_tg)
    rnd = random.Random(11)
    for i in range(10):
        hitam = i % 2
        B.silinder(f"bidak_{i}", 0.022, 0.06 + rnd.random() * 0.04, (cx - 0.2 + rnd.random() * 0.4, cy - 0.2 + rnd.random() * 0.4, 0.8),
                   bahan=M.polos(f"bidak_{hitam}", "#1e1e22" if hitam else "#f4f0e8", kilap=0.3), koleksi=kol, seg=12)
    for s in (-1, 1):
        B.kotak(f"bangku_catur_{s}", (0.4, 0.4, 0.42), (cx + s * 0.75, cy, 0.21), 0.03, bahan=kayu, koleksi=kol)
    # rumah warga di belakang, pohon mangga, pagar
    _rumah("rumah_pos_1", x0 - 5.5, 7.0, kol, "#e7d3a6")
    _rumah("rumah_pos_2", x0 - 1.0, 7.4, kol, "#b9d3c2", atap="#7d4a32")
    _rumah("rumah_pos_3", x0 + 3.8, 7.0, kol, "#f0c7b4")
    _rumah("rumah_pos_4", x0 + 8.0, 7.2, kol, "#cfd7e8", atap="#5f6f8a")
    L["goyang"] += _pohon("mangga_pos", x0 - 4.6, 4.2, kol, kol_tg, tinggi=3.8, jari=1.5)
    L["goyang"] += _pohon("pohon_pos_kanan", x0 + 5.5, 4.6, kol, kol_tg, tinggi=3.4, daun="#5aa64e")
    # jemuran kerupuk di depan rumah kanan
    B.kotak("tampah_kerupuk", (1.0, 0.7, 0.05), (x0 + 3.9, 4.6, 0.62), 0.02, bahan=M.polos("tampah", "#c8a060", kasar=0.9), koleksi=kol)
    B.kotak("rak_kerupuk", (1.0, 0.7, 0.6), (x0 + 3.9, 4.6, 0.3), 0.02, bahan=kayu, koleksi=kol)
    rnd = random.Random(5)
    for i in range(14):
        B.silinder(f"kerupuk_{i}", 0.07, 0.01, (x0 + 3.5 + rnd.random() * 0.8, 4.35 + rnd.random() * 0.5, 0.66),
                   bahan=M.polos("kerupuk", "#f3e1b0", kasar=0.8), koleksi=kol_tg, seg=12)
    # bendera kertas melintang di atas jalan
    L["bendera"] += _bendera_kertas("bendera_pos_1", (x0 - 2.4, 5.2, 3.35), (x0 + 2.4, 5.2, 3.35), kol_tg)
    L["bendera"] += _bendera_kertas("bendera_pos_2", (x0 - 1.4, 2.4, 2.55), (x0 - 4.6, 4.0, 3.0), kol_tg, n=10)
    # lampion tahun baru (belum menyala) tergantung di atap pos
    for i, dx in enumerate((-1.0, 0.0, 1.0)):
        ob = B.bola(f"lampion_{i}", 0.13, (gx + dx, gy - 1.05, 2.25), (1, 1, 1.25),
                    bahan=M.polos(f"lampion_{i}", ["#e23b3b", "#f2b630", "#e23b3b"][i], kasar=0.6), koleksi=kol, seg=16)
        L["goyang"].append(ob)
    # kucing di atap seng
    kucing = M.polos("kucing", "#e59a4c", kasar=0.8)
    L["kucing"] = B.kotak("kucing_badan", (0.36, 0.18, 0.16), (gx + 0.9, gy + 0.6, 2.78), 0.06, bahan=kucing, koleksi=kol)
    B.kotak("kucing_kepala", (0.16, 0.14, 0.14), (0.2, 0.0, 0.08), 0.05, bahan=kucing, induk=L["kucing"], koleksi=kol)
    # langit dan matahari pagi
    langit = M.gambar("langit_pos", tekstur_langit(folder, "langit_pos"), kasar=1.0, emisi=1.0)
    B.bidang("langit_pos", 60, 22, (x0, 18, 9), bahan=langit, koleksi=kol_tg)
    return L


# ------------------------------------------------------------------ 2. teras dan halaman rumah Arga
def teras(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = TERAS_X
    L = {"goyang": []}
    rumput = M.polos("rumput_teras", "#78a85a", kasar=0.95)
    B.lantai("halaman_teras", 30, 30, (x0, 0, 0), bahan=rumput, koleksi=kol_tg)
    ubin = M.gambar("ubin_teras", tekstur_ubin(folder, "ubin_teras", "#d9c6a6", "#c9b08a"), kasar=0.5, ulang=(4, 2))
    B.kotak("lantai_teras", (6.0, 2.6, 0.16), (x0, 1.3, 0.08), 0.02, bahan=ubin, koleksi=kol)
    dinding = M.polos("dinding_rumah_arga", "#f2e6c8", kasar=0.85)
    B.kotak("dinding_rumah_arga", (7.0, 0.25, 3.0), (x0, 2.75, 1.5), 0.02, bahan=dinding, koleksi=kol)
    B.kotak("pintu_rumah_arga", (1.0, 0.08, 2.1), (x0 - 0.6, 2.6, 1.13), 0.02, bahan=M.polos("pintu_arga", "#7b4a2a", kasar=0.6), koleksi=kol)
    B.kotak("ruang_tamu_gelap", (0.95, 0.04, 2.0), (x0 - 0.6, 2.66, 1.1), 0.0, bahan=M.polos("dalam_rumah", "#5a4636"), koleksi=kol_tg)
    for i, dx in enumerate((1.2, 2.4)):
        B.kotak(f"jendela_arga_{i}", (0.9, 0.06, 1.0), (x0 + dx, 2.6, 1.6), 0.02, bahan=M.polos("kaca_arga", "#a6cfe2", kasar=0.1, kilap=0.3), koleksi=kol)
        B.kotak(f"tirai_arga_{i}", (0.85, 0.03, 0.3), (x0 + dx, 2.56, 1.95), 0.02, bahan=M.polos("tirai_arga", "#e58e8e", kasar=0.9), koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"tiang_teras_{s}", (0.2, 0.2, 2.8), (x0 + s * 2.8, 0.15, 1.4), 0.02, bahan=dinding, koleksi=kol)
    ob = B.kotak("atap_teras", (6.6, 3.0, 0.1), (x0, 1.3, 2.9), 0.02, bahan=M.polos("atap_teras", "#a24a30", kasar=0.7), koleksi=kol)
    ob.rotation_euler = (r(-6), 0, 0)
    # kursi plastik hijau, meja kecil, pot bunga, sandal
    plastik = M.polos("kursi_plastik", "#3f9f6a", kasar=0.4, kilap=0.2)
    kx, ky = x0 + 0.9, 1.5
    L["kursi_xy"] = (kx, ky)
    B.kotak("kursi_plastik_duduk", (0.5, 0.48, 0.06), (kx, ky, 0.62), 0.03, bahan=plastik, koleksi=kol)
    B.kotak("kursi_plastik_sandar", (0.5, 0.06, 0.5), (kx, ky + 0.24, 0.9), 0.03, bahan=plastik, koleksi=kol)
    for i, (dx, dy) in enumerate(((-0.22, -0.2), (0.22, -0.2), (-0.22, 0.2), (0.22, 0.2))):
        B.kotak(f"kursi_plastik_kaki_{i}", (0.05, 0.05, 0.46), (kx + dx, ky + dy, 0.39), 0.01, bahan=plastik, koleksi=kol)
    B.kotak("meja_teras", (0.5, 0.5, 0.45), (kx + 0.75, ky + 0.1, 0.39), 0.02, bahan=M.polos("meja_teras", "#8a5a34"), koleksi=kol)
    B.silinder("gelas_teh", 0.04, 0.11, (kx + 0.7, ky + 0.05, 0.67), bahan=M.kaca("gelas_teh", "#c98a3a"), koleksi=kol)
    for i, dx in enumerate((-2.5, -1.7, 2.0)):
        B.silinder(f"pot_teras_{i}", 0.2, 0.34, (x0 + dx, 0.4, 0.33), jari_atas=0.24, bahan=M.polos(f"pot_{i}", "#b5562f", kasar=0.8), koleksi=kol)
        L["goyang"].append(B.bola(f"tanaman_teras_{i}", 0.32, (x0 + dx, 0.4, 0.75), bahan=M.polos("tanaman_teras", "#4f9a45", kasar=0.8), koleksi=kol_tg, seg=16))
        for k in range(3):
            B.bola(f"bunga_teras_{i}_{k}", 0.05, (x0 + dx - 0.15 + k * 0.15, 0.25, 0.85 + (k % 2) * 0.1),
                   bahan=M.polos(f"bunga_{k}", ["#e8473c", "#f2c12e", "#f08ac0"][k]), koleksi=kol_tg, seg=10)
    for i in range(4):
        B.kotak(f"sandal_{i}", (0.12, 0.28, 0.03), (x0 - 1.4 + i * 0.18, 0.15, 0.175), 0.02,
                bahan=M.polos(f"sandal_{i % 2}", ["#3b5fa8", "#d84b4b"][i % 2], kasar=0.7), koleksi=kol)
    # tanaman halaman untuk disiram Abah, pagar, pohon pisang
    for i in range(6):
        L["goyang"].append(B.bola(f"semak_halaman_{i}", 0.35, (x0 + 2.0 + i * 0.6, -1.6 - (i % 2) * 0.3, 0.3),
                                  bahan=M.polos("semak", "#5aa04c", kasar=0.85), koleksi=kol_tg, seg=14))
    putih = M.polos("pagar_putih", "#f4f1ea", kasar=0.7)
    for i in range(18):
        B.kotak(f"pagar_{i}", (0.08, 0.06, 0.9), (x0 - 4.5 + i * 0.55, -3.6, 0.45), 0.01, bahan=putih, koleksi=kol)
    B.kotak("pagar_palang", (10.0, 0.05, 0.08), (x0, -3.6, 0.7), 0.01, bahan=putih, koleksi=kol)
    L["goyang"] += _pohon("pohon_teras", x0 - 4.2, -1.0, kol, kol_tg, tinggi=3.5, daun="#4e9445")
    _rumah("rumah_seberang", x0 + 6.5, 4.5, kol, "#cfe0f0", pintu=False)
    langit = M.gambar("langit_teras", tekstur_langit(folder, "langit_teras"), kasar=1.0, emisi=1.0)
    B.bidang("langit_teras", 60, 22, (x0, 14, 8), bahan=langit, koleksi=kol_tg)
    # lampu teras (tidak menyala, siang)
    B.bola("lampu_teras_bohlam", 0.07, (x0 - 0.6, 2.5, 2.55), bahan=M.polos("bohlam_mati", "#f6f2e6", kilap=0.5), koleksi=kol_tg)
    return L


# ------------------------------------------------------------------ 3. dapur Bunda
def dapur(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = DAPUR_X
    L = {"goyang": []}
    ubin = M.gambar("ubin_dapur", tekstur_ubin(folder, "ubin_dapur", "#e8e4dc", "#c7cfd6"), kasar=0.5, ulang=(5, 4))
    B.lantai("lantai_dapur", 6, 5, (x0, 0.5, 0), ulang=(1, 1), bahan=ubin, koleksi=kol_tg)
    dinding = M.polos("dinding_dapur", "#f3ead2", kasar=0.85)
    B.kotak("dinding_dapur_belakang", (6.0, 0.15, 2.9), (x0, 2.0, 1.45), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("dinding_dapur_kiri", (0.15, 5.0, 2.9), (x0 - 2.7, 0.0, 1.45), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("dinding_dapur_kanan", (0.15, 5.0, 2.9), (x0 + 2.7, 0.0, 1.45), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("plafon_dapur", (6.0, 5.0, 0.08), (x0, 0.0, 2.92), 0.0, bahan=M.polos("plafon", "#f6f4ee"), koleksi=kol)
    keramik = M.gambar("keramik_dapur", tekstur_ubin(folder, "keramik_dapur", "#ffffff", "#e3eef2", 12), kasar=0.3, ulang=(4, 1))
    B.kotak("keramik_dinding", (4.6, 0.02, 0.7), (x0 - 0.3, 1.91, 1.25), 0.0, bahan=keramik, koleksi=kol_tg)
    # meja dapur keramik + lemari bawah
    meja = M.polos("meja_dapur", "#e8e2d4", kasar=0.4)
    B.kotak("meja_dapur", (4.6, 0.7, 0.08), (x0 - 0.3, 1.55, 0.86), 0.02, bahan=meja, koleksi=kol)
    B.kotak("lemari_bawah", (4.6, 0.65, 0.82), (x0 - 0.3, 1.58, 0.41), 0.02, bahan=M.polos("lemari_dapur", "#7fa6b8", kasar=0.6), koleksi=kol)
    for i in range(4):
        B.kotak(f"gagang_lemari_{i}", (0.12, 0.03, 0.03), (x0 - 1.8 + i * 1.1, 1.24, 0.7), 0.01, bahan=M.polos("gagang", "#c9c9c9", kilap=0.5), koleksi=kol)
    # kompor gas dua tungku tua: tungku kiri berkarat dengan selotip RUSAK, tungku kanan menyala biru
    kx, ky = x0 + 0.2, 1.55
    L["kompor_xy"] = (kx, ky)
    B.kotak("kompor_badan", (0.7, 0.42, 0.12), (kx, ky, 0.96), 0.02, bahan=M.polos("kompor", "#2b2b30", kasar=0.3, kilap=0.4), koleksi=kol)
    B.kotak("kompor_depan", (0.7, 0.03, 0.12), (kx, ky - 0.215, 0.96), 0.01, bahan=M.polos("kompor_depan", "#a8adb2", kasar=0.3, kilap=0.5), koleksi=kol)
    for i, dx in enumerate((-0.2, 0.2)):
        B.silinder(f"kenop_{i}", 0.03, 0.03, (kx + dx, ky - 0.24, 0.96), bahan=M.polos("kenop", "#1a1a1e"), koleksi=kol, seg=12).rotation_euler = (r(90), 0, 0)
        warna = "#7a4a2a" if i == 0 else "#3a3a40"
        B.silinder(f"tungku_{i}", 0.1, 0.03, (kx + dx, ky, 1.035), bahan=M.polos(f"tungku_{i}", warna, kasar=0.6, kilap=0.2), koleksi=kol, seg=20)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            B.kotak(f"penyangga_{i}_{k}", (0.13, 0.02, 0.02), (kx + dx + math.cos(a) * 0.08, ky + math.sin(a) * 0.08, 1.06), 0.0,
                    bahan=M.polos("penyangga", "#202024"), koleksi=kol).rotation_euler = (0, 0, a)
    # selotip RUSAK di tungku kiri
    PT.papan("selotip_rusak", "RUSAK", folder / "prop", kol_tg, lokasi=(kx - 0.2, ky - 0.02, 1.056), rotasi=(r(-90), 0, r(8)),
             lebar=0.22, tinggi=0.07, warna_papan="#e9e0b8", cat="#c0262a", kayu=False)
    # api biru tungku kanan: kelopak api kecil yang berkedip (bukan lingkaran)
    api = M.cahaya("api_biru", "#4f86ff", 14.0)
    L["api"] = []
    for k in range(10):
        a = k / 10 * 6.28
        ob = B.bola(f"api_{k}", 0.018, (kx + 0.2 + math.cos(a) * 0.07, ky + math.sin(a) * 0.07, 1.07), (0.7, 0.7, 1.8), bahan=api, koleksi=kol_tg, seg=10)
        L["api"].append(ob)
    L["lampu_api"] = R.lampu_titik("lampu_api", (kx + 0.2, ky - 0.05, 1.12), "#6f9aff", watt=6, jari=0.05, koleksi=kol_tg)
    # panci sayur di tungku kanan, wajan di meja, rak piring, bak cuci dengan panci mi gosong
    B.silinder("panci_sayur", 0.14, 0.16, (kx + 0.2, ky, 1.15), bahan=M.polos("panci_sayur", "#c9ccd1", kasar=0.25, kilap=0.6), koleksi=kol, seg=24)
    B.silinder("sayur_isi", 0.13, 0.01, (kx + 0.2, ky, 1.225), bahan=M.polos("sayur", "#d9a640", kasar=0.3), koleksi=kol_tg, seg=24)
    L["uap"] = [B.bola(f"uap_{i}", 0.05 + i * 0.015, (kx + 0.2, ky, 1.3 + i * 0.1), bahan=M.polos("uap", "#ffffff", kasar=1.0), koleksi=kol_tg, seg=10)
                for i in range(4)]
    for ob in L["uap"]:
        for s in ob.material_slots:
            pass
    B.silinder("bak_cuci", 0.28, 0.12, (x0 - 1.6, 1.55, 0.86), bahan=M.polos("bak_cuci", "#b9c2c9", kasar=0.2, kilap=0.6), koleksi=kol, seg=24)
    B.silinder("panci_gosong", 0.13, 0.11, (x0 - 1.6, 1.55, 0.93), bahan=M.polos("panci_gosong_bak", "#26201c", kasar=0.7), koleksi=kol, seg=20)
    B.kotak("kran", (0.04, 0.2, 0.04), (x0 - 1.6, 1.78, 1.12), 0.01, bahan=M.polos("kran", "#d0d0d0", kilap=0.7), koleksi=kol)
    rak = M.polos("rak_piring", "#d0d4d8", kasar=0.3, kilap=0.4)
    B.kotak("rak_piring", (0.7, 0.3, 0.5), (x0 + 1.4, 1.75, 1.2), 0.02, bahan=rak, koleksi=kol)
    for i in range(5):
        B.silinder(f"piring_{i}", 0.13, 0.015, (x0 + 1.15 + i * 0.12, 1.75, 1.25), bahan=M.polos(f"piring_{i % 2}", ["#ffffff", "#9fd0e8"][i % 2]), koleksi=kol, seg=20).rotation_euler = (0, r(90), 0)
    # tabung gas biru di bawah, botol kecap, toples
    B.silinder("tabung_gas", 0.15, 0.4, (kx + 0.5, 1.1, 0.2), bahan=M.polos("tabung_gas", "#2f8f5a", kasar=0.4, kilap=0.3), koleksi=kol, seg=20)
    for i, (dx, w) in enumerate(((0.9, "#3a2416"), (1.0, "#c83a2a"), (-0.7, "#e8c070"))):
        B.silinder(f"botol_{i}", 0.04, 0.22, (x0 + dx, 1.7, 1.01), bahan=M.polos(f"botol_{i}", w, kasar=0.3, kilap=0.3), koleksi=kol, seg=12)
    # jendela dengan sinar pagi di dinding kiri
    B.kotak("jendela_dapur", (0.05, 1.1, 0.9), (x0 - 2.62, 0.3, 1.75), 0.01, bahan=M.cahaya("jendela_dapur", "#eaf4ff", 3.0), koleksi=kol_tg)
    L["jendela"] = bpy.data.objects["jendela_dapur"]
    # jendela kecil di dinding belakang (terlihat dari depan): siang langit, malam biru gelap dengan bulan sabit
    L["jendela_belakang"] = B.kotak("jendela_belakang", (0.8, 0.03, 0.6), (x0 + 1.85, 1.92, 1.95), 0.01,
                                    bahan=M.cahaya("jendela_belakang", "#cfe6ff", 2.5), koleksi=kol_tg)
    kusen = M.polos("kusen_belakang", "#f4f1ea")
    for dz in (-0.32, 0.32):
        B.kotak(f"kusen_belakang_{dz}", (0.9, 0.05, 0.05), (x0 + 1.85, 1.9, 1.95 + dz), 0.01, bahan=kusen, koleksi=kol)
    for dxk in (-0.43, 0.0, 0.43):
        B.kotak(f"kusen_belakang_v{dxk}", (0.05, 0.05, 0.68), (x0 + 1.85 + dxk, 1.9, 1.95), 0.01, bahan=kusen, koleksi=kol)
    L["bulan"] = B.bola("bulan_malam", 0.06, (x0 + 2.05, 1.895, 2.08), bahan=M.cahaya("bulan", "#fff4cc", 6.0), koleksi=kol_tg, seg=16)
    L["lampu_jendela"] = R.lampu_bidang("lampu_jendela_dapur", (x0 - 2.4, 0.3, 1.75), (x0, 0.8, 0.9), "#fff4e2", watt=120, ukuran=1.0, koleksi=kol_tg)
    # lampu neon di plafon (sumber cahaya terlihat)
    B.kotak("neon_dapur", (1.1, 0.07, 0.05), (x0 + 0.0, 0.6, 2.85), 0.02, bahan=M.cahaya("neon", "#f6faff", 6.0), koleksi=kol_tg)
    B.kotak("neon_rumah", (1.2, 0.12, 0.04), (x0 + 0.0, 0.6, 2.89), 0.01, bahan=M.polos("neon_rumah", "#e8e8e8"), koleksi=kol)
    L["lampu_neon"] = R.lampu_bidang("lampu_neon_dapur", (x0, 0.6, 2.8), (x0, 0.6, 0), "#f6f8ff", watt=70, ukuran=1.2, koleksi=kol_tg)
    # kalender dinding dan jam
    PT.kertas("kalender_dapur", "DESEMBER\n2026", folder / "prop", kol_tg, lokasi=(x0 - 0.9, 1.91, 1.95), rotasi=(r(90), 0, 0),
              lebar=0.4, tinggi=0.5, garis_buku=False, warna_kertas="#ffffff", tinta="#c0262a")
    return L


# ------------------------------------------------------------------ 4. meja kilas balik: buku tulis SD
def meja_kilas(kol, kol_tg, folder):
    folder = Path(folder)
    x0 = KILAS_X
    L = {}
    kayu = M.gambar("kayu_meja_kilas", tekstur_kayu(folder, "kayu_meja_kilas", "#b98a5a"), kasar=0.7)
    B.kotak("meja_kilas", (2.0, 1.2, 0.08), (x0, 0.4, 0.76), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("dinding_kilas", (4.0, 0.1, 2.5), (x0, 1.2, 1.25), 0.0, bahan=M.polos("dinding_kilas", "#f2dcb2"), koleksi=kol)
    B.lantai("lantai_kilas", 6, 6, (x0, 0, 0), bahan=M.polos("lantai_kilas", "#c9a77a"), koleksi=kol_tg)
    L["lampu"] = R.lampu_bidang("lampu_kilas", (x0 - 0.8, -0.5, 2.0), (x0, 0.4, 0.8), "#ffe6c0", watt=220, ukuran=1.2, koleksi=kol_tg)
    B.bola("bohlam_kilas", 0.06, (x0 - 0.7, 1.05, 1.9), bahan=M.cahaya("bohlam_kilas", "#ffd79a", 8), koleksi=kol_tg)
    return L


def _bintang(d, cx, cy, ra, warna, garis=None):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = ra if i % 2 == 0 else ra * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=warna, outline=garis)


def tulisan_anak(folder, nama, baris, lebar_px=1200, tinggi_px=900, bintang=True, garis=True, tinta=(40, 52, 120)):
    """Tulisan tangan anak kecil: huruf besar tidak rata, huruf R terbalik (digambar dibalik), bintang krayon kuning
    di pojok kanan bawah. Dipakai untuk formulir pendaftaran dan buku tulis SD."""
    font_p = AKAR / "font" / "PatrickHand-Regular.ttf"
    if not font_p.exists():
        cand = list((AKAR / "font").glob("Patrick*"))
        font_p = cand[0] if cand else FONT_CAT
    im = Image.new("RGB", (lebar_px, tinggi_px), (246, 242, 230))
    d = ImageDraw.Draw(im)
    if garis:
        for y in range(int(tinggi_px * 0.12), tinggi_px, int(tinggi_px * 0.11)):
            d.line([(0, y), (lebar_px, y)], fill=(160, 186, 220), width=3)
        d.line([(int(lebar_px * 0.08), 0), (int(lebar_px * 0.08), tinggi_px)], fill=(225, 125, 125), width=3)
    rnd = random.Random(nama)
    uk = int(tinggi_px * 0.11)
    y = int(tinggi_px * 0.1)
    for teks in baris:
        x = int(lebar_px * 0.12)
        for ch in teks:
            s_ = int(uk * rnd.uniform(0.9, 1.15))
            if ch == " ":
                x += int(s_ * 0.42)
                continue
            f = ImageFont.truetype(str(font_p), s_)
            hur = Image.new("RGBA", (s_ * 2, s_ * 2), (0, 0, 0, 0))
            dh = ImageDraw.Draw(hur)
            dh.text((s_ * 0.4, s_ * 0.2), ch, font=f, fill=tinta + (255,), stroke_width=2, stroke_fill=tinta + (255,))
            kotak = hur.getbbox()
            if not kotak:
                continue
            gl = hur.crop((kotak[0], 0, kotak[2], hur.height))
            if ch == "R":
                gl = gl.transpose(Image.FLIP_LEFT_RIGHT)
            gl = gl.rotate(rnd.uniform(-7, 7), resample=Image.BICUBIC, expand=True)
            im.paste(gl, (x, y + rnd.randint(-6, 6) - int(s_ * 0.05)), gl)
            x += (kotak[2] - kotak[0]) + int(s_ * 0.1)
        y += int(tinggi_px * 0.18)
    if bintang:
        _bintang(d, lebar_px * 0.86, tinggi_px * 0.82, tinggi_px * 0.09, (250, 206, 40), (220, 160, 20))
    Path(folder).mkdir(parents=True, exist_ok=True)
    p = Path(folder) / f"{nama}.png"
    im.save(p)
    return p
