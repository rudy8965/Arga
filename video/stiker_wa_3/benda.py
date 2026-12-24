"""Benda baru untuk "Mukaku Jadi Stiker WA" Bagian 3. Semua dimodel baru dari bentuk dasar arga/bentuk.py
(tidak ada yang diambil dari bagian 1 dan 2).

Ruang tengah: sofa kain hijau tua berbingkai kayu dengan jok berkancing, bantal kotak-kotak, lampu lantai bertiang
kayu berkap kain silinder, lampu langit-langit berkap kubah kain, meja kecil kayu persegi, toples cupang tabung
bertutup cincin, rak TV, jam dinding bundar, HP (Abah layar retak, Bunda bersarung bunga, Arga, Nayla, HP lama
Nenek bergantungan manik-manik).
Kampung: rumah limasan kayu (teras, tiang, dinding gedek, pintu kayu dua daun, jendela, genteng), kursi kayu
panjang, bohlam teras gantung, kandang ayam bambu, ayam jago (kepala dan ekor bisa bergerak), pohon pisang, pohon
kelapa, pohon jambu air, pagar bambu, tali jemuran dengan kain, rumpun padi, mobil kecil krem dengan interior dan
karung beras 25 kg berpita.
"""
import math
import random

import bpy
import bmesh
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


def _akar(nama, lokasi, putar, kol):
    a = B.kosong(nama, lokasi, None, kol)
    a.rotation_euler = (0, 0, math.radians(putar))
    return a


# ================================================================== ruang tengah
def sofa(nama, kol, tx, lokasi, putar=0.0, lebar=2.0):
    """Sofa tiga dudukan: bingkai kayu tipis di lengan dan kaki, jok kain hijau tua berkancing, menghadap -y lokal.
    Kembalikan (akar, daftar x dudukan lokal)."""
    akar = _akar(nama, lokasi, putar, kol)
    kain = M.gambar(nama + "_kain", tx["tenun_sofa"], kasar=0.9, ulang=(3, 3))
    kayu = M.gambar(nama + "_kayu", tx["kayu"], 0.45)
    d = 0.82
    B.kotak(nama + "_dasar", (lebar - 0.24, d - 0.04, 0.22), (0, 0, 0.21), 0.04, bahan=kain, induk=akar, koleksi=kol)
    B.kotak(nama + "_sandaran", (lebar - 0.24, 0.22, 0.5), (0, d / 2 - 0.12, 0.6), 0.07, bahan=kain, induk=akar, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"{nama}_lengan_{s}", (0.12, d, 0.5), (s * (lebar / 2 - 0.06), 0, 0.35), 0.03, bahan=kayu, induk=akar, koleksi=kol)
        B.kotak(f"{nama}_lengan_alas_{s}", (0.16, d + 0.02, 0.04), (s * (lebar / 2 - 0.06), 0, 0.61), 0.015, bahan=kayu, induk=akar, koleksi=kol)
        for t in (-1, 1):
            B.kotak(f"{nama}_kaki_{s}_{t}", (0.06, 0.06, 0.12), (s * (lebar / 2 - 0.06), t * (d / 2 - 0.05), 0.06), 0.01, bahan=kayu,
                    induk=akar, koleksi=kol)
    n = 3
    lb = (lebar - 0.3) / n
    titik = []
    kancing = M.polos(nama + "_kancing_b", "#1f3d2a", 0.5)
    for i in range(n):
        x = -lebar / 2 + 0.15 + lb * (i + 0.5)
        B.kotak(f"{nama}_jok_{i}", (lb - 0.03, d - 0.26, 0.11), (x, -0.09, 0.37), 0.04, bahan=kain, induk=akar, koleksi=kol)
        for k in range(3):
            B.bola(f"{nama}_kancing_{i}_{k}", 0.011, (x + (k - 1) * 0.16, d / 2 - 0.235, 0.66 + (k % 2) * 0.1), (1, 0.6, 1), kancing,
                   akar, kol, seg=8)
        titik.append(x)
    return akar, titik


def bantal(nama, kol, tx, lokasi, putar=(0, 0, 0), ukuran=(0.34, 0.12, 0.32)):
    b = M.gambar(nama + "_b", tx["bantal_kotak"], kasar=0.9, ulang=(1.2, 1.2))
    ob = B.kotak_uv(nama, ukuran, lokasi, b, None, kol, tumpul=0.05)
    ob.rotation_euler = [math.radians(v) for v in putar]
    for v in ob.data.vertices:
        if abs(v.co.y) > 0.01:
            v.co.y *= 1 + 0.6 * (1 - min(1, (abs(v.co.x) / (ukuran[0] / 2)) ** 2)) * (1 - min(1, (abs(v.co.z) / (ukuran[2] / 2)) ** 2))
    return ob


def lampu_lantai(nama, kol, kol_tg, lokasi, tinggi=1.45, watt=90):
    """Lampu lantai: alas bundar besi hitam, tiang kayu lurus, kap kain silinder krem berpendar, bohlam terlihat."""
    x, y, z = lokasi
    B.silinder(nama + "_alas", 0.16, 0.03, (x, y, z + 0.015), bahan=M.polos(nama + "_besi", "#26221e", 0.4, 0.5), koleksi=kol, seg=32, tumpul=0.01)
    B.silinder(nama + "_tiang", 0.016, tinggi, (x, y, z + tinggi / 2), bahan=M.polos(nama + "_kayu", "#7a5232", 0.45), koleksi=kol, seg=12)
    kap = M.polos(nama + "_kap_b", "#f6e2bc", 0.9)
    p = kap.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = M.warna("#ffcf8a")
    p.inputs["Emission Strength"].default_value = 1.8
    B.silinder(nama + "_kap", 0.22, 0.3, (x, y, z + tinggi + 0.06), jari_atas=0.17, bahan=kap, koleksi=kol, seg=40, tutup=False)
    B.bola(nama + "_bohlam", 0.05, (x, y, z + tinggi + 0.0), (1, 1, 1.25), M.cahaya(nama + "_bohlam_b", "#fff2cc", 20), None, kol_tg, seg=16)
    return R.lampu_titik(nama + "_cahaya", (x, y, z + tinggi + 0.03), "#ffc47a", watt=watt, jari=0.1, koleksi=kol_tg)


def lampu_langit(nama, kol, kol_tg, lokasi, watt=25):
    """Lampu langit-langit: kubah kain krem dengan rantai pendek, menyala redup."""
    x, y, z = lokasi
    B.silinder(nama + "_rantai", 0.008, 0.3, (x, y, z - 0.15), bahan=M.polos(nama + "_logam", "#b8963e", 0.3, 0.6), koleksi=kol, seg=8)
    kap = M.polos(nama + "_kap_b", "#f2dcb4", 0.9)
    p = kap.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = M.warna("#ffd28e")
    p.inputs["Emission Strength"].default_value = 0.9
    ob = B.bola(nama + "_kap", 0.24, (x, y, z - 0.36), (1, 1, 0.5), kap, None, kol, seg=32)
    for v in ob.data.vertices:
        if v.co.z < -0.02:
            v.co.z = -0.02
    B.bola(nama + "_bohlam", 0.045, (x, y, z - 0.4), (1, 1, 1.1), M.cahaya(nama + "_bohlam_b", "#fff0c8", 10), None, kol_tg, seg=12)
    return R.lampu_titik(nama + "_cahaya", (x, y, z - 0.45), "#ffcf90", watt=watt, jari=0.15, koleksi=kol_tg)


def meja_kecil(nama, kol, tx, lokasi, sisi=0.5, tinggi=0.45):
    x, y, z = lokasi
    kayu = M.gambar(nama + "_kayu", tx["kayu"], 0.45)
    B.kotak(nama + "_atas", (sisi, sisi, 0.04), (x, y, z + tinggi - 0.02), 0.012, bahan=kayu, koleksi=kol)
    B.kotak(nama + "_rak", (sisi - 0.08, sisi - 0.08, 0.025), (x, y, z + 0.14), 0.008, bahan=kayu, koleksi=kol)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.kotak(f"{nama}_kaki_{sx}_{sy}", (0.04, 0.04, tinggi - 0.04), (x + sx * (sisi / 2 - 0.04), y + sy * (sisi / 2 - 0.04), z + (tinggi - 0.04) / 2),
                    0.006, bahan=kayu, koleksi=kol)


def toples_cupang(nama, kol, kol_tg, lokasi, warna_ikan="#3a5fd0", jari=0.09, tinggi=0.2, acak=0):
    """Toples kaca tabung dengan cincin tutup kayu, air, kerikil putih, tanaman kecil dan seekor cupang biru.
    Kembalikan (toples, ikan, sirip)."""
    x, y, z = lokasi
    kaca = M.kaca(nama + "_kaca", "#f0faff", 0.02)
    tp = B.silinder(nama, jari, tinggi, (x, y, z + tinggi / 2), bahan=kaca, koleksi=kol, seg=40, tutup=False)
    B.silinder(nama + "_dasar", jari, 0.01, (x, y, z + 0.005), bahan=kaca, koleksi=kol, seg=40)
    B.silinder(nama + "_cincin", jari + 0.006, 0.02, (x, y, z + tinggi), bahan=M.polos(nama + "_cincin_b", "#8a5a34", 0.4), koleksi=kol,
               seg=40, tutup=False)
    air = M.kaca(nama + "_air_b", "#c8eef4", 0.02)
    air.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    B.silinder(nama + "_air", jari * 0.95, tinggi * 0.78, (x, y, z + tinggi * 0.4), bahan=air, koleksi=kol_tg, seg=32)
    rnd = random.Random(acak + 50)
    for i in range(16):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0, jari * 0.75)
        B.bola(f"{nama}_kerikil_{i}", 0.01, (x + math.cos(a) * r, y + math.sin(a) * r, z + 0.016), (1, 1, 0.7),
               M.polos(f"{nama}_kerikil_{i % 3}", ("#f4f1e8", "#d8d2c4", "#9fc6d8")[i % 3], 0.5), None, kol, seg=8)
    daun = M.polos(nama + "_daun", "#4f9a4e", 0.6)
    for i in range(4):
        ob = B.bola(f"{nama}_tanaman_{i}", 0.012, (x - 0.04 + i * 0.012, y + 0.03, z + 0.05 + i % 2 * 0.01), (0.5, 0.3, 3.2), daun, None, kol, seg=8)
        ob.rotation_euler = (0.2 * (i - 1.5), 0, 0)
    ikan = B.kosong(nama + "_ikan", (x, y, z + tinggi * 0.45), None, kol)
    w = M.polos(nama + "_ikan_b", warna_ikan, 0.35, 0.4)
    ws = M.polos(nama + "_sirip_b", "#6a3ab8", 0.4)
    ws.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.3
    B.bola(nama + "_ikan_badan", 0.022, (0, 0, 0), (1.4, 0.55, 0.7), w, ikan, kol, seg=16)
    sirip = [B.bola(nama + "_ikan_ekor", 0.034, (-0.044, 0, 0), (0.9, 0.12, 1.4), ws, ikan, kol, seg=14)]
    for s in (-1, 1):
        sirip.append(B.bola(f"{nama}_ikan_sirip_{s}", 0.02, (-0.008, 0, s * 0.02), (1.0, 0.1, 1.0), ws, ikan, kol, seg=12))
    for s in (-1, 1):
        B.bola(f"{nama}_ikan_mata_{s}", 0.004, (0.022, s * 0.01, 0.004), (1, 1, 1), M.polos(nama + "_mata", "#111111", 0.2), ikan, kol, seg=8)
    ikan["acak"] = acak
    ikan["pusat"] = (x, y, z + tinggi * 0.42)
    ikan["jari"] = jari * 0.45
    return tp, ikan, sirip


def renang(ikan, sirip, f0, f1, fps=30):
    cx, cy, cz = ikan["pusat"]
    r = ikan["jari"]
    ac = ikan["acak"]
    for f in range(f0, f1 + 1, 3):
        t = f / fps
        a = 0.5 * t + ac
        ikan.location = (cx + r * math.cos(a), cy + r * math.sin(a), cz + 0.02 * math.sin(t * 0.7 + ac))
        ikan.rotation_euler = (0, 0.1 * math.sin(t * 0.9), a + math.pi / 2)
        ikan.keyframe_insert("location", frame=f)
        ikan.keyframe_insert("rotation_euler", frame=f)
        sirip[0].rotation_euler = (0, 0, 0.5 * math.sin(t * 5.0 + ac))
        sirip[0].keyframe_insert("rotation_euler", frame=f)
        for ob in sirip[1:]:
            ob.rotation_euler = (0.3 * math.sin(t * 4 + ac), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=f)


def rak_tv(nama, kol, kol_tg, tx, lokasi, putar=0.0):
    """Rak TV kayu panjang dengan rak terbuka berisi buku, TV kotak layar datar mati dengan pantulan, vas."""
    akar = _akar(nama, lokasi, putar, kol)
    kayu = M.gambar(nama + "_kayu", tx["kayu_muda"], 0.45)
    B.kotak_uv(nama + "_rak", (1.4, 0.38, 0.42), (0, 0, 0.21), kayu, akar, kol, tumpul=0.015)
    B.kotak(nama + "_rongga", (1.25, 0.05, 0.16), (0, -0.17, 0.21), 0.01, bahan=M.polos(nama + "_rongga_b", "#4a3020", 0.7), induk=akar, koleksi=kol)
    for i, w in enumerate(("#b04a3a", "#3a6a9a", "#e0b040", "#5a8a4a", "#8a5aa0", "#d0d0c0")):
        B.kotak(f"{nama}_buku_{i}", (0.04, 0.16, 0.14), (-0.5 + i * 0.05, -0.12, 0.21), 0.004, bahan=M.polos(f"{nama}_buku_{i}_b", w, 0.6),
                induk=akar, koleksi=kol)
    B.kotak(nama + "_tv", (1.0, 0.06, 0.6), (0, 0.04, 0.42 + 0.36), 0.012, bahan=M.polos(nama + "_tv_b", "#18191c", 0.3, 0.2), induk=akar, koleksi=kol)
    B.kotak(nama + "_kaki_tv", (0.34, 0.2, 0.04), (0, 0.04, 0.44), 0.01, bahan=M.polos(nama + "_tv_b2", "#18191c", 0.3), induk=akar, koleksi=kol)
    B.bidang(nama + "_layar", 0.95, 0.55, (0, 0.006, 0.78), (0, 0, 0), M.polos(nama + "_layar_b", "#0e1014", 0.12, 0.6), akar, kol)
    B.silinder(nama + "_vas", 0.05, 0.18, (0.58, -0.04, 0.51), jari_atas=0.03, bahan=M.polos(nama + "_vas_b", "#3e7a8a", 0.3, 0.3), induk=akar,
               koleksi=kol, seg=16)
    return akar


def jam_dinding(nama, kol, kol_tg, lokasi, normal=(0, -1, 0), jari=0.17):
    """Jam dinding bundar bingkai kuningan, muka putih, angka besar. Kembalikan dict poros jarum (putar sumbu Y lokal)."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (math.pi / 2, 0, math.atan2(normal[0], -normal[1]))
    B.silinder(nama + "_bingkai", jari, 0.05, (0, 0, 0), bahan=M.polos(nama + "_bingkai_b", "#b8923a", 0.3, 0.7), induk=akar, koleksi=kol, seg=48)
    B.silinder(nama + "_muka", jari * 0.88, 0.01, (0, 0, 0.022), bahan=M.polos(nama + "_muka_b", "#faf6ec", 0.5), induk=akar, koleksi=kol, seg=48)
    hitam = M.polos(nama + "_garis_b", "#222222", 0.5)
    for k in range(12):
        a = k * math.pi / 6
        r = jari * 0.72
        ob = B.kotak(f"{nama}_garis_{k}", (0.01 if k % 3 else 0.018, 0.035 if k % 3 == 0 else 0.02, 0.004), (math.sin(a) * r, math.cos(a) * r, 0.03),
                     0.001, bahan=hitam, induk=akar, koleksi=kol)
        ob.rotation_euler = (0, 0, -a)
    poros = B.kosong(nama + "_pusat", (0, 0, 0), akar, kol)
    poros.rotation_euler = (-math.pi / 2, 0, 0)
    jarum = {}
    for i, (n_, pj, tb, w_) in enumerate((("jam", 0.08, 0.013, "#1e1e1e"), ("menit", 0.12, 0.009, "#1e1e1e"), ("detik", 0.13, 0.004, "#cc3322"))):
        p = B.kosong(f"{nama}_poros_{n_}", (0, -0.034 - i * 0.003, 0), poros, kol)
        B.kotak(f"{nama}_jarum_{n_}", (tb, 0.003, pj), (0, 0, pj / 2 - 0.02), 0.002, bahan=M.polos(f"{nama}_jarum_{n_}_b", w_, 0.4), induk=p,
                koleksi=kol_tg)
        jarum[n_] = p
    return jarum


def gerak_jarum(jarum, f0, f1, fps=30, jam=20.95):
    """Jam 20.57 di awal (tiga menit sebelum lomba ditutup), jarum detik berdetak."""
    for f in range(f0, f1 + 1):
        d = (f - 1) / fps
        detik = math.floor(d) + min(1.0, (d % 1.0) / 0.12)
        jarum["detik"].rotation_euler = (0, math.radians(6 * (detik + 10)), 0)
        jarum["detik"].keyframe_insert("rotation_euler", frame=f)
    for f in (f0, f1):
        d = (f - 1) / fps
        jarum["menit"].rotation_euler = (0, math.radians(6 * 57 + d * 0.1), 0)
        jarum["jam"].rotation_euler = (0, math.radians(30 * (jam % 12) + d * 0.008), 0)
        jarum["menit"].keyframe_insert("rotation_euler", frame=f)
        jarum["jam"].keyframe_insert("rotation_euler", frame=f)
    for ob in jarum.values():
        _lurus(ob)


# ================================================================== HP
def hp(nama, kol, kol_tg, warna="#2b2f3a", lebar=0.13, tinggi=0.27, tebal=0.016, retak=False, sarung_tx=None, lama=False):
    """HP. Layar menghadap -Y lokal, atas ke +Z lokal. Kembalikan (akar, layar).
    lama: HP lama Nenek (bingkai tebal krem, sarung karet, gantungan manik-manik di pojok)."""
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    if sarung_tx:
        B.kotak_uv(nama + "_badan", (lebar, tebal, tinggi), (0, 0, 0), M.gambar(nama + "_badan_b", sarung_tx, 0.6), akar, kol,
                   tumpul=min(0.012, lebar * 0.12))
    else:
        B.kotak(nama + "_badan", (lebar, tebal, tinggi), (0, 0, 0), min(0.014, lebar * 0.15), bahan=M.polos(nama + "_badan_b", warna, 0.4, 0.3),
                induk=akar, koleksi=kol)
    kx, kz = -lebar * 0.26, tinggi * 0.35
    B.kotak(nama + "_kamera", (0.04, 0.006, 0.05), (kx, tebal / 2 + 0.002, kz), 0.01, bahan=M.polos(nama + "_kamera_b", "#14161b", 0.2, 0.6),
            induk=akar, koleksi=kol)
    for i, dz in enumerate((0.012, -0.012)):
        B.silinder(f"{nama}_lensa_{i}", 0.008, 0.004, (kx, tebal / 2 + 0.006, kz + dz), bahan=M.kaca(nama + "_lensa_b", "#1c2434", 0.05),
                   induk=akar, koleksi=kol, seg=16).rotation_euler = (math.pi / 2, 0, 0)
    skala_layar = (0.84, 0.82) if lama else (0.92, 0.94)
    layar = B.bidang(nama + "_layar", lebar * skala_layar[0], tinggi * skala_layar[1], (0, -tebal / 2 - 0.0007, 0.0 if not lama else tinggi * 0.03),
                     (0, 0, 0), M.cahaya(nama + "_layar_kosong", "#0b0d12", 0.2), akar, kol_tg)
    if lama:
        B.kotak(nama + "_tombol", (0.03, 0.004, 0.012), (0, -tebal / 2 - 0.001, -tinggi * 0.44), 0.004,
                bahan=M.polos(nama + "_tombol_b", "#9a9488", 0.4), induk=akar, koleksi=kol)
        tali = M.polos(nama + "_tali", "#c03a3a", 0.5)
        warna_manik = ("#e8c040", "#3aa0c8", "#e86a8a", "#f4f1e8", "#5ab05a")
        for i in range(7):
            B.bola(f"{nama}_manik_{i}", 0.009, (lebar / 2 - 0.005, 0.0, -tinggi / 2 - 0.012 - i * 0.017), (1, 1, 1),
                   M.polos(f"{nama}_manik_{i % 5}", warna_manik[i % 5], 0.3, 0.3), akar, kol, seg=10)
        B.silinder(nama + "_tali", 0.002, 0.13, (lebar / 2 - 0.005, 0, -tinggi / 2 - 0.06), bahan=tali, induk=akar, koleksi=kol, seg=6)
    if retak:
        _retak(nama, akar, kol_tg, lebar * 0.92, tinggi * 0.94, tebal)
    return akar, layar


def manik(akar):
    return [o for o in akar.children if "_manik_" in o.name or o.name.endswith("_tali")]


def _retak(nama, akar, kol_tg, lw, lh, tebal):
    """Retak di sudut kiri atas layar: garis putih tipis bercabang."""
    rnd = random.Random(29)
    pusat = Vector((-lw * 0.34, 0, lh * 0.38))
    rb = M.polos(nama + "_retak_b", "#f4f8ff", 0.2)
    rb.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = M.warna("#ffffff")
    rb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.3
    for i in range(8):
        a = rnd.uniform(0, 2 * math.pi)
        titik = pusat.copy()
        for j in range(3):
            pj = rnd.uniform(0.005, 0.011)
            ujung = titik + Vector((math.cos(a), 0, math.sin(a))) * pj
            if abs(ujung.x) > lw / 2 or abs(ujung.z) > lh / 2:
                break
            ob = B.kotak(f"{nama}_retak_{i}_{j}", (pj, 0.0005, 0.0005), (titik + ujung) / 2 + Vector((0, -tebal / 2 - 0.0011, 0)), 0.0,
                         bahan=rb, induk=akar, koleksi=kol_tg)
            ob.rotation_euler = (0, -a, 0)
            titik = ujung
            a += rnd.uniform(-0.7, 0.7)


# ================================================================== kampung
def rumah_limasan(nama, kol, kol_tg, tx, lokasi, putar=0.0):
    """Rumah limasan kayu menghadap -y lokal. Lantai teras kayu setinggi 0.25 m di depan (y -2.2 .. -0.2),
    badan rumah gedek di y -0.2 .. 3.5, pintu dua daun di tengah (terbuka), jendela kiri kanan, atap genteng
    limas menaungi teras. Kembalikan dict titik penting (lokal) dan daun pintu."""
    akar = _akar(nama, lokasi, putar, kol)
    kayu = M.gambar(nama + "_kayu", tx["kayu_tua"], 0.55)
    kayu_m = M.gambar(nama + "_kayu_m", tx["kayu"], 0.5)
    gedek = M.gambar(nama + "_gedek", tx["gedek"], 0.85, ulang=(3, 2))
    genteng = M.gambar(nama + "_genteng", tx["genteng"], 0.7, ulang=(4, 3))
    lb = 6.0
    # lantai rumah dan teras (umpak batu)
    B.kotak(nama + "_umpak", (lb + 0.4, 6.1, 0.22), (0, 1.25, 0.11), 0.02, bahan=M.polos(nama + "_batu", "#9a948a", 0.9), induk=akar, koleksi=kol)
    B.kotak_uv(nama + "_lantai_teras", (lb + 0.3, 2.1, 0.05), (0, -1.2, 0.245), kayu_m, akar, kol)
    B.kotak(nama + "_undak", (1.4, 0.3, 0.12), (0, -2.35, 0.06), 0.01, bahan=M.polos(nama + "_batu2", "#a8a296", 0.9), induk=akar, koleksi=kol)
    # dinding depan gedek dengan lubang pintu (x -0.7..0.7, z 0.25..2.25) dan jendela
    yd = -0.2
    h = 2.6
    z0 = 0.25
    for nm, x0, x1 in (("kiri", -lb / 2, -0.7), ("kanan", 0.7, lb / 2)):
        B.kotak_uv(f"{nama}_dinding_{nm}", (x1 - x0, 0.08, h), ((x0 + x1) / 2, yd, z0 + h / 2), gedek, akar, kol)
    B.kotak_uv(nama + "_dinding_atas_pintu", (1.4, 0.08, h - 2.0), (0, yd, z0 + 2.0 + (h - 2.0) / 2), gedek, akar, kol)
    for nm, x in (("kiri", -lb / 2), ("kanan", lb / 2)):
        B.kotak_uv(f"{nama}_dinding_sisi_{nm}", (0.08, 3.7, h), (x, 1.65, z0 + h / 2), gedek, akar, kol)
    B.kotak_uv(nama + "_dinding_belakang", (lb, 0.08, h), (0, 3.5, z0 + h / 2), gedek, akar, kol)
    B.kotak(nama + "_plafon", (lb, 3.7, 0.04), (0, 1.65, z0 + h), 0.0, bahan=kayu_m, induk=akar, koleksi=kol)
    # kusen pintu, dua daun pintu kayu
    for x in (-0.72, 0.72):
        B.kotak(f"{nama}_kusen_{x}", (0.08, 0.14, 2.05), (x, yd, z0 + 1.02), 0.01, bahan=kayu, induk=akar, koleksi=kol)
    B.kotak(nama + "_kusen_atas", (1.52, 0.14, 0.1), (0, yd, z0 + 2.05), 0.01, bahan=kayu, induk=akar, koleksi=kol)
    daun = []
    for s in (-1, 1):
        engsel = B.kosong(f"{nama}_engsel_{s}", (s * 0.68, yd + 0.02, z0), akar, kol)
        B.kotak(f"{nama}_daun_pintu_{s}", (0.66, 0.04, 2.0), (-s * 0.33, 0, 1.0), 0.008, bahan=kayu, induk=engsel, koleksi=kol)
        for k in range(3):
            B.kotak(f"{nama}_daun_papan_{s}_{k}", (0.56, 0.05, 0.5), (-s * 0.33, -0.005, 0.35 + k * 0.62), 0.006, bahan=kayu_m, induk=engsel, koleksi=kol)
        daun.append(engsel)
    # ruang dalam gelap hangat (terlihat dari pintu terbuka)
    B.bidang(nama + "_dalam", 1.5, 2.0, (0, 1.2, z0 + 1.0), (0, 0, 0), M.polos(nama + "_dalam_b", "#3a2818", 0.9), akar, kol)
    # jendela kayu berjeruji
    for s in (-1, 1):
        x = s * 1.9
        B.kotak(f"{nama}_jendela_{s}", (0.9, 0.1, 0.9), (x, yd - 0.02, z0 + 1.3), 0.01, bahan=kayu, induk=akar, koleksi=kol)
        B.kotak(f"{nama}_jendela_kaca_{s}", (0.76, 0.11, 0.76), (x, yd - 0.02, z0 + 1.3), 0.0, bahan=M.polos(nama + "_jendela_dalam", "#2a1c12", 0.9),
                induk=akar, koleksi=kol)
        for k in range(4):
            B.kotak(f"{nama}_jeruji_{s}_{k}", (0.03, 0.13, 0.76), (x - 0.27 + k * 0.18, yd - 0.02, z0 + 1.3), 0.005, bahan=kayu_m, induk=akar, koleksi=kol)
    # tiang teras
    for x in (-2.8, -1.1, 1.1, 2.8):
        B.kotak(f"{nama}_tiang_{x}", (0.14, 0.14, h), (x, -2.1, z0 + h / 2), 0.015, bahan=kayu, induk=akar, koleksi=kol)
        B.kotak(f"{nama}_umpak_tiang_{x}", (0.24, 0.24, 0.12), (x, -2.1, z0 + 0.06), 0.02, bahan=M.polos(nama + "_batu3", "#8c867c", 0.9), induk=akar,
                koleksi=kol)
    B.kotak(nama + "_balok_teras", (lb + 0.2, 0.16, 0.16), (0, -2.1, z0 + h), 0.01, bahan=kayu, induk=akar, koleksi=kol)
    # atap limas: dua bidang miring depan-belakang dan dua segitiga samping
    tinggi_atap = 1.7
    zt = z0 + h
    me = bpy.data.meshes.new(nama + "_atap_m")
    bm = bmesh.new()
    y0, y1 = -2.6, 4.0
    xa, xb = -lb / 2 - 0.5, lb / 2 + 0.5
    v = [bm.verts.new(p) for p in ((xa, y0, zt - 0.15), (xb, y0, zt - 0.15), (xb, y1, zt - 0.15), (xa, y1, zt - 0.15),
                                   (-1.4, 0.7, zt + tinggi_atap), (1.4, 0.7, zt + tinggi_atap))]
    for f in ((v[0], v[1], v[5], v[4]), (v[2], v[3], v[4], v[5]), (v[1], v[2], v[5]), (v[3], v[0], v[4])):
        bm.faces.new(f)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.08)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            lp[uv].uv = (co.x * 0.3 + co.y * 0.15, co.z * 0.5 + co.y * 0.3)
    bm.to_mesh(me)
    bm.free()
    atap = bpy.data.objects.new(nama + "_atap", me)
    kol.objects.link(atap)
    atap.parent = akar
    me.materials.append(genteng)
    for p in me.polygons:
        p.use_smooth = False
    B.kotak(nama + "_bubungan", (2.9, 0.16, 0.12), (0, 0.7, zt + tinggi_atap + 0.04), 0.03, bahan=M.polos(nama + "_bubungan_b", "#8a3a22", 0.7),
            induk=akar, koleksi=kol)
    return {"akar": akar, "daun_pintu": daun, "teras_z": 0.27, "pintu": (0.0, yd), "kursi": (-1.9, -0.75), "bohlam": (0.0, -1.3, z0 + h - 0.05)}


def kursi_panjang(nama, kol, tx, lokasi, putar=0.0, lebar=1.6, tinggi=0.42):
    """Kursi kayu panjang bersandaran (lincak) menghadap -y lokal."""
    akar = _akar(nama, lokasi, putar, kol)
    kayu = M.gambar(nama + "_kayu", tx["kayu_muda"], 0.55)
    for k in range(4):
        B.kotak(f"{nama}_bilah_{k}", (lebar, 0.1, 0.035), (0, -0.16 + k * 0.11, tinggi), 0.008, bahan=kayu, induk=akar, koleksi=kol)
    for s in (-1, 1):
        for t in (-1, 1):
            B.kotak(f"{nama}_kaki_{s}_{t}", (0.06, 0.06, tinggi), (s * (lebar / 2 - 0.06), t * 0.18, tinggi / 2), 0.008, bahan=kayu, induk=akar, koleksi=kol)
        B.kotak(f"{nama}_tiang_sandar_{s}", (0.06, 0.05, 0.45), (s * (lebar / 2 - 0.06), 0.2, tinggi + 0.22), 0.008, bahan=kayu, induk=akar, koleksi=kol)
        B.kotak(f"{nama}_lengan_{s}", (0.06, 0.42, 0.04), (s * (lebar / 2 - 0.04), 0.0, tinggi + 0.2), 0.008, bahan=kayu, induk=akar, koleksi=kol)
    for k in range(2):
        B.kotak(f"{nama}_sandaran_{k}", (lebar, 0.035, 0.08), (0, 0.21, tinggi + 0.22 + k * 0.16), 0.008, bahan=kayu, induk=akar, koleksi=kol)
    return akar


def bohlam_teras(nama, kol, kol_tg, lokasi, panjang_kabel=0.4, watt=70):
    """Satu bohlam kuning menggantung dari balok teras dengan fiting hitam. Kembalikan (lampu, bahan bohlam)."""
    x, y, z = lokasi
    B.silinder(nama + "_kabel", 0.005, panjang_kabel, (x, y, z - panjang_kabel / 2), bahan=M.polos(nama + "_kabel_b", "#141414", 0.6), koleksi=kol, seg=6)
    B.silinder(nama + "_fiting", 0.025, 0.06, (x, y, z - panjang_kabel - 0.02), bahan=M.polos(nama + "_fiting_b", "#1c1c1c", 0.4), koleksi=kol, seg=14)
    bb = M.cahaya(nama + "_bohlam_b", "#ffe2a0", 14)
    B.bola(nama + "_bohlam", 0.05, (x, y, z - panjang_kabel - 0.09), (1, 1, 1.25), bb, None, kol_tg, seg=16)
    lt = R.lampu_titik(nama + "_cahaya", (x, y, z - panjang_kabel - 0.1), "#ffcf7a", watt=watt, jari=0.06, koleksi=kol_tg)
    return lt, bb


def kandang_ayam(nama, kol, tx, lokasi, putar=0.0):
    """Kandang ayam bambu beratap seng miring."""
    akar = _akar(nama, lokasi, putar, kol)
    bambu = M.polos(nama + "_bambu", "#c8a860", 0.6)
    for k in range(9):
        x = -0.5 + k * 0.125
        B.silinder(f"{nama}_jeruji_d_{k}", 0.018, 0.8, (x, -0.4, 0.4), bahan=bambu, induk=akar, koleksi=kol, seg=8)
        B.silinder(f"{nama}_jeruji_b_{k}", 0.018, 0.95, (x, 0.4, 0.47), bahan=bambu, induk=akar, koleksi=kol, seg=8)
    for y in (-0.4, 0.4):
        for z in (0.05, 0.75):
            ob = B.silinder(f"{nama}_palang_{y}_{z}", 0.02, 1.05, (0, y, z), bahan=bambu, induk=akar, koleksi=kol, seg=8)
            ob.rotation_euler = (0, math.pi / 2, 0)
    for s in (-1, 1):
        B.kotak_uv(f"{nama}_sisi_{s}", (0.03, 0.8, 0.8), (s * 0.52, 0, 0.42), M.gambar(nama + "_gedek", tx["gedek"], 0.85), akar, kol)
    atap = B.kotak(nama + "_atap", (1.25, 1.0, 0.03), (0, 0.0, 0.92), 0.005, bahan=M.polos(nama + "_seng", "#8a8e90", 0.4, 0.5), induk=akar, koleksi=kol)
    atap.rotation_euler = (math.radians(-10), 0, 0)
    B.kotak(nama + "_jerami", (0.9, 0.7, 0.06), (0, 0, 0.04), 0.02, bahan=M.polos(nama + "_jerami_b", "#d8c070", 0.9), induk=akar, koleksi=kol)
    return akar


def ayam_jago(nama, kol, lokasi, putar=0.0, skala=1.0):
    """Ayam jago: badan cokelat kemerahan, dada hitam kehijauan, jengger dan pial merah, ekor melengkung hitam-hijau.
    Kembalikan (akar, kepala) supaya kepala bisa menggeleng."""
    akar = _akar(nama, lokasi, putar, kol)
    akar.scale = (skala, skala, skala)
    cokelat = M.polos(nama + "_bulu", "#b4502a", 0.6)
    gelap = M.polos(nama + "_bulu_gelap", "#1e2a24", 0.4, 0.3)
    merah = M.polos(nama + "_jengger", "#d82a22", 0.5)
    kuning = M.polos(nama + "_kaki", "#e8b030", 0.5)
    B.bola(nama + "_badan", 0.16, (0, 0, 0.34), (0.9, 1.25, 0.95), cokelat, akar, kol, seg=24)
    B.bola(nama + "_dada", 0.12, (0, -0.1, 0.3), (0.85, 0.8, 1.0), gelap, akar, kol, seg=20)
    for s in (-1, 1):
        ob = B.bola(f"{nama}_sayap_{s}", 0.1, (s * 0.12, 0.03, 0.36), (0.35, 1.1, 0.7), M.polos(nama + "_sayap_b", "#7a3218", 0.6), akar, kol, seg=16)
        ob.rotation_euler = (math.radians(10), 0, 0)
        B.silinder(f"{nama}_kaki_{s}", 0.012, 0.2, (s * 0.05, 0.0, 0.12), bahan=kuning, induk=akar, koleksi=kol, seg=8)
        B.kotak(f"{nama}_cakar_{s}", (0.05, 0.08, 0.012), (s * 0.05, -0.02, 0.01), 0.005, bahan=kuning, induk=akar, koleksi=kol)
    for k in range(5):
        ob = B.bola(f"{nama}_ekor_{k}", 0.06, (0, 0.2 + k * 0.012, 0.48 + k * 0.03), (0.15, 0.5, 1.6), gelap, akar, kol, seg=14)
        ob.rotation_euler = (math.radians(-25 - k * 12), 0, math.radians((k - 2) * 8))
    leher = B.kosong(nama + "_leher", (0, -0.14, 0.46), akar, kol)
    B.bola(nama + "_leher_bulu", 0.075, (0, 0, 0.04), (0.9, 0.9, 1.3), M.polos(nama + "_leher_b", "#e08a3a", 0.6), leher, kol, seg=16)
    kepala = B.kosong(nama + "_kepala", (0, -0.02, 0.13), leher, kol)
    B.bola(nama + "_kepala_b", 0.06, (0, 0, 0), (0.9, 1.1, 1.0), M.polos(nama + "_kepala_bb", "#c8602a", 0.6), kepala, kol, seg=16)
    for k in range(4):
        B.bola(f"{nama}_jengger_{k}", 0.028, (0, -0.03 + k * 0.022, 0.06 + (0.01 if k in (1, 2) else 0)), (0.4, 0.8, 1.0), merah, kepala, kol, seg=10)
    B.bola(nama + "_pial", 0.022, (0, -0.05, -0.05), (0.5, 0.6, 1.2), merah, kepala, kol, seg=10)
    paruh = B.silinder(nama + "_paruh", 0.016, 0.05, (0, -0.075, -0.005), jari_atas=0.002, bahan=kuning, induk=kepala, koleksi=kol, seg=8)
    paruh.rotation_euler = (math.radians(95), 0, 0)
    for s in (-1, 1):
        B.bola(f"{nama}_mata_{s}", 0.01, (s * 0.045, -0.03, 0.015), (1, 1, 1), M.polos(nama + "_mata_b", "#111111", 0.2), kepala, kol, seg=8)
    return akar, kepala


def geleng_ayam(kepala, f0, f1, acak=0, fps=30):
    rnd = random.Random(acak)
    f = f0
    while f <= f1:
        kepala.rotation_euler = (math.radians(rnd.uniform(-15, 20)), 0, math.radians(rnd.uniform(-45, 45)))
        kepala.keyframe_insert("rotation_euler", frame=f)
        kepala.keyframe_insert("rotation_euler", frame=f + rnd.randint(6, 14))
        f += rnd.randint(16, 34)


def pohon_pisang(nama, kol, lokasi, tinggi=2.4, acak=0):
    """Batang pisang dan daun lebar panjang yang melengkung. Kembalikan daftar daun (untuk bergoyang)."""
    x, y, z = lokasi
    batang = M.polos(nama + "_batang", "#8aa056", 0.7)
    daun_b = M.polos(nama + "_daun_b", "#4f9a3e", 0.6)
    B.silinder(nama + "_batang", 0.11, tinggi, (x, y, z + tinggi / 2), jari_atas=0.08, bahan=batang, koleksi=kol, seg=16)
    rnd = random.Random(acak + 9)
    daun = []
    for k in range(6):
        a = k * 2 * math.pi / 6 + rnd.uniform(-0.3, 0.3)
        poros = B.kosong(f"{nama}_poros_{k}", (x, y, z + tinggi - 0.05), None, kol)
        poros.rotation_euler = (0, 0, a)
        ob = B.kotak(f"{nama}_daun_{k}", (0.36, 1.4, 0.015), (0, 0.75, 0.2), 0.04, 3, bahan=daun_b, induk=poros, koleksi=kol)
        for v in ob.data.vertices:
            v.co.z -= 0.25 * (v.co.y / 0.7) ** 2
            v.co.x *= 1 - 0.5 * abs(v.co.y / 0.7) ** 3
        ob.rotation_euler = (math.radians(rnd.uniform(15, 35)), 0, 0)
        daun.append(poros)
    return daun


def pohon_kelapa(nama, kol, lokasi, tinggi=6.0, condong=8.0, acak=0):
    x, y, z = lokasi
    batang = M.polos(nama + "_batang", "#8a7458", 0.8)
    daun_b = M.polos(nama + "_daun_b", "#5a9a3e", 0.6)
    akar = _akar(nama, (x, y, z), acak * 40, kol)
    ob = B.silinder(nama + "_batang", 0.16, tinggi, (0, 0, tinggi / 2), jari_atas=0.12, bahan=batang, induk=akar, koleksi=kol, seg=14)
    akar.rotation_euler = (math.radians(condong), 0, math.radians(acak * 40))
    daun = []
    for k in range(8):
        poros = B.kosong(f"{nama}_poros_{k}", (0, 0, tinggi), akar, kol)
        poros.rotation_euler = (0, 0, k * math.pi / 4)
        d = B.kotak(f"{nama}_daun_{k}", (0.32, 2.2, 0.02), (0, 1.1, 0), 0.05, 3, bahan=daun_b, induk=poros, koleksi=kol)
        for v in d.data.vertices:
            v.co.z -= 0.7 * (max(0.0, v.co.y + 1.1) / 2.2) ** 2
            v.co.x *= 1 - 0.8 * (max(0.0, v.co.y + 1.1) / 2.2) ** 2
        d.rotation_euler = (math.radians(12), 0, 0)
        daun.append(poros)
    for k in range(3):
        B.bola(f"{nama}_buah_{k}", 0.1, (math.cos(k * 2.1) * 0.15, math.sin(k * 2.1) * 0.15, tinggi - 0.15), (1, 1, 1.1),
               M.polos(nama + "_buah_b", "#6a8a2e", 0.5), akar, kol, seg=12)
    return daun


def pohon_jambu(nama, kol, lokasi, tinggi=2.6, acak=0):
    """Pohon jambu air: batang bercabang, tajuk dari gumpalan daun, buah jambu merah muda. Kembalikan gumpalan daun."""
    x, y, z = lokasi
    batang = M.polos(nama + "_batang", "#6a4a30", 0.8)
    daun_b = M.polos(nama + "_daun_b", "#4a8a3a", 0.65)
    buah = M.polos(nama + "_buah", "#e86a7a", 0.35, 0.2)
    B.silinder(nama + "_batang", 0.1, tinggi * 0.6, (x, y, z + tinggi * 0.3), jari_atas=0.07, bahan=batang, koleksi=kol, seg=12)
    rnd = random.Random(acak + 4)
    gumpal = []
    for k in range(9):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0.2, 0.75)
        ob = B.bola(f"{nama}_tajuk_{k}", rnd.uniform(0.42, 0.6), (x + math.cos(a) * r, y + math.sin(a) * r, z + tinggi * 0.75 + rnd.uniform(-0.2, 0.35)),
                    (1, 1, 0.8), daun_b, None, kol, seg=16)
        gumpal.append(ob)
    for k in range(14):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0.6, 0.95)
        B.bola(f"{nama}_jambu_{k}", 0.045, (x + math.cos(a) * r, y + math.sin(a) * r, z + tinggi * 0.6 + rnd.uniform(-0.1, 0.3)), (1, 1, 1.25), buah,
               None, kol, seg=10)
    return gumpal


def pagar_bambu(nama, kol, a, b, tinggi=0.9, jarak=0.12):
    """Pagar bambu dari titik a ke b (x, y)."""
    bambu = M.polos(nama + "_bambu", "#c8aa66", 0.6)
    ax, ay = a
    bx, by = b
    panjang = math.dist(a, b)
    n = int(panjang / jarak)
    sudut = math.atan2(by - ay, bx - ax)
    for k in range(n + 1):
        x = ax + (bx - ax) * k / n
        y = ay + (by - ay) * k / n
        h = tinggi + (0.06 if k % 2 else 0.0)
        B.silinder(f"{nama}_tiang_{k}", 0.025, h, (x, y, h / 2), bahan=bambu, koleksi=kol, seg=8)
    for z in (0.3, tinggi - 0.15):
        ob = B.silinder(f"{nama}_palang_{z}", 0.02, panjang, ((ax + bx) / 2, (ay + by) / 2, z), bahan=bambu, koleksi=kol, seg=8)
        ob.rotation_euler = (0, math.pi / 2, sudut)


def jemuran(nama, kol, lokasi, panjang=2.0, putar=0.0):
    """Dua tiang bambu dengan tali dan kain-kain berwarna (berayun pelan). Kembalikan daftar kain."""
    akar = _akar(nama, lokasi, putar, kol)
    bambu = M.polos(nama + "_bambu", "#b89a5a", 0.6)
    for s in (-1, 1):
        B.silinder(f"{nama}_tiang_{s}", 0.025, 1.7, (s * panjang / 2, 0, 0.85), bahan=bambu, induk=akar, koleksi=kol, seg=8)
    tali = B.silinder(nama + "_tali", 0.004, panjang, (0, 0, 1.62), bahan=M.polos(nama + "_tali_b", "#e8e4dc", 0.6), induk=akar, koleksi=kol, seg=6)
    tali.rotation_euler = (0, math.pi / 2, 0)
    kain = []
    for k, (w, lb, h) in enumerate((("#e8d0a0", 0.45, 0.6), ("#5a8ac8", 0.35, 0.45), ("#c84a4a", 0.5, 0.7), ("#f4f1e8", 0.3, 0.4))):
        poros = B.kosong(f"{nama}_poros_{k}", (-panjang / 2 + 0.35 + k * 0.45, 0, 1.62), akar, kol)
        B.kotak(f"{nama}_kain_{k}", (lb, 0.01, h), (0, 0, -h / 2), 0.004, bahan=M.polos(f"{nama}_kain_{k}_b", w, 0.85), induk=poros, koleksi=kol)
        kain.append(poros)
    return kain


def rumpun_padi(nama, kol, x0, x1, y0, y1, jarak=0.32, acak=0):
    """Satu mesh berisi banyak rumpun padi (tiap rumpun beberapa helai runcing). Kembalikan objek."""
    rnd = random.Random(acak + 77)
    me = bpy.data.meshes.new(nama + "_m")
    bm = bmesh.new()
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            cx, cy = x + rnd.uniform(-0.06, 0.06), y + rnd.uniform(-0.06, 0.06)
            for _ in range(5):
                a = rnd.uniform(0, 6.28)
                cd = rnd.uniform(0.04, 0.12)
                h = rnd.uniform(0.38, 0.55)
                lebar = 0.018
                bx, by = cx + math.cos(a) * 0.015, cy + math.sin(a) * 0.015
                tx_, ty_ = bx + math.cos(a) * cd, by + math.sin(a) * cd
                px, py = -math.sin(a) * lebar, math.cos(a) * lebar
                v0 = bm.verts.new((bx - px, by - py, 0))
                v1 = bm.verts.new((bx + px, by + py, 0))
                v2 = bm.verts.new((tx_, ty_, h))
                bm.faces.new((v0, v1, v2))
            x += jarak
        y += jarak
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nama, me)
    kol.objects.link(ob)
    m = M.polos(nama + "_b", "#6aaa3e", 0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
    me.materials.append(m)
    return ob


# ================================================================== mobil dan karung beras
def karung_beras(nama, kol, tx, lokasi, putar=0.0, skala=1.0):
    """Karung beras 25 kg putih dengan label hijau dan pita merah di ikatan atas."""
    akar = _akar(nama, lokasi, putar, kol)
    akar.scale = (skala, skala, skala)
    karung = M.gambar(nama + "_b", tx["label_beras"], 0.85)
    ob = B.kotak_uv(nama + "_badan", (0.42, 0.24, 0.55), (0, 0, 0.28), karung, akar, kol, tumpul=0.08)
    for v in ob.data.vertices:
        k = 1 - 0.18 * (v.co.z / 0.275) ** 2
        v.co.x *= k
        v.co.y *= k + 0.15
    B.bola(nama + "_ikat", 0.08, (0, 0, 0.6), (1.2, 0.8, 0.7), M.polos(nama + "_putih", "#f2eee2", 0.85), akar, kol, seg=14)
    pita = M.polos(nama + "_pita", "#d42c2c", 0.4, 0.2)
    B.silinder(nama + "_pita_ikat", 0.06, 0.04, (0, 0, 0.6), bahan=pita, induk=akar, koleksi=kol, seg=16)
    for s in (-1, 1):
        ob = B.bola(f"{nama}_pita_simpul_{s}", 0.05, (s * 0.06, -0.04, 0.64), (1.2, 0.3, 0.7), pita, akar, kol, seg=12)
        ob.rotation_euler = (0, s * 0.5, 0)
        ob = B.kotak(f"{nama}_pita_ekor_{s}", (0.03, 0.01, 0.14), (s * 0.04, -0.06, 0.53), 0.004, bahan=pita, induk=akar, koleksi=kol)
        ob.rotation_euler = (0, s * 0.3, 0)
    return akar


def _kaca_bening(nama, kilap=0.1):
    """Kaca depan bening tanpa pembiasan: sebagian besar tembus, sedikit kilap pantulan langit."""
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.92, 0.97, 0.98, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.06
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = kilap
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def mobil(nama, kol, kol_tg, tx, lokasi, putar=0.0):
    """Mobil kecil krem bergaya mainan, menghadap +x lokal. Panjang 4.2 m, lebar 2.1 m, atap 2.4 m.
    Dua baris kursi (depan x 0.35, belakang x -0.75), setir di kiri depan (Abah menyetir), karung beras di bagasi.
    Kembalikan dict: akar, roda (untuk berputar), pintu belakang kiri (engsel), titik kursi (lokal), karung."""
    akar = _akar(nama, lokasi, putar, kol)
    cat = M.polos(nama + "_cat", "#ecdcb4", 0.35, 0.25)
    cat_gelap = M.polos(nama + "_cat_gelap", "#c8b88e", 0.4, 0.2)
    kaca = _kaca_bening(nama + "_kaca", kilap=0.5)
    hitam = M.polos(nama + "_hitam", "#1c1c1e", 0.6)
    jok = M.polos(nama + "_jok", "#8a5a3a", 0.75)
    L, W_ = 4.2, 2.1
    # sasis bawah dan bodi bawah (dinding pintu)
    B.kotak(nama + "_lantai", (L - 0.2, W_ - 0.1, 0.12), (0, 0, 0.36), 0.04, bahan=hitam, induk=akar, koleksi=kol)
    B.kotak(f"{nama}_sisi_-1", (L - 0.4, 0.08, 0.55), (-0.05, -(W_ / 2 - 0.04), 0.68), 0.04, bahan=cat, induk=akar, koleksi=kol)
    # sisi kiri (+y) berlubang pintu belakang (x lokal -1.72 .. -0.24), ditutup panel pintu yang bisa dibuka
    for x0, x1 in ((-L / 2 + 0.15, -1.72), (-0.24, L / 2 - 0.25)):
        B.kotak(f"{nama}_sisi_1_{x0:.1f}", (x1 - x0, 0.08, 0.55), ((x0 + x1) / 2, W_ / 2 - 0.04, 0.68), 0.03, bahan=cat, induk=akar, koleksi=kol)
    B.kotak(nama + "_kap", (1.0, W_, 0.55), (L / 2 - 0.5, 0, 0.66), 0.12, bahan=cat, induk=akar, koleksi=kol)
    B.kotak(nama + "_buritan", (0.36, W_, 0.62), (-L / 2 + 0.18, 0, 0.7), 0.1, bahan=cat, induk=akar, koleksi=kol)
    B.kotak(nama + "_bemper_d", (0.14, W_ + 0.04, 0.18), (L / 2 + 0.02, 0, 0.42), 0.05, bahan=cat_gelap, induk=akar, koleksi=kol)
    B.kotak(nama + "_bemper_b", (0.14, W_ + 0.04, 0.18), (-L / 2 - 0.02, 0, 0.42), 0.05, bahan=cat_gelap, induk=akar, koleksi=kol)
    for s in (-1, 1):
        B.bola(f"{nama}_lampu_{s}", 0.11, (L / 2 + 0.0, s * 0.68, 0.72), (0.4, 1, 1), M.cahaya(nama + "_lampu_b", "#fff8e0", 1.5), akar, kol, seg=16)
        B.kotak(f"{nama}_lampu_blk_{s}", (0.04, 0.2, 0.14), (-L / 2, s * 0.75, 0.82), 0.02, bahan=M.polos(nama + "_merah", "#c02a2a", 0.3), induk=akar,
                koleksi=kol)
    # tiang atap dan atap
    zt = 2.4   # atap tinggi: kepala tokoh balok (0.66 m) muat saat duduk
    for x in (1.0, -0.2, -1.85):
        for s in (-1, 1):
            B.kotak(f"{nama}_tiang_{x}_{s}", (0.1, 0.08, zt - 0.95), (x, s * (W_ / 2 - 0.06), (zt + 0.95) / 2), 0.03, bahan=cat, induk=akar, koleksi=kol)
    B.kotak(nama + "_atap", (3.05, W_ - 0.04, 0.1), (-0.42, 0, zt), 0.05, bahan=cat, induk=akar, koleksi=kol)
    kd = B.kotak(nama + "_kaca_depan", (0.04, W_ - 0.2, zt - 0.98), (1.08, 0, (zt + 0.95) / 2), 0.0, bahan=_kaca_bening(nama + "_kaca_bening"),
                 induk=akar, koleksi=kol_tg)
    kd.rotation_euler = (0, math.radians(-14), 0)
    kd.name = nama + "_kaca_depan"
    for s in (-1, 1):
        for x0, x1, nm in ((-0.15, 0.95, "d"), (-1.8, -0.25, "b")):
            B.kotak(f"{nama}_kaca_{nm}_{s}", (x1 - x0, 0.02, zt - 1.0), ((x0 + x1) / 2, s * (W_ / 2 - 0.05), (zt + 0.95) / 2), 0.0, bahan=kaca, induk=akar, koleksi=kol_tg)
    B.kotak(nama + "_kaca_belakang", (0.02, W_ - 0.2, zt - 1.05), (-1.9, 0, (zt + 0.95) / 2), 0.0, bahan=kaca, induk=akar, koleksi=kol_tg)
    # roda
    roda = []
    for x in (1.35, -1.35):
        for s in (-1, 1):
            r = B.kosong(f"{nama}_poros_roda_{x}_{s}", (x, s * (W_ / 2 - 0.08), 0.33), akar, kol)
            ob = B.silinder(f"{nama}_ban_{x}_{s}", 0.33, 0.24, (0, 0, 0), bahan=hitam, induk=r, koleksi=kol, seg=32, tumpul=0.04)
            ob.rotation_euler = (math.pi / 2, 0, 0)
            ob = B.silinder(f"{nama}_velg_{x}_{s}", 0.18, 0.25, (0, 0, 0), bahan=M.polos(nama + "_velg_b", "#d8d8d4", 0.3, 0.7), induk=r, koleksi=kol, seg=6)
            ob.rotation_euler = (math.pi / 2, 0, 0)
            roda.append(r)
    # interior: dasbor, setir, kursi depan dan belakang
    B.kotak(nama + "_dasbor", (0.4, W_ - 0.2, 0.3), (0.95, 0, 0.98), 0.06, bahan=M.polos(nama + "_dasbor_b", "#5a4a3a", 0.6), induk=akar, koleksi=kol)
    setir_p = B.kosong(nama + "_setir", (0.72, 0.45, 1.12), akar, kol)
    setir_p.rotation_euler = (0, math.radians(-60), 0)
    B.silinder(nama + "_setir_roda", 0.17, 0.03, (0, 0, 0), bahan=hitam, induk=setir_p, koleksi=kol, seg=28, tutup=False)
    B.silinder(nama + "_setir_tiang", 0.02, 0.3, (0, 0, -0.15), bahan=hitam, induk=setir_p, koleksi=kol, seg=8)
    titik = {}
    for nm, x in (("depan", 0.25), ("belakang", -0.95)):
        for s, sisi in ((1, "kiri"), (-1, "kanan")):
            y = s * 0.47
            B.kotak(f"{nama}_jok_{nm}_{sisi}", (0.55, 0.78, 0.14), (x, y, 0.62), 0.05, bahan=jok, induk=akar, koleksi=kol)
            B.kotak(f"{nama}_sandar_{nm}_{sisi}", (0.12, 0.78, 0.75), (x - 0.32, y, 1.05), 0.05, bahan=jok, induk=akar, koleksi=kol)
            titik[f"{nm}_{sisi}"] = (x + 0.02, y)
    # pintu belakang kiri yang bisa dibuka (Arga turun di 25a): panel pintu menutup celah samping belakang kiri
    engsel = B.kosong(nama + "_engsel_pintu", (-0.22, W_ / 2 - 0.02, 0.45), akar, kol)
    B.kotak(nama + "_pintu_blk", (1.5, 0.07, 0.6), (-0.76, 0, 0.3), 0.04, bahan=cat_gelap, induk=engsel, koleksi=kol)
    B.kotak(nama + "_pintu_blk_kaca", (1.45, 0.025, 1.2), (-0.76, 0, 1.18), 0.0, bahan=kaca, induk=engsel, koleksi=kol_tg)
    B.kotak(nama + "_gagang", (0.14, 0.03, 0.03), (-0.3, 0.05, 0.48), 0.01, bahan=M.polos(nama + "_gagang_b", "#b8b8b4", 0.3, 0.7), induk=engsel,
            koleksi=kol)
    k = karung_beras(nama + "_karung", kol, tx, (0, 0, 0), 0)
    k.parent = akar
    k.location = (-1.6, -0.35, 0.42)
    k.scale = (1.1, 1.1, 1.1)
    return {"akar": akar, "roda": roda, "engsel": engsel, "kursi": titik, "karung": k, "setir": setir_p}
