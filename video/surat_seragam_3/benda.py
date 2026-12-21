"""Benda baru untuk "Surat di Saku Seragam" bagian 3. Semua dibuat di file ini, tidak ada yang diambil dari
video sebelumnya: telur pecah, tomat, kain lap, surat terlipat, seragam terlipat, toples dan kerupuk, kantong
belanja, buku tebal Bu Ratih, tumpukan buku tugas, bingkai foto, gelas es teh kampus, buku catatan, jambu air.
"""
import math
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFont

from arga import bahan as M, bentuk as B

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-SemiBold.woff"
R = math.radians


# ------------------------------------------------------------------ tekstur
def tekstur_surat(folder):
    """Kertas krem bergaris dengan tulisan tangan biru: judul terbaca, isi berupa coretan halus, angka 1998."""
    S = 1024
    im = Image.new("RGB", (S, S), (246, 236, 208))
    d = ImageDraw.Draw(im)
    for y in range(150, S, 64):
        d.line((40, y, S - 40, y), fill=(198, 214, 230), width=3)
    # garis lipatan empat
    d.line((S // 2, 0, S // 2, S), fill=(222, 208, 176), width=5)
    d.line((0, S // 2, S, S // 2), fill=(222, 208, 176), width=5)
    biru = (38, 54, 120)
    f = ImageFont.truetype(str(FONT), 58)
    lapis = Image.new("RGBA", (S, 200), (0, 0, 0, 0))
    ImageDraw.Draw(lapis).text((60, 40), "Untuk gadis berkepang dua", font=f, fill=biru)
    ImageDraw.Draw(lapis).text((60, 110), "di kelas sebelah", font=f, fill=biru)
    lapis = lapis.transform(lapis.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), resample=Image.BICUBIC)
    im.paste(lapis, (0, 70), lapis)
    import random
    r = random.Random(98)
    for y in range(330, 900, 64):
        x = 70
        while x < S - 120:
            w = r.randint(40, 130)
            pts = [(x + i * 6, y - 18 + 6 * math.sin(i * 0.9 + r.random())) for i in range(w // 6)]
            d.line(pts, fill=biru, width=4)
            x += w + r.randint(18, 34)
    f2 = ImageFont.truetype(str(FONT), 40)
    d.text((S - 190, S - 110), "1998", font=f2, fill=biru)
    p = Path(folder) / "surat_tulisan.png"
    im.save(p)
    return p


def tekstur_kotak(folder, nama, a, b, n=8):
    S = 512
    im = Image.new("RGB", (S, S), a)
    d = ImageDraw.Draw(im)
    s = S // n
    for i in range(n):
        for j in range(n):
            if (i + j) % 2:
                d.rectangle((i * s, j * s, (i + 1) * s, (j + 1) * s), fill=b)
    p = Path(folder) / f"{nama}.png"
    im.save(p)
    return p


# ------------------------------------------------------------------ benda dapur dan meja
def telur_pecah(nama, lokasi, kol, kol_tg, besar=1.0):
    """Genangan putih telur bening, kuning telur bulat pipih, dua pecahan cangkang. Mengembalikan dict."""
    akar = B.kosong(nama, lokasi, None, kol)
    putih = M.kaca(f"{nama}_putih", "#f6f3e6", kasar=0.05)
    gen = B.silinder(f"{nama}_genangan", 0.17 * besar, 0.006, (0.02, 0.0, 0.003), bahan=putih, induk=akar, koleksi=kol_tg, seg=48)
    gen.scale = (1.25, 0.85, 1)
    kuning = M.polos(f"{nama}_kuning", "#f7a51e", kasar=0.12, kilap=0.8, sss=0.2)
    yolk = B.bola(f"{nama}_kuning", 0.055 * besar, (0, 0, 0.012), (1.0, 1.0, 0.45), kuning, akar, kol)
    leleh = B.silinder(f"{nama}_leleh", 0.06 * besar, 0.004, (0.07, -0.02, 0.004), bahan=kuning, induk=akar, koleksi=kol_tg, seg=32)
    leleh.scale = (1.6, 0.7, 1)
    cangkang = M.polos(f"{nama}_cangkang", "#e9c79d", kasar=0.5)
    pec = []
    for i, (x, y, rz) in enumerate(((-0.13, 0.06, 20), (0.16, -0.07, -40))):
        ob = B.bola(f"{nama}_cangkang_{i}", 0.045 * besar, (x, y, 0.02), (1.0, 1.2, 0.7), cangkang, akar, kol)
        ob.rotation_euler = (R(160), R(15 * i), R(rz))
        pec.append(ob)
    return {"akar": akar, "kuning": yolk, "leleh": leleh, "genangan": gen}


def tomat(nama, lokasi, kol, jari=0.06):
    m = M.polos(f"{nama}_kulit", "#d9372b", kasar=0.25, kilap=0.6)
    ob = B.bola(nama, jari, lokasi, (1, 1, 0.85), m, None, kol)
    hijau = M.polos(f"{nama}_tangkai", "#3f7d35", 0.6)
    for i in range(5):
        a = i * 2 * math.pi / 5
        d = B.bola(f"{nama}_daun_{i}", jari * 0.28, (math.cos(a) * jari * 0.25, math.sin(a) * jari * 0.25, jari * 0.82),
                   (1.6, 0.6, 0.3), hijau, ob, kol)
        d.rotation_euler = (0, 0, a)
    return ob


def kain_lap(nama, lokasi, kol, folder):
    m = M.gambar(f"{nama}_kotak", tekstur_kotak(folder, "lap_kotak", (238, 238, 230), (86, 140, 196), 6), kasar=0.9)
    ob = B.kotak_uv(nama, (0.22, 0.16, 0.025), lokasi, m, None, kol, tumpul=0.01)
    return ob


def surat(nama, kol, folder, terbuka=False, lokasi=(0, 0, 0)):
    """Kertas surat. terbuka=False: terlipat empat (kecil, tebal), True: bidang terbuka."""
    m = M.gambar(f"{nama}_kertas", tekstur_surat(folder), kasar=0.85)
    if terbuka:
        ob = B.kotak_uv(nama, (0.21, 0.21, 0.002), lokasi, m, None, kol)
        _uv_atas(ob)
    else:
        ob = B.kotak_uv(nama, (0.105, 0.105, 0.012), lokasi, m, None, kol, tumpul=0.002)
        _uv_atas(ob, potong=0.5)
    return ob


def _uv_atas(ob, potong=1.0):
    """UV dari atas: permukaan atas memakai seluruh (atau seperempat) gambar."""
    me = ob.data
    uvl = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl[li].uv = ((co.x - x0) / (x1 - x0) * potong, (1 - potong) + (co.y - y0) / (y1 - y0) * potong)


def seragam_terlipat(nama, lokasi, kol, putar=0.0):
    putih = M.polos(f"{nama}_kain", "#f1f0ea", kasar=0.8)
    ob = B.kotak(nama, (0.36, 0.28, 0.05), lokasi, 0.02, bahan=putih, koleksi=kol)
    ob.rotation_euler = (0, 0, putar)
    B.kotak(f"{nama}_kerah", (0.16, 0.05, 0.02), (0, 0.11, 0.03), 0.008, bahan=putih, induk=ob, koleksi=kol)
    B.kotak(f"{nama}_saku", (0.08, 0.075, 0.006), (0.08, -0.01, 0.027), 0.003,
            bahan=M.polos(f"{nama}_saku_k", "#e6e4dc", 0.8), induk=ob, koleksi=kol)
    for i in range(3):
        B.silinder(f"{nama}_kancing_{i}", 0.008, 0.006, (-0.01, 0.06 - i * 0.06, 0.027),
                   bahan=M.polos(f"{nama}_kancing", "#d8d4c6", 0.4), induk=ob, koleksi=kol, seg=12)
    return ob


def toples_kerupuk(nama, lokasi, kol, kol_tg):
    akar = B.kosong(nama, lokasi, None, kol)
    B.silinder(f"{nama}_kaca", 0.09, 0.2, (0, 0, 0.1), jari_atas=0.085, bahan=M.kaca(f"{nama}_kaca", "#eef6f4"),
               induk=akar, koleksi=kol)
    B.silinder(f"{nama}_tutup", 0.088, 0.035, (0, 0, 0.215), bahan=M.polos(f"{nama}_tutup_m", "#d84a3c", 0.4, kilap=0.3),
               induk=akar, koleksi=kol, tumpul=0.01)
    kr = M.polos(f"{nama}_kerupuk", "#f3dca6", kasar=0.8)
    for i in range(9):
        ob = B.bola(f"{nama}_kerupuk_{i}", 0.04, ((i % 3 - 1) * 0.035, (i // 3 - 1) * 0.03, 0.04 + 0.04 * (i % 4)),
                    (1.2, 1.0, 0.3), kr, akar, kol_tg)
        ob.rotation_euler = (0.4 * i, 0.3, i)
    return akar


def kerupuk(nama, kol):
    return B.bola(nama, 0.045, (0, 0, 0), (1.25, 1.0, 0.28), M.polos(f"{nama}_m", "#f3dca6", 0.8), None, kol)


def kantong_belanja(nama, lokasi, kol, putar=0.0):
    m = M.polos(f"{nama}_plastik", "#f2f0ea", kasar=0.35, kilap=0.2)
    ob = B.kotak(nama, (0.3, 0.2, 0.28), lokasi, 0.08, bahan=m, koleksi=kol, lancip=0.85)
    ob.rotation_euler = (0, 0, putar)
    for s in (-1, 1):
        B.kotak(f"{nama}_tali_{s}", (0.03, 0.02, 0.1), (s * 0.09, 0, 0.17), 0.01, bahan=m, induk=ob, koleksi=kol)
    return ob


def gelas_teh(nama, lokasi, kol, kol_tg):
    akar = B.kosong(nama, lokasi, None, kol)
    B.silinder(f"{nama}_kaca", 0.045, 0.12, (0, 0, 0.06), jari_atas=0.05, bahan=M.kaca(f"{nama}_kaca"), induk=akar, koleksi=kol)
    B.silinder(f"{nama}_isi", 0.04, 0.08, (0, 0, 0.045), bahan=M.polos(f"{nama}_teh", "#a24a18", 0.15), induk=akar, koleksi=kol_tg)
    return akar


# ------------------------------------------------------------------ sekolah dan kampus
def buku_tebal(nama, lokasi, kol, warna="#7a2f2f"):
    akar = B.kosong(nama, lokasi, None, kol)
    sampul = M.polos(f"{nama}_sampul", warna, 0.6)
    kertas = M.polos(f"{nama}_kertas", "#f3ead4", 0.9)
    bawah = B.kotak(f"{nama}_bawah", (0.24, 0.17, 0.012), (0, 0, 0.006), 0.004, bahan=sampul, induk=akar, koleksi=kol)
    isi = B.kotak(f"{nama}_isi", (0.23, 0.16, 0.05), (0.004, 0, 0.037), 0.003, bahan=kertas, induk=akar, koleksi=kol)
    engsel = B.kosong(f"{nama}_engsel", (-0.12, 0, 0.062), akar, kol)
    atas = B.kotak(f"{nama}_atas", (0.24, 0.17, 0.012), (0.12, 0, 0.006), 0.004, bahan=sampul, induk=engsel, koleksi=kol)
    B.kotak(f"{nama}_punggung", (0.014, 0.17, 0.074), (-0.122, 0, 0.037), 0.004, bahan=sampul, induk=akar, koleksi=kol)
    return {"akar": akar, "engsel": engsel, "sampul_atas": atas}


def tumpukan_buku(nama, lokasi, kol, n=6, seed=0):
    import random
    r = random.Random(seed)
    warna = ["#3f7fb8", "#e1b33c", "#5aa36b", "#d6584a", "#8c6bb8", "#f0efe8"]
    z = 0.0
    akar = B.kosong(nama, lokasi, None, kol)
    for i in range(n):
        t = r.uniform(0.012, 0.025)
        ob = B.kotak(f"{nama}_{i}", (0.21 + r.uniform(-0.02, 0.02), 0.15, t), (r.uniform(-0.01, 0.01), r.uniform(-0.01, 0.01), z + t / 2),
                     0.003, bahan=M.polos(f"{nama}_{i}_m", r.choice(warna), 0.7), induk=akar, koleksi=kol)
        ob.rotation_euler = (0, 0, R(r.uniform(-6, 6)))
        z += t
    return akar


def bingkai_foto(nama, lokasi, kol, folder, putar=0.0):
    """Bingkai kecil berdiri: dua sosok samar berdampingan (wajah tidak terbaca)."""
    S = 512
    im = Image.new("RGB", (S, int(S * 1.25)), (236, 214, 178))
    d = ImageDraw.Draw(im)
    d.rectangle((0, int(S * 0.75), S, int(S * 1.25)), fill=(178, 196, 150))
    for x, w, c in ((0.36, 0.2, (90, 70, 60)), (0.64, 0.2, (210, 140, 120))):
        cx = int(S * x)
        d.rounded_rectangle((cx - int(S * w / 2), int(S * 0.55), cx + int(S * w / 2), int(S * 1.05)), 18, fill=c)
        d.rounded_rectangle((cx - int(S * 0.11), int(S * 0.3), cx + int(S * 0.11), int(S * 0.52)), 16, fill=(226, 160, 110))
    d.rounded_rectangle((int(S * 0.25), int(S * 0.24), int(S * 0.47), int(S * 0.32)), 10, fill=(20, 18, 16))  # peci
    d.rounded_rectangle((int(S * 0.52), int(S * 0.22), int(S * 0.76), int(S * 0.42)), 20, fill=(229, 154, 134))  # kerudung
    p = Path(folder) / "foto_bingkai.png"
    im.save(p)
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, putar)
    B.kotak(f"{nama}_bingkai", (0.14, 0.02, 0.17), (0, 0, 0.085), 0.006, bahan=M.polos(f"{nama}_kayu", "#8a5a36", 0.5),
            induk=akar, koleksi=kol)
    foto = B.bidang(f"{nama}_foto", 0.11, 0.135, (0, -0.0105, 0.085), (0, 0, 0), M.gambar(f"{nama}_gbr", p, 0.6), akar, kol)
    kaki = B.kotak(f"{nama}_kaki", (0.03, 0.08, 0.12), (0, 0.04, 0.06), 0.004, bahan=M.polos(f"{nama}_kayu2", "#8a5a36", 0.5),
                   induk=akar, koleksi=kol)
    kaki.rotation_euler = (R(-20), 0, 0)
    return akar


def gelas_es_teh(nama, lokasi, kol, kol_tg):
    """Gelas plastik es teh kantin: bening berembun, teh jingga, es batu, sedotan merah."""
    akar = B.kosong(nama, lokasi, None, kol)
    B.silinder(f"{nama}_plastik", 0.05, 0.15, (0, 0, 0.075), jari_atas=0.06, bahan=M.kaca(f"{nama}_plastik_m", "#f4fbff", 0.25),
               induk=akar, koleksi=kol, tutup=False)
    B.silinder(f"{nama}_teh", 0.046, 0.12, (0, 0, 0.062), jari_atas=0.055, bahan=M.polos(f"{nama}_teh_m", "#c2651f", 0.15),
               induk=akar, koleksi=kol_tg)
    es = M.kaca(f"{nama}_es", "#ffffff", 0.1)
    for i in range(3):
        ob = B.kotak(f"{nama}_es_{i}", (0.03, 0.03, 0.026), ((i - 1) * 0.018, (i % 2) * 0.01, 0.12), 0.006, bahan=es,
                     induk=akar, koleksi=kol_tg)
        ob.rotation_euler = (0.3 * i, 0.5, 0.7 * i)
    s = B.silinder(f"{nama}_sedotan", 0.006, 0.22, (0.015, 0, 0.15), bahan=M.polos(f"{nama}_sedotan_m", "#e23b3b", 0.4),
                   induk=akar, koleksi=kol, seg=10)
    s.rotation_euler = (0, R(12), 0)
    return akar


def tumpahan_teh(nama, lokasi, kol_tg):
    m = M.kaca(f"{nama}_m", "#c2651f", 0.08)
    ob = B.silinder(nama, 0.22, 0.004, lokasi, bahan=m, koleksi=kol_tg, seg=40)
    ob.scale = (1.3, 0.8, 1)
    return ob


def buku_catatan(nama, lokasi, kol, folder, putar=0.0):
    S = 512
    im = Image.new("RGB", (S, S), (250, 248, 240))
    d = ImageDraw.Draw(im)
    for y in range(40, S, 30):
        d.line((20, y, S - 20, y), fill=(170, 196, 226), width=2)
    d.line((60, 0, 60, S), fill=(230, 140, 140), width=2)
    import random
    r = random.Random(3)
    for y in range(64, S - 30, 30):
        x = 80
        while x < S - 60:
            w = r.randint(30, 90)
            d.line((x, y - 8, x + w, y - 8 + r.randint(-2, 2)), fill=(60, 60, 90), width=3)
            x += w + r.randint(12, 24)
    p = Path(folder) / "buku_catatan.png"
    im.save(p)
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, putar)
    m = M.gambar(f"{nama}_hal", p, 0.85)
    for s in (-1, 1):
        ob = B.kotak_uv(f"{nama}_hal_{s}", (0.17, 0.23, 0.01), (s * 0.087, 0, 0.005), m, akar, kol)
        _uv_atas(ob)
        ob.rotation_euler = (0, R(-3 * s), 0)
    return akar


def jambu_air(nama, lokasi, kol, induk=None):
    m = M.polos(f"{nama}_m", "#e8506a", kasar=0.3, kilap=0.5)
    ob = B.silinder(nama, 0.03, 0.06, lokasi, jari_atas=0.018, bahan=m, induk=induk, koleksi=kol, seg=20, tumpul=0.008)
    return ob
