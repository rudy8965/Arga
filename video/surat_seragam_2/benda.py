"""Benda baru untuk "Surat di Saku Seragam" Bagian 2: kursi plastik, toples kerupuk, kerupuk, kantong belanja
berisi tomat dan telur, surat terlipat 1998, seragam lama Abah, jam dinding, lampu gantung rotan, gelas teh,
pensil, kertas, buku tulis dan tangan-tangan kilas balik. Tidak ada yang diambil dari video sebelumnya.
"""
import math
import bpy
from mathutils import Vector

from arga import bentuk as B
from arga import bahan as M


def _hias(ob):
    """Benda kecil: tidak memberi bayangan ke dirinya sendiri terlalu keras (tetap terlihat di pantulan)."""
    return ob


# ---------------------------------------------------------------- perabot ruang makan
def kursi_plastik(nama, lokasi, tinggi, putar, warna, kol):
    """Kursi plastik warung yang mengilap: dudukan, empat kaki lancip, sandaran berlubang tiga."""
    x, y = lokasi
    akar = B.kosong(nama, (x, y, 0), None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    pl = M.polos(nama + "_plastik", warna, kasar=0.32, kilap=0.35)
    B.kotak(nama + "_dudukan", (0.44, 0.42, 0.04), (0, 0, tinggi - 0.02), 0.018, bahan=pl, induk=akar, koleksi=kol)
    for sx in (-0.19, 0.19):
        for sy in (-0.18, 0.18):
            ob = B.silinder(nama + f"_kaki_{sx}_{sy}", 0.022, tinggi - 0.03, (sx * 1.08, sy * 1.08, (tinggi - 0.03) / 2),
                            jari_atas=0.016, bahan=pl, induk=akar, koleksi=kol, seg=14)
            ob.rotation_euler = (math.radians(-sy * 22), math.radians(sx * 22), 0)
    # sandaran di belakang (sisi +y menurut kursi; kursi menghadap -y)
    sand = B.kotak(nama + "_sandaran", (0.42, 0.035, 0.34), (0, 0.2, tinggi + 0.2), 0.016, bahan=pl, induk=akar, koleksi=kol)
    sand.rotation_euler = (math.radians(-8), 0, 0)
    gelap = M.polos(nama + "_lubang", "#2a2420", kasar=0.8)
    for i, dx in enumerate((-0.11, 0.0, 0.11)):
        lb = B.kotak(nama + f"_lubang_{i}", (0.05, 0.04, 0.13), (dx, 0.2 - 0.004, tinggi + 0.24), 0.02, bahan=gelap, induk=akar, koleksi=kol)
        lb.rotation_euler = (math.radians(-8), 0, 0)
    return akar


def meja_makan(kol, x0, x1, y0, y1, z, tx):
    """Meja kayu panjang dengan taplak kotak-kotak yang menjuntai di sisi."""
    kayu = M.polos("meja_kayu_jati", "#8a5532", kasar=0.45, kilap=0.15)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, d = x1 - x0, y1 - y0
    B.kotak("meja_atas", (w, d, 0.05), (cx, cy, z - 0.025), 0.015, bahan=kayu, koleksi=kol)
    for sx in (x0 + 0.07, x1 - 0.07):
        for sy in (y0 + 0.07, y1 - 0.07):
            B.kotak(f"meja_kaki_{sx:.2f}_{sy:.2f}", (0.07, 0.07, z - 0.05), (sx, sy, (z - 0.05) / 2), 0.012, bahan=kayu, koleksi=kol)
    taplak = M.gambar("taplak", tx["taplak"], kasar=0.85, ulang=(3, 1.5))
    ob = B.lantai("taplak_atas", w - 0.18, d + 0.02, (cx, cy, z + 0.002), (1, 1), taplak, kol)
    # juntaian taplak di sisi panjang
    for sisi, yy in ((-1, y0 - 0.008), (1, y1 + 0.008)):
        j = B.bidang(f"taplak_juntai_{sisi}", w - 0.18, 0.16, (cx, yy, z - 0.08), (0, 0, math.pi if sisi > 0 else 0), taplak, None, kol)
    return ob


def toples_kerupuk(kol, kol_tg, lokasi, z):
    """Toples kaca bertutup merah berisi kerupuk putih."""
    x, y = lokasi
    akar = B.kosong("toples", (x, y, z), None, kol)
    B.silinder("toples_kaca", 0.085, 0.24, (0, 0, 0.12), jari_atas=0.08, bahan=M.kaca("toples_kaca_b", "#eef6f2", 0.08),
               induk=akar, koleksi=kol_tg, seg=32)
    tutup = B.silinder("toples_tutup", 0.088, 0.035, (x, y, z + 0.255), bahan=M.polos("tutup_merah", "#d2382f", 0.4, 0.3),
                       koleksi=kol, seg=32, tumpul=0.008)
    B.silinder("toples_kenop", 0.03, 0.025, (0, 0, 0.03), bahan=M.polos("kenop_merah", "#b82a24", 0.4), induk=tutup, koleksi=kol, seg=20)
    putih = M.polos("kerupuk_isi", "#f6ecd6", kasar=0.85)
    for i in range(9):
        a = i * 2.4
        ob = B.bola(f"kerupuk_dalam_{i}", 0.045, (0.035 * math.cos(a), 0.035 * math.sin(a), 0.04 + i * 0.022),
                    (1.2, 1.0, 0.3), putih, akar, kol_tg, seg=16)
        ob.rotation_euler = (0.4 * math.sin(i), 0.5 * math.cos(i), a)
    return akar, tutup


def kerupuk(nama, kol, lokasi=(0, 0, 0)):
    ob = B.bola(nama, 0.05, lokasi, (1.25, 1.0, 0.28), M.polos(nama + "_b", "#f6ecd6", kasar=0.85), None, kol, seg=18)
    ob.rotation_euler = (0.2, 0.1, 0.5)
    return ob


def kantong_belanja(kol, tx, lokasi=(0, 0, 0)):
    """Kantong belanja kain bergaris dengan dua tali, berisi tomat, telur dalam plastik dan daun bawang."""
    akar = B.kosong("kantong", lokasi, None, kol)
    kain = M.gambar("kantong_kain", tx["kantong"], kasar=0.9)
    w, d, h = 0.3, 0.17, 0.26
    B.kotak_uv("kantong_badan", (w, d, h), (0, 0, h / 2), kain, akar, kol, tumpul=0.03)
    gelap = M.polos("kantong_dalam", "#4b3b2a", kasar=0.9)
    B.kotak("kantong_mulut", (w - 0.03, d - 0.03, 0.01), (0, 0, h - 0.004), 0.0, bahan=gelap, induk=akar, koleksi=kol)
    tali = M.polos("kantong_tali", "#365e4a", kasar=0.8)
    for sisi in (-1, 1):
        cu = bpy.data.curves.new(f"kantong_tali_{sisi}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.011
        cu.bevel_resolution = 3
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        titik = [(-0.09, sisi * 0.07, h - 0.01), (0, sisi * 0.07, h + 0.11), (0.09, sisi * 0.07, h - 0.01)]
        for p, co in zip(sp.bezier_points, titik):
            p.co = co
            p.handle_left_type = p.handle_right_type = "AUTO"
        ob = bpy.data.objects.new(f"kantong_tali_{sisi}", cu)
        kol.objects.link(ob)
        ob.data.materials.append(tali)
        ob.parent = akar
    isi = {}
    merah = M.polos("tomat_merah", "#d8342a", kasar=0.3, kilap=0.4)
    hijau = M.polos("tangkai_tomat", "#3f7d36", kasar=0.6)
    for i, (dx, dy) in enumerate(((-0.07, 0.02), (0.06, -0.03))):
        ob = B.bola(f"tomat_kantong_{i}", 0.045, (dx, dy, h - 0.015), (1, 1, 0.85), merah, akar, kol, seg=20)
        B.bola(f"tomat_kantong_{i}_tangkai", 0.014, (0, 0, 0.038), (1.6, 1.6, 0.5), hijau, ob, kol, seg=10)
    telur_b = M.polos("telur_kulit", "#efd9b8", kasar=0.55)
    plastik = M.kaca("plastik_telur", "#f4f8ff", 0.25)
    isi["telur"] = []
    for i in range(4):
        ob = B.bola(f"telur_kantong_{i}", 0.026, (0.08 - i * 0.025, 0.045, h - 0.02 + (i % 2) * 0.006), (1, 1, 1.3), telur_b, akar, kol, seg=16)
        ob.rotation_euler = (math.radians(70), 0, math.radians(i * 25))
        isi["telur"].append(ob)
    B.kotak("plastik_telur_bungkus", (0.13, 0.065, 0.045), (0.04, 0.045, h - 0.02), 0.02, bahan=plastik, induk=akar, koleksi=kol)
    daun = M.polos("daun_bawang", "#5aa04a", kasar=0.6)
    for i in range(3):
        ob = B.silinder(f"daun_bawang_{i}", 0.008, 0.2, (-0.11 + i * 0.012, -0.05, h + 0.05), bahan=daun, induk=akar, koleksi=kol, seg=10)
        ob.rotation_euler = (math.radians(12 - i * 8), math.radians(-14 + i * 6), 0)
    return akar, isi


def tomat(nama, kol, lokasi):
    ob = B.bola(nama, 0.045, lokasi, (1, 1, 0.85), M.polos("tomat_merah_l", "#d8342a", kasar=0.3, kilap=0.4), None, kol, seg=20)
    B.bola(nama + "_tangkai", 0.014, (0, 0, 0.038), (1.6, 1.6, 0.5), M.polos("tangkai_tomat_l", "#3f7d36", 0.6), ob, kol, seg=10)
    return ob


def telur_pecah(nama, kol, kol_tg, lokasi):
    """Telur pecah di lantai: dua cangkang retak, putih telur bening dan kuning telur yang meleleh (diskala saat animasi)."""
    x, y = lokasi
    akar = B.kosong(nama, (x, y, 0.0), None, kol)
    putih = M.kaca(nama + "_putih_b", "#fbf6ea", 0.12)
    kuning = M.polos(nama + "_kuning_b", "#f2a51c", kasar=0.12, kilap=0.6)
    cang = M.polos(nama + "_cangkang_b", "#efd9b8", kasar=0.55)
    pt = B.bola(nama + "_putih", 0.06, (0, 0, 0.004), (1.0, 0.85, 0.08), putih, akar, kol_tg, seg=24)
    ku = B.bola(nama + "_kuning", 0.026, (0.006, -0.004, 0.012), (1, 1, 0.45), kuning, akar, kol_tg, seg=20)
    for i, (dx, rz) in enumerate(((-0.06, 20), (0.065, 200))):
        c = B.bola(nama + f"_cangkang_{i}", 0.026, (dx, 0.01 * i, 0.018), (1, 1, 1.25), cang, akar, kol, seg=14)
        c.rotation_euler = (math.radians(100), 0, math.radians(rz))
        c.scale = (1, 1, 0.65)
    return akar, pt, ku


def surat(nama, kol, tx, lokasi=(0, 0, 0), kunci="surat_luar", lebar=0.15):
    """Surat terlipat empat: lembar kertas tipis, sisi atas bergambar tulisan. Rotasi akar bebas."""
    akar = B.kosong(nama, lokasi, None, kol)
    remas = B.kosong(nama + "_remas", (0, 0, 0), akar, kol)   # diskala/diputar saat surat diremas atau dilipat
    tinggi = lebar * 0.7
    B.kotak(nama + "_kertas", (lebar, tinggi, 0.003), (0, 0, 0.0015), 0.0006, segmen=1,
            bahan=M.polos(nama + "_kertas_b", "#f3ead2", kasar=0.8), induk=remas, koleksi=kol)
    m = M.gambar(nama + "_muka_b", tx[kunci], kasar=0.8)
    B.bidang(nama + "_muka", lebar * 0.995, tinggi * 0.995, (0, 0, 0.0032), (-math.pi / 2, 0, 0), m, remas, kol)
    akar["remas"] = remas.name
    return akar


def seragam_lama(kol, tx, lokasi, putar=0.0):
    """Seragam lama Abah, terlipat di meja: kemeja putih kekuningan, kerah, kancing, saku dada dengan lencana."""
    x, y, z = lokasi
    akar = B.kosong("seragam", (x, y, z), None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    kain = M.polos("seragam_kain", "#f1ead6", kasar=0.85)
    B.kotak("seragam_lipat", (0.4, 0.3, 0.05), (0, 0, 0.025), 0.02, bahan=kain, induk=akar, koleksi=kol)
    for sisi in (-1, 1):
        k = B.kotak(f"seragam_kerah_{sisi}", (0.12, 0.07, 0.012), (sisi * 0.05, 0.12, 0.055), 0.008, bahan=kain, induk=akar, koleksi=kol)
        k.rotation_euler = (0, 0, math.radians(sisi * 28))
    kancing = M.polos("seragam_kancing", "#dcd6c6", kasar=0.4)
    for i in range(3):
        B.silinder(f"seragam_kancing_{i}", 0.008, 0.004, (0.0, 0.07 - i * 0.09, 0.052), bahan=kancing, induk=akar, koleksi=kol, seg=12)
    B.kotak("seragam_saku", (0.11, 0.12, 0.006), (-0.1, -0.02, 0.053), 0.004, bahan=kain, induk=akar, koleksi=kol)
    B.kotak("seragam_tutup_saku", (0.115, 0.035, 0.008), (-0.1, 0.035, 0.057), 0.004, bahan=kain, induk=akar, koleksi=kol)
    lb = M.gambar("seragam_lencana_b", tx["lencana"], kasar=0.7, alpha=True)
    B.bidang("seragam_lencana", 0.05, 0.06, (-0.1, -0.03, 0.0575), (-math.pi / 2, 0, 0), lb, akar, kol)
    return akar


def jam_dinding(kol, kol_tg, tx, lokasi, normal_y=-1):
    """Jam dinding bulat berbingkai kayu. Mengembalikan jarum (jam, menit, detik) untuk dianimasikan."""
    x, y, z = lokasi
    akar = B.kosong("jam", (x, y, z), None, kol)
    if normal_y > 0:
        akar.rotation_euler = (0, 0, math.pi)
    bingkai = B.silinder("jam_bingkai", 0.2, 0.05, (0, 0, 0), bahan=M.polos("jam_bingkai_b", "#7a4a2a", 0.4, 0.3),
                         induk=akar, koleksi=kol, seg=48, tumpul=0.01)
    bingkai.rotation_euler = (math.pi / 2, 0, 0)
    muka = B.bidang("jam_muka", 0.36, 0.36, (0, -0.026, 0), (0, 0, 0), M.gambar("jam_muka_b", tx["jam"], 0.5, alpha=True), akar, kol_tg)
    hitam = M.polos("jarum_hitam", "#222020", 0.4)
    merah = M.polos("jarum_merah", "#d23a2a", 0.4)
    jarum = {}
    for n, pj, tb, bh, dy in (("jam", 0.085, 0.012, hitam, -0.029), ("menit", 0.125, 0.008, hitam, -0.03), ("detik", 0.14, 0.004, merah, -0.031)):
        poros = B.kosong(f"jarum_{n}", (0, dy, 0), akar, kol)
        B.kotak(f"jarum_{n}_batang", (tb, 0.003, pj), (0, 0, pj / 2 - 0.015), 0.0015, segmen=1, bahan=bh, induk=poros, koleksi=kol)
        jarum[n] = poros
    B.silinder("jarum_poros", 0.01, 0.006, (0, -0.033, 0), bahan=merah, induk=akar, koleksi=kol, seg=12).rotation_euler = (math.pi / 2, 0, 0)
    return akar, jarum


def lampu_rotan(kol, kol_tg, tx, lokasi):
    """Lampu gantung rotan: kap anyaman berlubang dari atas meja, bohlam menyala di dalam."""
    x, y, z = lokasi
    akar = B.kosong("lampu_rotan", (x, y, z), None, kol)
    B.silinder("lampu_tali", 0.006, 1.0, (0, 0, 0.62), bahan=M.polos("lampu_tali_b", "#2b241f"), induk=akar, koleksi=kol, seg=8)
    m = M.gambar("rotan_b", tx["rotan"], kasar=0.7, alpha=True, ulang=(6, 2))
    kap = B.bola("lampu_kap", 0.26, (0, 0, 0.02), (1, 1, 0.62), m, akar, kol, seg=40)
    # potong bagian bawah kap (bola terbuka di bawah)
    for v in kap.data.vertices:
        if v.co.z < -0.12:
            v.co.z = -0.12
    me = kap.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl[li].uv = (math.atan2(co.y, co.x) / (2 * math.pi) + 0.5, co.z * 2 + 0.5)
    B.bola("lampu_bohlam", 0.045, (0, 0, -0.04), (1, 1, 1.2), M.cahaya("lampu_bohlam_b", "#fff0cf", 22), akar, kol_tg, seg=20)
    B.silinder("lampu_fiting", 0.025, 0.05, (0, 0, 0.02), bahan=M.polos("fiting_b", "#3b3330"), induk=akar, koleksi=kol, seg=12)
    return akar


def gelas_teh(nama, kol, kol_tg, lokasi):
    x, y, z = lokasi
    akar = B.kosong(nama, (x, y, z), None, kol)
    B.silinder(nama + "_kaca", 0.035, 0.1, (0, 0, 0.05), jari_atas=0.04, bahan=M.kaca(nama + "_kaca_b"), induk=akar, koleksi=kol, seg=24)
    B.silinder(nama + "_isi", 0.032, 0.07, (0, 0, 0.036), jari_atas=0.035, bahan=M.polos(nama + "_teh", "#a2521e", 0.15), induk=akar, koleksi=kol_tg, seg=24)
    return akar


# ---------------------------------------------------------------- benda sekolah 1998
def pensil(nama, kol, lokasi=(0, 0, 0)):
    akar = B.kosong(nama, lokasi, None, kol)
    B.silinder(nama + "_batang", 0.006, 0.15, (0, 0, 0.075), bahan=M.polos(nama + "_kuning", "#f2c230", 0.5), induk=akar, koleksi=kol, seg=6)
    B.silinder(nama + "_mata", 0.0001, 0.02, (0, 0, -0.01), jari_atas=0.006, bahan=M.polos(nama + "_kayu2", "#e8c39a"),
                       induk=akar, koleksi=kol, seg=6)
    B.silinder(nama + "_hapus", 0.0062, 0.018, (0, 0, 0.159), bahan=M.polos(nama + "_pink", "#e98a9a", 0.6), induk=akar, koleksi=kol, seg=10)
    return akar


def kertas(nama, kol, path, lokasi, lebar=0.21, tinggi=0.27, putar=0.0):
    """Selembar kertas mendatar bergambar (sisi atas)."""
    x, y, z = lokasi
    akar = B.kosong(nama, (x, y, z), None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    B.bidang(nama + "_muka", lebar, tinggi, (0, 0, 0.001), (-math.pi / 2, 0, 0), M.gambar(nama + "_b", path, 0.8, alpha=True), akar, kol)
    return akar


def tangan_muda(nama, kol, warna_lengan="#f2ecdc", kulit="#e0a066"):
    """Tangan anak SMA 1998 untuk sisipan dekat: manset kemeja putih dan kepalan tangan dengan jempol.
    Akar di pergelangan; tangan mengarah ke -y lokal."""
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    kain = M.polos(nama + "_lengan_b", warna_lengan, kasar=0.85)
    kl = M.polos(nama + "_kulit_b", kulit, kasar=0.5, sss=0.04)
    B.kotak(nama + "_manset", (0.075, 0.2, 0.07), (0, 0.11, 0), 0.025, bahan=kain, induk=akar, koleksi=kol)
    B.bola(nama + "_kepal", 0.042, (0, -0.02, 0), (1.05, 1.15, 0.85), kl, akar, kol, seg=20)
    B.bola(nama + "_jempol", 0.016, (-0.035, -0.04, 0.012), (1, 1.4, 1), kl, akar, kol, seg=12)
    return akar
