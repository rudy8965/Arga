"""Benda baru untuk "Mukaku Jadi Stiker WA" Bagian 1. Semua dibuat baru dari bentuk dasar arga/bentuk.py:
sofa kain hijau tua dengan bantal kotak-kotak, lampu lantai berkap kain, toples ikan cupang dengan ikan yang
berenang, TV tabung di rak, jam dinding, HP (HP Arga, HP Abah berlayar retak, HP Bunda, HP Nayla, HP satpam),
bohlam gantung, panci dengan uap, kompor, centong kayu, piring kerupuk, meja dapur, kipas angin plafon, kentongan,
tas sekolah dan rumah kampung kecil dengan jendela yang bisa menyala.
"""
import math
import random

import bpy
from mathutils import Vector

from arga import bentuk as B
from arga import bahan as M
from arga import render as R
from arga import cahaya_lembut as CL


def _kunci(ob, jalur, nilai):
    for f, v in nilai:
        setattr(ob, jalur, v)
        ob.keyframe_insert(jalur, frame=f)


# ================================================================== ruang tengah
def sofa(nama, kol, tx, lokasi, putar=0.0, lebar=1.7):
    """Sofa tiga dudukan menghadap -y lokal (putar dalam derajat). Kembalikan (akar, dict titik dudukan)."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    kain = M.gambar(nama + "_kain", tx["kain_sofa"], kasar=0.85, ulang=(3, 3))
    gelap = M.polos(nama + "_kaki", "#3a2416", 0.5)
    d = 0.78
    # dudukan setinggi 0,36 m (pas untuk pinggul tokoh mainan, lihat gerak_perbaikan.DudukTinggi)
    B.kotak(nama + "_dasar", (lebar, d, 0.18), (0, 0, 0.17), 0.04, bahan=kain, induk=akar, koleksi=kol)
    B.kotak(nama + "_sandaran", (lebar, 0.22, 0.56), (0, d / 2 - 0.11, 0.5), 0.08, bahan=kain, induk=akar, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"{nama}_lengan_{s}", (0.18, d, 0.36), (s * (lebar / 2 - 0.09), 0, 0.3), 0.07, bahan=kain, induk=akar, koleksi=kol)
        for t in (-1, 1):
            B.silinder(f"{nama}_kakinya_{s}_{t}", 0.03, 0.08, (s * (lebar / 2 - 0.08), t * (d / 2 - 0.08), 0.04), 0.022, bahan=gelap,
                       induk=akar, koleksi=kol, seg=12)
    n = 3
    lb = (lebar - 0.36) / n
    titik = []
    for i in range(n):
        x = -lebar / 2 + 0.18 + lb * (i + 0.5)
        B.kotak(f"{nama}_dudukan_{i}", (lb - 0.02, d - 0.26, 0.11), (x, -0.08, 0.305), 0.05, bahan=kain, induk=akar, koleksi=kol)
        B.kotak(f"{nama}_bantal_sandar_{i}", (lb - 0.04, 0.16, 0.4), (x, d / 2 - 0.3, 0.58), 0.08, bahan=kain, induk=akar, koleksi=kol)
        titik.append(x)
    return akar, titik


def bantal(nama, kol, tx, lokasi, putar=(0, 0, 0), ukuran=(0.34, 0.12, 0.32)):
    b = M.gambar(nama + "_b", tx["bantal_kotak"], kasar=0.9, ulang=(1.5, 1.5))
    ob = B.kotak_uv(nama, ukuran, lokasi, b, None, kol, tumpul=0.05)
    ob.rotation_euler = [math.radians(v) for v in putar]
    # tengah bantal mengembung
    for v in ob.data.vertices:
        if abs(v.co.y) > 0.01:
            v.co.y *= 1 + 0.6 * (1 - min(1, (abs(v.co.x) / (ukuran[0] / 2)) ** 2)) * (1 - min(1, (abs(v.co.z) / (ukuran[2] / 2)) ** 2))
    return ob


def lampu_lantai(nama, kol, kol_tg, lokasi, tinggi=1.55, watt=70):
    """Lampu lantai berkap kain krem: kap tembus cahaya, bohlam terlihat dari bawah, lampu titik di dalam."""
    x, y, z = lokasi
    logam = M.polos(nama + "_logam", "#5a4636", 0.35, 0.3)
    B.silinder(nama + "_kaki", 0.17, 0.04, (x, y, z + 0.02), bahan=logam, koleksi=kol, seg=32, tumpul=0.01)
    B.silinder(nama + "_tiang", 0.016, tinggi, (x, y, z + tinggi / 2), bahan=logam, koleksi=kol, seg=12)
    kap = M.polos(nama + "_kap_b", "#f6e3bc", 0.9)
    p = kap.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value = 0.0
    p.inputs["Emission Color"].default_value = M.warna("#ffcf88")
    p.inputs["Emission Strength"].default_value = 1.4
    B.silinder(nama + "_kap", 0.2, 0.3, (x, y, z + tinggi + 0.05), jari_atas=0.13, bahan=kap, koleksi=kol, seg=40, tutup=False)
    B.bola(nama + "_bohlam", 0.045, (x, y, z + tinggi + 0.0), (1, 1, 1.2), M.cahaya(nama + "_bohlam_b", "#fff0c8", 16), None, kol_tg, seg=16)
    lt = R.lampu_titik(nama + "_cahaya", (x, y, z + tinggi + 0.02), "#ffc982", watt=watt, jari=0.09, koleksi=kol_tg)
    return lt


def toples_cupang(nama, kol, kol_tg, lokasi, warna_ikan="#3b6cf0", jari=0.085, tinggi=0.2, acak=0):
    """Toples kaca bulat berisi air dan seekor ikan cupang bersirip lebar. Kembalikan (toples, ikan, sirip)."""
    x, y, z = lokasi
    kaca = M.kaca(nama + "_kaca", "#eef8ff", 0.03)
    tp = B.silinder(nama, jari, tinggi, (x, y, z + tinggi / 2), bahan=kaca, koleksi=kol, seg=40, tumpul=0.02)
    for v in tp.data.vertices:
        v.co.x *= 1 + 0.18 * math.cos(v.co.z / tinggi * math.pi)
        v.co.y *= 1 + 0.18 * math.cos(v.co.z / tinggi * math.pi)
    air = M.kaca(nama + "_air_b", "#bfe6ee", 0.02)
    air.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    B.silinder(nama + "_air", jari * 1.05, tinggi * 0.78, (x, y, z + tinggi * 0.4), bahan=air, koleksi=kol_tg, seg=32)
    B.silinder(nama + "_pasir", jari * 0.95, 0.02, (x, y, z + 0.015), bahan=M.polos(nama + "_pasir_b", "#e6d2a8", 0.9), koleksi=kol, seg=24)
    daun = M.polos(nama + "_daun_b", "#4f9a52", 0.6)
    for i in range(3):
        ob = B.bola(f"{nama}_tanaman_{i}", 0.02, (x + 0.03 * math.cos(i * 2), y + 0.03 * math.sin(i * 2), z + 0.06), (0.4, 0.4, 1.8), daun, None, kol)
        ob.rotation_euler = (0.2 * math.sin(i), 0.2 * math.cos(i), 0)
    # ikan
    ikan = B.kosong(nama + "_ikan", (x, y, z + tinggi * 0.45), None, kol)
    warna = M.polos(nama + "_ikan_b", warna_ikan, 0.35, 0.4)
    warna_sirip = M.polos(nama + "_sirip_b", warna_ikan, 0.4)
    warna_sirip.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.3
    B.bola(nama + "_ikan_badan", 0.022, (0, 0, 0), (1.4, 0.55, 0.7), warna, ikan, kol, seg=16)
    sirip = []
    ekor = B.bola(nama + "_ikan_ekor", 0.03, (-0.04, 0, 0), (0.9, 0.12, 1.2), warna_sirip, ikan, kol, seg=14)
    sirip.append(ekor)
    for s in (-1, 1):
        ob = B.bola(f"{nama}_ikan_sirip_{s}", 0.02, (-0.01, 0, s * 0.02), (1.0, 0.1, 0.9), warna_sirip, ikan, kol, seg=12)
        sirip.append(ob)
    for s in (-1, 1):
        B.bola(f"{nama}_ikan_mata_{s}", 0.004, (0.022, s * 0.011, 0.004), (1, 1, 1), M.polos(nama + "_mata", "#111111", 0.2), ikan, kol, seg=8)
    ikan["acak"] = acak
    ikan["pusat"] = (x, y, z + tinggi * 0.45)
    ikan["jari"] = jari * 0.45
    return tp, ikan, sirip


def renang(ikan, sirip, f0, f1, fps=30):
    """Ikan berenang pelan melingkar di toples, ekor dan sirip mengibas."""
    cx, cy, cz = ikan["pusat"]
    r = ikan["jari"]
    ac = ikan["acak"]
    for f in range(f0, f1 + 1, 3):
        t = f / fps
        a = 0.35 * t + ac
        ikan.location = (cx + r * math.cos(a), cy + r * math.sin(a), cz + 0.02 * math.sin(t * 0.7 + ac))
        ikan.rotation_euler = (0, 0.15 * math.sin(t * 0.9), a + math.pi / 2)
        ikan.keyframe_insert("location", frame=f)
        ikan.keyframe_insert("rotation_euler", frame=f)
        sirip[0].rotation_euler = (0, 0, 0.45 * math.sin(t * 5 + ac))
        sirip[0].keyframe_insert("rotation_euler", frame=f)
        for ob in sirip[1:]:
            ob.rotation_euler = (0.3 * math.sin(t * 4 + ac), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=f)


def tv_tabung(nama, kol, kol_tg, tx, lokasi, putar=0.0):
    """TV tabung lama di atas rak kayu, layar menyala (acara masak), antena kelinci."""
    x, y, z = lokasi
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    kayu = M.gambar(nama + "_rak_b", tx["kayu"], 0.5)
    B.kotak_uv(nama + "_rak", (1.1, 0.42, 0.55), (0, 0, 0.275), kayu, akar, kol, tumpul=0.02)
    B.kotak(nama + "_rak_lubang", (0.9, 0.02, 0.22), (0, -0.21, 0.2), 0.01, bahan=M.polos(nama + "_gelap", "#2a1c14", 0.6), induk=akar, koleksi=kol)
    badan = M.polos(nama + "_badan_b", "#d8d0c2", 0.45, 0.2)
    B.kotak(nama + "_badan", (0.62, 0.46, 0.48), (0, 0.02, 0.55 + 0.24), 0.05, bahan=badan, induk=akar, koleksi=kol, lancip=0.9)
    layar = M.gambar(nama + "_layar_b", tx["layar_tv"], 0.3, emisi=2.2)
    B.bidang(nama + "_layar", 0.46, 0.34, (-0.04, -0.212, 0.55 + 0.25), (0, 0, 0), layar, akar, kol_tg)
    for i in range(2):
        B.silinder(f"{nama}_tombol_{i}", 0.018, 0.02, (0.24, -0.215, 0.7 + i * 0.07), bahan=M.polos(nama + "_tombol_b", "#5a5048", 0.4),
                   induk=akar, koleksi=kol, seg=12).rotation_euler = (math.pi / 2, 0, 0)
    for s in (-1, 1):
        ob = B.silinder(f"{nama}_antena_{s}", 0.006, 0.5, (s * 0.12, 0.08, 1.24), bahan=M.polos(nama + "_antena_b", "#c0c0c0", 0.2, 0.5),
                        induk=akar, koleksi=kol, seg=8)
        ob.rotation_euler = (0, math.radians(s * 28), 0)
    R.lampu_bidang(nama + "_cahaya_layar", (x, y - 0.3, z + 0.8), (x, y - 2.0, z + 0.6), "#bcd6ff", watt=6, ukuran=0.4, koleksi=kol_tg)
    return akar


def jam_dinding(nama, kol, kol_tg, tx, lokasi, normal=(0, -1, 0), jari=0.17):
    """Jam dinding bulat menghadap arah normal. Kembalikan dict jarum (jam, menit, detik) yang berputar di sumbu lokal Y."""
    x, y, z = lokasi
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.atan2(normal[0], -normal[1]))
    B.silinder(nama + "_bingkai", jari + 0.02, 0.05, (0, 0, 0), bahan=M.polos(nama + "_bingkai_b", "#b8412f", 0.4, 0.3), induk=akar,
               koleksi=kol, seg=48).rotation_euler = (math.pi / 2, 0, 0)
    B.bidang(nama + "_muka", jari * 2, jari * 2, (0, -0.027, 0), (0, 0, 0), M.gambar(nama + "_muka_b", tx["muka_jam"], 0.6, alpha=True),
             akar, kol_tg)
    jarum = {}
    for n_, pj, tb, w_ in (("jam", 0.09, 0.012, "#2a2420"), ("menit", 0.135, 0.008, "#2a2420"), ("detik", 0.15, 0.004, "#d62d20")):
        p = B.kosong(f"{nama}_poros_{n_}", (0, -0.032 - len(jarum) * 0.003, 0), akar, kol)
        B.kotak(f"{nama}_jarum_{n_}", (tb, 0.004, pj), (0, 0, pj / 2 - 0.02), 0.002, bahan=M.polos(f"{nama}_jarum_{n_}_b", w_, 0.4), induk=p,
                koleksi=kol_tg)
        jarum[n_] = p
    return jarum


def gerak_jarum(jarum, f0, f1, fps=30, jam=4.5):
    for f in range(f0, f1 + 1):
        d = (f - 1) / fps
        detik = math.floor(d) + min(1.0, (d % 1.0) / 0.12)
        jarum["detik"].rotation_euler = (0, math.radians(6 * (detik + 12)), 0)
        jarum["detik"].keyframe_insert("rotation_euler", frame=f)
    for f in (f0, f1):
        d = (f - 1) / fps
        jarum["menit"].rotation_euler = (0, math.radians(6 * 33 + d * 0.1), 0)
        jarum["jam"].rotation_euler = (0, math.radians(30 * jam + d * 0.008), 0)
        jarum["menit"].keyframe_insert("rotation_euler", frame=f)
        jarum["jam"].keyframe_insert("rotation_euler", frame=f)
    for ob in jarum.values():
        _lurus(ob)


def _lurus(ob):
    from arga.gerak import _fcurves
    if ob.animation_data and ob.animation_data.action:
        for fc in _fcurves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


# ================================================================== HP
def hp(nama, kol, kol_tg, warna="#2b2f3a", lebar=0.075, tinggi=0.155, tebal=0.009, retak=False, sarung=None):
    """HP layar penuh. Muka layar menghadap -Y lokal, atas ke +Z lokal. Kembalikan (akar, layar).
    Layar adalah bidang terpisah; bahannya dipasang oleh layar.py (gambar per frame)."""
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    badan = M.polos(nama + "_badan_b", sarung or warna, 0.35, 0.4)
    B.kotak(nama + "_badan", (lebar, tebal, tinggi), (0, 0, 0), min(0.012, lebar * 0.15), bahan=badan, induk=akar, koleksi=kol)
    B.kotak(nama + "_kamera", (0.022, 0.004, 0.03), (lebar * 0.28, tebal / 2 + 0.001, tinggi * 0.36), 0.005,
            bahan=M.polos(nama + "_kamera_b", "#111318", 0.2, 0.6), induk=akar, koleksi=kol)
    for i, dz in enumerate((0.008, -0.006)):
        B.silinder(f"{nama}_lensa_{i}", 0.0045, 0.003, (lebar * 0.28, tebal / 2 + 0.003, tinggi * 0.36 + dz),
                   bahan=M.kaca(nama + "_lensa_b", "#202838", 0.05), induk=akar, koleksi=kol, seg=14).rotation_euler = (math.pi / 2, 0, 0)
    layar = B.bidang(nama + "_layar", lebar * 0.92, tinggi * 0.94, (0, -tebal / 2 - 0.0007, 0), (0, 0, 0),
                     M.cahaya(nama + "_layar_kosong", "#0b0d12", 0.2), akar, kol_tg)
    if retak:
        _retak(nama, akar, kol_tg, lebar * 0.92, tinggi * 0.94, tebal)
    return akar, layar


def _retak(nama, akar, kol_tg, lw, lh, tebal):
    """Garis retak putih tipis memancar dari sudut kiri atas layar (dari bentuk kotak tipis, bukan gambar)."""
    rnd = random.Random(7)
    pusat = Vector((-lw * 0.22, 0, lh * 0.28))
    retak_b = M.polos(nama + "_retak_b", "#f4f8ff", 0.2)
    retak_b.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = M.warna("#ffffff")
    retak_b.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        titik = pusat.copy()
        for j in range(3):
            pj = rnd.uniform(0.015, 0.04)
            arah = Vector((math.cos(a), 0, math.sin(a)))
            ujung = titik + arah * pj
            if abs(ujung.x) > lw / 2 or abs(ujung.z) > lh / 2:
                break
            ob = B.kotak(f"{nama}_retak_{i}_{j}", (pj, 0.0008, 0.0012), (titik + ujung) / 2 + Vector((0, -tebal / 2 - 0.0012, 0)), 0.0,
                         bahan=retak_b, induk=akar, koleksi=kol_tg)
            ob.rotation_euler = (0, -a, 0)
            titik = ujung
            a += rnd.uniform(-0.6, 0.6)
    for r in (0.006, 0.012):
        for k in range(10):
            a = k * 2 * math.pi / 10
            ob = B.kotak(f"{nama}_retak_lingkar_{r}_{k}", (r * 0.7, 0.0008, 0.001),
                         pusat + Vector((math.cos(a) * r, -tebal / 2 - 0.0012, math.sin(a) * r)), 0.0, bahan=retak_b, induk=akar, koleksi=kol_tg)
            ob.rotation_euler = (0, -(a + math.pi / 2), 0)


# ================================================================== dapur
def bohlam_gantung(nama, kol, kol_tg, lokasi, panjang_kabel=0.6, watt=85):
    x, y, z = lokasi
    B.silinder(nama + "_kabel", 0.004, panjang_kabel, (x, y, z + panjang_kabel / 2 + 0.06), bahan=M.polos(nama + "_kabel_b", "#202020", 0.5),
               koleksi=kol, seg=8)
    B.silinder(nama + "_fiting", 0.022, 0.05, (x, y, z + 0.05), bahan=M.polos(nama + "_fiting_b", "#e8e2d4", 0.4), koleksi=kol, seg=16)
    kap = M.polos(nama + "_kap_b", "#e9ede8", 0.35, 0.3)
    B.silinder(nama + "_kap", 0.16, 0.08, (x, y, z + 0.02), jari_atas=0.03, bahan=kap, koleksi=kol, seg=40, tutup=False)
    B.bola(nama + "_bola", 0.04, (x, y, z - 0.03), (1, 1, 1.25), M.cahaya(nama + "_bola_b", "#fff1cc", 18), None, kol_tg, seg=16)
    return R.lampu_titik(nama + "_cahaya", (x, y, z - 0.06), "#ffcf8a", watt=watt, jari=0.06, koleksi=kol_tg)


def panci(nama, kol, kol_tg, lokasi, jari=0.13):
    """Panci aluminium dengan sayur bening dan uap (bidang lembut yang naik pelan). Kembalikan (panci, daftar uap)."""
    x, y, z = lokasi
    al = M.polos(nama + "_b", "#c9ccd1", 0.3, 0.2)
    pc = B.silinder(nama, jari, 0.14, (x, y, z + 0.07), bahan=al, koleksi=kol, seg=40, tutup=False)
    B.silinder(nama + "_dasar", jari, 0.01, (x, y, z + 0.005), bahan=al, koleksi=kol, seg=40)
    B.silinder(nama + "_kuah", jari * 0.97, 0.01, (x, y, z + 0.11), bahan=M.polos(nama + "_kuah_b", "#d9a84a", 0.15, 0.3), koleksi=kol, seg=40)
    for s in (-1, 1):
        B.kotak(f"{nama}_pegangan_{s}", (0.06, 0.03, 0.02), (x + s * (jari + 0.025), y, z + 0.12), 0.008,
                bahan=M.polos(nama + "_pegangan_b", "#2a2420", 0.5), koleksi=kol)
    uap = []
    b = M.polos(nama + "_uap_b", "#ffffff", 0.9)
    p = b.node_tree.nodes["Principled BSDF"]
    p.inputs["Alpha"].default_value = 0.16
    for i in range(5):
        ob = B.bola(f"{nama}_uap_{i}", 0.05, (x, y, z + 0.2), (1, 1, 1.6), b, None, kol_tg, seg=12)
        ob.visible_shadow = False
        uap.append(ob)
    return pc, uap


def gerak_uap(uap, pusat, f0, f1, fps=30):
    x, y, z = pusat
    for i, ob in enumerate(uap):
        for f in range(f0, f1 + 1, 3):
            t = f / fps + i * 0.6
            u = (t * 0.35) % 1.0
            ob.location = (x + 0.04 * math.sin(t * 1.3 + i), y + 0.03 * math.cos(t + i), z + 0.18 + u * 0.4)
            s = 0.6 + u * 1.2
            ob.scale = (s, s, s * 1.5)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


def kompor(nama, kol, kol_tg, lokasi):
    x, y, z = lokasi
    B.kotak(nama, (0.62, 0.42, 0.1), (x, y, z + 0.05), 0.02, bahan=M.polos(nama + "_b", "#3a3d44", 0.35, 0.3), koleksi=kol)
    for i, dx in enumerate((-0.15, 0.15)):
        B.silinder(f"{nama}_tungku_{i}", 0.08, 0.02, (x + dx, y, z + 0.11), bahan=M.polos(nama + "_tungku_b", "#1d1e22", 0.4), koleksi=kol, seg=24)
        if i == 0:
            api = M.cahaya(nama + "_api", "#5aa0ff", 6)
            for k in range(10):
                a = k * 2 * math.pi / 10
                ob = B.bola(f"{nama}_api_{k}", 0.012, (x + dx + 0.06 * math.cos(a), y + 0.06 * math.sin(a), z + 0.13), (1, 1, 1.8), api, None, kol_tg, seg=8)
                ob.visible_shadow = False
    for i in range(2):
        B.silinder(f"{nama}_kenop_{i}", 0.02, 0.02, (x - 0.1 + i * 0.2, y - 0.215, z + 0.05), bahan=M.polos(nama + "_kenop_b", "#c8c8c8", 0.3),
                   koleksi=kol, seg=12).rotation_euler = (math.pi / 2, 0, 0)


def centong(nama, kol, kol_tg=None):
    """Centong kayu (sendok nasi), tegak ke +Z lokal, kepala di bawah. Kembalikan akar (pegangan di titik asal)."""
    akar = B.kosong(nama, (0, 0, 0), None, kol)
    kayu = M.polos(nama + "_b", "#c89a64", 0.6)
    B.kotak(nama + "_gagang", (0.022, 0.012, 0.2), (0, 0, 0.0), 0.006, bahan=kayu, induk=akar, koleksi=kol)
    B.bola(nama + "_kepala", 0.045, (0, 0, -0.12), (1, 0.25, 1.15), kayu, akar, kol, seg=20)
    return akar


def piring_kerupuk(nama, kol, lokasi, n=5):
    x, y, z = lokasi
    B.silinder(nama, 0.12, 0.015, (x, y, z + 0.008), jari_atas=0.13, bahan=M.polos(nama + "_b", "#f2f4f6", 0.25, 0.4), koleksi=kol, seg=36)
    krupuk = []
    rnd = random.Random(3)
    b = M.polos(nama + "_krupuk_b", "#f3dfa8", 0.8)
    for i in range(n):
        ob = kerupuk(f"{nama}_kerupuk_{i}", kol, (x + rnd.uniform(-0.04, 0.04), y + rnd.uniform(-0.04, 0.04), z + 0.03 + i * 0.012), b)
        ob.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6))
        krupuk.append(ob)
    return krupuk


def kerupuk(nama, kol, lokasi, bahan=None):
    b = bahan or M.polos(nama + "_b", "#f3dfa8", 0.8)
    ob = B.silinder(nama, 0.055, 0.008, lokasi, bahan=b, koleksi=kol, seg=18)
    rnd = random.Random(len(nama))
    for v in ob.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > 0.03:
            k = 1 + 0.12 * math.sin(math.atan2(v.co.y, v.co.x) * 7 + rnd.random())
            v.co.x *= k
            v.co.y *= k
        v.co.z += 0.004 * math.sin(v.co.x * 90) * math.cos(v.co.y * 70)
    return ob


def meja_dapur(nama, kol, tx, x0, x1, y0, y1, z):
    kayu = M.gambar(nama + "_kayu", tx["kayu_muda"], 0.55, ulang=(2, 1))
    B.kotak_uv(nama + "_atas", (x1 - x0, y1 - y0, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.025), kayu, None, kol, tumpul=0.01)
    kaki = M.polos(nama + "_kaki_b", "#8a5a36", 0.5)
    for x in (x0 + 0.06, x1 - 0.06):
        for y in (y0 + 0.06, y1 - 0.06):
            B.kotak(f"{nama}_kaki_{x:.2f}_{y:.2f}", (0.05, 0.05, z - 0.05), (x, y, (z - 0.05) / 2), 0.01, bahan=kaki, koleksi=kol)


def bangku_kayu(nama, kol, lokasi, tinggi, lebar=0.42):
    x, y = lokasi
    kayu = M.polos(nama + "_b", "#9b6a42", 0.55)
    B.kotak(nama + "_atas", (lebar, 0.34, 0.04), (x, y, tinggi - 0.02), 0.01, bahan=kayu, koleksi=kol)
    for dx in (-1, 1):
        for dy in (-1, 1):
            B.kotak(f"{nama}_kaki_{dx}_{dy}", (0.04, 0.04, tinggi - 0.04), (x + dx * (lebar / 2 - 0.04), y + dy * 0.13, (tinggi - 0.04) / 2), 0.008,
                    bahan=kayu, koleksi=kol)


# ================================================================== sekolah
def kipas_plafon(nama, kol, lokasi):
    """Kipas angin plafon tiga baling. Kembalikan poros yang diputar."""
    x, y, z = lokasi
    putih = M.polos(nama + "_b", "#ece8e0", 0.4, 0.2)
    B.silinder(nama + "_batang", 0.012, 0.3, (x, y, z - 0.15), bahan=putih, koleksi=kol, seg=10)
    poros = B.kosong(nama + "_poros", (x, y, z - 0.32), None, kol)
    B.silinder(nama + "_motor", 0.08, 0.08, (0, 0, 0), bahan=putih, induk=poros, koleksi=kol, seg=24)
    for i in range(3):
        a = i * 2 * math.pi / 3
        ob = B.kotak(f"{nama}_baling_{i}", (0.5, 0.11, 0.012), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0), 0.01, bahan=putih, induk=poros, koleksi=kol)
        ob.rotation_euler = (math.radians(8), 0, a)
    return poros


def putar_kipas(poros, f0, f1, fps=30, kecepatan=1.6):
    for f in (f0, f1):
        poros.rotation_euler = (0, 0, (f / fps) * kecepatan * 2 * math.pi)
        poros.keyframe_insert("rotation_euler", frame=f)
    _lurus(poros)


def kentongan(nama, kol, lokasi):
    x, y, z = lokasi
    kayu = M.polos(nama + "_b", "#8b5a2f", 0.6)
    B.silinder(nama, 0.06, 0.42, (x, y, z), bahan=kayu, koleksi=kol, seg=20)
    B.kotak(nama + "_celah", (0.02, 0.122, 0.26), (x, y, z), 0.004, bahan=M.polos(nama + "_celah_b", "#2a1a10", 0.7), koleksi=kol)
    B.silinder(nama + "_tali", 0.005, 0.14, (x, y, z + 0.28), bahan=M.polos(nama + "_tali_b", "#d9c8a0", 0.8), koleksi=kol, seg=6)


def tas_sekolah(nama, kol, lokasi, warna="#2c5aa0", putar=0.0):
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    b = M.polos(nama + "_b", warna, 0.7)
    B.kotak(nama + "_badan", (0.3, 0.14, 0.38), (0, 0, 0.19), 0.06, bahan=b, induk=akar, koleksi=kol)
    B.kotak(nama + "_saku", (0.22, 0.06, 0.16), (0, -0.08, 0.12), 0.04, bahan=b, induk=akar, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"{nama}_tali_{s}", (0.04, 0.02, 0.3), (s * 0.08, 0.08, 0.2), 0.01, bahan=M.polos(nama + "_tali_b", "#1d2a40", 0.7),
                induk=akar, koleksi=kol)
    return akar


# ================================================================== kampung
def rumah_kampung(nama, kol, kol_tg, lokasi, lebar=2.4, tinggi=2.4, warna="#d9c9a8", atap="#9a3f2e", putar=0.0, n_jendela=2):
    """Rumah kecil kampung: dinding, atap pelana genteng, pintu, jendela yang menyala (bahan diatur kuatnya per frame).
    Kembalikan daftar node Emission jendela."""
    x, y, z = lokasi
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, math.radians(putar))
    B.kotak(nama + "_dinding", (lebar, 2.0, tinggi), (0, 0, tinggi / 2), 0.02, bahan=M.polos(nama + "_dinding_b", warna, 0.9), induk=akar, koleksi=kol)
    gb = M.polos(nama + "_atap_b", atap, 0.7)
    for s in (-1, 1):
        ob = B.kotak(f"{nama}_atap_{s}", (lebar + 0.3, 1.25, 0.06), (0, s * 0.5, tinggi + 0.38), 0.01, bahan=gb, induk=akar, koleksi=kol)
        ob.rotation_euler = (math.radians(-s * 35), 0, 0)
    B.kotak(nama + "_pintu", (0.5, 0.02, 1.0), (-lebar * 0.25, -1.005, 0.5), 0.01, bahan=M.polos(nama + "_pintu_b", "#6a4428", 0.6), induk=akar, koleksi=kol)
    jendela = []
    for i in range(n_jendela):
        m = M.cahaya(f"{nama}_jendela_{i}_b", "#ffc46a", 0.0)
        em = [n for n in m.node_tree.nodes if n.type == "EMISSION"][0]
        B.bidang(f"{nama}_jendela_{i}", 0.42, 0.42, (lebar * (0.05 + 0.3 * i), -1.012, 1.15), (0, 0, 0), m, akar, kol_tg)
        jendela.append(em)
    return jendela
