"""Modal app for selector training: data volume upload and a GPU smoke run."""

import modal

app = modal.App("tlf-selector")
volume = modal.Volume.from_name("tlf-selector-data", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install_from_requirements("requirements-training.txt")
    .add_local_python_source("training")
)

ELECTRA_ID = "dbmdz/electra-small-turkish-cased-discriminator"
ELECTRA_REVISION = "6e0249165ebce3a4c15aae466387cb2127a7f076"


@app.local_entrypoint()
def upload() -> None:
    # Imported here: the manifest reads plan/data, which only exists locally.
    from training.data.examples import EXAMPLES_DIR
    from training.data.manifest import REPO_ROOT, load_manifest, upload_files

    files = upload_files(load_manifest())  # load_manifest verifies sha256
    with volume.batch_upload(force=True) as batch:
        for f in files:
            batch.put_file(REPO_ROOT / f.path, f"ud-2.18/{f.bank}/{f.path.name}")
        for split in ("train", "dev"):
            batch.put_file(EXAMPLES_DIR / f"examples_{split}.jsonl.gz", f"examples/examples_{split}.jsonl.gz")
    print(f"uploaded {len(files)} files and 2 example files")


@app.function(gpu="T4", image=image, volumes={"/data": volume})
def smoke_remote() -> tuple[str, list[int]]:
    import torch
    from transformers import AutoModel, AutoTokenizer

    conllu = "/data/ud-2.18/BOUN/tr_boun-ud-dev.conllu"
    with open(conllu, encoding="utf-8") as fh:
        text = next(line[len("# text = "):].strip() for line in fh if line.startswith("# text = "))
    tok = AutoTokenizer.from_pretrained(ELECTRA_ID, revision=ELECTRA_REVISION)
    model = AutoModel.from_pretrained(ELECTRA_ID, revision=ELECTRA_REVISION).to("cuda").eval()
    batch = tok(text, return_tensors="pt").to("cuda")
    with torch.no_grad():
        hidden = model(**batch).last_hidden_state
    return torch.cuda.get_device_name(), list(hidden.shape)


@app.local_entrypoint()
def smoke() -> None:
    print(smoke_remote.remote())


@app.function(gpu="T4", image=image, volumes={"/data": volume}, timeout=6 * 3600)
def train_remote(recipe: str, seed: int, overrides: list[str]) -> dict:
    from pathlib import Path

    from training.train.loop import RECIPES, apply_overrides, train

    run_name = recipe + ("+" + "+".join(overrides) if overrides else "")
    out_dir = Path(f"/data/runs/{run_name}/seed{seed}")
    metrics = train(apply_overrides(RECIPES[recipe], overrides), seed, Path("/data/examples"), out_dir)
    volume.commit()
    return metrics


@app.local_entrypoint()
def train(recipe: str, seed: int = 0, override: str = "") -> None:
    # Why: .remote() ties the call to this client; a closed laptop cancels it even with --detach.
    # spawn() detaches the call; metrics land in the Volume (metrics.json).
    call = train_remote.spawn(recipe, seed, [o for o in override.split(",") if o])
    print("spawned", call.object_id)
