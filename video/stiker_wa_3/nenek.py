"""Tokoh baru: Nenek (ibu Abah, sekitar 75 tahun, tinggal sendirian di kampung). Dibuat baru dengan gaya
keluarga_cerah (kepala balok, wajah gambar) memakai perakit arga/tokoh.py; bukan modifikasi tokoh lain.

Badan kecil sedikit bungkuk (bungkuk diatur di adegan dengan condong), rambut putih disanggul dengan tusuk konde
kayu, kerudung tipis krem yang disampirkan di belakang kepala dan bahu, kacamata baca tebal bergagang cokelat yang
melorot di hidung, keriput di dahi, sudut mata dan pipi, kebaya katun hijau pucat bermotif bunga kecil, kain batik
cokelat, sandal jepit cokelat.

Pakai:
    nenek = buat(folder, kol, kol_tg)
    nenek.taruh(x, y, 0, putar, SKALA)
    WH.pasang(nenek, folder, WAJAH)
    pasang_keriput(nenek, folder)        # sesudah WH.pasang, supaya ikut dimajukan
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from arga import bahan as M
from arga import bentuk as B
from arga.tokoh import Tokoh
from tokoh import wajah_cerah as WC

R = math.radians
SKALA = 1.12          # lebih kecil dari Bunda (1.28) dan anak-anak (1.22)
KULIT = "#e0a26a"
WAJAH = {"jarak": 0.15, "y": 0.5, "rx": 0.034, "ry": 0.046, "alis": (214, 208, 200, 255), "tebal_alis": 0.016,
         "keriput": True, "warna_keriput": (150, 86, 50, 190), "y_mulut": 0.685, "lebar_mulut": 0.05,
         "pipi": (240, 128, 112, 150), "geser_pipi": 0.05}
UK = 1024


def _kanvas():
    return Image.new("RGBA", (UK * 2, UK * 2), (0, 0, 0, 0))


def _p(x, y):
    return (x * UK * 2, y * UK * 2)


def _garis(d, titik, lebar, warna):
    d.line([_p(*t) for t in titik], fill=warna, width=max(1, int(lebar * UK * 2)), joint="curve")
    for t in (titik[0], titik[-1]):
        r = lebar * UK
        x, y = _p(*t)
        d.ellipse((x - r, y - r, x + r, y + r), fill=warna)


def _busur(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def gambar_keriput(path):
    """Keriput dahi (tiga garis melengkung), kantung mata, garis senyum di pipi, dua bintik usia."""
    im = _kanvas()
    d = ImageDraw.Draw(im)
    c = (150, 84, 48, 150)
    c2 = (150, 84, 48, 110)
    for i, (y, lb) in enumerate(((0.33, 0.17), (0.365, 0.2), (0.4, 0.15))):
        _garis(d, _busur(0.5, y + 0.05, lb, 0.05, 200, 340), 0.006 if i != 1 else 0.007, c)
    for s in (-1, 1):
        cx = 0.5 + s * 0.15
        _garis(d, _busur(cx, 0.545, 0.04, 0.016, 20, 160), 0.005, c2)          # kantung mata
        _garis(d, [(0.5 + s * 0.085, 0.6), (0.5 + s * 0.1, 0.66), (0.5 + s * 0.085, 0.715)], 0.006, c2)   # garis senyum
    for x, y, r in ((0.32, 0.62, 0.008), (0.69, 0.43, 0.006)):
        xx, yy = _p(x, y)
        d.ellipse((xx - r * UK * 2, yy - r * UK * 2, xx + r * UK * 2, yy + r * UK * 2), fill=(140, 82, 46, 120))
    im = im.filter(ImageFilter.GaussianBlur(1.5)).resize((UK, UK), Image.LANCZOS)
    im.save(path)
    return path


def gambar_kacamata(path):
    """Kacamata baca tebal bergagang cokelat, lensa bulat-kotak besar sedikit di bawah mata (melorot ke hidung)."""
    im = _kanvas()
    d = ImageDraw.Draw(im)
    bingkai = (96, 56, 30, 255)
    y = 0.535
    for s in (-1, 1):
        cx = 0.5 + s * 0.15
        x0, y0 = _p(cx - 0.085, y - 0.06)
        x1, y1 = _p(cx + 0.085, y + 0.065)
        d.rounded_rectangle((x0, y0, x1, y1), int(0.05 * UK * 2), fill=(230, 240, 250, 46), outline=bingkai, width=int(0.018 * UK * 2))
        # kilau lensa
        kx, ky = _p(cx - 0.04, y - 0.03)
        d.line((kx, ky, kx + 0.03 * UK * 2, ky - 0.012 * UK * 2), fill=(255, 255, 255, 150), width=int(0.008 * UK * 2))
        # gagang ke samping kepala
        _garis(d, [(cx + s * 0.085, y - 0.03), (cx + s * 0.13, y - 0.045)], 0.014, bingkai)
    _garis(d, _busur(0.5, y - 0.005, 0.066, 0.025, 200, 340), 0.014, bingkai)     # jembatan hidung
    im = im.resize((UK, UK), Image.LANCZOS)
    im.save(path)
    return path


def rambut_nenek(t):
    """Rambut putih disisir ke belakang, sanggul bulat dengan tusuk konde kayu, kerudung tipis krem disampirkan."""
    putih = M.polos("nenek_rambut", "#e9e6e0", kasar=0.55)
    abu = M.polos("nenek_rambut_abu", "#c9c4bc", kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    t.bagian("rambut_tudung", (kw * 1.04, kd * 1.04, 0.085), (0, 0.01, atas - 0.03), putih, tumpul=0.04)
    t.bagian("rambut_belakang", (kw * 1.04, 0.1, kh * 0.62), (0, kd / 2 - 0.03, atas - kh * 0.3), abu, tumpul=0.04)
    for sisi in (-1, 1):
        t.bagian(f"rambut_samping_{sisi}", (0.05, kd * 0.72, 0.2), (sisi * (kw / 2 + 0.004), 0.05, atas - 0.13), putih, tumpul=0.022)
    # garis sisiran: tiga lajur tipis di atas kepala
    for i in (-1, 0, 1):
        ob = t.bagian(f"rambut_sisir_{i}", (0.025, kd * 0.9, 0.02), (i * 0.11, 0.02, atas + 0.012), abu, tumpul=0.008)
        ob.rotation_euler = (0, 0, 0)
    t.bulat("sanggul", 0.1, (0, kd / 2 + 0.07, atas - 0.1), putih, (1.15, 0.85, 0.95))
    t.bulat("sanggul_ikat", 0.06, (0, kd / 2 + 0.015, atas - 0.11), abu, (1.4, 0.7, 0.8))
    kayu = M.polos("nenek_konde", "#7a4a26", kasar=0.4)
    tusuk = B.silinder("nenek_tusuk_konde", 0.011, 0.32, (0.0, kd / 2 + 0.09, atas - 0.08), bahan=kayu, induk=t.kepala, koleksi=t.kol, seg=10)
    tusuk.rotation_euler = (0, R(72), R(10))
    B.bola("nenek_tusuk_ujung", 0.022, (0.155, kd / 2 + 0.12, atas - 0.03), (1, 1, 1), kayu, t.kepala, t.kol, seg=12)
    # kerudung tipis krem: kain di belakang kepala (di bawah sanggul) yang turun ke bahu dan dada
    kain = M.polos("nenek_kerudung", "#efe4cc", kasar=0.85)
    pb = kain.node_tree.nodes["Principled BSDF"]
    pb.inputs["Transmission Weight"].default_value = 0.2
    pb.inputs["Subsurface Weight"].default_value = 0.15 if "Subsurface Weight" in pb.inputs else 0.0
    ob = t.bagian("kerudung_kepala", (kw * 1.08, 0.06, kh * 0.4), (0, kd / 2 + 0.02, atas - kh * 0.72), kain, tumpul=0.03)
    ob.rotation_euler = (R(-8), 0, 0)
    bw, bd, bh = t.ukuran_badan
    t.kerudung_ujung = []
    for sisi in (-1, 1):
        ob = t.bagian(f"kerudung_bahu_{sisi}", (0.16, bd + 0.06, 0.07), (sisi * (bw / 2 - 0.02), 0.0, bh + 0.02), kain, tumpul=0.03,
                      induk=t.badan)
        ujung = t.bagian(f"kerudung_ujung_{sisi}", (0.15, 0.04, bh * 0.75), (sisi * (bw / 2 - 0.04), -bd / 2 - 0.03, bh * 0.62), kain,
                         tumpul=0.02, induk=t.badan, lancip=0.85)
        t.kerudung_ujung.append(ujung)


def aksesori_nenek(t):
    # kancing kebaya kecil dan bros di dada, gelang kayu
    bw, bd, bh = t.ukuran_badan
    emas = M.polos("nenek_bros", "#d4a84a", kasar=0.3, kilap=0.6)
    t.bulat("bros", 0.025, (0, -bd / 2 - 0.012, bh * 0.82), emas, (1, 0.5, 1), induk=t.badan)
    for i in range(3):
        t.bulat(f"kancing_{i}", 0.012, (0, -bd / 2 - 0.01, bh * (0.6 - i * 0.18)), M.polos("nenek_kancing", "#f6f0e2", 0.4), (1, 0.5, 1),
                induk=t.badan)
    t.bulat("gelang", 0.05, (0, 0, -0.24), M.polos("nenek_gelang", "#6a3e22", 0.4), (1.1, 1.1, 0.35), induk=t.bahu["L"])


def buat(folder, kol, kol_tg, tx):
    """tx: dict tekstur dari tekstur.semua() (kebaya, batik)."""
    folder = Path(folder)
    spek = {
        "kulit": KULIT,
        "kepala": (0.52, 0.45, 0.47),
        "badan": (0.43, 0.3, 0.42),
        "lancip_badan": 0.9,
        "tinggi_kaki": 0.28,
        "sarung": True,
        "lengan_panjang": True,
        "baju": lambda t: M.gambar("nenek_kebaya", tx["kebaya"], kasar=0.85),
        "celana": lambda t: M.gambar("nenek_kain", tx["batik"], kasar=0.85),
        "sepatu": "#6a4630",
        "rambut": rambut_nenek,
        "aksesori": aksesori_nenek,
        "wajah": dict(WAJAH),
    }
    t = Tokoh("nenek", spek, folder / "wajah_nenek", kol, kol_tg)
    # wajah gaya cerah (mata mengilap, alis putih tipis, keriput di sudut mata)
    gambar = WC.buat_semua(folder / "wajah_cerah", "nenek", dict(WAJAH))
    for n in t.pipi.active_material.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = __import__("bpy").data.images.load(str(gambar["pipi"]), check_existing=True)
    kw, kd, kh = t.ukuran_kepala
    tonjol = kd * (spek.get("lancip_kepala", 1.04) - 1.0) / 2
    for ob in t.kepala.children:
        if any(ob.name.startswith("nenek" + k) for k in ("_pipi", "_mata_", "_mulut_")):
            ob.location.y -= tonjol + 0.003
    return t


def pasang_keriput(t, folder):
    """Keriput dan kacamata baca, dipasang setelah WH.pasang (jarak lapisan: pipi 2 mm, keriput 3 mm, mulut 4,5 mm,
    mata 5,5 mm, alis 6,2 mm, kacamata 9 mm, semua ditambah tonjolan kepala)."""
    folder = Path(folder) / "wajah_nenek"
    folder.mkdir(parents=True, exist_ok=True)
    kw, kd, kh = t.ukuran_kepala
    maju = kd * (t.spek.get("lancip_kepala", 1.04) - 1.0) / 2 + 0.003
    k = t.tempel_wajah("keriput", gambar_keriput(folder / "nenek_keriput.png"), 0.003)
    k.location.y -= maju
    kc = t.tempel_wajah("kacamata", gambar_kacamata(folder / "nenek_kacamata.png"), 0.009)
    kc.location.y -= maju
    t.kacamata = kc
    return k, kc
