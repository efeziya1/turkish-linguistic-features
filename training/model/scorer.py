"""Factorized candidate scorer and its losses (spec 3.2, 3.3, 3.5, 4.4)."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

import torch
import torch.nn.functional as F
from safetensors.torch import load_file, save_file
from torch import Tensor, nn
from transformers import ElectraConfig, ElectraModel, PreTrainedModel

from training.data.examples import IGNORE, Vocab

WordVector = Literal["first", "first_last"]


@dataclass(frozen=True)
class AuxSizes:
    upos: int
    feats: dict[str, int]
    lemmas: int

    @classmethod
    def of(cls, vocab: Vocab) -> "AuxSizes":
        return cls(len(vocab.upos), {n: len(v) for n, v in vocab.feats.items()}, len(vocab.lemmas_out))


class CandidateScorer(nn.Module):
    """Scores each candidate of a word as dot(q, sum of its tag, UD-tag and derivation-group embeddings)."""

    def __init__(self, encoder: PreTrainedModel, n_tags: int, n_ud_tags: int, n_lemmas: int = 0,
                 n_groups: int = 16,
                 word_vector: WordVector = "first", aux: AuxSizes | None = None,
                 dropout: float = 0.1) -> None:
        super().__init__()
        d = encoder.config.hidden_size
        self.encoder, self.n_groups, self.word_vector, self.aux_sizes = encoder, n_groups, word_vector, aux
        self.n_tags, self.n_ud_tags, self.n_lemmas = n_tags, n_ud_tags, n_lemmas
        self.dropout = nn.Dropout(dropout)
        self.q = nn.Linear(d * (2 if word_vector == "first_last" else 1), d)
        self.tag_emb = nn.Embedding(n_tags, d)
        self.ud_emb = nn.Embedding(n_ud_tags, d)
        self.group_emb = nn.Embedding(n_groups, d)
        self.lemma_emb = nn.Embedding(n_lemmas, d) if n_lemmas > 0 else None
        for emb in (self.tag_emb, self.ud_emb, self.group_emb, self.lemma_emb):
            if emb is not None:
                nn.init.normal_(emb.weight, 0.0, 0.02)
        self.heads = nn.ModuleDict()
        if aux is not None:
            self.heads["upos"] = nn.Linear(d, aux.upos)
            for name, n in aux.feats.items():
                self.heads[f"feats:{name}"] = nn.Linear(d, n)
            if aux.lemmas > 0:
                self.heads["lemma"] = nn.Linear(d, aux.lemmas)

    def forward(self, input_ids: Tensor, attention_mask: Tensor, word_first: Tensor, word_last: Tensor,
                tag_ids: Tensor, ud_ids: Tensor, group_ids: Tensor, cand_lemma_ids: Tensor,
                cand_mask: Tensor) -> tuple[Tensor, dict[str, Tensor]]:
        hidden = self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        d = hidden.size(-1)

        def at(pos: Tensor) -> Tensor:
            return hidden.gather(1, pos.unsqueeze(-1).expand(-1, -1, d))

        vec = at(word_first)
        if self.word_vector == "first_last":
            vec = torch.cat([vec, at(word_last)], dim=-1)
        q = self.q(self.dropout(vec))
        pieces = self.tag_emb(tag_ids) + self.group_emb(group_ids.clamp(max=self.n_groups - 1))
        cand = (pieces * (tag_ids != 0).unsqueeze(-1)).sum(dim=-2)
        cand = cand + (self.ud_emb(ud_ids) * (ud_ids != 0).unsqueeze(-1)).sum(dim=-2)
        if self.lemma_emb is not None:
            cand = cand + self.lemma_emb(cand_lemma_ids)
        scores = torch.einsum("bwd,bwcd->bwc", q, cand).masked_fill(~cand_mask, float("-inf"))
        return scores, {key: head(q) for key, head in self.heads.items()}

    def save(self, run_dir: Path) -> None:
        run_dir.mkdir(parents=True, exist_ok=True)
        save_file({k: v.contiguous() for k, v in self.state_dict().items()}, run_dir / "model.safetensors")
        self.encoder.config.to_json_file(str(run_dir / "encoder_config.json"))
        meta = {"n_tags": self.n_tags, "n_ud_tags": self.n_ud_tags, "n_lemmas": self.n_lemmas,
                "n_groups": self.n_groups,
                "word_vector": self.word_vector, "aux": asdict(self.aux_sizes) if self.aux_sizes else None}
        (run_dir / "scorer.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")

    @classmethod
    def load(cls, run_dir: Path) -> "CandidateScorer":
        meta = json.loads((run_dir / "scorer.json").read_text(encoding="utf-8"))
        if "n_ud_tags" not in meta:
            raise ValueError(f"old-format scorer file {run_dir / 'scorer.json'} (no n_ud_tags): retrain")
        aux = AuxSizes(**meta.pop("aux")) if meta["aux"] else None
        meta.pop("aux", None)
        encoder = ElectraModel(ElectraConfig.from_json_file(str(run_dir / "encoder_config.json")))
        model = cls(encoder, aux=aux, **meta)
        model.load_state_dict(load_file(run_dir / "model.safetensors"))
        return model


def _empty(scores: Tensor) -> Tensor:
    """Zero loss that stays attached to the graph and is NaN-free when no row qualifies."""
    return (scores.masked_fill(~torch.isfinite(scores), 0) * 0).sum()


def marginal_loss(scores: Tensor, correct_mask: Tensor, train_mask: Tensor) -> Tensor:
    if not train_mask.any():
        return _empty(scores)
    s, c = scores[train_mask], correct_mask[train_mask]
    return (torch.logsumexp(s, -1) - torch.logsumexp(s.masked_fill(~c, float("-inf")), -1)).mean()


def hard_negative_loss(scores: Tensor, correct_mask: Tensor, cand_mask: Tensor, train_mask: Tensor,
                       min_cands: int = 3) -> Tensor:
    right, wrong = correct_mask & cand_mask, cand_mask & ~correct_mask
    rows = train_mask & (cand_mask.sum(-1) >= min_cands) & right.any(-1) & wrong.any(-1)
    if not rows.any():
        return _empty(scores)
    s = scores[rows]
    best_right = s.masked_fill(~right[rows], float("-inf")).max(-1).values
    best_wrong = s.masked_fill(~wrong[rows], float("-inf")).max(-1).values
    return F.softplus(best_wrong - best_right).mean()


def rdrop_loss(scores_a: Tensor, scores_b: Tensor, cand_mask: Tensor, train_mask: Tensor) -> Tensor:
    """Symmetric KL (mean of both directions) between two dropout passes over the valid candidates."""
    if not train_mask.any():
        return _empty(scores_a)
    a, b, valid = scores_a[train_mask], scores_b[train_mask], cand_mask[train_mask]
    # Why: invalid slots are -inf; zero them before subtracting, since where() alone leaves NaN gradients.
    log_a = F.log_softmax(a, -1).masked_fill(~valid, 0.0)
    log_b = F.log_softmax(b, -1).masked_fill(~valid, 0.0)
    diff = (log_a.exp() * valid - log_b.exp() * valid) * (log_a - log_b)
    return (diff.sum(-1) / 2).mean()


def aux_loss(aux_logits: dict[str, Tensor], labels: dict[str, Tensor]) -> Tensor:
    """Mean of per-head cross-entropy over heads that have at least one labelled word."""
    losses = []
    for key, logits in aux_logits.items():
        target = labels[key]
        if (target != IGNORE).any():
            losses.append(F.cross_entropy(logits.reshape(-1, logits.size(-1)), target.reshape(-1),
                                          ignore_index=IGNORE))
    if not losses:
        return _empty(next(iter(aux_logits.values())))
    return torch.stack(losses).mean()
