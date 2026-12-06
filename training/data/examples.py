"""Selector training examples: UD sentences with Akana candidate tag sequences (spec 1.4, 2.3, 3.3, 3.4).

Usage: python -m training.data.examples --write
"""

import argparse
import gzip
import json
import sys
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

import torch

from training.data.manifest import MODAL_UPLOAD_SPLITS, REPO_ROOT, load_manifest, select, upload_files

EXAMPLES_DIR = REPO_ROOT / "plan/data/processed/secici"
Tag = tuple[str, int]
UPOS = ("ADJ", "ADP", "ADV", "AUX", "CCONJ", "DET", "INTJ", "NOUN", "NUM", "PART", "PRON", "PROPN",
        "PUNCT", "SCONJ", "SYM", "VERB", "X")
IGNORE = -100
PAD, UNK = "<pad>", "<unk>"
NO_FEAT = "_none"


def cand_tags(morphemes: list[list]) -> tuple[Tag, ...]:
    """Tag of every morpheme (root included) with its derivation-group index; surface forms excluded."""
    group, out = 0, []
    for tag, _surface, derivational in morphemes:
        group += bool(derivational)
        out.append((tag, group))
    return tuple(out)


def ud_tags(key: tuple[tuple[str, str, str], ...]) -> tuple[str, ...]:
    """UPOS and FEATS tags of a reading, each prefixed with its word index inside the token."""
    return tuple(t for i, (_lemma, upos, feats) in enumerate(key)
                 for t in (f"{i}:UPOS={upos}", *(f"{i}:{f}" for f in feats.split("|") if f != "_")))


def reading_lemma(key: tuple[tuple[str, str, str], ...]) -> str:
    """Lemma of a reading: the lemmas of its words joined with "+"."""
    return "+".join(lemma for lemma, _, _ in key)


@dataclass(frozen=True)
class WordExample:
    form: str
    cands: tuple[tuple[Tag, ...], ...]
    cand_lemmas: tuple[str, ...]
    correct: tuple[int, ...]
    upos: str
    feats: str
    lemma: str
    cand_ud: tuple[tuple[str, ...], ...]  # UD tags of each candidate's reading

    def __post_init__(self) -> None:
        n = len(self.cands)
        for name in ("cand_lemmas", "cand_ud"):
            if len(getattr(self, name)) != n:
                raise ValueError(f"word {self.form!r}: {n} candidates but {len(getattr(self, name))} {name}")


@dataclass(frozen=True)
class SentenceExample:
    bank: str
    sent_id: str
    words: tuple[WordExample, ...]


def is_trained(w: WordExample) -> bool:
    return len(w.cands) >= 2 and bool(w.correct)


def is_evaluated(w: WordExample) -> bool:
    return len(w.cands) >= 2


def build_examples(bank: str, path: Path, rules_path: Path | None = None) -> Iterator[SentenceExample]:
    # Imported here: the scripts live under plan/data, which is not part of the package.
    scripts = str(REPO_ROOT / "plan/data/scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    from akana_parser import AkanaParser, parse_analysis
    from donusturucu import AKANA_OUT, read_model
    from gold_rules import RULES_PATH, read_gold
    from secici_olc import candidates, converter_key, correct_set, gold_key, readings

    parse, model = AkanaParser(), read_model(converter_key(bank), out=AKANA_OUT)
    Memo = tuple[Any, tuple[tuple[Tag, ...], ...], tuple[str, ...], tuple[tuple[str, ...], ...]]
    memo: dict[str, Memo] = {}

    def analyses(form: str):
        if form not in memo:
            cs = readings(candidates(form, parse, model))  # one candidate per UD reading
            parsed = [parse_analysis(c.analysis) for c in cs]
            memo[form] = (cs, tuple(cand_tags(p[3]) for p in parsed),
                          tuple(reading_lemma(c.ud[0]) for c in cs),
                          tuple(ud_tags(c.ud[0]) for c in cs))
        return memo[form]

    for sent in read_gold(path, bank, parse, rules_path or RULES_PATH):
        words = []
        for tok in sent.tokens:
            cs, tags, lemmas, uds = analyses(tok.form)
            first = tok.words[0]
            words.append(WordExample(tok.form, tags, lemmas, tuple(sorted(correct_set(cs, gold_key(tok)))),
                                     first.upos, first.feats, first.lemma, uds))
        yield SentenceExample(bank, sent.sent_id, tuple(words))


def write_examples(path: Path, sents: Iterable[SentenceExample]) -> None:
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        for s in sents:
            fh.write(json.dumps(asdict(s), ensure_ascii=False) + "\n")


def _word(d: dict) -> WordExample:
    return WordExample(d["form"], tuple(tuple((t, g) for t, g in c) for c in d["cands"]),
                       tuple(d["cand_lemmas"]), tuple(d["correct"]), d["upos"], d["feats"], d["lemma"],
                       tuple(tuple(c) for c in d["cand_ud"]))


def read_examples(path: Path) -> list[SentenceExample]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    try:
        return [SentenceExample(r["bank"], r["sent_id"], tuple(_word(w) for w in r["words"])) for r in rows]
    except KeyError as err:
        raise ValueError(f"old-format examples file {path} (missing {err}): regenerate") from err


# --- vocabulary -------------------------------------------------------------------

def _feat_pairs(feats: str) -> list[tuple[str, str]]:
    return [tuple(f.split("=", 1)) for f in feats.split("|")] if feats != "_" else []  # type: ignore[misc]


def _index(items: Iterable[str]) -> dict[str, int]:
    return {s: i for i, s in enumerate([PAD, UNK, *sorted(set(items))])}


@dataclass(frozen=True)
class Vocab:
    tags: dict[str, int]
    ud_tags: dict[str, int]
    lemmas_in: dict[str, int]
    upos: dict[str, int]
    feats: dict[str, dict[str, int]]
    lemmas_out: dict[str, int]

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=1), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "Vocab":
        data = json.loads(path.read_text(encoding="utf-8"))
        if missing := {f.name for f in fields(cls)} - data.keys():
            raise ValueError(f"old-format vocab file {path} (missing {sorted(missing)}): retrain")
        return cls(**data)


def build_vocab(train: Iterable[SentenceExample]) -> Vocab:
    tags: set[str] = set()
    uds: set[str] = set()
    cand_lemmas: Counter[str] = Counter()
    gold_lemmas: Counter[str] = Counter()
    values: dict[str, set[str]] = {}
    for s in train:
        for w in s.words:
            tags.update(t for c in w.cands for t, _ in c)
            uds.update(t for c in w.cand_ud for t in c)
            cand_lemmas.update(set(w.cand_lemmas))  # once per word
            for name, value in _feat_pairs(w.feats):
                values.setdefault(name, set()).add(value)
            if w.upos != "PUNCT":
                gold_lemmas[w.lemma] += 1
    feats = {n: {v: i for i, v in enumerate([*sorted(vs), NO_FEAT])} for n, vs in sorted(values.items())}
    return Vocab(
        tags=_index(tags),
        ud_tags=_index(uds),
        lemmas_in=_index(lem for lem, n in cand_lemmas.items() if n >= 2),
        upos={u: i for i, u in enumerate(UPOS)},
        feats=feats,
        lemmas_out={lem: i for i, lem in enumerate(sorted(lem for lem, n in gold_lemmas.items() if n >= 2))},
    )


# --- windows ----------------------------------------------------------------------

def windows(n: int, max_len: int = 510, overlap: int = 128) -> list[tuple[int, int]]:
    out, start = [], 0
    while True:
        end = min(start + max_len, n)
        out.append((start, end))
        if end == n:
            return out
        start += max_len - overlap


def assign_window(pos: int, wins: list[tuple[int, int]]) -> int:
    """Window holding `pos` with the most context on its thinner side; ties go to the earlier window."""
    inside = [i for i, (a, b) in enumerate(wins) if a <= pos < b]
    return max(inside, key=lambda i: min(pos - wins[i][0], wins[i][1] - 1 - pos))


# --- encoding ---------------------------------------------------------------------

def _word_fields(w: WordExample, vocab: Vocab) -> dict[str, Any]:
    labelled = w.upos != "PUNCT"
    given = dict(_feat_pairs(w.feats))
    out: dict[str, Any] = {
        "train_mask": is_trained(w), "eval_mask": is_evaluated(w),
        "upos_label": vocab.upos.get(w.upos, IGNORE) if labelled else IGNORE,
        "lemma_label": vocab.lemmas_out.get(w.lemma, IGNORE) if labelled else IGNORE,
        "cand_mask": [True] * len(w.cands),
        "correct_mask": [i in w.correct for i in range(len(w.cands))],
        "cand_lemma_ids": [vocab.lemmas_in.get(lem, 1) for lem in w.cand_lemmas],
        "tag_ids": [[vocab.tags.get(t, 1) for t, _ in c] for c in w.cands],
        "group_ids": [[g for _, g in c] for c in w.cands],
        "ud_ids": [[vocab.ud_tags.get(t, 1) for t in c] for c in w.cand_ud],
    }
    for name, values in vocab.feats.items():
        out[f"feats:{name}"] = values.get(given.get(name, NO_FEAT), IGNORE) if labelled else IGNORE
    return out


def _empty_word_fields(vocab: Vocab) -> dict[str, Any]:
    out: dict[str, Any] = {"train_mask": False, "eval_mask": False, "upos_label": IGNORE,
                           "lemma_label": IGNORE, "cand_mask": [], "correct_mask": [],
                           "cand_lemma_ids": [], "tag_ids": [], "group_ids": [], "ud_ids": []}
    out.update({f"feats:{name}": IGNORE for name in vocab.feats})
    return out


def encode(sent: SentenceExample, tokenizer: Any, vocab: Vocab) -> list[dict]:
    enc = tokenizer([w.form for w in sent.words], is_split_into_words=True, add_special_tokens=False)
    ids, word_ids = enc["input_ids"], enc.word_ids()
    pieces: dict[int, list[int]] = {}
    for pos, wi in enumerate(word_ids):
        pieces.setdefault(wi, []).append(pos)
    for wi, w in enumerate(sent.words):
        if w.cands and wi not in pieces:  # would never be scored: no window owns it
            raise ValueError(f"word {w.form!r} (index {wi}) has no subword pieces in {sent.sent_id!r}")
    wins = windows(len(ids))
    owner = {wi: assign_window(p[0], wins) for wi, p in pieces.items()}
    records = []
    for k, (a, b) in enumerate(wins):
        rec: dict[str, Any] = {"input_ids": [tokenizer.cls_token_id, *ids[a:b], tokenizer.sep_token_id]}
        per_word = []
        first, last = [], []
        for wi, w in enumerate(sent.words):
            if owner.get(wi) == k:
                first.append(pieces[wi][0] - a + 1)
                last.append(min(pieces[wi][-1], b - 1) - a + 1)
                per_word.append(_word_fields(w, vocab))
            else:
                first.append(0)
                last.append(0)
                per_word.append(_empty_word_fields(vocab))
        rec["word_first"], rec["word_last"] = first, last
        rec.update({key: [p[key] for p in per_word] for key in per_word[0]} if per_word else {})
        records.append(rec)
    return records


class Collator:
    def __init__(self, pad_id: int) -> None:
        self.pad_id = pad_id

    def __call__(self, features: list[dict]) -> dict[str, torch.Tensor]:
        B = len(features)
        T = max(len(f["input_ids"]) for f in features)
        W = max(len(f["word_first"]) for f in features)
        C = max((len(c) for f in features for c in f["cand_mask"]), default=0)
        K = max((len(t) for f in features for c in f["tag_ids"] for t in c), default=0)
        U = max((len(u) for f in features for c in f["ud_ids"] for u in c), default=0)
        out: dict[str, torch.Tensor] = {}
        ids = torch.full((B, T), self.pad_id, dtype=torch.long)
        att = torch.zeros(B, T, dtype=torch.bool)
        for b, f in enumerate(features):
            ids[b, :len(f["input_ids"])] = torch.tensor(f["input_ids"])
            att[b, :len(f["input_ids"])] = True
        out["input_ids"], out["attention_mask"] = ids, att.long()
        for key in features[0]:
            if key == "input_ids":
                continue
            if key in ("word_first", "word_last"):
                out[key] = self._fill((B, W), 0, torch.long, features, key, 1)
            elif key in ("train_mask", "eval_mask"):
                out[key] = self._fill((B, W), False, torch.bool, features, key, 1)
            elif key in ("cand_mask", "correct_mask"):
                out[key] = self._fill((B, W, C), False, torch.bool, features, key, 2)
            elif key == "cand_lemma_ids":
                out[key] = self._fill((B, W, C), 0, torch.long, features, key, 2)
            elif key in ("tag_ids", "group_ids"):
                out[key] = self._fill((B, W, C, K), 0, torch.long, features, key, 3)
            elif key == "ud_ids":
                out[key] = self._fill((B, W, C, U), 0, torch.long, features, key, 3)
            else:
                out[key] = self._fill((B, W), IGNORE, torch.long, features, key, 1)
        return out

    @staticmethod
    def _fill(shape: tuple[int, ...], value: Any, dtype: torch.dtype, features: list[dict], key: str,
              depth: int) -> torch.Tensor:
        t = torch.full(shape, value, dtype=dtype)

        def put(idx: tuple[int, ...], data: Any, d: int) -> None:
            if d == 0:
                t[idx] = data
                return
            for i, x in enumerate(data):
                put((*idx, i), x, d - 1)

        for b, f in enumerate(features):
            put((b,), f[key], depth)
        return t


# --- CLI --------------------------------------------------------------------------

def write_all() -> None:
    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    files = upload_files(load_manifest())
    for split in MODAL_UPLOAD_SPLITS:
        stats: dict[str, list[int]] = {}

        def sents(split: str = split, stats: dict[str, list[int]] = stats) -> Iterator[SentenceExample]:
            for f in select(files, splits=[split]):
                for s in build_examples(f.bank, REPO_ROOT / f.path):
                    n = stats.setdefault(f.bank, [0, 0, 0])
                    n[0] += 1
                    n[1] += sum(map(is_trained, s.words))
                    n[2] += sum(map(is_evaluated, s.words))
                    yield s

        write_examples(EXAMPLES_DIR / f"examples_{split}.jsonl.gz", sents())
        for bank, (n, trained, evaluated) in stats.items():
            print(f"{split} {bank}: {n} sentences, {trained} trained words, "
                  f"{evaluated} evaluated (2+ candidates)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", required=True)
    ap.parse_args()
    write_all()
