"""Benda baru untuk "Mukaku Jadi Stiker WA" Bagian 2. Semua dimodel baru dari bentuk dasar arga/bentuk.py:
sofa korduroi hijau tua berlengan bulat, bantal kotak-kotak, lampu lantai berkaki tiga berkap tabung, toples cupang
bulat di atas meja rotan bundar, rak TV dan TV layar datar, jam dinding kayu persegi, HP (Abah layar retak dengan
lampu flash, Arga, Nayla, Bunda bersarung bunga), bohlam gantung berkap seng, kompor dua tungku dengan api yang bisa
padam, wajan sayur bening beruap, centong kayu, rak centong, rice cooker, toples kerupuk, meja kayu dapur,
kursi rotan teras, tali jemuran, kipas angin berdiri, kotak tisu.
"""
import math
import random

import bpy
from mathutils import Vector

from arga import bentuk as B
from arga import bahan as M
from arga import render as R


def _lurus(ob):
    from arga.gerak import _fcurves
    if ob.animation_data and ob.animation_data.action:
        for fc in _fcurves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


# ================================================================== ruang tengah
def sofa(nama, kol, tx, lokasi, putar=0.0, lebar=1.9):
    """Sofa korduroi tiga dudukan, lengan bulat, kaki kayu runcing; menghadap -y lokal. Kembalikan (akar, x dudukan)."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    kain = M.gambar(nama + "_kain", tx["kain_sofa"], kasar=0.9, ulang=(3, 3))
    kayu = M.polos(nama + "_kaki_b", "#6b4224", 0.45)
    d = 0.8
    B.kotak(nama + "_dasar", (lebar - 0.3, d, 0.2), (0, 0, 0.2), 0.05, bahan=kain, induk=akar, koleksi=kol)
    B.kotak(nama + "_sandaran", (lebar - 0.2, 0.2, 0.52), (0, d / 2 - 0.1, 0.52), 0.09, bahan=kain, induk=akar, koleksi=kol)
    for s in (-1, 1):
        ob = B.silinder(f"{nama}_lengan_{s}", 0.17, d, (s * (lebar / 2 - 0.17), 0, 0.42), bahan=kain, induk=akar, koleksi=kol, seg=28, tumpul=0.04)
        ob.rotation_euler = (math.pi / 2, 0, 0)
        B.kotak(f"{nama}_lengan_bawah_{s}", (0.3, d, 0.3), (s * (lebar / 2 - 0.17), 0, 0.27), 0.05, bahan=kain, induk=akar, koleksi=kol)
        for t in (-1, 1):
            ob = B.silinder(f"{nama}_kakinya_{s}_{t}", 0.03, 0.12, (s * (lebar / 2 - 0.12), t * (d / 2 - 0.1), 0.06), jari_atas=0.02,
                            bahan=kayu, induk=akar, koleksi=kol, seg=12)
    n = 3
    lb = (lebar - 0.68) / n
    titik = []
    for i in range(n):
        x = -lebar / 2 + 0.34 + lb * (i + 0.5)
        B.kotak(f"{nama}_dudukan_{i}", (lb - 0.02, d - 0.24, 0.1), (x, -0.08, 0.32), 0.045, bahan=kain, induk=akar, koleksi=kol)
        for k in range(2):      # kancing jok
            B.bola(f"{nama}_kancing_{i}_{k}", 0.012, (x + (k - 0.5) * 0.2, d / 2 - 0.205, 0.62), (1, 0.6, 1), M.polos(nama + "_kancing_b", "#23422e", 0.5),
                   akar, kol, seg=8)
        titik.append(x)
    return akar, titik


def bantal(nama, kol, tx, lokasi, putar=(0, 0, 0), ukuran=(0.36, 0.13, 0.34)):
    b = M.gambar(nama + "_b", tx["bantal_kotak"], kasar=0.9, ulang=(1.4, 1.4))
    ob = B.kotak_uv(nama, ukuran, lokasi, b, None, kol, tumpul=0.06)
    ob.rotation_euler = [math.radians(v) for v in putar]
    for v in ob.data.vertices:
        if abs(v.co.y) > 0.01:
            v.co.y *= 1 + 0.7 * (1 - min(1, (abs(v.co.x) / (ukuran[0] / 2)) ** 2)) * (1 - min(1, (abs(v.co.z) / (ukuran[2] / 2)) ** 2))
    return ob


def lampu_lantai(nama, kol, kol_tg, lokasi, tinggi=1.5, watt=80):
    """Lampu lantai berkaki tiga kayu, kap tabung kain jingga muda yang berpendar, bohlam terlihat dari bawah."""
    x, y, z = lokasi
    kayu = M.polos(nama + "_kayu", "#8a5a34", 0.45)
    for k in range(3):
        a = k * 2 * math.pi / 3
        ob = B.silinder(f"{nama}_kaki_{k}", 0.014, tinggi * 0.72, (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z + tinggi * 0.35), bahan=kayu,
                        koleksi=kol, seg=10)
        ob.rotation_euler = (-math.sin(a) * 0.18, math.cos(a) * 0.18, 0)
    B.silinder(nama + "_tiang", 0.014, tinggi * 0.4, (x, y, z + tinggi * 0.8), bahan=M.polos(nama + "_logam", "#c9a64a", 0.3, 0.6), koleksi=kol, seg=10)
    kap = M.polos(nama + "_kap_b", "#f4cf96", 0.9)
    p = kap.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = M.warna("#ffc77a")
    p.inputs["Emission Strength"].default_value = 1.6
    B.silinder(nama + "_kap", 0.19, 0.26, (x, y, z + tinggi + 0.05), bahan=kap, koleksi=kol, seg=40, tutup=False)
    for dz in (-0.12, 0.12):
        B.silinder(f"{nama}_cincin_{dz}", 0.193, 0.015, (x, y, z + tinggi + 0.05 + dz), bahan=M.polos(nama + "_cincin_b", "#c9a64a", 0.3, 0.6),
                   koleksi=kol, seg=40, tutup=False)
    B.bola(nama + "_bohlam", 0.045, (x, y, z + tinggi), (1, 1, 1.25), M.cahaya(nama + "_bohlam_b", "#fff0c8", 18), None, kol_tg, seg=16)
    return R.lampu_titik(nama + "_cahaya", (x, y, z + tinggi + 0.02), "#ffc27a", watt=watt, jari=0.09, koleksi=kol_tg)


def toples_cupang(nama, kol, kol_tg, lokasi, warna_ikan="#d0303c", jari=0.1, acak=0):
    """Toples kaca bulat (seperti bola terpotong) berisi air, kerikil warna dan seekor cupang. Kembalikan (toples, ikan, sirip)."""
    x, y, z = lokasi
    kaca = M.kaca(nama + "_kaca", "#f0faff", 0.02)
    tp = B.bola(nama, jari, (x, y, z + jari * 0.9), (1, 1, 0.92), kaca, None, kol, seg=40)
    for v in tp.data.vertices:
        if v.co.z > jari * 0.7:
            v.co.z = jari * 0.7 + (v.co.z - jari * 0.7) * 0.15
    air = M.kaca(nama + "_air_b", "#c6ecf2", 0.02)
    air.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    B.bola(nama + "_air", jari * 0.93, (x, y, z + jari * 0.82), (1, 1, 0.8), air, None, kol_tg, seg=32)
    rnd = random.Random(acak + 5)
    for i in range(14):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0, jari * 0.55)
        B.bola(f"{nama}_kerikil_{i}", 0.011, (x + math.cos(a) * r, y + math.sin(a) * r, z + 0.018), (1, 1, 0.7),
               M.polos(f"{nama}_kerikil_{i % 4}", ("#f2c14e", "#4fa3d9", "#e8735a", "#f4f1e8")[i % 4], 0.5), None, kol, seg=8)
    ikan = B.kosong(nama + "_ikan", (x, y, z + jari * 0.95), None, kol)
    w = M.polos(nama + "_ikan_b", warna_ikan, 0.35, 0.4)
    ws = M.polos(nama + "_sirip_b", warna_ikan, 0.4)
    ws.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.35
    B.bola(nama + "_ikan_badan", 0.024, (0, 0, 0), (1.4, 0.55, 0.7), w, ikan, kol, seg=16)
    sirip = [B.bola(nama + "_ikan_ekor", 0.034, (-0.045, 0, 0), (0.9, 0.12, 1.3), ws, ikan, kol, seg=14)]
    for s in (-1, 1):
        sirip.append(B.bola(f"{nama}_ikan_sirip_{s}", 0.022, (-0.01, 0, s * 0.022), (1.0, 0.1, 0.9), ws, ikan, kol, seg=12))
    for s in (-1, 1):
        B.bola(f"{nama}_ikan_mata_{s}", 0.004, (0.024, s * 0.011, 0.004), (1, 1, 1), M.polos(nama + "_mata", "#111111", 0.2), ikan, kol, seg=8)
    ikan["acak"] = acak
    ikan["pusat"] = (x, y, z + jari * 0.95)
    ikan["jari"] = jari * 0.4
    return tp, ikan, sirip


def renang(ikan, sirip, f0, f1, fps=30):
    cx, cy, cz = ikan["pusat"]
    r = ikan["jari"]
    ac = ikan["acak"]
    for f in range(f0, f1 + 1, 3):
        t = f / fps
        a = -0.4 * t + ac
        ikan.location = (cx + r * math.cos(a), cy + r * math.sin(a), cz + 0.015 * math.sin(t * 0.8 + ac))
        ikan.rotation_euler = (0, 0.12 * math.sin(t * 0.9), a - math.pi / 2)
        ikan.keyframe_insert("location", frame=f)
        ikan.keyframe_insert("rotation_euler", frame=f)
        sirip[0].rotation_euler = (0, 0, 0.5 * math.sin(t * 5.5 + ac))
        sirip[0].keyframe_insert("rotation_euler", frame=f)
        for ob in sirip[1:]:
            ob.rotation_euler = (0.3 * math.sin(t * 4 + ac), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=f)


def meja_rotan(nama, kol, tx, lokasi, jari=0.36, tinggi=0.42):
    """Meja kopi bundar: kaki rotan anyaman berbentuk tabung, daun meja kayu bundar."""
    x, y, z = lokasi
    rot = M.gambar(nama + "_rotan", tx["rotan"], 0.7, ulang=(4, 1))
    B.silinder(nama + "_kaki", jari * 0.6, tinggi - 0.04, (x, y, z + (tinggi - 0.04) / 2), jari_atas=jari * 0.45, bahan=rot, koleksi=kol, seg=32)
    B.silinder(nama + "_atas", jari, 0.04, (x, y, z + tinggi - 0.02), bahan=M.gambar(nama + "_kayu", tx["kayu"], 0.4), koleksi=kol, seg=48, tumpul=0.01)


def rak_tv(nama, kol, kol_tg, tx, lokasi, putar=0.0):
    """Rak TV kayu rendah dengan dua laci dan TV layar datar (layar menyala biru samar). Menghadap -y lokal."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    kayu = M.gambar(nama + "_kayu", tx["kayu"], 0.45)
    B.kotak_uv(nama + "_rak", (1.3, 0.4, 0.45), (0, 0, 0.225), kayu, akar, kol, tumpul=0.015)
    for i, dx in enumerate((-0.32, 0.32)):
        B.kotak(f"{nama}_laci_{i}", (0.56, 0.02, 0.3), (dx, -0.205, 0.22), 0.01, bahan=M.polos(nama + "_laci_b", "#8f5e38", 0.5), induk=akar, koleksi=kol)
        B.kotak(f"{nama}_gagang_{i}", (0.12, 0.02, 0.02), (dx, -0.22, 0.3), 0.005, bahan=M.polos(nama + "_gagang_b", "#d8c08a", 0.3, 0.6),
                induk=akar, koleksi=kol)
    B.kotak(nama + "_tv", (0.95, 0.05, 0.56), (0, 0.02, 0.45 + 0.34), 0.01, bahan=M.polos(nama + "_tv_b", "#1a1c20", 0.3, 0.2), induk=akar, koleksi=kol)
    B.kotak(nama + "_kaki_tv", (0.3, 0.18, 0.04), (0, 0.02, 0.47), 0.01, bahan=M.polos(nama + "_tv_b2", "#1a1c20", 0.3), induk=akar, koleksi=kol)
    B.bidang(nama + "_layar", 0.9, 0.51, (0, -0.007, 0.79), (0, 0, 0), M.cahaya(nama + "_layar_b", "#1e2a44", 0.6), akar, kol_tg)
    # pot kecil dan bingkai foto di rak
    B.silinder(nama + "_pot", 0.06, 0.1, (0.52, -0.05, 0.5), bahan=M.polos(nama + "_pot_b", "#e7e2d6", 0.5), induk=akar, koleksi=kol, seg=16)
    for i in range(4):
        B.bola(f"{nama}_kaktus_{i}", 0.03, (0.52 + (i - 1.5) * 0.02, -0.05, 0.6 + (i % 2) * 0.04), (0.6, 0.6, 1.4),
               M.polos(nama + "_kaktus_b", "#5f9a5a", 0.6), akar, kol, seg=10)
    return akar


def jam_dinding(nama, kol, kol_tg, lokasi, normal=(0, -1, 0), sisi=0.3):
    """Jam dinding kayu persegi dengan muka krem dan angka garis. Kembalikan dict poros jarum (putar sumbu Y lokal)."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.atan2(normal[0], -normal[1]))
    B.kotak(nama + "_bingkai", (sisi, 0.05, sisi), (0, 0, 0), 0.02, bahan=M.polos(nama + "_bingkai_b", "#6e4226", 0.45), induk=akar, koleksi=kol)
    B.kotak(nama + "_muka", (sisi * 0.84, 0.01, sisi * 0.84), (0, -0.026, 0), 0.01, bahan=M.polos(nama + "_muka_b", "#f6eedc", 0.6), induk=akar,
            koleksi=kol)
    for k in range(12):
        a = k * math.pi / 6
        r = sisi * 0.34
        ob = B.kotak(f"{nama}_garis_{k}", (0.008, 0.004, 0.03 if k % 3 == 0 else 0.016), (math.sin(a) * r, -0.033, math.cos(a) * r), 0.001,
                     bahan=M.polos(nama + "_garis_b", "#3a2a1e", 0.5), induk=akar, koleksi=kol)
        ob.rotation_euler = (0, a, 0)
    jarum = {}
    for n_, pj, tb, w_ in (("jam", 0.07, 0.012, "#2a2420"), ("menit", 0.105, 0.008, "#2a2420"), ("detik", 0.115, 0.004, "#c8402e")):
        p = B.kosong(f"{nama}_poros_{n_}", (0, -0.036 - len(jarum) * 0.003, 0), akar, kol)
        B.kotak(f"{nama}_jarum_{n_}", (tb, 0.003, pj), (0, 0, pj / 2 - 0.015), 0.002, bahan=M.polos(f"{nama}_jarum_{n_}_b", w_, 0.4), induk=p,
                koleksi=kol_tg)
        jarum[n_] = p
    return jarum


def gerak_jarum(jarum, f0, f1, fps=30, jam=5.8):
    for f in range(f0, f1 + 1):
        d = (f - 1) / fps
        detik = math.floor(d) + min(1.0, (d % 1.0) / 0.12)
        jarum["detik"].rotation_euler = (0, math.radians(6 * (detik + 40)), 0)
        jarum["detik"].keyframe_insert("rotation_euler", frame=f)
    for f in (f0, f1):
        d = (f - 1) / fps
        jarum["menit"].rotation_euler = (0, math.radians(6 * 48 + d * 0.1), 0)
        jarum["jam"].rotation_euler = (0, math.radians(30 * jam + d * 0.008), 0)
        jarum["menit"].keyframe_insert("rotation_euler", frame=f)
        jarum["jam"].keyframe_insert("rotation_euler", frame=f)
    for ob in jarum.values():
        _lurus(ob)


# ================================================================== HP
def hp(nama, kol, kol_tg, warna="#2b2f3a", lebar=0.13, tinggi=0.27, tebal=0.014, retak=False, sarung_tx=None, flash=False):
    """HP layar penuh. Layar menghadap -Y lokal, atas ke +Z lokal. Kembalikan (akar, layar, bahan_flash atau None).
    Kamera belakang tiga lensa di +Y; lampu flash bisa dinyalakan (kekuatan emisi dikunci per frame)."""
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    if sarung_tx:
        badan = M.gambar(nama + "_badan_b", sarung_tx, 0.6, ulang=(1, 1))
        B.kotak_uv(nama + "_badan", (lebar, tebal, tinggi), (0, 0, 0), badan, akar, kol, tumpul=min(0.012, lebar * 0.12))
    else:
        B.kotak(nama + "_badan", (lebar, tebal, tinggi), (0, 0, 0), min(0.012, lebar * 0.15), bahan=M.polos(nama + "_badan_b", warna, 0.35, 0.4),
                induk=akar, koleksi=kol)
    kx, kz = -lebar * 0.24, tinggi * 0.33
    B.kotak(nama + "_kamera", (0.05, 0.005, 0.07), (kx, tebal / 2 + 0.002, kz), 0.01, bahan=M.polos(nama + "_kamera_b", "#14161b", 0.2, 0.6),
            induk=akar, koleksi=kol)
    for i, dz in enumerate((0.02, -0.002, -0.022)):
        B.silinder(f"{nama}_lensa_{i}", 0.008, 0.004, (kx - 0.006, tebal / 2 + 0.005, kz + dz), bahan=M.kaca(nama + "_lensa_b", "#1c2434", 0.05),
                   induk=akar, koleksi=kol, seg=16).rotation_euler = (math.pi / 2, 0, 0)
    b_flash = None
    if flash:
        b_flash = M.cahaya(nama + "_flash_b", "#fff8ea", 0.4)
        B.silinder(nama + "_flash", 0.0055, 0.004, (kx + 0.014, tebal / 2 + 0.005, kz + 0.01), bahan=b_flash, induk=akar, koleksi=kol_tg,
                   seg=14).rotation_euler = (math.pi / 2, 0, 0)
    layar = B.bidang(nama + "_layar", lebar * 0.92, tinggi * 0.94, (0, -tebal / 2 - 0.0007, 0), (0, 0, 0),
                     M.cahaya(nama + "_layar_kosong", "#0b0d12", 0.2), akar, kol_tg)
    if retak:
        _retak(nama, akar, kol_tg, lebar * 0.92, tinggi * 0.94, tebal)
    return akar, layar, b_flash


def _retak(nama, akar, kol_tg, lw, lh, tebal):
    """Retak kecil di sudut kanan bawah layar: garis putih tipis bercabang dari satu titik pukul."""
    rnd = random.Random(19)
    pusat = Vector((lw * 0.36, 0, -lh * 0.41))
    rb = M.polos(nama + "_retak_b", "#f4f8ff", 0.2)
    rb.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = M.warna("#ffffff")
    rb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        titik = pusat.copy()
        for j in range(3):
            pj = rnd.uniform(0.005, 0.012)
            ujung = titik + Vector((math.cos(a), 0, math.sin(a))) * pj
            if abs(ujung.x) > lw / 2 or abs(ujung.z) > lh / 2:
                break
            ob = B.kotak(f"{nama}_retak_{i}_{j}", (pj, 0.0005, 0.0005), (titik + ujung) / 2 + Vector((0, -tebal / 2 - 0.0011, 0)), 0.0,
                         bahan=rb, induk=akar, koleksi=kol_tg)
            ob.rotation_euler = (0, -a, 0)
            titik = ujung
            a += rnd.uniform(-0.7, 0.7)


# ================================================================== dapur
def bohlam_gantung(nama, kol, kol_tg, lokasi, panjang_kabel=0.7, watt=95):
    """Bohlam gantung berkap seng hijau tua bertepi putih (lampu dapur), bohlam bulat terang di bawah kap."""
    x, y, z = lokasi
    B.silinder(nama + "_kabel", 0.004, panjang_kabel, (x, y, z + panjang_kabel / 2 + 0.1), bahan=M.polos(nama + "_kabel_b", "#202020", 0.5),
               koleksi=kol, seg=8)
    seng = M.polos(nama + "_kap_b", "#2f5d4a", 0.35, 0.4)
    B.silinder(nama + "_kap", 0.17, 0.11, (x, y, z + 0.05), jari_atas=0.035, bahan=seng, koleksi=kol, seg=40, tutup=False)
    B.silinder(nama + "_kap_dalam", 0.165, 0.105, (x, y, z + 0.05), jari_atas=0.032, bahan=M.polos(nama + "_kap_putih", "#f6f3ea", 0.4), koleksi=kol,
               seg=40, tutup=False)
    B.bola(nama + "_bola", 0.042, (x, y, z - 0.02), (1, 1, 1.15), M.cahaya(nama + "_bola_b", "#fff1cc", 20), None, kol_tg, seg=16)
    return R.lampu_titik(nama + "_cahaya", (x, y, z - 0.06), "#ffcb82", watt=watt, jari=0.06, koleksi=kol_tg)


def wajan(nama, kol, kol_tg, lokasi, jari=0.15):
    """Wajan hitam bergagang kayu berisi sayur bening (kuah, bayam, irisan jagung) dan uap. Kembalikan (wajan, uap)."""
    x, y, z = lokasi
    hitam = M.polos(nama + "_b", "#26272b", 0.35, 0.4)
    w = B.bola(nama, jari, (x, y, z + jari * 0.55), (1, 1, 0.55), hitam, None, kol, seg=40)
    for v in w.data.vertices:
        if v.co.z > 0:
            v.co.z = 0.0
    B.silinder(nama + "_kuah", jari * 0.9, 0.006, (x, y, z + jari * 0.5), bahan=M.polos(nama + "_kuah_b", "#d7c27a", 0.12, 0.2), koleksi=kol, seg=40)
    rnd = random.Random(8)
    for i in range(16):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0, jari * 0.7)
        if i % 3:
            ob = B.bola(f"{nama}_bayam_{i}", 0.025, (x + math.cos(a) * r, y + math.sin(a) * r, z + jari * 0.52), (1.2, 0.8, 0.15),
                        M.polos(nama + "_bayam_b", "#3f7a36", 0.6), None, kol, seg=10)
        else:
            ob = B.silinder(f"{nama}_jagung_{i}", 0.018, 0.012, (x + math.cos(a) * r, y + math.sin(a) * r, z + jari * 0.52),
                            bahan=M.polos(nama + "_jagung_b", "#f2c43c", 0.5), koleksi=kol, seg=12)
        ob.rotation_euler = (0, 0, rnd.uniform(0, 6))
    g = B.kotak(nama + "_gagang", (0.3, 0.035, 0.03), (x - jari - 0.13, y, z + jari * 0.52), 0.01, bahan=M.polos(nama + "_gagang_b", "#6b4224", 0.5),
                koleksi=kol)
    g.rotation_euler = (0, math.radians(-8), 0)
    uap = []
    b = M.polos(nama + "_uap_b", "#ffffff", 0.9)
    b.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.14
    for i in range(6):
        ob = B.bola(f"{nama}_uap_{i}", 0.05, (x, y, z + 0.2), (1, 1, 1.6), b, None, kol_tg, seg=12)
        ob.visible_shadow = False
        uap.append(ob)
    return w, uap


def gerak_uap(uap, pusat, f0, f1, fps=30, padam=None):
    """Uap naik pelan dari wajan. padam = frame api dimatikan: sesudahnya uap menipis pelan."""
    x, y, z = pusat
    for i, ob in enumerate(uap):
        for f in range(f0, f1 + 1, 3):
            t = f / fps + i * 0.55
            u = (t * 0.32) % 1.0
            ob.location = (x + 0.05 * math.sin(t * 1.2 + i), y + 0.04 * math.cos(t + i), z + 0.14 + u * 0.45)
            k = 1.0 if padam is None or f < padam else max(0.25, 1 - (f - padam) / 90)
            s = (0.6 + u * 1.2) * k
            ob.scale = (s, s, s * 1.5)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


def kompor(nama, kol, kol_tg, lokasi):
    """Kompor gas dua tungku kaca hitam, kenop di depan (-y lokal). Kembalikan (daftar bola api tungku kiri, kenop kiri)."""
    x, y, z = lokasi
    B.kotak(nama, (0.7, 0.44, 0.09), (x, y, z + 0.045), 0.02, bahan=M.polos(nama + "_b", "#1c1e22", 0.15, 0.3), koleksi=kol)
    api = []
    for i, dx in enumerate((-0.17, 0.17)):
        B.silinder(f"{nama}_tungku_{i}", 0.075, 0.02, (x + dx, y, z + 0.1), bahan=M.polos(nama + "_tungku_b", "#3a3a3e", 0.3, 0.5), koleksi=kol, seg=24)
        for k in range(4):
            ob = B.kotak(f"{nama}_dudukan_{i}_{k}", (0.17, 0.012, 0.02), (x + dx, y, z + 0.125), 0.003, bahan=M.polos(nama + "_dudukan_b", "#202022", 0.4),
                         koleksi=kol)
            ob.rotation_euler = (0, 0, k * math.pi / 4)
        if i == 0:
            b = M.cahaya(nama + "_api", "#4f9cff", 7)
            for k in range(12):
                a = k * 2 * math.pi / 12
                ob = B.bola(f"{nama}_api_{k}", 0.011, (x + dx + 0.058 * math.cos(a), y + 0.058 * math.sin(a), z + 0.122), (1, 1, 1.9), b, None,
                            kol_tg, seg=8)
                ob.visible_shadow = False
                api.append(ob)
    kenop = []
    for i, dx in enumerate((-0.17, 0.17)):
        ob = B.silinder(f"{nama}_kenop_{i}", 0.024, 0.025, (x + dx, y - 0.232, z + 0.045), bahan=M.polos(nama + "_kenop_b", "#d4d4d4", 0.3, 0.5),
                        koleksi=kol, seg=16)
        ob.rotation_euler = (math.pi / 2, 0, 0)
        B.kotak(f"{nama}_kenop_garis_{i}", (0.006, 0.004, 0.03), (0, 0, -0.013), 0.001, bahan=M.polos(nama + "_garis_b", "#c03020", 0.4), induk=ob,
                koleksi=kol).rotation_euler = (math.pi / 2, 0, 0)
        kenop.append(ob)
    return api, kenop[0]


def centong(nama, kol, kol_tg=None):
    """Centong kayu panjang (sendok sayur kayu): gagang menghadap +Z lokal, kepala cekung di bawah."""
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    kayu = M.polos(nama + "_b", "#c69460", 0.6)
    B.silinder(nama + "_gagang", 0.011, 0.26, (0, 0, 0.02), jari_atas=0.009, bahan=kayu, induk=akar, koleksi=kol, seg=12)
    B.bola(nama + "_kepala", 0.04, (0, 0, -0.13), (1, 0.45, 1.25), kayu, akar, kol, seg=20)
    B.silinder(nama + "_ujung", 0.012, 0.012, (0, 0, 0.155), bahan=M.polos(nama + "_tali_b", "#8a3a2a", 0.6), induk=akar, koleksi=kol, seg=10)
    return akar


def rak_centong(nama, kol, lokasi, normal=(-1, 0, 0), n=5):
    """Batang gantungan kayu di dinding dengan centong, sutil dan sendok sayur bergantung."""
    x, y, z = lokasi
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.atan2(normal[0], -normal[1]))
    B.silinder(nama + "_batang", 0.012, 0.6, (0, 0.03, 0), bahan=M.polos(nama + "_b", "#8a5a34", 0.5), induk=akar, koleksi=kol, seg=12
               ).rotation_euler = (0, math.pi / 2, 0)
    alat = []
    for i in range(n):
        ob = centong(f"{nama}_alat_{i}", kol)
        ob.parent = akar
        ob.location = (-0.24 + i * 0.12, 0.0, -0.17)
        if i % 2:
            ob.scale = (1.3, 1.0, 0.85)
        alat.append(ob)
    return alat


def rice_cooker(nama, kol, lokasi, putar=0.0):
    x, y, z = lokasi
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    B.silinder(nama + "_badan", 0.14, 0.2, (0, 0, 0.1), bahan=M.polos(nama + "_b", "#f4f1ea", 0.35, 0.2), induk=akar, koleksi=kol, seg=36, tumpul=0.02)
    B.bola(nama + "_tutup", 0.14, (0, 0, 0.2), (1, 1, 0.35), M.polos(nama + "_tutup_b", "#e46f7a", 0.35, 0.2), akar, kol, seg=32)
    B.kotak(nama + "_panel", (0.08, 0.02, 0.05), (0, -0.135, 0.1), 0.01, bahan=M.polos(nama + "_panel_b", "#30333a", 0.3), induk=akar, koleksi=kol)
    B.bola(nama + "_lampu", 0.008, (0.02, -0.146, 0.11), (1, 1, 1), M.cahaya(nama + "_lampu_b", "#ff6a3a", 6), akar, kol, seg=8)
    B.kotak(nama + "_pegangan", (0.12, 0.03, 0.02), (0, 0, 0.27), 0.008, bahan=M.polos(nama + "_pegangan_b", "#3a3d44", 0.4), induk=akar, koleksi=kol)


def toples_kerupuk(nama, kol, lokasi):
    """Toples kerupuk kaca tinggi bertutup merah, berisi kerupuk kuning muda."""
    x, y, z = lokasi
    B.silinder(nama, 0.09, 0.3, (x, y, z + 0.15), bahan=M.kaca(nama + "_kaca", "#f4fbff", 0.04), koleksi=kol, seg=6, tumpul=0.01)
    B.silinder(nama + "_tutup", 0.095, 0.05, (x, y, z + 0.325), bahan=M.polos(nama + "_tutup_b", "#c8352c", 0.4, 0.2), koleksi=kol, seg=6, tumpul=0.01)
    rnd = random.Random(4)
    b = M.polos(nama + "_isi_b", "#f4dfa4", 0.8)
    for i in range(9):
        ob = B.silinder(f"{nama}_kerupuk_{i}", 0.05, 0.008, (x + rnd.uniform(-0.02, 0.02), y + rnd.uniform(-0.02, 0.02), z + 0.03 + i * 0.028),
                        bahan=b, koleksi=kol, seg=14)
        ob.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0)


def meja_kayu(nama, kol, tx, x0, x1, y0, y1, z):
    """Meja makan kayu dapur dengan taplak plastik kotak kecil di tengah."""
    kayu = M.gambar(nama + "_kayu", tx["kayu_muda"], 0.5, ulang=(2, 1))
    B.kotak_uv(nama + "_atas", (x1 - x0, y1 - y0, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.025), kayu, None, kol, tumpul=0.012)
    kaki = M.polos(nama + "_kaki_b", "#7a4c2a", 0.5)
    for x in (x0 + 0.07, x1 - 0.07):
        for y in (y0 + 0.07, y1 - 0.07):
            B.silinder(f"{nama}_kaki_{x:.2f}_{y:.2f}", 0.03, z - 0.05, (x, y, (z - 0.05) / 2), jari_atas=0.025, bahan=kaki, koleksi=kol, seg=12)
    B.kotak(nama + "_taplak", ((x1 - x0) * 0.55, (y1 - y0) * 0.7, 0.004), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.002), 0.0,
            bahan=M.polos(nama + "_taplak_b", "#e9f0f6", 0.4), koleksi=kol)


def kursi_kayu(nama, kol, lokasi, tinggi=0.42, putar=0.0):
    x, y, z = lokasi
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    kayu = M.polos(nama + "_b", "#8f5c34", 0.5)
    B.kotak(nama + "_dudukan", (0.4, 0.4, 0.04), (0, 0, tinggi), 0.01, bahan=kayu, induk=akar, koleksi=kol)
    B.kotak(nama + "_sandaran", (0.4, 0.04, 0.4), (0, 0.18, tinggi + 0.24), 0.01, bahan=kayu, induk=akar, koleksi=kol)
    for dx in (-0.17, 0.17):
        for dy in (-0.17, 0.17):
            B.kotak(f"{nama}_kaki_{dx}_{dy}", (0.035, 0.035, tinggi), (dx, dy, tinggi / 2), 0.005, bahan=kayu, induk=akar, koleksi=kol)


# ================================================================== tempat di foto stiker
def kursi_rotan(nama, kol, tx, lokasi, putar=0.0):
    """Kursi rotan teras: dudukan bundar, sandaran melengkung tinggi, lengan. Menghadap -y lokal."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    rot = M.gambar(nama + "_b", tx["rotan"], 0.7, ulang=(3, 3))
    kerangka = M.polos(nama + "_rangka", "#a06a34", 0.5)
    B.silinder(nama + "_dudukan", 0.36, 0.08, (0, 0, 0.4), bahan=rot, induk=akar, koleksi=kol, seg=36, tumpul=0.02)
    sb = B.silinder(nama + "_sandaran", 0.36, 0.6, (0, 0.06, 0.72), bahan=rot, induk=akar, koleksi=kol, seg=36, tutup=False)
    for v in sb.data.vertices:
        if v.co.y < -0.05:
            v.co.z = min(v.co.z, -0.1 + 0.6 * (0.5 + v.co.y))
    for s in (-1, 1):
        B.silinder(f"{nama}_lengan_{s}", 0.025, 0.5, (s * 0.34, -0.05, 0.6), bahan=kerangka, induk=akar, koleksi=kol, seg=12).rotation_euler = (math.pi / 2, 0, 0)
        for t in (-1, 1):
            B.silinder(f"{nama}_kaki_{s}_{t}", 0.022, 0.4, (s * 0.24, t * 0.24, 0.2), bahan=kerangka, induk=akar, koleksi=kol, seg=10)
    return akar


def jemuran(nama, kol, tx, lokasi, panjang=2.2):
    """Tali jemuran di antara dua tiang dengan kaos, sarung dan handuk tergantung. Kembalikan daftar kain (diayun)."""
    x, y, z = lokasi
    besi = M.polos(nama + "_tiang_b", "#8c8f94", 0.4, 0.5)
    for s in (-1, 1):
        B.silinder(f"{nama}_tiang_{s}", 0.025, 1.8, (x + s * panjang / 2, y, z + 0.9), bahan=besi, koleksi=kol, seg=10)
    B.silinder(nama + "_tali", 0.004, panjang, (x, y, z + 1.72), bahan=M.polos(nama + "_tali_b", "#e8e2d0", 0.6), koleksi=kol, seg=6
               ).rotation_euler = (0, math.pi / 2, 0)
    kain = []
    for i, (dx, lb, tg, w) in enumerate(((-0.7, 0.42, 0.5, "jemuran"), (-0.15, 0.5, 0.75, "#3a6f9a"), (0.45, 0.4, 0.45, "#e8c64a"),
                                          (0.85, 0.3, 0.55, "#d06a5a"))):
        poros = B.kosong(f"{nama}_poros_{i}", (x + dx, y, z + 1.72), None, kol)
        b = M.gambar(f"{nama}_kain_{i}_b", tx["jemuran"], 0.9) if w == "jemuran" else M.polos(f"{nama}_kain_{i}_b", w, 0.9)
        B.kotak(f"{nama}_kain_{i}", (lb, 0.015, tg), (0, 0, -tg / 2), 0.01, bahan=b, induk=poros, koleksi=kol)
        kain.append(poros)
    return kain


def kipas_berdiri(nama, kol, lokasi, putar=0.0, tinggi=1.15):
    """Kipas angin berdiri: kaki bundar, tiang, rumah kipas berjeruji, baling tiga. Menghadap -y lokal.
    Kembalikan (akar, poros baling) - poros diputar di sumbu Y lokal."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    biru = M.polos(nama + "_b", "#5aa2c8", 0.35, 0.2)
    putih = M.polos(nama + "_putih", "#f2f2ee", 0.4)
    B.silinder(nama + "_kaki", 0.2, 0.04, (0, 0, 0.02), bahan=putih, induk=akar, koleksi=kol, seg=32)
    B.silinder(nama + "_tiang", 0.018, tinggi, (0, 0, tinggi / 2), bahan=putih, induk=akar, koleksi=kol, seg=12)
    B.kotak(nama + "_motor", (0.12, 0.16, 0.12), (0, 0.08, tinggi + 0.02), 0.04, bahan=putih, induk=akar, koleksi=kol)
    for k in range(16):
        a = k * math.pi / 8
        ob = B.kotak(f"{nama}_jeruji_{k}", (0.004, 0.004, 0.44), (0, -0.06, tinggi + 0.02), 0.0, bahan=biru, induk=akar, koleksi=kol)
        ob.rotation_euler = (0, a, 0)
    B.silinder(nama + "_cincin", 0.22, 0.02, (0, -0.06, tinggi + 0.02), bahan=biru, induk=akar, koleksi=kol, seg=40, tutup=False
               ).rotation_euler = (math.pi / 2, 0, 0)
    poros = B.kosong(nama + "_poros", (0, -0.03, tinggi + 0.02), akar, kol)
    for i in range(3):
        a = i * 2 * math.pi / 3
        ob = B.bola(f"{nama}_baling_{i}", 0.09, (math.sin(a) * 0.1, 0, math.cos(a) * 0.1), (0.55, 0.08, 1.0), M.polos(nama + "_baling_b", "#9fd0ea", 0.3),
                    poros, kol, seg=14)
        ob.rotation_euler = (0, a, 0)
    return akar, poros


def tisu(nama, kol, lokasi):
    x, y, z = lokasi
    B.kotak(nama, (0.22, 0.12, 0.09), (x, y, z + 0.045), 0.01, bahan=M.polos(nama + "_b", "#7fb6d9", 0.5), koleksi=kol)
    B.bola(nama + "_lembar", 0.05, (x, y, z + 0.11), (1.2, 0.3, 0.8), M.polos(nama + "_lembar_b", "#fbfbf8", 0.8), None, kol, seg=12)
