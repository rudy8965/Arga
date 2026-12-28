"""Kumpulkan hasil uji: ukur nada dasar tiap suara (laki-laki kira-kira di bawah 165 Hz), gabungkan tiga kalimat
(narator, Arga, Abah) per suara jadi satu MP3, dan tulis daftar.txt."""
import subprocess, sys
from pathlib import Path
import numpy as np
SR = 16000
masuk = Path(sys.argv[1]); keluar = Path(sys.argv[2]); keluar.mkdir(parents=True, exist_ok=True)


def baca(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def nada(x):
    f = []
    for i in range(0, len(x) - 1024, 512):
        w = x[i:i + 1024]
        if np.sqrt((w ** 2).mean()) < 0.02: continue
        w = w - w.mean(); ac = np.correlate(w, w, "full")[1023:]
        lo, hi = SR // 400, SR // 70; k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.3 * ac[0]: f.append(SR / k)
    return float(np.median(f)) if f else 0.0


hasil = {}
for p in sorted(masuk.rglob("*.wav")):
    suara, kode = p.stem.rsplit("_", 1); hasil.setdefault(suara, {})[kode] = (p, nada(baca(p)))
baris = []
for suara, d in sorted(hasil.items()):
    hz = float(np.median([v[1] for v in d.values()])); lk = "laki-laki" if 0 < hz < 165 else "perempuan atau tidak jelas"
    baris.append(f"{suara}: {hz:.0f} Hz ({lk}), {len(d)} kalimat")
    daftar = [str(d[k][0]) for k in sorted(d)]; n = len(daftar)
    args = sum((["-i", f] for f in daftar), [])
    filt = "".join(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur=0.5[p{i}];" for i in range(n))
    filt += "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", filt, "-map", "[o]", "-b:a", "160k", str(keluar / f"{suara}.mp3")])
(keluar / "daftar.txt").write_text("\n".join(baris) + "\n"); print("\n".join(baris))
