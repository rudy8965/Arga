"""Benda buatan baru untuk 'Surat di Saku Seragam': seragam terlipat dan terbentang (lama, baru, robek),
surat terlipat dan terbuka, sikat gigi, kantong belanja dengan tomat, tetes keringat dan rona pipi."""
import math
import bpy
from mathutils import Vector

from arga import bentuk as B
from arga import bahan as M


def _r(d):
    return math.radians(d)


def seragam_lipat(nama, kol, kol_tg, tx_kain, tx_bordir, lokasi=(0, 0, 0), putar_z=0.0):
    """Seragam putih terlipat rapi dengan lambang sekolah di atasnya. Titik asal di tengah bawah."""
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = (0, 0, putar_z)
    kain = M.gambar(f"{nama}_kain", tx_kain, kasar=0.85)
    B.kotak_uv(f"{nama}_lipatan", (0.34, 0.28, 0.07), (0, 0, 0.035), kain, akar, kol, tumpul=0.015)
    B.kotak(f"{nama}_kerah", (0.2, 0.06, 0.02), (0, 0.11, 0.075), 0.008, bahan=kain, induk=akar, koleksi=kol)
    B.bidang(f"{nama}_bordir", 0.08, 0.08, (0.08, -0.02, 0.0712), (_r(-90), 0, 0),
             M.gambar(f"{nama}_bordir_b", tx_bordir, kasar=0.7, alpha=True), akar, kol_tg)
    return akar


def seragam_bentang(nama, kol, kol_tg, tx_kain, tx_bordir, tx_kancing, lokasi=(0, 0, 0)):
    """Kemeja seragam putih terbentang, menghadap -Y, titik asal di bahu tengah (tempat dipegang).
    Saku dada di kiri pemakai (kanan layar saat menghadap kamera), lambang sekolah di atas saku."""
    akar = B.kosong(nama, lokasi, None, kol)
    kain = M.gambar(f"{nama}_kain", tx_kain, kasar=0.85)
    B.kotak_uv(f"{nama}_badan", (0.44, 0.035, 0.52), (0, 0, -0.27), kain, akar, kol, tumpul=0.02)
    for s in (-1, 1):
        lg = B.kotak_uv(f"{nama}_lengan_{s}", (0.2, 0.032, 0.14), (s * 0.27, 0, -0.08), kain, akar, kol, tumpul=0.02)
        lg.rotation_euler = (0, _r(s * 35), 0)
    B.kotak(f"{nama}_kerah", (0.2, 0.05, 0.04), (0, -0.005, 0.0), 0.01, bahan=kain, induk=akar, koleksi=kol)
    for i in range(4):
        B.bidang(f"{nama}_kancing_{i}", 0.022, 0.022, (0, -0.019, -0.08 - i * 0.11), (0, 0, 0),
                 M.gambar(f"{nama}_kancing_b", tx_kancing, alpha=True), akar, kol_tg)
    B.kotak(f"{nama}_saku", (0.11, 0.01, 0.12), (0.12, -0.021, -0.2), 0.004, bahan=kain, induk=akar, koleksi=kol)
    B.kotak(f"{nama}_saku_tutup", (0.115, 0.012, 0.012), (0.12, -0.026, -0.142), 0.003,
            bahan=M.polos(f"{nama}_jahitan", "#d8d8d0", 0.8), induk=akar, koleksi=kol)
    B.bidang(f"{nama}_bordir", 0.085, 0.085, (0.12, -0.0195, -0.085), (0, 0, 0),
             M.gambar(f"{nama}_bordir_b", tx_bordir, kasar=0.7, alpha=True), akar, kol_tg)
    return akar


def surat_lipat(nama, kol, tx_belakang, lokasi=(0, 0, 0)):
    """Kertas kecil terlipat empat (setinggi saku), kuning tua."""
    akar = B.kosong(nama, lokasi, None, kol)
    b = M.gambar(f"{nama}_b", tx_belakang, kasar=0.85)
    B.kotak_uv(f"{nama}_kertas", (0.075, 0.006, 0.1), (0, 0, 0), b, akar, kol, tumpul=0.002)
    return akar


def surat_buka(nama, kol, tx_surat, tx_belakang, lokasi=(0, 0, 0), lebar=0.21, tinggi=0.28):
    """Surat terbuka menghadap -Y. Titik asal di tengah bawah (tempat dipegang)."""
    akar = B.kosong(nama, lokasi, None, kol)
    depan = M.gambar(f"{nama}_depan", tx_surat, kasar=0.85)
    blk = M.gambar(f"{nama}_blk", tx_belakang, kasar=0.85)
    B.bidang(f"{nama}_depan", lebar, tinggi, (0, -0.002, tinggi / 2), (0, 0, 0), depan, akar, kol)
    B.bidang(f"{nama}_belakang", lebar, tinggi, (0, 0.002, tinggi / 2), (0, 0, _r(180)), blk, akar, kol)
    return akar


def sikat_gigi(nama, kol, kol_tg, lokasi=(0, 0, 0)):
    """Sikat gigi biru dengan busa putih di ujung. Titik asal di gagang (tempat dipegang); kepala sikat ke +Z."""
    akar = B.kosong(nama, lokasi, None, kol)
    B.kotak(f"{nama}_gagang", (0.02, 0.012, 0.17), (0, 0, 0.06), 0.005, bahan=M.polos(f"{nama}_b", "#3aa0e8", 0.3, kilap=0.4), induk=akar, koleksi=kol)
    B.kotak(f"{nama}_bulu", (0.02, 0.02, 0.035), (0, -0.012, 0.13), 0.004, bahan=M.polos(f"{nama}_bulu_b", "#f4f4f4", 0.7), induk=akar, koleksi=kol)
    for i in range(4):
        B.bola(f"{nama}_busa_{i}", 0.014, (0.01 * (i % 2) - 0.005, -0.024, 0.115 + 0.012 * i), (1, 1, 1), M.polos(f"{nama}_busa_b", "#ffffff", 0.4), akar, kol_tg)
    return akar


def tomat(nama, kol, lokasi=(0, 0, 0), jari=0.045):
    akar = B.kosong(nama, lokasi, None, kol)
    B.bola(f"{nama}_buah", jari, (0, 0, 0), (1, 1, 0.88), M.polos(f"{nama}_b", "#e0352a", 0.3, kilap=0.5), akar, kol)
    for i in range(5):
        a = i * 2 * math.pi / 5
        d = B.kotak(f"{nama}_daun_{i}", (0.008, 0.026, 0.004), (0.012 * math.cos(a), 0.012 * math.sin(a), jari * 0.86), 0.002,
                    bahan=M.polos(f"{nama}_daun_b", "#3a8a3a", 0.6), induk=akar, koleksi=kol)
        d.rotation_euler = (0, 0, a + math.pi / 2)
    return akar


def kantong_belanja(nama, kol, lokasi=(0, 0, 0)):
    """Kantong plastik merah putih berisi sayur. Titik asal di pegangan atas."""
    akar = B.kosong(nama, lokasi, None, kol)
    plastik = M.polos(f"{nama}_plastik", "#f2f2ee", 0.35, kilap=0.3)
    merah = M.polos(f"{nama}_garis", "#d83a3a", 0.35)
    B.kotak(f"{nama}_badan", (0.3, 0.2, 0.3), (0, 0, -0.27), 0.07, bahan=plastik, induk=akar, koleksi=kol, lancip=0.85)
    B.kotak(f"{nama}_garis", (0.305, 0.205, 0.04), (0, 0, -0.2), 0.02, bahan=merah, induk=akar, koleksi=kol)
    for s in (-1, 1):
        p = B.kotak(f"{nama}_pegangan_{s}", (0.03, 0.02, 0.14), (s * 0.06, 0, -0.06), 0.01, bahan=plastik, induk=akar, koleksi=kol)
        p.rotation_euler = (0, _r(-s * 25), 0)
    # sayur menyembul
    B.silinder(f"{nama}_daun_bawang", 0.012, 0.22, (0.07, 0.02, -0.05), bahan=M.polos(f"{nama}_bawang_b", "#4aa84a", 0.6), induk=akar, koleksi=kol)
    B.bola(f"{nama}_tomat_atas", 0.045, (-0.06, 0.0, -0.13), (1, 1, 0.88), M.polos(f"{nama}_tomat_b", "#e0352a", 0.3, kilap=0.5), akar, kol)
    return akar


def tetes_keringat(nama, kol_tg, induk, lokasi):
    ob = B.bola(nama, 0.03, lokasi, (0.75, 0.5, 1.25), M.polos(f"{nama}_b", "#8fd3ff", 0.1, kilap=0.8), induk, kol_tg)
    ob.visible_shadow = False
    return ob


def rona_pipi(t, kol_tg, dy=0.012):
    """Dua rona merah muda di pipi tokoh (anak kepala). Skala dianimasikan dari 0 supaya pipi memerah pelan."""
    kw, kd, kh = t.ukuran_kepala
    hasil = []
    bahan = M.cahaya(f"{t.nama}_rona_b", "#ff7a8a", 0.9)
    for s in (-1, 1):
        ob = B.bola(f"{t.nama}_rona_{s}", 0.055, (s * kw * 0.3, -kd / 2 - dy, kh * 0.36), (1.3, 0.12, 0.7), bahan, t.kepala, kol_tg)
        ob.visible_shadow = False
        hasil.append(ob)
    return hasil


def sembunyi(ob, f, sembunyi_=True):
    """Kunci terlihat/tidak terlihat pada frame f (anak-anaknya ikut)."""
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = sembunyi_
        o.keyframe_insert("hide_render", frame=f)
        o.hide_viewport = sembunyi_
        o.keyframe_insert("hide_viewport", frame=f)


def tampil_antara(ob, f0, f1):
    """Benda hanya terlihat dari frame f0 sampai f1."""
    sembunyi(ob, 1, True)
    if f0 > 1:
        sembunyi(ob, f0, False)
    else:
        sembunyi(ob, 1, False)
    sembunyi(ob, f1 + 1, True)
