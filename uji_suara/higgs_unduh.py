"""Unduh Higgs Audio v2 versi awal (format yang cocok dengan kode repo boson-ai/higgs-audio).
Konfigurasi tokenizer di Hugging Face sudah diganti ke format baru, jadi diambil revisi paling awal yang masih punya model.pth."""
from huggingface_hub import HfApi, snapshot_download
api = HfApi()
for repo, tujuan, wajib in (("bosonai/higgs-audio-v2-tokenizer", "/tmp/higgs_tok", "model.pth"),
                            ("bosonai/higgs-audio-v2-generation-3B-base", "/tmp/higgs_model", "config.json")):
    komit = list(api.list_repo_commits(repo))   # terbaru dulu
    for c in komit: print(repo, c.commit_id[:8], c.created_at, c.title)
    pilih = None
    for c in reversed(komit):                   # dari paling awal
        if wajib in api.list_repo_files(repo, revision=c.commit_id):
            pilih = c.commit_id; break
    print("pakai", repo, pilih)
    snapshot_download(repo, revision=pilih, local_dir=tujuan)
