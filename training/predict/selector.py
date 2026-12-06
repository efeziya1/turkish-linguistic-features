"""Model selector for the shared evaluation (spec 4.6): picks one reading per word."""

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import torch
from transformers import AutoTokenizer

from training.data.examples import (
    Collator,
    SentenceExample,
    Vocab,
    WordExample,
    cand_tags,
    encode,
    reading_lemma,
    ud_tags,
)
from training.data.manifest import REPO_ROOT
from training.model.scorer import CandidateScorer

_SCRIPTS = str(REPO_ROOT / "plan/data/scripts")


def make_model_selector(run_dir: Path, tokenizer: Any = None, threads: int = 4) -> Callable[..., list[int]]:
    """Return a selector (forms, reading candidates per form) -> reading index per form, -1 when none."""
    if _SCRIPTS not in sys.path:  # scripts live under plan/data, outside the package
        sys.path.insert(0, _SCRIPTS)
    from akana_parser import parse_analysis

    torch.set_num_threads(threads)
    model = CandidateScorer.load(run_dir).eval()
    vocab = Vocab.load(run_dir / "vocab.json")
    tokenizer = tokenizer or AutoTokenizer.from_pretrained(run_dir)
    collate = Collator(tokenizer.pad_token_id)

    def select(forms: list[str], cands: list[list]) -> list[int]:
        picks = [-1] * len(forms)
        if not any(cands):
            return picks
        words = []
        for form, cs in zip(forms, cands, strict=True):
            parsed = [parse_analysis(c.analysis) for c in cs]
            words.append(WordExample(form, tuple(cand_tags(p[3]) for p in parsed),
                                     tuple(reading_lemma(c.ud[0]) for c in cs), (), "_", "_", "_",
                                     tuple(ud_tags(c.ud[0]) for c in cs)))
        records = encode(SentenceExample("", "", tuple(words)), tokenizer, vocab)
        batch = collate(records)
        with torch.no_grad():
            scores, _ = model(**{k: batch[k] for k in (
                "input_ids", "attention_mask", "word_first", "word_last", "tag_ids", "ud_ids", "group_ids",
                "cand_lemma_ids", "cand_mask")})
        # Each word's candidates live in exactly one window record; the others hold an empty mask.
        for b in range(scores.size(0)):
            for j in range(len(forms)):
                if batch["cand_mask"][b, j].any():
                    picks[j] = int(scores[b, j].argmax())
        return picks

    return select
