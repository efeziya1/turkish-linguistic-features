"""sha256-checked manifest of the UD 2.18 split files every training script reads."""

import argparse
import hashlib
import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = REPO_ROOT / "training/data/manifest.json"
UD_DIR = REPO_ROOT / "plan/data/raw/ud-2.18"
UD_VERSION = "2.18"
TRAIN_BANKS = ("BOUN", "Penn", "Kenet", "Tourism", "FrameNet", "Atis")
TEST_ONLY_BANKS = ("GB", "PUD", "TueCL")
MODAL_UPLOAD_SPLITS = ("train", "dev")


@dataclass(frozen=True)
class SplitFile:
    bank: str
    split: Literal["train", "dev", "test"]
    path: Path  # relative to the repo root
    sha256: str


class ManifestError(Exception):
    pass


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_manifest(ud_dir: Path = UD_DIR, root: Path = REPO_ROOT) -> dict[str, Any]:
    files = []
    for bank in sorted(TRAIN_BANKS + TEST_ONLY_BANKS):
        for split in ("dev", "test", "train"):
            for p in sorted((ud_dir / f"UD_Turkish-{bank}").glob(f"*-ud-{split}.conllu")):
                files.append({"bank": bank, "split": split,
                              "path": p.relative_to(root).as_posix(), "sha256": _sha256(p)})
    return {"ud_version": UD_VERSION, "files": files}


def load_manifest(manifest: Path = MANIFEST, root: Path = REPO_ROOT) -> list[SplitFile]:
    out = []
    for e in json.loads(manifest.read_text(encoding="utf-8"))["files"]:
        path = Path(e["path"])
        if not (root / path).is_file():
            raise ManifestError(f"missing: {path}")
        if _sha256(root / path) != e["sha256"]:
            raise ManifestError(f"sha256 mismatch: {path}")
        out.append(SplitFile(e["bank"], cast(Any, e["split"]), path, e["sha256"]))
    return out


def select(files: list[SplitFile], *, banks: Iterable[str] | None = None,
           splits: Iterable[str] | None = None) -> list[SplitFile]:
    b = None if banks is None else set(banks)
    s = None if splits is None else set(splits)
    return [f for f in files if (b is None or f.bank in b) and (s is None or f.split in s)]


def upload_files(files: list[SplitFile]) -> list[SplitFile]:
    """Files that may leave plan/: train and dev of the training banks only."""
    return select(files, banks=TRAIN_BANKS, splits=MODAL_UPLOAD_SPLITS)


def write_manifest(path: Path = MANIFEST, ud_dir: Path = UD_DIR, root: Path = REPO_ROOT) -> None:
    path.write_text(json.dumps(build_manifest(ud_dir, root), indent=1, ensure_ascii=False) + "\n",
                    encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", required=True)
    ap.parse_args()
    write_manifest()
