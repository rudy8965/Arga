"""Rakit 'Surat di Saku Seragam' jadi MP4: subtitle gaya Arga (potongan pendek 2-3 kata, Oswald Bold kapital,
putih dengan bayangan gelap, kalimat tokoh diberi label nama dan warna khas tokoh), kilas balik sepia,
dan suara (VO + suara latar).

Pakai: python -m video.surat_seragam.rakit --mutu video [--sumber folder_frame] [--keluar file.mp4]
Frame dibaca dari build/surat_seragam/frame_<mutu> (nama 0001.png dst.), atau dari potongan MP4 di --sumber.
"""
import argparse
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import adegan as A
from . import suara_latar

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"
PUTIH = (255, 255, 255)
GELAP = (18, 12, 8)
BATAS_LEBAR = 0.76
WARNA = {
    None: (PUTIH, None, None),
    "ARGA": (PUTIH, (255, 255, 255), (20, 20, 20)),
    "BUNDA": ((255, 150, 190), (255, 120, 170), PUTIH),
    "KAK NAYLA": ((190, 170, 255), (150, 125, 240), PUTIH),
    "ABAH": ((255, 214, 10), (255, 200, 0), (20, 20, 20)),
}

# (kalimat, mulai, selesai, teks, pembicara). mulai/selesai: None = awal/akhir kalimat, angka = detik di VO.
# "kataku" (11) dan "goda Kak Nayla" (24) tidak terdengar di VO kedua, jadi tidak ditampilkan.
TT = A.TITIK
SUB = [
    (1, None, None, "Minggu lalu, seragam sekolahku robek kena paku.", None),
    (2, None, None, "Jadi Bunda memberiku seragam lama Abah dari lemari. Dulu, sekolah kami sama.", None),
    (3, None, None, "Pagi ini, Bunda mencuci seragam itu.", None),
    (4, None, None, "Dari saku dadanya, jatuh selembar kertas kecil yang terlipat empat.", None),
    (5, None, None, "Bunda membukanya.", None),
    (6, None, TT["kutip_6"], "Lalu Bunda memanggil dengan suara paling tenang di dunia.", None),
    (6, TT["kutip_6"], None, "Arga, sini sebentar.", "BUNDA"),
    (7, None, None, "Aku tahu, suara tenang Bunda itu yang paling berbahaya.", None),
    (8, None, None, "Kak Nayla ikut datang, seperti mencium ada berita besar.", None),
    (9, None, 31.8, "Bunda mengangkat kertas itu. Di atasnya tertulis:", None),
    (9, 31.8, None, "Untuk gadis berkepang dua di kelas sebelah.", None),
    (10, None, TT["kutip_10"], "Kak Nayla menutup mulut.", None),
    (10, TT["kutip_10"], None, "Arga punya pacar!", "KAK NAYLA"),
    (11, None, None, "Bukan punyaku!", "ARGA"),
    (12, None, None, "Kak Nayla merebut kertas itu dan membacanya keras-keras.", None),
    (13, None, None, "Kalau kamu mau, tunggu aku di bawah pohon jambu, sepulang sekolah.", "KAK NAYLA"),
    (14, None, None, "Kak Nayla menahan tawa. Aku ingin menghilang ke dalam mesin cuci.", None),
    (15, None, None, "Lalu Bunda menunjuk tulisan kecil di pojok kertas.", None),
    (16, None, None, "Ada tahunnya: 1998.", None),
    (17, None, None, "Kami bertiga terdiam.", None),
    (18, None, None, "Tahun itu, aku belum lahir.", None),
    (19, None, None, "Pelan-pelan, Bunda tersenyum. Dulu, Bunda juga berkepang dua.", None),
    (20, None, TT["kutip_20"], "Pipinya memerah.", None),
    (20, TT["kutip_20"], None, "Jadi ini surat dari Abah... untuk Bunda.", "BUNDA"),
    (21, None, None, "Tepat saat itu, pintu depan terbuka. Abah pulang dari pasar.", None),
    (22, None, None, "Abah melihat kertas di tangan Bunda.", None),
    (23, None, None, "Kantong belanjanya jatuh. Tomat menggelinding ke kaki kami.", None),
    (24, None, None, "Abah romantis juga ya, dulu,", "KAK NAYLA"),
    (25, None, None, "Tapi Abah tidak tersenyum. Abah menelan ludah.", None),
    (26, None, None, "Bunda membaca suratnya sekali lagi, lalu menatap Abah.", None),
    (27, None, None, "Tapi Bah... kok surat ini tidak pernah sampai ke Bunda?", "BUNDA"),
    (28, None, None, "Abah membuka mulut. Lalu menutupnya lagi.", None),
]


def _detik(n, t, ujung):
    a, b = A.KALIMAT[n]
    return (a if ujung == 0 else b) if t is None else t


def _potong(teks):
    """Pecah kalimat jadi potongan pendek (maks 3 kata / 20 huruf)."""
    hasil, kini = [], []
    for k in teks.replace('"', "").split():
        calon = " ".join(kini + [k])
        if kini and (len(kini) >= 3 or len(calon) > 20):
            hasil.append(" ".join(kini))
            kini = [k]
        else:
            kini.append(k)
    if kini:
        hasil.append(" ".join(kini))
    rapi = []
    for h in hasil:
        if rapi and len(h.split()) == 1 and len(rapi[-1]) + len(h) < 22 and len(rapi[-1].split()) < 3:
            rapi[-1] = rapi[-1] + " " + h
        else:
            rapi.append(h)
    return rapi


def _jadwal():
    out = []
    for i, (n, t0, t1, teks, siapa) in enumerate(SUB):
        f0 = A.F(_detik(n, t0, 0))
        if i + 1 < len(SUB):
            m, q0 = SUB[i + 1][0], SUB[i + 1][1]
            batas = A.F(_detik(m, q0, 0)) - 1
        else:
            batas = A.AKHIR
        f_ucap = A.F(_detik(n, t1, 1))
        pot = _potong(teks)
        bobot = [len(p) + 4 for p in pot]
        tot = sum(bobot)
        a = f0
        for j, (p, w) in enumerate(zip(pot, bobot)):
            b = batas if j == len(pot) - 1 else a + max(8, round((f_ucap - f0 + 1) * w / tot)) - 1
            out.append((a, min(b, batas), p.upper(), siapa))
            a = b + 1
    return out


JADWAL = _jadwal()


def tulis_subtitle(im, teks, siapa=None):
    w, h = im.size
    warna, warna_label, huruf_label = WARNA[siapa]
    cx, cy = w / 2, h * 0.66
    f = ImageFont.truetype(str(FONT), int(w * 0.068))
    d = ImageDraw.Draw(im)
    tepi = max(1, int(f.size * 0.04))
    while True:
        kotak = d.textbbox((cx, cy), teks, font=f, anchor="mm", stroke_width=tepi)
        if kotak[2] - kotak[0] <= w * BATAS_LEBAR or f.size <= 10:
            break
        f = ImageFont.truetype(str(FONT), f.size - 2)
    bayang = Image.new("L", im.size, 0)
    ImageDraw.Draw(bayang).text((cx, cy + f.size * 0.06), teks, font=f, fill=190, anchor="mm",
                               stroke_width=max(2, int(f.size * 0.09)), stroke_fill=190)
    bayang = bayang.filter(ImageFilter.GaussianBlur(max(2, f.size * 0.07)))
    im.paste(Image.new("RGB", im.size, GELAP), (0, 0), bayang)
    d = ImageDraw.Draw(im)
    if siapa:
        fl = ImageFont.truetype(str(FONT), int(f.size * 0.5))
        lk = d.textbbox((0, 0), siapa, font=fl, anchor="mm")
        lw, lh = lk[2] - lk[0], lk[3] - lk[1]
        px, py = fl.size * 0.55, fl.size * 0.3
        ly = kotak[1] - py - lh / 2 - f.size * 0.18
        d.rounded_rectangle((cx - lw / 2 - px, ly - lh / 2 - py, cx + lw / 2 + px, ly + lh / 2 + py),
                            radius=int(fl.size * 0.35), fill=warna_label)
        d.text((cx, ly), siapa, font=fl, fill=huruf_label, anchor="mm")
    d.text((cx, cy), teks, font=f, fill=warna, anchor="mm", stroke_width=tepi, stroke_fill=GELAP)
    return im


def subtitle_pada(frame):
    for a, b, t, siapa in JADWAL:
        if a <= frame <= b:
            return t, siapa
    return None


def sepia(im, kuat):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    abu = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    s = np.stack([abu * 1.07 + 0.05, abu * 0.86 + 0.03, abu * 0.62], axis=-1)
    h, w = abu.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    pinggir = np.clip(1.0 - 0.45 * (r - 0.55).clip(0) ** 1.3, 0.45, 1)[..., None]
    hasil = a * (1 - kuat) + s * pinggir * kuat
    return Image.fromarray((np.clip(hasil, 0, 1) * 255).astype(np.uint8))


def kuat_sepia(f):
    for f0, f1 in A.KILAS_BALIK:
        if f0 <= f <= f1:
            return min(1.0, (f - f0 + 1) / 4, (f1 - f + 1) / 4)
    return 0.0


def pudar_hitam(im, f):
    """Layar memudar ke hitam setelah Abah terpaku, lalu tulisan BERSAMBUNG muncul pelan."""
    if f < A.PUDAR0:
        return im
    k = min(1.0, (f - A.PUDAR0) / max(1, A.PUDAR1 - A.PUDAR0))
    k = k * k * (3 - 2 * k)
    im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), k)
    a = min(1.0, max(0.0, (f - (A.PUDAR1 - 6)) / 15))
    if a <= 0:
        return im
    w, h = im.size
    f_ = ImageFont.truetype(str(FONT), int(w * 0.085))
    lapis = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lapis)
    d.text((w / 2, h / 2), "BERSAMBUNG", font=f_, fill=(255, 255, 255, int(255 * a)), anchor="mm")
    garis = int(w * 0.16 * a)
    y = h / 2 + f_.size * 0.75
    d.rounded_rectangle((w / 2 - garis, y - 3, w / 2 + garis, y + 3), radius=3, fill=(255, 196, 90, int(255 * a)))
    im = im.convert("RGBA")
    im.alpha_composite(lapis)
    return im.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="video")
    ap.add_argument("--sumber", default=None, help="folder frame PNG (bawaan build/surat_seragam/frame_<mutu>)")
    ap.add_argument("--keluar", default=None)
    ap.add_argument("--ukuran", default="1080x1920", help="ukuran akhir video")
    a = ap.parse_args()
    kerja = AKAR / "build" / "surat_seragam"
    kerja.mkdir(parents=True, exist_ok=True)
    sumber = Path(a.sumber) if a.sumber else kerja / f"frame_{a.mutu}"
    hasil = kerja / "frame_rakit"
    if hasil.exists():
        shutil.rmtree(hasil)
    hasil.mkdir(parents=True)
    W, H = (int(x) for x in a.ukuran.split("x"))
    lalu = None
    for f in range(1, A.AKHIR_VIDEO + 1):
        p = sumber / f"{f:04d}.png"
        if p.exists():
            lalu = p
        elif lalu is None:
            continue
        im = Image.open(lalu).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        k = kuat_sepia(f)
        if k:
            im = sepia(im, k)
        t = subtitle_pada(f)
        if t and f < A.PUDAR0:
            tulis_subtitle(im, *t)
        im = pudar_hitam(im, f)
        im.save(hasil / f"{f:04d}.png")
    wav = suara_latar.buat(kerja / "suara.wav", A, A._vo())
    keluar = Path(a.keluar) if a.keluar else kerja / "surat_seragam.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(A.FPS), "-i", str(hasil / "%04d.png"),
        "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(keluar),
    ], check=True)
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
