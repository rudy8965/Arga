"""Tokoh dan pakaian baru untuk "Surat di Saku Seragam" bagian 3. Semua dibuat di file ini.

- Bu Ratih: guru, sekitar 45 tahun, kerudung salem, kacamata bulat, blus biru dongker, rok panjang abu,
  cincin di jari manis, jam tangan kulit. Wajah gaya cerah (mata oval mengilap) dan lapisan wajah hidup.
- Siluet 1998 (kilas balik, tanpa wajah): Darto muda berpeci, gadis berkepang dua (Bunda muda),
  anak laki-laki berpeci miring (Abah muda), dan cowok-cowok berpeci miring untuk montase.
- Abah muda dan Bunda muda (sekitar 2003, kantin kampus), hanya terlihat dari belakang.
- Peci hitam baru untuk Abah (ditempel di kepala Abah di adegan ini saja; file tokoh keluarga tidak diubah).
- Seragam sekolah putih abu-abu untuk Arga: hanya bahan di adegan sekolah yang diganti, bentuk tubuh,
  wajah dan rambut Arga tetap.
"""
import math
from pathlib import Path

import bpy
from PIL import Image, ImageDraw

from arga import bahan as M, bentuk as B
from arga.tokoh import Tokoh
from tokoh import keluarga_cerah as KC, wajah_cerah as WC, wajah_hidup as WH

R = math.radians

WAJAH_RATIH = {"jarak": 0.15, "y": 0.5, "rx": 0.037, "ry": 0.054, "alis": (70, 46, 34, 255), "tebal_alis": 0.011,
               "bulu_mata": True, "y_mulut": 0.67, "lebar_mulut": 0.038, "pipi": (240, 124, 112, 150)}
KULIT_RATIH = "#e9a56a"
SKALA = {"ratih": 1.27, "siluet": 1.18, "muda": 1.22}


# ------------------------------------------------------------------ peci
def peci(t, nama="peci", miring=8.0, warna="#16130f"):
    """Peci hitam beludru di atas kepala. Mengembalikan empty engsel (putar sumbu Y untuk memiringkan)."""
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    engsel = B.kosong(f"{t.nama}_{nama}_engsel", (0, 0.0, atas - 0.02), t.kepala, t.kol)
    m = M.polos(f"{t.nama}_{nama}_beludru", warna, kasar=0.85)
    badan = B.silinder(f"{t.nama}_{nama}", 1.0, 0.17, (0, 0, 0.07), jari_atas=0.93, bahan=m, induk=engsel,
                       koleksi=t.kol, seg=48, tumpul=0.02)
    badan.scale = (kw * 0.56, kd * 0.58, 1.0)
    pita = M.polos(f"{t.nama}_{nama}_pita", "#3a2c22", kasar=0.5)
    lis = B.silinder(f"{t.nama}_{nama}_lis", 1.0, 0.018, (0, 0, -0.005), bahan=pita, induk=engsel, koleksi=t.kol, seg=48)
    lis.scale = (kw * 0.565, kd * 0.585, 1.0)
    engsel.rotation_euler = (0, R(miring), 0)
    return engsel


# ------------------------------------------------------------------ seragam Arga
def _gambar_seragam(folder):
    """Tekstur kemeja putih: kain putih bersih dengan serat tipis, saku dada, dan bordir kecil."""
    S = 1024
    im = Image.new("RGB", (S, S), (244, 244, 240))
    d = ImageDraw.Draw(im)
    for y in range(0, S, 6):
        d.line((0, y, S, y), fill=(236, 236, 231), width=1)
    p = Path(folder) / "kain_seragam_putih.png"
    im.save(p)
    return p


def seragam_arga(arga, folder):
    """Kemeja putih dan celana abu-abu, saku dada kiri, papan nama kecil di dada kanan."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    putih = M.gambar("seragam_putih", _gambar_seragam(folder), kasar=0.7)
    abu = M.polos("seragam_abu", "#6f7477", kasar=0.8)
    for ob in bpy.data.objects:
        if not ob.name.startswith("arga_") or ob.type != "MESH":
            continue
        if ob.name.startswith(("arga_dada", "arga_lengan_baju")):
            ob.data.materials.clear()
            ob.data.materials.append(putih)
        elif ob.name.startswith(("arga_celana", "arga_paha", "arga_betis")):
            ob.data.materials.clear()
            ob.data.materials.append(abu)
    bw, bd, bh = arga.ukuran_badan
    saku_m = M.polos("seragam_saku", "#ebebe6", kasar=0.75)
    saku = B.kotak("arga_saku_dada", (0.12, 0.012, 0.11), (bw * 0.22, -bd / 2 - 0.004, bh * 0.68), 0.004,
                   bahan=saku_m, induk=arga.badan, koleksi=arga.kol)
    B.kotak("arga_papan_nama", (0.1, 0.008, 0.025), (-bw * 0.22, -bd / 2 - 0.003, bh * 0.72), 0.002,
            bahan=M.polos("papan_nama_hitam", "#1d2a33", 0.5), induk=arga.badan, koleksi=arga.kol)
    B.kotak("arga_kerah", (bw * 0.5, bd * 0.6, 0.05), (0, -0.02, bh + 0.0), 0.02, bahan=putih, induk=arga.badan,
            koleksi=arga.kol)
    return saku


# ------------------------------------------------------------------ Bu Ratih
def _kerudung_ratih(t):
    """Kerudung salem yang membingkai wajah, ujungnya jatuh menutup bahu dan dada (bentuk baru)."""
    m = M.polos("ratih_kerudung", "#e59a86", kasar=0.85)
    kw, kd, kh = t.ukuran_kepala
    tengah = kh / 2 + 0.02
    tudung = t.bagian("kerudung", (kw + 0.08, kd + 0.08, kh + 0.13), (0, 0.01, tengah + 0.025), m, tumpul=0.12)
    pemotong = t.bagian("kerudung_lubang", (kw * 0.88, 0.3, kh * 0.82), (0, -kd / 2 - 0.02, tengah - 0.03), m, tumpul=0.1)
    pemotong.hide_render = True
    pemotong.display_type = "WIRE"
    for kol in list(pemotong.users_collection):
        kol.objects.unlink(pemotong)
    t.kol_tg.objects.link(pemotong)
    bol = tudung.modifiers.new("lubang_wajah", "BOOLEAN")
    bol.operation = "DIFFERENCE"
    bol.object = pemotong
    bol.solver = "EXACT"
    tudung.modifiers.move(len(tudung.modifiers) - 1, 1)
    t.bagian("kerudung_dagu", (kw + 0.08, kd + 0.05, 0.13), (0, 0.0, 0.0), m, tumpul=0.06)
    bw, bd, bh = t.ukuran_badan
    t.bagian("kerudung_jatuh", (bw + 0.12, bd + 0.1, 0.34), (0, 0.0, bh - 0.12), m, tumpul=0.09, induk=t.badan, lancip=0.7)
    # bros kecil di bawah dagu
    t.bulat("bros", 0.022, (0.05, -kd / 2 - 0.035, -0.03), M.polos("ratih_bros", "#f3e2b4", 0.3, kilap=0.5))


def _kacamata_bulat(folder, jarak, y):
    S = 3072
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = int(0.011 * S)
    r = int(0.085 * S)
    warna = (120, 74, 46, 255)
    for sisi in (-1, 1):
        cx, cy = int((0.5 + sisi * jarak) * S), int(y * S)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=warna, width=w)
        d.ellipse((cx - r + w, cy - r + w, cx + r - w, cy + r - w), fill=(255, 255, 255, 22))
        # kilau kaca
        d.arc((cx - r + 3 * w, cy - r + 3 * w, cx + r - 3 * w, cy + r - 3 * w), 200, 250, fill=(255, 255, 255, 120), width=w)
    jx0, jx1 = int((0.5 - jarak) * S) + r, int((0.5 + jarak) * S) - r
    d.arc((jx0, int(y * S) - r // 2, jx1, int(y * S) + r // 3), 200, 340, fill=warna, width=w)
    im = im.resize((1024, 1024), Image.LANCZOS)
    p = Path(folder) / "kacamata_ratih.png"
    im.save(p)
    return p


def bu_ratih(folder, kol, kol_tg):
    folder = Path(folder)
    (folder / "wajah_ratih").mkdir(parents=True, exist_ok=True)
    spek = {
        "kulit": KULIT_RATIH,
        "kepala": (0.54, 0.47, 0.49),
        "badan": (0.5, 0.33, 0.46),
        "tinggi_kaki": 0.34,
        "sarung": True,
        "lengan_panjang": True,
        "baju": "#24365c",
        "celana": "#5d5f66",
        "sepatu": "#3b2a20",
        "rambut": _kerudung_ratih,
        "wajah": dict(WAJAH_RATIH),
    }
    t = Tokoh("ratih", spek, folder / "wajah_ratih", kol, kol_tg)
    KC._warna_kulit(t, KULIT_RATIH)
    gambar = WC.buat_semua(folder / "wajah_cerah_ratih", "ratih", dict(WAJAH_RATIH))
    KC._ganti_gambar(t.pipi, gambar["pipi"])
    for k, p in gambar["mata"].items():
        if k in t.lapis_mata:
            KC._ganti_gambar(t.lapis_mata[k], p)
        else:
            t.lapis_mata[k] = t.tempel_wajah(f"mata_{k}", p, 0.005)
    for k, p in gambar["mulut"].items():
        if k in t.lapis_mulut:
            KC._ganti_gambar(t.lapis_mulut[k], p)
        else:
            t.lapis_mulut[k] = t.tempel_wajah(f"mulut_{k}", p, 0.004)
    t.tempel_wajah("kacamata", _kacamata_bulat(folder / "wajah_ratih", WAJAH_RATIH["jarak"], WAJAH_RATIH["y"]), dy=0.008)
    KC._majukan_wajah(t)
    WH.pasang(t, folder, dict(WAJAH_RATIH))
    # kerah putih blus, cincin dan jam tangan
    bw, bd, bh = t.ukuran_badan
    B.kotak("ratih_kerah", (0.16, 0.012, 0.1), (0, -bd / 2 - 0.004, bh * 0.78), 0.01,
            bahan=M.polos("ratih_kerah_putih", "#f4efe6", 0.6), induk=t.badan, koleksi=kol)
    for i in (-1, 1):
        B.kotak(f"ratih_kancing_{i}", (0.022, 0.01, 0.022), (0, -bd / 2 - 0.006, bh * (0.5 + 0.18 * i)), 0.008,
                bahan=M.polos("ratih_kancing", "#e8d9b0", 0.3, kilap=0.4), induk=t.badan, koleksi=kol)
    emas = M.polos("ratih_cincin_emas", "#e7bf55", kasar=0.15, kilap=0.9)
    cincin = B.silinder("ratih_cincin", 0.03, 0.018, (0.035, -0.045, -0.315), bahan=emas, induk=t.bahu["R"],
                        koleksi=kol, seg=24)
    cincin.rotation_euler = (R(90), 0, 0)
    B.bola("ratih_permata", 0.012, (0.035, -0.07, -0.315), (1, 1, 1), M.polos("ratih_permata", "#fdf6e8", 0.05, kilap=1.0),
           t.bahu["R"], kol)
    B.bola("ratih_jam", 0.04, (0, 0, -0.22), (1.15, 1.15, 0.45), M.polos("ratih_jam_kulit", "#6b4026", 0.5), t.bahu["L"], kol)
    t.cincin = cincin
    return t


# ------------------------------------------------------------------ rambut tokoh muda dan siluet
def _rambut_kepang(t, warna="#1d1512", kepang=True, kuncir=False):
    m = M.polos(f"{t.nama}_rambut", warna, kasar=0.55)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    t.bagian("rambut_tudung", (kw * 1.06, kd * 1.06, 0.12), (0, 0.0, atas - 0.03), m, tumpul=0.05)
    t.bagian("rambut_belakang", (kw * 1.06, 0.13, kh * 0.9), (0, kd / 2 - 0.02, atas - kh * 0.45), m, tumpul=0.05)
    for sisi in (-1, 1):
        t.bagian(f"rambut_sisi_{sisi}", (0.06, kd * 0.85, kh * 0.6), (sisi * (kw / 2 + 0.01), 0.03, atas - kh * 0.3), m, tumpul=0.03)
    t.bagian("rambut_poni", (kw * 0.98, 0.06, 0.09), (0, -kd / 2 - 0.005, atas - 0.05), m, tumpul=0.03)
    t.kepang = []
    if kepang:
        for sisi in (-1, 1):
            eng = B.kosong(f"{t.nama}_kepang_{sisi}", (sisi * (kw / 2 + 0.02), 0.06, kh * 0.25), t.kepala, t.kol)
            for i in range(6):
                t.bulat(f"kepang_{sisi}_{i}", 0.05 - i * 0.004, (0, 0, -0.06 * i), m, (1.0, 1.0, 1.15), induk=eng)
            B.bola(f"{t.nama}_ikat_{sisi}", 0.03, (0, 0, -0.36), (1.2, 1.2, 0.8),
                   M.polos(f"{t.nama}_ikat", "#c94a4a", 0.5), eng, t.kol)
            t.kepang.append(eng)
    if kuncir:
        eng = B.kosong(f"{t.nama}_kuncir", (0, kd / 2 + 0.04, atas - 0.12), t.kepala, t.kol)
        B.bola(f"{t.nama}_ikat_kuncir", 0.035, (0, 0, 0), (1, 1, 1), M.polos(f"{t.nama}_ikat_k", "#e0b24a", 0.5), eng, t.kol)
        for i in range(5):
            t.bulat(f"kuncir_{i}", 0.06 - i * 0.006, (0, 0.03 + 0.02 * i, -0.06 * i - 0.04), m, (1.0, 1.0, 1.2), induk=eng)
        t.kepang.append(eng)


def _rambut_pendek(t, warna="#1b1411"):
    m = M.polos(f"{t.nama}_rambut", warna, kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    t.bagian("rambut_tudung", (kw * 1.04, kd * 1.04, 0.09), (0, 0.0, atas - 0.025), m, tumpul=0.04)
    t.bagian("rambut_belakang", (kw * 1.04, 0.11, kh * 0.45), (0, kd / 2 - 0.03, atas - kh * 0.22), m, tumpul=0.04)
    for sisi in (-1, 1):
        t.bagian(f"rambut_samping_{sisi}", (0.06, kd * 0.8, 0.18), (sisi * (kw / 2 + 0.005), 0.03, atas - 0.11), m, tumpul=0.025)


def _sembunyikan_wajah(t):
    for ob in t.kepala.children:
        if any(ob.name.startswith(t.nama + k) for k in ("_pipi", "_mata_", "_mulut_")):
            ob.hide_render = True


def _orang(nama, folder, kol, kol_tg, kulit, baju, celana, rambut, sarung=False, lengan_panjang=False,
           badan=(0.46, 0.3, 0.45), kaki=0.38, sepatu="#2a2420"):
    spek = {
        "kulit": kulit, "kepala": (0.54, 0.46, 0.49), "badan": badan, "tinggi_kaki": kaki,
        "sarung": sarung, "lengan_panjang": lengan_panjang, "celana_panjang": True,
        "baju": baju, "celana": celana, "sepatu": sepatu, "rambut": rambut,
        "wajah": {"jarak": 0.15, "y": 0.5, "rx": 0.036, "ry": 0.05, "alis": (40, 30, 24, 255), "tebal_alis": 0.012,
                  "y_mulut": 0.67, "lebar_mulut": 0.04, "pipi": (230, 120, 100, 90)},
    }
    (Path(folder) / f"wajah_{nama}").mkdir(parents=True, exist_ok=True)
    t = Tokoh(nama, spek, Path(folder) / f"wajah_{nama}", kol, kol_tg)
    _sembunyikan_wajah(t)
    return t


GELAP = "#2b1f18"


def siluet(nama, jenis, folder, kol, kol_tg):
    """Tokoh kilas balik tanpa wajah, berwarna gelap (melawan cahaya matahari sore).
    jenis: 'darto' (berpeci tegak), 'gadis' (berkepang dua), 'abah_muda' (berpeci miring), 'cowok' (berpeci miring)."""
    if jenis == "gadis":
        t = _orang(nama, folder, kol, kol_tg, GELAP, GELAP, GELAP, lambda t: _rambut_kepang(t, GELAP),
                   sarung=True, badan=(0.44, 0.29, 0.44), kaki=0.36)
    else:
        t = _orang(nama, folder, kol, kol_tg, GELAP, GELAP, GELAP, lambda t: _rambut_pendek(t, GELAP))
        t.peci = peci(t, miring=0.0 if jenis == "darto" else 14.0, warna="#120d0a")
    return t


def abah_muda(folder, kol, kol_tg):
    """Abah sekitar 2003, mahasiswa: kemeja kotak-kotak hijau, celana krem, peci miring. Terlihat dari belakang."""
    t = _orang("abah_muda", folder, kol, kol_tg, "#dc9048", "#4f8a63", "#d9c3a0", lambda t: _rambut_pendek(t),
               badan=(0.5, 0.32, 0.46), kaki=0.4)
    t.peci = peci(t, miring=14.0)
    return t


def bunda_muda(folder, kol, kol_tg, rambut="kuncir", warna_baju="#e98a8a"):
    """Bunda muda. rambut='kuncir' (kampus 2003, terlihat dari belakang) atau 'kepang' (1998)."""
    t = _orang("bunda_muda", folder, kol, kol_tg, "#f0ad66", warna_baju, "#3d4a6b",
               lambda t: _rambut_kepang(t, kepang=(rambut == "kepang"), kuncir=(rambut == "kuncir")),
               sarung=True, lengan_panjang=True, badan=(0.44, 0.29, 0.44), kaki=0.36)
    return t


def ayun_rambut(t, f0, f1, kuat=6.0, tempo=0.6, fps=30):
    """Kepang atau kuncir bergoyang pelan tertiup angin santai."""
    for i, e in enumerate(getattr(t, "kepang", [])):
        for f in range(f0, f1 + 1, 2):
            d = f / fps
            e.rotation_euler = (R(kuat * 0.6 * math.sin(d * tempo * 2 * math.pi + i)),
                                R(kuat * math.sin(d * tempo * 1.7 * math.pi + 1.3 * i)), 0)
            e.keyframe_insert("rotation_euler", frame=f)
