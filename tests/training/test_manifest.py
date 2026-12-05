from pathlib import Path

import pytest

from training.data.manifest import (
    TEST_ONLY_BANKS,
    TRAIN_BANKS,
    ManifestError,
    SplitFile,
    build_manifest,
    load_manifest,
    select,
    upload_files,
    write_manifest,
)


def _setup(tmp_path):
    ud = tmp_path / "ud"
    for rel in (
        "UD_Turkish-BOUN/tr_boun-ud-train.conllu",
        "UD_Turkish-BOUN/tr_boun-ud-dev.conllu",
        "UD_Turkish-BOUN/tr_boun-ud-test.conllu",
        "UD_Turkish-BOUN/not-to-release/x.conllu",
        "UD_Turkish-IMST/tr_imst-ud-dev.conllu",
        "UD_Turkish-GB/tr_gb-ud-test.conllu",
    ):
        p = ud / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# {rel}\n", encoding="utf-8")
    mpath = tmp_path / "manifest.json"
    write_manifest(mpath, ud, tmp_path)
    return ud, mpath


def test_build_manifest_lists_only_ud_splits_of_known_banks_sorted(tmp_path):
    ud, _ = _setup(tmp_path)
    m = build_manifest(ud, tmp_path)
    assert [(f["bank"], f["split"]) for f in m["files"]] == [
        ("BOUN", "dev"), ("BOUN", "test"), ("BOUN", "train"), ("GB", "test")]
    assert m["files"][0]["path"] == "ud/UD_Turkish-BOUN/tr_boun-ud-dev.conllu"
    assert m["ud_version"] == "2.18"


def test_load_manifest_hash_mismatch_raises(tmp_path):
    ud, mpath = _setup(tmp_path)
    with (ud / "UD_Turkish-BOUN/tr_boun-ud-dev.conllu").open("a") as f:
        f.write("x")
    with pytest.raises(ManifestError, match="sha256"):
        load_manifest(mpath, tmp_path)


def test_load_manifest_missing_file_raises(tmp_path):
    ud, mpath = _setup(tmp_path)
    (ud / "UD_Turkish-GB/tr_gb-ud-test.conllu").unlink()
    with pytest.raises(ManifestError, match="missing"):
        load_manifest(mpath, tmp_path)


def test_select_filters_by_bank_and_split(tmp_path):
    _, mpath = _setup(tmp_path)
    files = load_manifest(mpath, tmp_path)
    assert [(f.bank, f.split) for f in select(files, banks=["BOUN"], splits=["dev"])] == [("BOUN", "dev")]
    assert select(files) == files


def test_upload_files_only_train_banks_train_dev():
    files = [SplitFile(b, s, Path(f"{b}-{s}"), "0") for b in TRAIN_BANKS for s in ("train", "dev", "test")]
    files += [SplitFile(b, "test", Path(b), "0") for b in TEST_ONLY_BANKS]
    picked = upload_files(files)
    assert len(picked) == 12
    assert {f.split for f in picked} == {"train", "dev"}
    assert not {f.bank for f in picked} & {"GB", "PUD", "TueCL", "IMST"}
