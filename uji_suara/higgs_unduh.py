"""Unduh Higgs Audio v2 versi 2025 (format yang cocok dengan kode repo boson-ai/higgs-audio).
Sejak April 2026 berkas di Hugging Face diganti ke format transformers, jadi diambil revisi terakhir sebelum 2026."""
from datetime import datetime, timezone
from huggingface_hub import HfApi, snapshot_download
api = HfApi(); batas = datetime(2026, 1, 1, tzinfo=timezone.utc)
for repo, tujuan in (("bosonai/higgs-audio-v2-tokenizer", "/tmp/higgs_tok"), ("bosonai/higgs-audio-v2-generation-3B-base", "/tmp/higgs_model")):
    komit = [c for c in api.list_repo_commits(repo) if c.created_at < batas]   # terbaru dulu
    pilih = komit[0].commit_id
    print("pakai", repo, pilih[:8], komit[0].created_at, komit[0].title)
    snapshot_download(repo, revision=pilih, local_dir=tujuan)
    print(sorted(api.list_repo_files(repo, revision=pilih)))
