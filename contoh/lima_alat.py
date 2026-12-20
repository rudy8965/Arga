"""Contoh adegan untuk lima alat baru (20 Des 2026): mulut sinkron, ekspresi wajah, cahaya lembut, kamera hidup,
dan perbaikan gerak (bangku tinggi, gelas sampai mulut, rangkul dari samping).

Adegan pendek 11 detik, latar dan benda semuanya baru: pojok makan sore hari, Arga dan Kak Nayla duduk di bangku
tinggi di belakang meja. Suara memakai dua kalimat dari rekaman VO "Remot yang Hilang".

  1. Lebar: keduanya duduk, Arga melirik Kak Nayla.
  2. Dekat Arga: "Tadi sore Kakak yang nonton drama!" sambil menunjuk.
  3. Reaksi Kak Nayla: kaget lalu menyipit.
  4. Dua tokoh, fokus pindah dari Arga ke Kak Nayla: "Tapi kamu yang terakhir main game!"
  5. Reaksi Arga, kamera mendorong cepat: kaget, lalu salah tingkah.
  6. Samping: Arga mengambil es teh dan meminumnya sampai habis setengah.
  7. Reaksi Kak Nayla: tertawa.
  8. Lebar, kamera maju pelan: keduanya tertawa dan saling merangkul dari samping.

Pakai:
  ARGA_VO=/jalan/ke/vo_remot_elevenlabs.mp3 python -m contoh.lima_alat --mutu video [--frame 1-330] [--keluar folder]
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))

from arga import render as R, bentuk as B, bahan as M                      # noqa: E402
from arga import gerak_halus as GH, siku_halus as SH, jalan_halus as JH    # noqa: E402
from arga import mulut_sinkron as MS, ekspresi_wajah as EW                 # noqa: E402
from arga import cahaya_lembut as CL, kamera_hidup as KH, gerak_perbaikan as GP  # noqa: E402
from tokoh import keluarga_cerah as KC, wajah_hidup as WH                  # noqa: E402

FPS = 30
AKHIR = 330
VO = os.environ.get("ARGA_VO", "/mnt/project-files/arga/suara-remot/vo_remot_elevenlabs.mp3")

# kalimat: (tokoh, detik mulai di VO, detik selesai di VO, detik mulai di video, teks)
KALIMAT = [
    ("arga", 32.20, 34.27, 1.00, "Tadi sore Kakak yang nonton drama!"),
    ("nayla", 34.27, 36.50, 3.40, "Tapi kamu yang terakhir main game!"),
]

KURSI = {"arga": (-0.42, 0.0), "nayla": (0.42, 0.0)}
TINGGI_BANGKU = 0.36
MEJA_Z = 0.74
MEJA_Y = (-0.74, -0.13)       # tepi depan, tepi belakang (dekat tokoh)
GELAS = (-0.66, -0.3)


def F(detik):
    return int(round(detik * FPS)) + 1


# ------------------------------------------------------------------ latar baru: pojok makan sore
def latar(kol, kol_tg):
    L = {}
    kayu_lantai = M.polos("lantai_kayu_sore", "#c78f5c", kasar=0.6)
    B.lantai("lantai", 7, 6, (0, 0.6, 0), bahan=kayu_lantai, koleksi=kol)
    # garis papan lantai
    garis = M.polos("garis_papan", "#a8703f", kasar=0.7)
    for i in range(-9, 10):
        B.kotak(f"papan_{i}", (0.008, 6, 0.002), (i * 0.32, 0.6, 0.001), 0.0, bahan=garis, koleksi=kol)
    dinding = M.polos("dinding_persik", "#f4d9bd", kasar=0.9)
    panel = M.polos("panel_bawah", "#e2b98c", kasar=0.8)
    lis = M.polos("lis_putih", "#fbf3e6", kasar=0.6)
    B.kotak("dinding_belakang", (7, 0.1, 3.2), (0, 1.0, 1.6), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("panel_belakang", (7, 0.04, 0.9), (0, 0.94, 0.45), 0.0, bahan=panel, koleksi=kol)
    B.kotak("lis_panel", (7, 0.06, 0.05), (0, 0.93, 0.92), 0.01, bahan=lis, koleksi=kol)
    B.kotak("dinding_kiri", (0.1, 6, 3.2), (-2.3, 0.0, 1.6), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("panel_kiri", (0.04, 6, 0.9), (-2.24, 0.0, 0.45), 0.0, bahan=panel, koleksi=kol)
    # jendela sore di dinding belakang kiri
    bingkai = M.polos("bingkai_jendela", "#fff7ea", kasar=0.5)
    langit = M.cahaya("langit_sore", "#ffc17a", kuat=2.0)
    jx, jz = -1.05, 1.55
    B.bidang("kaca_langit", 0.9, 0.95, (jx, 0.945, jz), (0, 0, 0), langit, None, kol_tg)
    for dx in (-0.47, 0.47):
        B.kotak(f"bingkai_v_{dx}", (0.06, 0.08, 1.05), (jx + dx, 0.93, jz), 0.01, bahan=bingkai, koleksi=kol)
    for dz in (-0.5, 0.5):
        B.kotak(f"bingkai_h_{dz}", (1.0, 0.08, 0.06), (jx, 0.93, jz + dz), 0.01, bahan=bingkai, koleksi=kol)
    B.kotak("bingkai_tengah_v", (0.04, 0.06, 0.95), (jx, 0.925, jz), 0.008, bahan=bingkai, koleksi=kol)
    B.kotak("bingkai_tengah_h", (0.9, 0.06, 0.04), (jx, 0.925, jz), 0.008, bahan=bingkai, koleksi=kol)
    B.kotak("ambang_jendela", (1.1, 0.16, 0.05), (jx, 0.88, jz - 0.54), 0.012, bahan=bingkai, koleksi=kol)
    kain = M.polos("tirai_kuning", "#f6c75a", kasar=0.9)
    for dx in (-0.6, 0.6):
        B.kotak(f"tirai_{dx}", (0.22, 0.05, 1.2), (jx + dx, 0.9, jz + 0.02), 0.04, bahan=kain, koleksi=kol)
    # rak dan toples di kanan
    rak = M.polos("rak_kayu_muda", "#d6a26b", kasar=0.6)
    B.kotak("rak_dinding", (0.9, 0.22, 0.04), (1.05, 0.86, 1.55), 0.01, bahan=rak, koleksi=kol)
    warna_toples = ["#e86a4f", "#5fb7a2", "#f2c14e"]
    for i, w in enumerate(warna_toples):
        B.silinder(f"toples_{i}", 0.07, 0.16 + 0.03 * i, (0.8 + i * 0.24, 0.86, 1.65 + 0.015 * i),
                   bahan=M.polos(f"toples_{i}_w", w, kasar=0.4, kilap=0.3), koleksi=kol, tumpul=0.01)
    # pigura
    B.kotak("pigura", (0.5, 0.03, 0.4), (1.05, 0.93, 2.15), 0.01, bahan=M.polos("pigura_bingkai", "#8a5a3a"), koleksi=kol)
    B.kotak("pigura_isi", (0.42, 0.02, 0.32), (1.05, 0.915, 2.15), 0.0, bahan=M.polos("pigura_gambar", "#9fd0c8", 0.8), koleksi=kol)
    # tanaman pot di pojok kanan
    pot = M.polos("pot_terakota", "#c76a43", kasar=0.7)
    B.silinder("pot", 0.18, 0.32, (1.75, 0.55, 0.16), jari_atas=0.22, bahan=pot, koleksi=kol, tumpul=0.02)
    daun = M.polos("daun_hijau", "#4f9a55", kasar=0.6)
    for i in range(7):
        a = i * 2 * math.pi / 7
        ob = B.bola(f"daun_{i}", 0.16, (1.75 + math.cos(a) * 0.12, 0.55 + math.sin(a) * 0.12, 0.62 + (i % 3) * 0.12),
                    (0.6, 0.35, 1.3), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.5, -math.cos(a) * 0.5, a)
    L["daun"] = [bpy.data.objects[f"daun_{i}"] for i in range(7)]
    # meja makan
    kayu_meja = M.polos("meja_kayu_madu", "#b97a44", kasar=0.45, kilap=0.2)
    y0, y1 = MEJA_Y
    B.kotak("meja_atas", (1.9, y1 - y0, 0.06), (0, (y0 + y1) / 2, MEJA_Z - 0.03), 0.02, bahan=kayu_meja, koleksi=kol)
    for sx in (-0.85, 0.85):
        for sy in (y0 + 0.07, y1 - 0.07):
            B.kotak(f"meja_kaki_{sx}_{sy}", (0.07, 0.07, MEJA_Z - 0.06), (sx, sy, (MEJA_Z - 0.06) / 2), 0.015,
                    bahan=kayu_meja, koleksi=kol)
    taplak = M.polos("taplak_kotak", "#f7efe2", kasar=0.9)
    B.kotak("taplak_tengah", (0.5, y1 - y0 - 0.06, 0.004), (0.1, (y0 + y1) / 2, MEJA_Z + 0.002), 0.0, bahan=taplak, koleksi=kol)
    # piring kerupuk dan toples kecil di meja
    piring = M.polos("piring_putih", "#fbfbf6", kasar=0.3, kilap=0.4)
    B.silinder("piring", 0.14, 0.02, (0.12, -0.42, MEJA_Z + 0.012), jari_atas=0.16, bahan=piring, koleksi=kol, tumpul=0.005)
    krupuk = M.polos("kerupuk", "#f5deb0", kasar=0.8)
    for i in range(5):
        ob = B.bola(f"kerupuk_{i}", 0.05, (0.08 + (i % 3) * 0.05, -0.44 + (i // 3) * 0.05, MEJA_Z + 0.04 + 0.01 * i),
                    (1.2, 1.0, 0.25), krupuk, None, kol)
        ob.rotation_euler = (0.3 * i, 0.2, i)
    # lampu gantung di atas meja (sumber cahaya yang terlihat)
    kap = M.polos("kap_lampu", "#2f6f6a", kasar=0.5, kilap=0.2)
    B.silinder("tali_lampu", 0.006, 1.2, (0.0, -0.42, 2.55), bahan=M.polos("tali", "#2b2b2b"), koleksi=kol)
    B.silinder("kap_lampu", 0.22, 0.18, (0.0, -0.42, 1.88), jari_atas=0.07, bahan=kap, koleksi=kol, tutup=False)
    B.bola("bohlam", 0.05, (0.0, -0.42, 1.83), (1, 1, 1.2), M.cahaya("bohlam_nyala", "#fff1d2", 14), None, kol_tg)
    L["lampu_gantung"] = R.lampu_titik("lampu_gantung", (0.0, -0.42, 1.8), "#ffd9a0", watt=60, jari=0.06, koleksi=kol_tg)
    return L


def gelas_es_teh(kol, kol_tg, lokasi):
    """Gelas baru: kaca bening, es teh cokelat jingga, dua es batu, sedotan tidak ada (diminum langsung)."""
    akar = B.kosong("gelas_es_teh", (lokasi[0], lokasi[1], MEJA_Z), None, kol)
    tinggi, jari = 0.17, 0.05
    B.silinder("gelas_kaca", jari, tinggi, (0, 0, tinggi / 2), jari_atas=jari * 1.12, bahan=M.kaca("kaca_gelas"),
               induk=akar, koleksi=kol, tutup=True)
    teh = M.polos("es_teh", "#b8561f", kasar=0.15)
    B.silinder("isi_teh", jari * 0.92, tinggi * 0.72, (0, 0, tinggi * 0.38), jari_atas=jari * 1.0, bahan=teh,
               induk=akar, koleksi=kol_tg)
    es = M.kaca("es_batu", "#f4fbff", kasar=0.15)
    for i, (dx, dy) in enumerate(((-0.012, 0.008), (0.014, -0.006))):
        ob = B.kotak(f"es_{i}", (0.026, 0.026, 0.024), (dx, dy, tinggi * 0.7), 0.006, bahan=es, induk=akar, koleksi=kol_tg)
        ob.rotation_euler = (0.3, 0.4 * i, 0.6 * i)
    return akar, tinggi, jari * 1.06


# ------------------------------------------------------------------ bangun adegan
def bangun(folder, mutu="video"):
    folder = Path(folder)
    sc = R.kosongkan()
    R.atur(sc, mutu, FPS, garis=False)
    sc.cycles.samples = {"cepat": 12, "video": 20, "pratinjau": 32, "akhir": 64}[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.22)
    L = latar(kol, kol_tg)

    kel = KC.buat(folder, kol, kol_tg, ("arga", "nayla"))
    arga, nayla = kel["arga"], kel["nayla"]
    for n, t in kel.items():
        x, y = KURSI[n]
        t.taruh(x, y, 0, math.radians(-10 if n == "arga" else 10), KC.SKALA[n])
        WH.pasang(t, folder)

    gelas, tinggi_gelas, jari_gelas = gelas_es_teh(kol, kol_tg, GELAS)

    # ---- gerak tubuh
    ga = GH.Gerak(arga, 1, AKHIR, acak=4)
    gn = GH.Gerak(nayla, 1, AKHIR, acak=9)
    sa, sn = SH.Siku(ga), SH.Siku(gn)
    ja, jn = JH.Jalan(ga), JH.Jalan(gn)
    da = GP.DudukTinggi(ga, ja, tinggi_kursi=TINGGI_BANGKU, duduk_awal=True, ayun_kaki=7)
    dn = GP.DudukTinggi(gn, jn, tinggi_kursi=TINGGI_BANGKU, duduk_awal=True, ayun_kaki=5)

    meja = lambda x, y: (x, y, MEJA_Z + 0.07)  # noqa: E731  tangan bertumpu di meja
    # tangan di meja sejak awal
    sa.raih(1, "R", meja(-0.2, -0.27), datang=1, pergi=None)
    sa.raih(1, "L", meja(-0.58, -0.22), datang=1, pergi=None)
    sn.raih(1, "L", meja(0.2, -0.27), datang=1, pergi=None)
    sn.raih(1, "R", meja(0.6, -0.24), datang=1, pergi=None)

    suara = MS.Suara(VO)
    ucap = {}
    for siapa, t0, t1, tv, teks in KALIMAT:
        ucap[siapa] = MS.Ucapan(suara, siapa, t0, t1, teks, geser=tv - t0)
    fa0, fa1 = ucap["arga"].rentang_frame(FPS)
    fn0, fn1 = ucap["nayla"].rentang_frame(FPS)

    # 1. Arga melirik Kak Nayla
    ga.toleh(12, 18, durasi=14)
    gn.toleh(8, -6)
    # 2. Arga bicara sambil menunjuk (tangan dalam)
    ga.hadap(fa0 - 4, 5)
    ga.toleh(fa0, 26)
    ga.bicara_kepala(fa0, fa1)
    sa.raih(fa0 + 6, "R", lambda f: arga.bahu["R"].matrix_world @ Vector((0.14, -0.26, 0.2)), datang=10, pergi=None)
    sa.raih(fa1 + 8, "R", meja(-0.2, -0.27), datang=14, pergi=None)
    # 3. reaksi Kak Nayla
    gn.toleh(fa1 - 22, -20, durasi=8)
    gn.condong(fa1 - 22, maju=-4, durasi=6)
    # 4. Kak Nayla membalas sambil menunjuk
    gn.condong(fn0 - 6, maju=4, durasi=10)
    gn.hadap(fn0 - 6, -5)
    gn.toleh(fn0, -28)
    gn.bicara_kepala(fn0, fn1, kuat=1.3)
    sn.raih(fn0 + 4, "L", lambda f: nayla.bahu["L"].matrix_world @ Vector((-0.14, -0.26, 0.22)), datang=10, pergi=None)
    sn.raih(fn1 + 10, "L", meja(0.2, -0.27), datang=14, pergi=None)
    # 5. reaksi Arga: kaget, mundur sedikit
    f_kaget = fn1 + 6
    ga.condong(f_kaget, maju=-6, durasi=5)
    ga.toleh(f_kaget, 30, tunduk=-6, durasi=5)
    ga.condong(f_kaget + 20, maju=0, durasi=10)
    ga.toleh(f_kaget + 18, 4, tunduk=0, durasi=12)
    # 6. Arga minum es teh dengan tangan luar (kiri)
    mi = GP.Minum(ga, sa, gelas, "L", tinggi=tinggi_gelas, jari=jari_gelas)
    f_ambil = mi.ambil(196, datang=14)
    f_selesai = mi.minum(f_ambil + 2, angkat=16, tenggak=34)
    mi.taruh(f_selesai + 4)
    # 7-8. tertawa lalu saling merangkul
    f_tawa = 258
    gn.toleh(f_tawa - 6, -12)
    gn.bicara_kepala(f_tawa, AKHIR, kuat=1.6)
    f_peluk = 280
    ga.toleh(f_peluk - 6, 10)
    ga.bicara_kepala(f_peluk, AKHIR, kuat=1.4)
    peluk = GP.PelukSamping((ga, sa), (gn, sn))
    peluk.peluk(f_peluk, lama=AKHIR, datang=16, tepuk=3, condong=4.0, miring=8.0)
    peluk.tanam([ja, da], [jn, dn])
    mi.tanam(1, AKHIR)

    # ---- bangku tinggi dengan pijakan setinggi telapak
    for n, d in (("arga", da), ("nayla", dn)):
        x, y = KURSI[n]
        pij = d.tinggi_telapak(40) - 0.03
        GP.bangku_tinggi(f"bangku_{n}", (x, y + 0.03), TINGGI_BANGKU, kol, pijakan=max(0.1, pij),
                         warna_bantal="#e9a23b" if n == "arga" else "#d9576a")
        CL.bayang_benda(f"bayang_bangku_{n}", (x, y + 0.03, 0), (0.55, 0.55), kol_tg, kuat=0.55)

    # ---- wajah
    ea = EW.Ekspresi(arga, 1, AKHIR, acak=4)
    en = EW.Ekspresi(nayla, 1, AKHIR, acak=9)
    ea.emosi(1, "netral")
    en.emosi(1, "ramah")
    ea.lirik(14, 0.9, 0.1, durasi=6, tahan=12)
    ea.emosi(fa0 - 2, "kesal")
    ea.bicara(ucap["arga"])
    en.emosi(fa1 - 22, "kaget")
    en.emosi(fa1 - 6, "curiga")
    en.lirik(fa1 - 6, -0.6, 0, durasi=4)
    en.emosi(fn0 - 3, "kesal")
    en.bicara(ucap["nayla"])
    en.lirik(fn1, 0, 0)
    ea.emosi(f_kaget, "kaget")
    ea.emosi(f_kaget + 20, "khawatir")
    ea.lirik(f_kaget + 22, 0.0, -0.8, durasi=8)
    ea.lirik(f_ambil + 10, 0.0, 0.0)
    ea.emosi(f_ambil + 4, "netral")
    ea.kedip(f_selesai + 2)
    ea.emosi(f_selesai + 6, "ramah")
    en.emosi(f_tawa, "tawa")
    ea.emosi(f_peluk - 4, "tawa")
    en.emosi(f_peluk + 30, "senang")
    for e in (ea, en):
        e.kedip_otomatis()
        e.tanam()

    # ---- cahaya lembut
    CL.pasang_lampu((0, 0, 0.6), arah_jendela=(-0.9, -0.5), tinggi=2.4, kuat=1.0, koleksi=kol_tg)
    for t in (arga, nayla):
        CL.bayang_kontak(t, kol_tg, kuat=0.5)
    CL.bayang_sudut("sudut_belakang", (-2.25, 0.95, 0), (3.5, 0.95, 0), kol_tg, tinggi=0.5, kuat=0.4, normal=(0, -1, 0))
    CL.bayang_sudut("sudut_kiri", (-2.25, -3, 0), (-2.25, 0.95, 0), kol_tg, tinggi=0.5, kuat=0.4, normal=(1, 0, 0))
    CL.bayang_benda("bayang_meja", (0, (MEJA_Y[0] + MEJA_Y[1]) / 2, 0), (2.1, 0.9), kol_tg, kuat=0.35)
    CL.bayang_benda("bayang_gelas", (GELAS[0], GELAS[1], MEJA_Z), (0.12, 0.12), kol_tg, kuat=0.45)
    CL.bayang_benda("bayang_piring", (0.12, -0.42, MEJA_Z), (0.36, 0.36), kol_tg, kuat=0.35)

    # daun bergoyang pelan (angin sore tenang)
    for i, d in enumerate(L["daun"]):
        r0 = tuple(d.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            d.rotation_euler = (r0[0] + 0.03 * math.sin(f / FPS * 1.3 + i), r0[1] + 0.025 * math.sin(f / FPS * 1.1 + 2 * i), r0[2])
            d.keyframe_insert("rotation_euler", frame=f)

    # ---- kamera
    wa, wn = KH.wajah(arga), KH.wajah(nayla)
    tengah = (0.0, 0.0, 1.1)
    muka_a, muka_n = (-0.42, -0.22, 1.34), (0.42, -0.22, 1.34)
    k_umum = R.Kamera("k_umum", (0.0, -3.5, 1.5), tengah, lensa=32, fstop=2.8)
    k_arga = R.Kamera("k_arga", (0.22, -1.55, 1.42), muka_a, lensa=30, fstop=1.4)
    k_nayla = R.Kamera("k_nayla", (-0.22, -1.55, 1.42), muka_n, lensa=30, fstop=1.4)
    k_dua = R.Kamera("k_dua", (-1.55, -2.15, 1.45), (0.2, -0.1, 1.32), lensa=40, fstop=0.9)
    k_minum = R.Kamera("k_minum", (-1.25, -1.6, 1.38), (-0.45, -0.3, 1.24), lensa=34, fstop=1.8)
    GH.KameraHalus(k_umum, acak=1).shot(1, AKHIR, (0.0, -3.5, 1.5), (0.0, -2.7, 1.45), tengah, (0.0, 0.0, 1.18))
    GH.KameraHalus(k_arga, acak=2).shot(1, AKHIR, (0.22, -1.55, 1.42), (0.2, -1.45, 1.41), muka_a)
    GH.KameraHalus(k_nayla, acak=3).shot(1, AKHIR, (-0.22, -1.55, 1.42), (-0.2, -1.47, 1.41), muka_n)
    GH.KameraHalus(k_dua, acak=4).shot(1, AKHIR, (-1.55, -2.15, 1.45), (-1.47, -2.05, 1.44), (0.2, -0.1, 1.32))
    GH.KameraHalus(k_minum, acak=5).shot(1, AKHIR, (-1.25, -1.6, 1.38), (-1.2, -1.52, 1.36), (-0.45, -0.3, 1.24))

    KH.KameraHidup(k_umum).fokus(1, lambda f: (wa(f) + wn(f)) / 2).tanam(1, AKHIR)
    KH.KameraHidup(k_arga).fokus(1, wa).dorong(f_kaget, 40, durasi=5).kejut(f_kaget, 0.012, 9).tanam(1, AKHIR)
    KH.KameraHidup(k_nayla).fokus(1, wn).tanam(1, AKHIR)
    KH.KameraHidup(k_dua).fokus(1, wa).fokus(fn0 - 4, wn, durasi=14).tanam(1, AKHIR)
    KH.KameraHidup(k_minum).fokus(1, lambda f: arga.kepala.matrix_world @ Vector(arga.titik_mulut)).tanam(1, AKHIR)

    rencana = KH.rencana_reaksi([(fa0 - 6, fa1, "arga")], {"arga": k_arga, "nayla": k_nayla}, umum=k_umum,
                                f_awal=1, lama_reaksi=18, sebelum_akhir=-4, minimal=30)
    rencana = [(f, k) for f, k in rencana if f < fn0 - 10]
    rencana += [(fn0 - 10, k_dua), (f_kaget, k_arga), (f_ambil - 14, k_minum), (f_tawa - 4, k_nayla), (f_peluk - 6, k_umum)]
    KH.pasang_potongan(sc, rencana)
    sc.frame_set(1)
    return sc, {"rencana": [(f, k.ob.name) for f, k in rencana], "kalimat": ucap,
                "kejadian": {"ambil": f_ambil, "minum": f_ambil + 2, "selesai": f_selesai, "taruh": f_selesai + 20,
                             "kaget": f_kaget, "tawa": f_tawa, "peluk": f_peluk}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="video")
    ap.add_argument("--frame", default=f"1-{AKHIR}")
    ap.add_argument("--keluar", default=str(AKAR / "build" / "contoh_lima_alat"))
    ap.add_argument("--simpan_blend", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    keluar = Path(a.keluar)
    sc, info = bangun(keluar / "aset", a.mutu)
    print("potongan:", info["rencana"])
    print("kejadian:", info["kejadian"])
    if a.simpan_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(keluar / "contoh.blend"))
    bagian = []
    for p in a.frame.split(","):
        if "-" in p:
            x, y = p.split("-")
            bagian += list(range(int(x), int(y) + 1))
        else:
            bagian.append(int(p))
    (keluar / f"frame_{a.mutu}").mkdir(parents=True, exist_ok=True)
    for f in bagian:
        sc.frame_set(f)
        sc.render.filepath = str(keluar / f"frame_{a.mutu}" / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
