"""Uji suara Zonos v0.1 (Zyphra, Apache 2.0) bahasa Indonesia di CPU, tanpa suara acuan: tiap seed memberi suara acak."""
import json, sys, time
from pathlib import Path
import torch, soundfile as sf
from zonos.model import Zonos
from zonos.conditioning import make_cond_dict

seed = int(sys.argv[1]); keluar = Path(sys.argv[2]); keluar.mkdir(parents=True, exist_ok=True)
kal = json.loads((Path(__file__).parent / "kalimat.json").read_text())
model = Zonos.from_pretrained("Zyphra/Zonos-v0.1-transformer", device="cpu")
for k in kal:
    torch.manual_seed(seed); t0 = time.time()
    try:
        cond = make_cond_dict(text=k["teks"], speaker=None, language="id", unconditional_keys={"speaker", "emotion"})
    except TypeError:
        cond = make_cond_dict(text=k["teks"], language="id")
    codes = model.generate(model.prepare_conditioning(cond), progress_bar=False)
    wav = model.autoencoder.decode(codes).cpu()
    sf.write(str(keluar / f"zonos_s{seed}_{k['kode']}.wav"), wav[0].squeeze(0).numpy(), model.autoencoder.sampling_rate)
    print(seed, k["kode"], f"{time.time() - t0:.0f} dtk", flush=True)
