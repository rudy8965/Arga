"""Uji suara 28 Des 2026: VoxCPM2 (OpenBMB, Apache-2.0) dengan Voice Design, suara laki-laki, kalimat uji yang sama.
Pemakaian: python voxcpm_uji.py <kode_suara> <keluar>"""
import json, sys, time
from pathlib import Path
import soundfile as sf
from voxcpm import VoxCPM
GAYA = {
    "d1": "A young Indonesian man in his twenties, warm and clear voice, calm storytelling narrator",
    "d2": "An Indonesian teenage boy around fifteen, bright and expressive voice, a little nervous",
    "d3": "An Indonesian man around fifty, warm gentle fatherly voice, slightly husky, relaxed pace",
    "d4": "An Indonesian adult man, deep baritone voice, natural casual conversation",
}
kode, keluar = sys.argv[1], Path(sys.argv[2]); keluar.mkdir(parents=True, exist_ok=True)
kalimat = json.loads(Path("uji_suara/kalimat.json").read_text())
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu")
import torch
for k in kalimat:
    torch.manual_seed(42)
    t = time.time()
    wav = model.generate(text=f"({GAYA[kode]}){k['teks']}", cfg_value=2.0, inference_timesteps=10)
    sf.write(str(keluar / f"voxcpm_{kode}_{k['kode']}.wav"), wav, model.tts_model.sample_rate)
    print(kode, k["kode"], f"{time.time() - t:.0f} dtk", flush=True)
