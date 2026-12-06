import math

import pytest
import torch

from tests.training.helpers import tiny_batch, tiny_scorer, tiny_vocab
from training.model.scorer import (
    AuxSizes,
    CandidateScorer,
    aux_loss,
    hard_negative_loss,
    marginal_loss,
    rdrop_loss,
)

_INPUTS = ("input_ids", "attention_mask", "word_first", "word_last", "tag_ids", "ud_ids", "group_ids",
           "cand_lemma_ids", "cand_mask")


def model_inputs(batch):
    return {k: batch[k] for k in _INPUTS}


def test_marginal_loss_values():
    s, m = torch.tensor([[[0.0, math.log(3)]]]), torch.tensor([[True]])
    assert marginal_loss(s, torch.tensor([[[False, True]]]), m).item() == pytest.approx(math.log(4 / 3))
    assert marginal_loss(s, torch.tensor([[[True, True]]]), m).item() == pytest.approx(0.0, abs=1e-6)


def test_losses_without_rows_are_zero_not_nan():
    s = torch.tensor([[[-math.inf, -math.inf]]], requires_grad=False)
    none, f = torch.tensor([[False]]), torch.tensor([[[False, False]]])
    assert marginal_loss(s, f, none).item() == 0.0 and hard_negative_loss(s, f, f, none).item() == 0.0
    assert rdrop_loss(s, s, f, none).item() == 0.0


def test_scorer_invalid_candidate_is_minus_inf():
    scores, aux = tiny_scorer().eval()(**model_inputs(tiny_batch()))
    assert scores.shape == (1, 2, 2) and aux == {}
    assert torch.isinf(scores[~tiny_batch()["cand_mask"]]).all()


def test_scorer_first_last_uses_last_position():
    b = model_inputs(tiny_batch())
    b2 = {**b, "word_last": b["word_first"]}
    fl, f = tiny_scorer(word_vector="first_last").eval(), tiny_scorer().eval()
    assert not torch.allclose(fl(**b)[0][0, 0], fl(**b2)[0][0, 0])
    assert torch.allclose(f(**b)[0][0, 0], f(**b2)[0][0, 0])


def test_scorer_lemma_vector_uses_candidate_lemma():
    b = model_inputs(tiny_batch())
    b2 = {**b, "cand_lemma_ids": torch.ones_like(b["cand_lemma_ids"])}
    m = tiny_scorer(n_lemmas=4).eval()
    assert not torch.allclose(m(**b)[0][0, 0], m(**b2)[0][0, 0])


def test_hard_negative_skips_two_candidate_words():
    s = torch.tensor([[[1.0, 0.0, -math.inf]]])
    correct, cands = torch.tensor([[[True, False, False]]]), torch.tensor([[[True, True, False]]])
    assert hard_negative_loss(s, correct, cands, torch.tensor([[True]])).item() == 0.0


def test_hard_negative_three_candidates_value():
    s = torch.tensor([[[2.0, 0.0, 1.0]]])
    c = torch.tensor([[[True, True, True]]])
    loss = hard_negative_loss(s, torch.tensor([[[True, False, False]]]), c, torch.tensor([[True]]))
    assert loss.item() == pytest.approx(math.log1p(math.exp(-1.0)))


def test_rdrop_zero_for_identical_scores():
    s, c = torch.tensor([[[0.0, 1.0]]]), torch.tensor([[[True, True]]])
    assert rdrop_loss(s, s, c, torch.tensor([[True]])).item() == pytest.approx(0.0, abs=1e-6)


def test_rdrop_positive_and_finite_with_invalid_candidates():
    a, b = torch.tensor([[[0.0, 1.0, -math.inf]]]), torch.tensor([[[1.0, 0.0, -math.inf]]])
    c = torch.tensor([[[True, True, False]]])
    v = rdrop_loss(a, b, c, torch.tensor([[True]])).item()
    assert math.isfinite(v) and v > 0


def test_rdrop_backward_finite_with_invalid_candidates():
    a = torch.tensor([[[0.0, 1.0, -math.inf]]], requires_grad=True)
    b = torch.tensor([[[1.0, 0.0, -math.inf]]], requires_grad=True)
    c = torch.tensor([[[True, True, False]]])
    rdrop_loss(a, b, c, torch.tensor([[True]])).backward()
    assert a.grad is not None and b.grad is not None
    assert torch.isfinite(a.grad).all() and torch.isfinite(b.grad).all()
    assert a.grad[0, 0, :2].abs().sum() > 0


def test_scorer_aux_heads_and_loss():
    vocab = tiny_vocab()
    sizes = AuxSizes.of(vocab)
    assert sizes.upos == len(vocab.upos) and sizes.feats["Case"] == len(vocab.feats["Case"])
    b = tiny_batch()
    m = tiny_scorer(aux=sizes).eval()
    _, aux = m(**model_inputs(b))
    assert "upos" in aux and "feats:Case" in aux and aux["upos"].shape == (1, 2, sizes.upos)
    labels = {k: b[{"upos": "upos_label", "lemma": "lemma_label"}.get(k, k)] for k in aux}
    assert aux_loss(aux, labels).item() > 0


def test_aux_loss_all_ignored_is_zero():
    logits = {"upos": torch.randn(1, 2, 5, requires_grad=True)}
    loss = aux_loss(logits, {"upos": torch.full((1, 2), -100)})
    assert loss.item() == 0.0
    loss.backward()


def test_scorer_save_load_roundtrip(tmp_path):
    m = tiny_scorer(aux=AuxSizes.of(tiny_vocab())).eval()
    m.save(tmp_path)
    b = model_inputs(tiny_batch())
    assert torch.allclose(m(**b)[0], CandidateScorer.load(tmp_path).eval()(**b)[0], equal_nan=True)


def test_scorer_ud_tags_change_score():
    b = model_inputs(tiny_batch())
    b2 = {**b, "ud_ids": torch.zeros_like(b["ud_ids"])}
    m = tiny_scorer().eval()
    assert not torch.allclose(m(**b)[0][0, 0], m(**b2)[0][0, 0])


def test_scorer_saves_n_ud_tags(tmp_path):
    m = tiny_scorer()
    m.save(tmp_path)
    assert CandidateScorer.load(tmp_path).n_ud_tags == len(tiny_vocab().ud_tags)


def test_scorer_load_old_run_without_ud_fails(tmp_path):
    import json

    tiny_scorer().save(tmp_path)
    meta = json.loads((tmp_path / "scorer.json").read_text())
    del meta["n_ud_tags"]
    (tmp_path / "scorer.json").write_text(json.dumps(meta))
    with pytest.raises(ValueError, match=r"old-format scorer file .*scorer\.json.*n_ud_tags.*retrain"):
        CandidateScorer.load(tmp_path)
