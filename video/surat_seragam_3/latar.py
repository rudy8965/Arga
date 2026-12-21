"""Latar baru "Surat di Saku Seragam" bagian 3. Semua dibangun di file ini, tidak ada yang diambil dari video lain.

ruang_makan   pagi: meja kayu bertaplak kotak hijau, kursi plastik warna-warni, lampu gantung rotan menyala,
              jam dinding, lemari piring kaca, jendela bertirai tipis, lantai keramik krem.
halaman_1998  sore (kilas balik, nanti diwarnai sepia): pohon jambu, bangku semen melingkar, pagar dan gerbang
              sekolah lama, gedung sekolah, matahari sore rendah yang terlihat.
montase       tiga tempat kecil berdampingan: gerbang sekolah, warung, halte; matahari sore di belakang.
kantin        kampus sekitar 2003: meja panjang dan bangku, dinding keramik, lampu neon menyala, kipas angin dinding,
              papan pengumuman.
kelas         ruang kelas pagi: papan tulis hijau, meja guru, lampu neon, jendela.
ruang_guru    pagi: deretan meja guru, lemari arsip, papan jadwal, kalender, lampu neon, jendela ke halaman.
halaman_kini  sore: pohon jambu yang sama, lebih besar dan tua, bangku semen dicat, gerbang sekolah baru,
              matahari sore rendah yang terlihat.
"""
import math
import random

import bpy
from PIL import Image, ImageDraw, ImageFont

from arga import bahan as M, bentuk as B, render as R
from . import benda

RAD = math.radians


def _tekstur(folder, nama, buat, ukuran=512):
    im = Image.new("RGB", (ukuran, ukuran))
    buat(im, ImageDraw.Draw(im), ukuran)
    p = folder / f"{nama}.png"
    im.save(p)
    return p


def _ubin(folder, nama, a, b, garis, n=4):
    def buat(im, d, S):
        d.rectangle((0, 0, S, S), fill=a)
        s = S // n
        r = random.Random(len(nama))
        for i in range(n):
            for j in range(n):
                c = tuple(max(0, min(255, v + r.randint(-6, 6))) for v in (a if (i + j) % 2 else b))
                d.rectangle((i * s, j * s, (i + 1) * s, (j + 1) * s), fill=c)
        for i in range(n + 1):
            d.line((i * s, 0, i * s, S), fill=garis, width=3)
            d.line((0, i * s, S, i * s), fill=garis, width=3)
    return _tekstur(folder, nama, buat)


def ayun(ob, f0, f1, sumbu=(0.02, 0.02, 0.0), tempo=0.35, fase=0.0, fps=30, langkah=3, lokasi=False):
    """Goyang pelan berulang (daun, tirai) dengan angin santai."""
    r0 = tuple(ob.location if lokasi else ob.rotation_euler)
    for f in range(f0, f1 + 1, langkah):
        d = f / fps
        v = [r0[i] + sumbu[i] * math.sin(2 * math.pi * tempo * d * (1 + 0.27 * i) + fase + i) for i in range(3)]
        if lokasi:
            ob.location = v
            ob.keyframe_insert("location", frame=f)
        else:
            ob.rotation_euler = v
            ob.keyframe_insert("rotation_euler", frame=f)


# ================================================================== ruang makan
MEJA_Z = 0.74
MEJA_X = 1.2        # setengah panjang
MEJA_Y = 0.6        # setengah lebar
KURSI_Z = 0.36
DUDUK = {"abah": (-1.55, 0.0, 90.0), "bunda": (-0.62, 0.76, 0.0), "nayla": (0.62, 0.76, 0.0), "arga": (1.55, 0.0, -90.0)}
TELUR = (-1.25, -0.85)
LAMPU_ROTAN = (0.0, 0.0, 1.95)


def ruang_makan(folder, kol, kol_tg, f0, f1):
    L = {}
    lantai = M.gambar("rm_lantai", _ubin(folder, "rm_ubin", (236, 222, 196), (228, 210, 182), (206, 190, 164), 4), kasar=0.35,
                      ulang=(6, 6))
    B.lantai("rm_lantai", 9, 8, (0, 0.5, 0), ulang=(1, 1), bahan=lantai, koleksi=kol)
    dinding = M.polos("rm_dinding", "#f3e3c8", kasar=0.9)
    lis = M.polos("rm_lis", "#c98d5a", kasar=0.6)
    B.kotak("rm_dinding_bel", (9, 0.1, 3.2), (0, 2.1, 1.6), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("rm_dinding_kiri", (0.1, 8, 3.2), (-3.0, 0.5, 1.6), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("rm_dinding_kanan", (0.1, 8, 3.2), (3.0, 0.5, 1.6), 0.0, bahan=dinding, koleksi=kol)
    for nama, uk, lok in (("rm_plint_bel", (9, 0.04, 0.12), (0, 2.04, 0.06)), ("rm_plint_kiri", (0.04, 8, 0.12), (-2.94, 0.5, 0.06)),
                          ("rm_plint_kanan", (0.04, 8, 0.12), (2.94, 0.5, 0.06))):
        B.kotak(nama, uk, lok, 0.005, bahan=lis, koleksi=kol)
    B.kotak("rm_langit2", (9, 8, 0.1), (0, 0.5, 3.2), 0.0, bahan=M.polos("rm_plafon", "#fbf4e8", 0.9), koleksi=kol)
    # jendela di dinding kanan dengan tirai tipis yang bergerak pelan
    langit = M.cahaya("rm_langit_pagi", "#fff0d2", kuat=3.0)
    B.bidang("rm_kaca", 1.2, 1.2, (2.94, 0.6, 1.55), (0, 0, RAD(-90)), langit, None, kol_tg)
    kusen = M.polos("rm_kusen", "#fff7ec", 0.5)
    for dy in (-0.62, 0.62):
        B.kotak(f"rm_kusen_v{dy}", (0.08, 0.07, 1.3), (2.92, 0.6 + dy, 1.55), 0.01, bahan=kusen, koleksi=kol)
    for dz in (-0.63, 0.63):
        B.kotak(f"rm_kusen_h{dz}", (0.08, 1.3, 0.07), (2.92, 0.6, 1.55 + dz), 0.01, bahan=kusen, koleksi=kol)
    B.kotak("rm_kusen_tengah", (0.06, 0.05, 1.2), (2.92, 0.6, 1.55), 0.01, bahan=kusen, koleksi=kol)
    tirai_m = M.polos("rm_tirai", "#fbeccf", kasar=0.9)
    L["tirai"] = []
    for i, dy in enumerate((-0.5, -0.25, 0.25, 0.5)):
        eng = B.kosong(f"rm_tirai_eng_{i}", (2.86, 0.6 + dy, 2.25), None, kol)
        B.kotak(f"rm_tirai_{i}", (0.03, 0.22, 1.42), (0, 0, -0.71), 0.02, bahan=tirai_m, induk=eng, koleksi=kol)
        L["tirai"].append(eng)
        ayun(eng, f0, f1, (0.0, 0.0, 0.0), 0.25, i)
        ayun(eng, f0, f1, (0.05, 0.0, 0.0), 0.22, i * 1.3)
    B.silinder("rm_batang_tirai", 0.015, 1.6, (2.86, 0.6, 2.27), bahan=lis, koleksi=kol).rotation_euler = (RAD(90), 0, 0)
    # jam dinding bulat di dinding belakang, jarum detik berjalan
    jx, jz = 1.2, 2.25
    B.silinder("rm_jam", 0.2, 0.05, (jx, 2.03, jz), bahan=M.polos("rm_jam_bingkai", "#2f6b5c", 0.4, kilap=0.3), koleksi=kol,
               tumpul=0.01).rotation_euler = (RAD(90), 0, 0)
    B.silinder("rm_jam_muka", 0.18, 0.01, (jx, 2.0, jz), bahan=M.polos("rm_jam_muka_m", "#fdfaf2", 0.4), koleksi=kol
               ).rotation_euler = (RAD(90), 0, 0)
    hitam = M.polos("rm_jarum", "#221a16", 0.5)
    for i in range(12):
        a = i * math.pi / 6
        B.kotak(f"rm_jam_angka_{i}", (0.012, 0.005, 0.03), (jx + math.sin(a) * 0.15, 1.993, jz + math.cos(a) * 0.15), 0.0,
                bahan=hitam, koleksi=kol).rotation_euler = (0, -a, 0)
    for nama, pj, rot in (("rm_jarum_jam", 0.09, 40), ("rm_jarum_menit", 0.14, 200)):
        eng = B.kosong(f"{nama}_eng", (jx, 1.99, jz), None, kol)
        B.kotak(nama, (0.014, 0.006, pj), (0, 0, pj / 2), 0.0, bahan=hitam, induk=eng, koleksi=kol)
        eng.rotation_euler = (0, RAD(rot), 0)
    eng = B.kosong("rm_jarum_detik_eng", (jx, 1.986, jz), None, kol)
    B.kotak("rm_jarum_detik", (0.006, 0.004, 0.16), (0, 0, 0.07), 0.0, bahan=M.polos("rm_detik", "#d23b2f", 0.5), induk=eng,
            koleksi=kol)
    for f in range(f0, f1 + 1):
        detik = math.floor((f - 1) / 30)
        eng.rotation_euler = (0, RAD(6 * detik + 30), 0)
        if f == f0 or (f - 1) % 30 in (0, 29):
            eng.keyframe_insert("rotation_euler", frame=f)
    L["jarum_detik"] = eng
    # lemari piring kaca di kiri belakang
    kayu = M.polos("rm_lemari_kayu", "#9c6238", 0.5, kilap=0.2)
    lx = -2.1
    B.kotak("rm_lemari", (1.2, 0.45, 1.9), (lx, 1.8, 0.95), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("rm_lemari_kaca", (1.05, 0.02, 1.0), (lx, 1.565, 1.35), 0.0, bahan=M.kaca("rm_kaca_lemari", "#eaf3f2", 0.08), koleksi=kol)
    warna_piring = ["#f6f2e8", "#9ed3d0", "#f3c26b", "#e88a7a"]
    for i in range(8):
        B.silinder(f"rm_piring_{i}", 0.1, 0.015, (lx - 0.4 + (i % 4) * 0.27, 1.7, 1.05 + (i // 4) * 0.45),
                   bahan=M.polos(f"rm_piring_{i}_m", warna_piring[i % 4], 0.3, kilap=0.3), koleksi=kol
                   ).rotation_euler = (RAD(80), 0, 0)
    # pigura dan tanaman
    B.kotak("rm_pigura", (0.6, 0.03, 0.45), (-0.4, 2.03, 2.1), 0.01, bahan=M.polos("rm_pigura_k", "#7c4f30", 0.5), koleksi=kol)
    B.kotak("rm_pigura_isi", (0.52, 0.02, 0.37), (-0.4, 2.015, 2.1), 0.0, bahan=M.polos("rm_pigura_g", "#b9d6a8", 0.8), koleksi=kol)
    pot = M.polos("rm_pot", "#cf7448", 0.7)
    B.silinder("rm_pot", 0.17, 0.3, (2.5, 1.7, 0.15), jari_atas=0.21, bahan=pot, koleksi=kol, tumpul=0.02)
    daun = M.polos("rm_daun", "#55a05a", 0.6)
    L["daun"] = []
    for i in range(7):
        a = i * 2 * math.pi / 7
        ob = B.bola(f"rm_daun_{i}", 0.16, (2.5 + math.cos(a) * 0.12, 1.7 + math.sin(a) * 0.12, 0.58 + (i % 3) * 0.12),
                    (0.6, 0.35, 1.3), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.5, -math.cos(a) * 0.5, a)
        ayun(ob, f0, f1, (0.025, 0.02, 0.0), 0.3, i)
    # meja makan, taplak kotak-kotak hijau
    kayu_meja = M.polos("rm_meja", "#b5773f", 0.45, kilap=0.2)
    B.kotak("rm_meja_atas", (MEJA_X * 2, MEJA_Y * 2, 0.06), (0, 0, MEJA_Z - 0.03), 0.02, bahan=kayu_meja, koleksi=kol)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.kotak(f"rm_meja_kaki_{sx}{sy}", (0.07, 0.07, MEJA_Z - 0.06), (sx * (MEJA_X - 0.1), sy * (MEJA_Y - 0.08), (MEJA_Z - 0.06) / 2),
                    0.015, bahan=kayu_meja, koleksi=kol)
    tap = M.gambar("rm_taplak", benda.tekstur_kotak(folder, "taplak_hijau", (246, 244, 236), (126, 186, 140), 10), kasar=0.85)
    ob = B.kotak_uv("rm_taplak", (MEJA_X * 1.8, MEJA_Y * 1.7, 0.006), (0, 0, MEJA_Z + 0.003), tap, None, kol)
    benda._uv_atas(ob)
    # kursi plastik warna-warni
    warna_kursi = {"abah": "#3d8bd0", "bunda": "#e0574f", "nayla": "#f1b62e", "arga": "#4fb37a"}
    for n, (x, y, rz) in DUDUK.items():
        m = M.polos(f"rm_kursi_{n}", warna_kursi[n], 0.35, kilap=0.3)
        akar = B.kosong(f"rm_kursi_{n}", (x, y, 0), None, kol)
        akar.rotation_euler = (0, 0, RAD(rz))
        B.kotak(f"rm_kursi_{n}_dudukan", (0.46, 0.44, 0.05), (0, 0.04, KURSI_Z - 0.025), 0.02, bahan=m, induk=akar, koleksi=kol)
        B.kotak(f"rm_kursi_{n}_sandaran", (0.44, 0.05, 0.5), (0, 0.25, KURSI_Z + 0.25), 0.02, bahan=m, induk=akar, koleksi=kol)
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.kotak(f"rm_kursi_{n}_kaki_{sx}{sy}", (0.04, 0.04, KURSI_Z), (sx * 0.19, 0.04 + sy * 0.18, KURSI_Z / 2), 0.01,
                        bahan=m, induk=akar, koleksi=kol)
    # benda di meja
    L["toples"] = benda.toples_kerupuk("rm_toples", (0.15, 0.2, MEJA_Z), kol, kol_tg)
    L["gelas"] = [benda.gelas_teh(f"rm_gelas_{n}", (x * 0.75, y * 0.62 - 0.05, MEJA_Z), kol, kol_tg)
                  for n, (x, y, _) in DUDUK.items()]
    L["seragam"] = benda.seragam_terlipat("rm_seragam", (0.6, -0.2, MEJA_Z + 0.03), kol, putar=RAD(-12))
    # lampu gantung rotan menyala di atas meja (sumber cahaya yang terlihat)
    rotan = M.polos("rm_rotan", "#c99a5b", kasar=0.8)
    lx, ly, lz = LAMPU_ROTAN
    B.silinder("rm_tali_lampu", 0.006, 1.2, (lx, ly, lz + 0.8), bahan=M.polos("rm_tali", "#3a2a20"), koleksi=kol)
    for i in range(10):
        a = i * math.pi / 10
        ob = B.silinder(f"rm_rotan_{i}", 0.27, 0.012, (lx, ly, lz), bahan=rotan, koleksi=kol, tutup=False, seg=40)
        ob.rotation_euler = (RAD(90), 0, a)
        ob.scale = (1, 1, 1)
    B.silinder("rm_rotan_cincin", 0.2, 0.03, (lx, ly, lz - 0.16), bahan=rotan, koleksi=kol, tutup=False)
    B.bola("rm_bohlam", 0.07, (lx, ly, lz - 0.02), (1, 1, 1.15), M.cahaya("rm_bohlam_nyala", "#fff0cf", 16), None, kol_tg)
    L["lampu"] = R.lampu_titik("rm_lampu_rotan", (lx, ly, lz - 0.05), "#ffd29a", watt=90, jari=0.1, koleksi=kol_tg)
    # lantai: telur pecah, tomat, kantong belanja di dekat kursi Abah
    L["telur"] = benda.telur_pecah("rm_telur", (TELUR[0], TELUR[1], 0.0), kol, kol_tg)
    L["tomat"] = [benda.tomat(f"rm_tomat_{i}", (x, y, 0.05), kol) for i, (x, y) in
                  enumerate(((-0.95, -1.0), (-1.6, -1.15), (-0.7, -0.72)))]
    L["kantong"] = benda.kantong_belanja("rm_kantong", (-1.75, -0.62, 0.12), kol, putar=RAD(70))
    L["kantong"].rotation_euler = (RAD(80), 0, RAD(70))
    return L


# ================================================================== pohon jambu
def pohon_jambu(nama, pusat, kol, kol_tg, f0, f1, besar=1.0, tua=False, bangku="#cfc8bb", buah=True):
    x, y = pusat
    L = {"daun": []}
    kulit = M.polos(f"{nama}_kulit", "#7b5a40" if not tua else "#6a4c36", kasar=0.85)
    t = 2.0 * besar
    B.silinder(f"{nama}_batang", 0.22 * besar, t, (x, y, t / 2), jari_atas=0.16 * besar, bahan=kulit, koleksi=kol, tumpul=0.03)
    r = random.Random(7 if not tua else 11)
    for i in range(4 if not tua else 6):
        a = i * 2 * math.pi / (4 if not tua else 6) + 0.3
        ob = B.silinder(f"{nama}_dahan_{i}", 0.08 * besar, 1.0 * besar, (x + math.cos(a) * 0.35 * besar, y + math.sin(a) * 0.35 * besar,
                        t * 0.82), jari_atas=0.04, bahan=kulit, koleksi=kol)
        ob.rotation_euler = (math.sin(a) * -0.9, math.cos(a) * 0.9, 0)
    warna = ["#3f8f46", "#4fa152", "#5aae58", "#357d3c"]
    for i in range(26 if not tua else 34):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(0.0, 1.25) * besar
        ob = B.bola(f"{nama}_rimbun_{i}", r.uniform(0.38, 0.6) * besar,
                    (x + math.cos(a) * d, y + math.sin(a) * d, t + r.uniform(0.2, 1.1) * besar),
                    (1.0, 1.0, 0.8), M.polos(f"{nama}_daun_{i % 4}", warna[i % 4], 0.7), None, kol, seg=20)
        ayun(ob, f0, f1, (0.02, 0.02, 0.015), 0.28, i * 0.7, langkah=4)
        L["daun"].append(ob)
    if buah:
        for i in range(14):
            a = r.uniform(0, 2 * math.pi)
            d = r.uniform(0.5, 1.2) * besar
            benda.jambu_air(f"{nama}_buah_{i}", (x + math.cos(a) * d, y + math.sin(a) * d, t + r.uniform(-0.05, 0.25) * besar), kol)
    # bangku semen melingkar
    sem = M.polos(f"{nama}_bangku", bangku, kasar=0.8)
    B.silinder(f"{nama}_bangku_dudukan", 0.75 * besar, 0.08, (x, y, 0.42), bahan=sem, koleksi=kol, tumpul=0.02)
    B.silinder(f"{nama}_bangku_kaki", 0.62 * besar, 0.38, (x, y, 0.19), bahan=sem, koleksi=kol)
    return L


def _matahari(nama, lokasi, kol_tg, kuat=6.0, jari=0.55, warna="#ffd08a"):
    B.bola(nama, jari, lokasi, (1, 1, 1), M.cahaya(f"{nama}_m", warna, kuat), None, kol_tg, seg=32)
    hal = B.bola(f"{nama}_halo", jari * 1.9, lokasi, (1, 1, 1), M.cahaya(f"{nama}_halo_m", "#ffb867", 0.6), None, kol_tg, seg=24)
    hal.visible_shadow = False


def _cahaya_sore(sc, arah=(RAD(80), 0, RAD(160)), kuat=3.2, warna="#ffcf96"):
    d = bpy.data.lights.new("matahari_sore", "SUN")
    d.energy = kuat
    d.color = M.warna(warna)[:3]
    d.angle = RAD(3)
    ob = bpy.data.objects.new("matahari_sore", d)
    sc.collection.objects.link(ob)
    ob.rotation_euler = arah
    return ob


def _gedung_sekolah(nama, x0, y0, lebar, kol, cat="#e9dfc7", atap="#a8452f", tinggi=2.8, jendela=7):
    dinding = M.polos(f"{nama}_dinding", cat, 0.85)
    B.kotak(f"{nama}_badan", (lebar, 0.4, tinggi), (x0, y0, tinggi / 2), 0.02, bahan=dinding, koleksi=kol)
    atap_m = M.polos(f"{nama}_atap", atap, 0.7)
    ob = B.kotak(f"{nama}_atap", (lebar + 0.4, 1.3, 0.12), (x0, y0 - 0.25, tinggi + 0.25), 0.02, bahan=atap_m, koleksi=kol)
    ob.rotation_euler = (RAD(-18), 0, 0)
    kaca = M.polos(f"{nama}_jendela", "#5d7f8f", 0.3, kilap=0.4)
    kusen = M.polos(f"{nama}_kusen", "#f6f1e4", 0.6)
    for i in range(jendela):
        x = x0 - lebar / 2 + (i + 0.5) * lebar / jendela
        B.kotak(f"{nama}_jendela_{i}", (lebar / jendela * 0.55, 0.03, 0.9), (x, y0 - 0.21, 1.6), 0.01, bahan=kaca, koleksi=kol)
        B.kotak(f"{nama}_kusen_{i}", (lebar / jendela * 0.6, 0.02, 0.98), (x, y0 - 0.2, 1.6), 0.01, bahan=kusen, koleksi=kol)
    B.kotak(f"{nama}_lis", (lebar, 0.45, 0.2), (x0, y0 - 0.02, 0.1), 0.01, bahan=M.polos(f"{nama}_lis_m", "#8b6a52", 0.7), koleksi=kol)


def _pagar(nama, x0, x1, y, kol, warna="#3d5a4a", tinggi=1.05):
    m = M.polos(f"{nama}_besi", warna, 0.5, kilap=0.2)
    n = int((x1 - x0) / 0.14)
    for i in range(n + 1):
        B.kotak(f"{nama}_jeruji_{i}", (0.025, 0.025, tinggi), (x0 + i * 0.14, y, tinggi / 2 + 0.3), 0.004, bahan=m, koleksi=kol)
    for z in (0.42, 0.3 + tinggi - 0.05):
        B.kotak(f"{nama}_palang_{z}", (x1 - x0, 0.04, 0.05), ((x0 + x1) / 2, y, z), 0.005, bahan=m, koleksi=kol)
    B.kotak(f"{nama}_tembok", (x1 - x0 + 0.2, 0.22, 0.3), ((x0 + x1) / 2, y, 0.15), 0.01,
            bahan=M.polos(f"{nama}_tembok_m", "#d8cdb7", 0.85), koleksi=kol)


def halaman_1998(folder, kol, kol_tg, f0, f1, sc):
    L = {}
    tanah = M.polos("h98_tanah", "#c9a77a", kasar=0.95)
    B.lantai("h98_tanah", 30, 30, (0, 4, 0), bahan=tanah, koleksi=kol)
    rumput = M.polos("h98_rumput", "#8fb066", 0.9)
    r = random.Random(4)
    for i in range(70):
        ob = B.bola(f"h98_rumput_{i}", r.uniform(0.06, 0.14), (r.uniform(-5, 5), r.uniform(-2.5, 4.5), 0.02),
                    (1.6, 1.2, 0.35), rumput, None, kol_tg, seg=12)
    L.update(pohon_jambu("h98_jambu", (0, 0), kol, kol_tg, f0, f1, besar=0.95))
    _gedung_sekolah("h98_gedung", -1.5, 6.0, 12, kol)
    _pagar("h98_pagar", -6, -1.0, -3.2, kol)
    _pagar("h98_pagar2", 1.0, 6, -3.2, kol)
    tiang = M.polos("h98_tiang", "#cfc3a8", 0.8)
    for x in (-1.0, 1.0):
        B.kotak(f"h98_tiang_{x}", (0.3, 0.3, 1.9), (x, -3.2, 0.95), 0.02, bahan=tiang, koleksi=kol)
    B.kotak("h98_papan", (2.4, 0.08, 0.35), (0, -3.2, 2.05), 0.02, bahan=M.polos("h98_papan_m", "#2d5c44", 0.6), koleksi=kol)
    # matahari sore rendah, terlihat dari arah bangku ke gerbang dan dari gerbang ke gedung
    _matahari("h98_matahari", (0.6, -14.0, 2.6), kol_tg, kuat=7.0, jari=0.9)
    _matahari("h98_matahari2", (-3.5, 15.0, 3.0), kol_tg, kuat=5.0, jari=0.9)
    L["matahari"] = _cahaya_sore(sc, (RAD(82), 0, RAD(10)), 3.0)
    R.dunia(sc, "#ffcf9a", 0.6)
    return L


def montase(folder, kol, kol_tg, f0, f1, sc):
    """Tiga tempat kecil berjajar ke samping (jarak 6 m): gerbang sekolah (x=-6), warung (x=0), halte (x=6)."""
    L = {}
    tanah = M.polos("mt_jalan", "#b9a083", 0.95)
    B.lantai("mt_tanah", 30, 20, (0, 2, 0), bahan=tanah, koleksi=kol)
    # gerbang
    _pagar("mt_pagar", -8.5, -6.9, 1.2, kol)
    _pagar("mt_pagar2", -5.1, -3.5, 1.2, kol)
    for x in (-6.9, -5.1):
        B.kotak(f"mt_tiang_{x}", (0.25, 0.25, 1.8), (x, 1.2, 0.9), 0.02, bahan=M.polos("mt_tiang_m", "#d9cdb3", 0.8), koleksi=kol)
    _gedung_sekolah("mt_gedung", -6, 5.0, 8, kol, cat="#e7d8bb")
    # warung: meja dagangan, atap terpal, toples
    kayu = M.polos("mt_kayu", "#8d5b37", 0.7)
    B.kotak("mt_warung_meja", (2.0, 0.6, 0.9), (0, 1.5, 0.45), 0.02, bahan=kayu, koleksi=kol)
    terpal = M.polos("mt_terpal", "#3a77b5", 0.7)
    ob = B.kotak("mt_terpal", (2.6, 1.6, 0.04), (0, 1.3, 2.25), 0.01, bahan=terpal, koleksi=kol)
    ob.rotation_euler = (RAD(-12), 0, 0)
    for x in (-1.2, 1.2):
        B.kotak(f"mt_tiang_w_{x}", (0.07, 0.07, 2.2), (x, 0.7, 1.1), 0.01, bahan=kayu, koleksi=kol)
    for i in range(5):
        benda.toples_kerupuk(f"mt_toples_{i}", (-0.8 + i * 0.4, 1.4, 0.9), kol, kol_tg)
    B.kotak("mt_warung_dinding", (2.4, 0.1, 2.2), (0, 2.1, 1.1), 0.01, bahan=M.polos("mt_warung_cat", "#e8c66a", 0.8), koleksi=kol)
    # halte: atap seng, bangku panjang, tiang
    besi = M.polos("mt_besi", "#5a7b86", 0.5)
    B.kotak("mt_halte_atap", (2.8, 1.4, 0.06), (6, 1.4, 2.4), 0.01, bahan=M.polos("mt_seng", "#9aa6a8", 0.4), koleksi=kol)
    for x in (4.8, 7.2):
        B.kotak(f"mt_halte_tiang_{x}", (0.08, 0.08, 2.4), (x, 1.9, 1.2), 0.01, bahan=besi, koleksi=kol)
    B.kotak("mt_halte_bangku", (2.2, 0.4, 0.06), (6, 1.8, 0.45), 0.01, bahan=besi, koleksi=kol)
    B.kotak("mt_halte_papan", (0.9, 0.05, 0.4), (7.0, 2.05, 1.7), 0.01, bahan=M.polos("mt_papan_halte", "#2d6aa0", 0.5), koleksi=kol)
    for i, x in enumerate((-6, 0, 6)):
        _matahari(f"mt_matahari_{i}", (x + 1.2, 14.0, 2.6), kol_tg, kuat=6.0, jari=0.8)
    L["matahari"] = _cahaya_sore(sc, (RAD(80), 0, RAD(185)), 3.0)
    R.dunia(sc, "#ffcf9a", 0.65)
    return L


# ================================================================== kantin kampus
def kantin(folder, kol, kol_tg, f0, f1):
    L = {}
    lantai = M.gambar("kt_lantai", _ubin(folder, "kt_ubin", (190, 196, 188), (176, 184, 176), (150, 156, 150), 4), 0.4)
    B.lantai("kt_lantai", 10, 8, (0, 1, 0), bahan=lantai, koleksi=kol)
    keramik = M.gambar("kt_dinding_keramik", _ubin(folder, "kt_keramik", (226, 236, 232), (214, 228, 224), (190, 204, 200), 8), 0.3)
    dinding = M.polos("kt_dinding", "#efe6c9", 0.9)
    B.kotak("kt_dinding_bel", (10, 0.1, 3.0), (0, 2.6, 1.5), 0.0, bahan=dinding, koleksi=kol)
    ob = B.kotak_uv("kt_keramik", (10, 0.04, 1.2), (0, 2.53, 0.6), keramik, None, kol)
    B.kotak("kt_dinding_kiri", (0.1, 8, 3.0), (-3.2, 1, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("kt_plafon", (10, 8, 0.1), (0, 1, 3.0), 0.0, bahan=M.polos("kt_plafon_m", "#f5efe0", 0.9), koleksi=kol)
    # lampu neon menyala di plafon
    neon = M.cahaya("kt_neon", "#f4fbff", 9.0)
    for i, x in enumerate((-1.6, 0.4, 2.4)):
        B.kotak(f"kt_neon_{i}", (1.1, 0.06, 0.05), (x, 0.4, 2.9), 0.01, bahan=neon, koleksi=kol_tg)
        B.kotak(f"kt_neon_kap_{i}", (1.2, 0.16, 0.04), (x, 0.4, 2.95), 0.005, bahan=M.polos("kt_kap", "#e6e6e0", 0.4), koleksi=kol)
        R.lampu_bidang(f"kt_lampu_{i}", (x, 0.4, 2.85), (x, 0.4, 0), "#eef6ff", watt=55, ukuran=1.1, koleksi=kol_tg)
    # kipas angin dinding dengan baling-baling berputar
    kx, ky, kz = 1.6, 2.45, 2.35
    B.kotak("kt_kipas_dudukan", (0.16, 0.1, 0.22), (kx, ky + 0.05, kz), 0.03, bahan=M.polos("kt_kipas_putih", "#f2f2ee", 0.4), koleksi=kol)
    B.bola("kt_kipas_mesin", 0.1, (kx, ky - 0.08, kz - 0.05), (1, 1.3, 1), M.polos("kt_kipas_m", "#f2f2ee", 0.4), None, kol)
    pusat = B.kosong("kt_kipas_pusat", (kx, ky - 0.24, kz - 0.05), None, kol)
    pusat.rotation_euler = (RAD(-15), 0, 0)
    bilah = M.polos("kt_bilah", "#7cc4e8", 0.3, kilap=0.3)
    for i in range(3):
        ob = B.kotak(f"kt_bilah_{i}", (0.07, 0.01, 0.2), (0, 0, 0.11), 0.02, bahan=bilah, induk=pusat, koleksi=kol)
        e = B.kosong(f"kt_bilah_eng_{i}", (0, 0, 0), pusat, kol)
        ob.parent = e
        e.rotation_euler = (0, RAD(120 * i), 0)
    B.silinder("kt_kipas_jeruji", 0.24, 0.02, (kx, ky - 0.25, kz - 0.05), bahan=M.polos("kt_jeruji", "#d7d7d2", 0.4),
               koleksi=kol_tg, tutup=False).rotation_euler = (RAD(75), 0, 0)
    for f in range(f0, f1 + 1):
        pusat.rotation_euler = (RAD(-15), RAD(f * 37.0), 0)
        pusat.keyframe_insert("rotation_euler", frame=f)
    L["kipas"] = pusat
    # papan pengumuman dengan kertas yang bergerak pelan
    B.kotak("kt_papan", (1.4, 0.04, 0.9), (-1.6, 2.53, 1.7), 0.01, bahan=M.polos("kt_gabus", "#c79a62", 0.9), koleksi=kol)
    r = random.Random(9)
    for i in range(7):
        e = B.kosong(f"kt_kertas_eng_{i}", (-2.1 + (i % 4) * 0.33, 2.5, 2.0 - (i // 4) * 0.42), None, kol)
        B.kotak(f"kt_kertas_{i}", (0.24, 0.006, 0.3), (0, 0, -0.15), 0.0,
                bahan=M.polos(f"kt_kertas_{i}_m", r.choice(["#fbfbf4", "#f8e08a", "#f4b6b6", "#bfe0f0"]), 0.9), induk=e, koleksi=kol)
        e.rotation_euler = (0, RAD(r.uniform(-6, 6)), 0)
        ayun(e, f0, f1, (RAD(4), 0, 0), 0.5, i)
    # meja panjang dan bangku
    kayu = M.polos("kt_meja", "#c58c55", 0.5, kilap=0.1)
    B.kotak("kt_meja_atas", (2.6, 0.8, 0.05), (0, 0, 0.74), 0.015, bahan=kayu, koleksi=kol)
    for sx in (-1.15, 1.15):
        for sy in (-0.3, 0.3):
            B.kotak(f"kt_meja_kaki_{sx}{sy}", (0.06, 0.06, 0.72), (sx, sy, 0.36), 0.01, bahan=kayu, koleksi=kol)
    for sy in (-0.62, 0.62):
        B.kotak(f"kt_bangku_{sy}", (2.6, 0.32, 0.05), (0, sy, 0.38), 0.012, bahan=kayu, koleksi=kol)
        for sx in (-1.1, 1.1):
            B.kotak(f"kt_bangku_kaki_{sy}{sx}", (0.05, 0.25, 0.36), (sx, sy, 0.18), 0.01, bahan=kayu, koleksi=kol)
    # gerobak/etalase makanan di belakang kiri
    B.kotak("kt_etalase", (1.8, 0.6, 1.0), (-1.9, 2.0, 0.5), 0.02, bahan=M.polos("kt_etalase_m", "#3f8f8a", 0.5), koleksi=kol)
    B.kotak("kt_etalase_kaca", (1.7, 0.5, 0.4), (-1.9, 2.0, 1.2), 0.01, bahan=M.kaca("kt_kaca"), koleksi=kol)
    # mahasiswa lain di latar (sederhana, buram)
    for i, (x, y, w) in enumerate(((2.6, 1.7, "#d0634f"), (3.1, 1.9, "#5f7fc0"), (-2.6, 1.2, "#e2b54c"))):
        B.kotak(f"kt_org_{i}_badan", (0.4, 0.28, 0.55), (x, y, 0.95), 0.08, bahan=M.polos(f"kt_org_{i}_b", w, 0.8), koleksi=kol)
        B.kotak(f"kt_org_{i}_kepala", (0.46, 0.4, 0.42), (x, y, 1.48), 0.08, bahan=M.polos(f"kt_org_{i}_k", "#dd9b5e", 0.6), koleksi=kol)
        B.kotak(f"kt_org_{i}_rambut", (0.48, 0.42, 0.1), (x, y, 1.72), 0.04, bahan=M.polos("kt_rambut", "#221814", 0.6), koleksi=kol)
        B.kotak(f"kt_org_{i}_kaki", (0.36, 0.26, 0.68), (x, y, 0.34), 0.05, bahan=M.polos("kt_celana", "#394a66", 0.8), koleksi=kol)
    # meja: buku catatan Bunda di sisi depan, nampan kosong
    L["buku"] = benda.buku_catatan("kt_buku", (0.25, -0.12, 0.77), kol, folder, putar=RAD(8))
    return L


# ================================================================== kelas
def _papan_tulis(folder):
    def buat(im, d, S):
        d.rectangle((0, 0, S, S), fill=(46, 92, 70))
        r = random.Random(2)
        for _ in range(30):
            x, y = r.randint(0, S), r.randint(0, S)
            d.ellipse((x - 40, y - 20, x + 40, y + 20), fill=(52, 98, 76))
        f = ImageFont.truetype(str(benda.FONT), 54)
        d.text((40, 60), "Bahasa Indonesia", font=f, fill=(236, 240, 232))
        f2 = ImageFont.truetype(str(benda.FONT), 38)
        d.text((40, 150), "Menulis surat pribadi", font=f2, fill=(236, 240, 232))
        for i, y in enumerate(range(230, 470, 50)):
            d.line((60, y, 60 + r.randint(200, 420), y), fill=(214, 222, 210), width=5)
    return _tekstur(folder, "papan_tulis", buat)


def kelas(folder, kol, kol_tg, f0, f1):
    L = {}
    lantai = M.gambar("kl_lantai", _ubin(folder, "kl_ubin", (218, 210, 196), (206, 198, 184), (180, 172, 160), 4), 0.4)
    B.lantai("kl_lantai", 10, 8, (0, 1, 0), bahan=lantai, koleksi=kol)
    dinding = M.polos("kl_dinding", "#f1ead2", 0.9)
    B.kotak("kl_dinding_bel", (10, 0.1, 3.0), (0, 1.6, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("kl_plint", (10, 0.04, 0.9), (0, 1.53, 0.45), 0.0, bahan=M.polos("kl_plint_m", "#b8c9a7", 0.8), koleksi=kol)
    B.kotak("kl_plafon", (10, 8, 0.1), (0, 1, 3.0), 0.0, bahan=M.polos("kl_plafon_m", "#f8f3e6", 0.9), koleksi=kol)
    m = M.gambar("kl_papan", _papan_tulis(folder), 0.8)
    B.bidang("kl_papan", 2.6, 1.15, (0, 1.53, 1.6), (0, 0, 0), m, None, kol)
    B.kotak("kl_papan_bingkai", (2.75, 0.05, 1.28), (0, 1.55, 1.6), 0.01, bahan=M.polos("kl_bingkai", "#7a5232", 0.6), koleksi=kol)
    B.kotak("kl_papan_rak", (2.6, 0.1, 0.04), (0, 1.48, 1.0), 0.005, bahan=M.polos("kl_bingkai2", "#7a5232", 0.6), koleksi=kol)
    neon = M.cahaya("kl_neon", "#f6fbff", 9.0)
    for i, x in enumerate((-1.2, 1.2)):
        B.kotak(f"kl_neon_{i}", (1.1, 0.06, 0.05), (x, 0.2, 2.9), 0.01, bahan=neon, koleksi=kol_tg)
        R.lampu_bidang(f"kl_lampu_{i}", (x, 0.2, 2.85), (x, 0.2, 0), "#eef6ff", watt=55, ukuran=1.1, koleksi=kol_tg)
    kayu = M.polos("kl_meja_guru", "#9a6236", 0.5)
    B.kotak("kl_meja_guru", (1.4, 0.65, 0.05), (1.6, 0.2, 0.76), 0.012, bahan=kayu, koleksi=kol)
    B.kotak("kl_meja_guru_depan", (1.4, 0.04, 0.7), (1.6, -0.12, 0.38), 0.01, bahan=kayu, koleksi=kol)
    benda.tumpukan_buku("kl_buku", (1.9, 0.25, 0.79), kol, 5, seed=4)
    # bangku murid di depan kamera (buram)
    for i, x in enumerate((-1.4, 0.0, 1.4)):
        B.kotak(f"kl_bangku_murid_{i}", (1.0, 0.55, 0.05), (x, -2.0, 0.72), 0.012, bahan=M.polos("kl_meja_murid", "#c8925c", 0.5), koleksi=kol)
    # jendela kiri dengan cahaya pagi
    B.bidang("kl_jendela", 1.4, 1.1, (-3.0, 0.4, 1.7), (0, 0, RAD(90)), M.cahaya("kl_langit", "#fff2d6", 3.0), None, kol_tg)
    B.kotak("kl_dinding_kiri", (0.1, 8, 3.0), (-3.05, 1, 1.5), 0.0, bahan=dinding, koleksi=kol)
    return L


# ================================================================== ruang guru
MEJA_GURU = (0.0, 0.0, 0.76)


def _jadwal(folder):
    def buat(im, d, S):
        d.rectangle((0, 0, S, S), fill=(250, 250, 244))
        f = ImageFont.truetype(str(benda.FONT), 40)
        d.text((30, 20), "JADWAL PELAJARAN", font=f, fill=(40, 60, 100))
        warna = [(255, 214, 120), (170, 214, 240), (190, 230, 180), (250, 180, 170)]
        for i in range(6):
            for j in range(5):
                d.rectangle((30 + j * 92, 90 + i * 66, 30 + j * 92 + 86, 90 + i * 66 + 60), fill=warna[(i + j) % 4])
    return _tekstur(folder, "jadwal", buat)


def _kalender(folder):
    def buat(im, d, S):
        d.rectangle((0, 0, S, S), fill=(252, 250, 244))
        d.rectangle((0, 0, S, 120), fill=(206, 70, 60))
        f = ImageFont.truetype(str(benda.FONT), 64)
        d.text((40, 20), "DESEMBER", font=f, fill=(255, 255, 255))
        for i in range(5):
            for j in range(7):
                d.rectangle((24 + j * 68, 150 + i * 70, 24 + j * 68 + 58, 150 + i * 70 + 58), outline=(200, 190, 180), width=3)
    return _tekstur(folder, "kalender", buat)


def ruang_guru(folder, kol, kol_tg, f0, f1):
    L = {}
    lantai = M.gambar("rg_lantai", _ubin(folder, "rg_ubin", (226, 220, 206), (214, 208, 194), (190, 184, 170), 4), 0.4)
    B.lantai("rg_lantai", 12, 10, (0, 1, 0), bahan=lantai, koleksi=kol)
    dinding = M.polos("rg_dinding", "#e7eedf", 0.9)
    B.kotak("rg_dinding_bel", (12, 0.1, 3.0), (0, 2.2, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("rg_dinding_kanan", (0.1, 10, 3.0), (3.2, 1, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("rg_dinding_kiri", (0.1, 10, 3.0), (-3.2, 1, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("rg_plint", (12, 0.04, 0.9), (0, 2.13, 0.45), 0.0, bahan=M.polos("rg_plint_m", "#c6b69a", 0.8), koleksi=kol)
    B.kotak("rg_plafon", (12, 10, 0.1), (0, 1, 3.0), 0.0, bahan=M.polos("rg_plafon_m", "#f8f4ea", 0.9), koleksi=kol)
    neon = M.cahaya("rg_neon", "#f6fbff", 9.0)
    for i, (x, y) in enumerate(((-0.2, 0.3), (1.8, 1.2), (-2.0, 1.2))):
        B.kotak(f"rg_neon_{i}", (1.1, 0.06, 0.05), (x, y, 2.9), 0.01, bahan=neon, koleksi=kol_tg)
        B.kotak(f"rg_neon_kap_{i}", (1.2, 0.16, 0.04), (x, y, 2.95), 0.005, bahan=M.polos("rg_kap", "#e6e6e0", 0.4), koleksi=kol)
        R.lampu_bidang(f"rg_lampu_{i}", (x, y, 2.85), (x, y, 0), "#eef6ff", watt=50, ukuran=1.1, koleksi=kol_tg)
    # jendela kanan ke halaman (cahaya pagi)
    B.bidang("rg_jendela", 1.6, 1.2, (3.14, 0.3, 1.65), (0, 0, RAD(-90)), M.cahaya("rg_langit", "#fff3d8", 3.2), None, kol_tg)
    kusen = M.polos("rg_kusen", "#ffffff", 0.5)
    for dy in (-0.8, 0.0, 0.8):
        B.kotak(f"rg_kusen_{dy}", (0.06, 0.06, 1.25), (3.12, 0.3 + dy, 1.65), 0.01, bahan=kusen, koleksi=kol)
    # papan jadwal, kalender dan lemari arsip
    B.bidang("rg_jadwal", 1.0, 1.0, (-1.0, 2.14, 1.75), (0, 0, 0), M.gambar("rg_jadwal_m", _jadwal(folder), 0.8), None, kol)
    L["kalender"] = B.bidang("rg_kalender", 0.36, 0.42, (1.0, 2.14, 1.8), (0, 0, 0), M.gambar("rg_kal_m", _kalender(folder), 0.8), None, kol)
    ayun(L["kalender"], f0, f1, (RAD(1.5), 0, 0), 0.4, 0.0)
    abu = M.polos("rg_lemari", "#8c9aa4", 0.4, kilap=0.2)
    B.kotak("rg_lemari", (0.9, 0.5, 1.5), (2.4, 1.85, 0.75), 0.02, bahan=abu, koleksi=kol)
    for i in range(3):
        B.kotak(f"rg_laci_{i}", (0.8, 0.02, 0.42), (2.4, 1.59, 0.3 + i * 0.47), 0.01, bahan=M.polos("rg_laci", "#9aa8b2", 0.4), koleksi=kol)
    # meja guru lain di belakang
    kayu = M.polos("rg_meja_kayu", "#a46c3c", 0.5)
    for i, (x, y) in enumerate(((-1.6, 1.3), (1.4, 1.3), (-2.2, -0.2))):
        B.kotak(f"rg_meja_lain_{i}", (1.3, 0.65, 0.05), (x, y, 0.76), 0.012, bahan=kayu, koleksi=kol)
        B.kotak(f"rg_meja_lain_{i}_d", (1.3, 0.04, 0.7), (x, y - 0.3, 0.38), 0.01, bahan=kayu, koleksi=kol)
        benda.tumpukan_buku(f"rg_buku_lain_{i}", (x + 0.3, y + 0.1, 0.79), kol, 4, seed=i + 10)
    # meja Bu Ratih
    mx, my, mz = MEJA_GURU
    B.kotak("rg_meja_ratih", (1.4, 0.7, 0.05), (mx, my, mz - 0.025), 0.012, bahan=kayu, koleksi=kol)
    B.kotak("rg_meja_ratih_depan", (1.4, 0.04, 0.7), (mx, my - 0.33, 0.38), 0.01, bahan=kayu, koleksi=kol)
    for sx in (-0.66, 0.66):
        B.kotak(f"rg_meja_ratih_sisi_{sx}", (0.04, 0.68, 0.72), (mx + sx, my, 0.36), 0.01, bahan=kayu, koleksi=kol)
    L["tumpukan"] = benda.tumpukan_buku("rg_tumpukan", (mx - 0.42, my - 0.05, mz), kol, 7, seed=1)
    L["foto"] = benda.bingkai_foto("rg_foto", (mx + 0.48, my + 0.18, mz), kol, folder, putar=RAD(-25))
    L["buku"] = benda.buku_tebal("rg_buku_ratih", (mx + 0.12, my + 0.02, mz), kol)
    B.silinder("rg_cangkir", 0.04, 0.09, (mx + 0.5, my - 0.12, mz + 0.045), bahan=M.polos("rg_cangkir_m", "#f3efe6", 0.3, kilap=0.4), koleksi=kol)
    # kursi Bu Ratih
    m = M.polos("rg_kursi", "#2f4f6f", 0.6)
    akar = B.kosong("rg_kursi", (mx, my + 0.55, 0), None, kol)
    B.kotak("rg_kursi_dudukan", (0.48, 0.46, 0.06), (0, 0, 0.42), 0.02, bahan=m, induk=akar, koleksi=kol)
    B.kotak("rg_kursi_sandaran", (0.46, 0.06, 0.55), (0, 0.24, 0.72), 0.02, bahan=m, induk=akar, koleksi=kol)
    B.silinder("rg_kursi_tiang", 0.03, 0.4, (0, 0, 0.2), bahan=M.polos("rg_besi", "#3a3a3a", 0.4), induk=akar, koleksi=kol)
    return L


def halaman_kini(folder, kol, kol_tg, f0, f1, sc):
    L = {}
    paving = M.gambar("hk_paving", _ubin(folder, "hk_paving", (196, 180, 160), (184, 168, 148), (150, 136, 120), 6), 0.9, ulang=(8, 8))
    B.lantai("hk_paving", 30, 30, (0, 4, 0), bahan=paving, koleksi=kol)
    rumput = M.polos("hk_rumput", "#7fae5c", 0.9)
    B.silinder("hk_taman", 2.3, 0.04, (0, 0, 0.02), bahan=rumput, koleksi=kol)
    L.update(pohon_jambu("hk_jambu", (0, 0), kol, kol_tg, f0, f1, besar=1.25, tua=True, bangku="#5db3b0"))
    _gedung_sekolah("hk_gedung", 0.5, 7.0, 14, kol, cat="#f1e6c8", atap="#b64a34", jendela=9)
    _pagar("hk_pagar", -7, -1.3, -4.0, kol, warna="#2e6fa3")
    _pagar("hk_pagar2", 1.3, 7, -4.0, kol, warna="#2e6fa3")
    for x in (-1.3, 1.3):
        B.kotak(f"hk_tiang_{x}", (0.35, 0.35, 2.1), (x, -4.0, 1.05), 0.02, bahan=M.polos("hk_tiang_m", "#e9e3d4", 0.6), koleksi=kol)
    B.kotak("hk_papan", (2.8, 0.1, 0.42), (0, -4.0, 2.25), 0.02, bahan=M.polos("hk_papan_m", "#24548c", 0.5), koleksi=kol)
    B.kotak("hk_tiang_bendera", (0.06, 0.06, 4.2), (3.2, 2.5, 2.1), 0.01, bahan=M.polos("hk_besi", "#d6d6d2", 0.3, kilap=0.3), koleksi=kol)
    _matahari("hk_matahari", (-2.6, 16.0, 2.6), kol_tg, kuat=7.0, jari=1.0)
    _matahari("hk_matahari2", (1.5, -16.0, 2.8), kol_tg, kuat=6.0, jari=1.0)
    L["matahari"] = _cahaya_sore(sc, (RAD(80), 0, RAD(195)), 3.4)
    R.dunia(sc, "#ffd6a8", 0.7)
    return L
