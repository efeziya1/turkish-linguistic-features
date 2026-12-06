import json

import pytest
import torch

from tests.training.helpers import tiny_batch, tiny_run_dir, tiny_scorer, tiny_vocab
from training.model.scorer import AuxSizes, CandidateScorer
from training.train.loop import (
    RECIPES,
    Recipe,
    SelectorTrainer,
    ambiguous_exact_counts,
    apply_overrides,
    make_optimizer,
    soup,
)


def test_recipe_values():
    r = RECIPES["R1"]
    assert (r.lr, r.warmup_ratio, r.weight_decay, r.batch_sentences, r.epochs) == (3e-4, 0.1, 0.01, 32, 10)
    assert (RECIPES["R2"].llrd, RECIPES["R2"].epochs, RECIPES["R2"].patience) == (0.8, 20, 3)
    assert RECIPES["R2-firstlast"].word_vector == "first_last" and RECIPES["R2-lemma"].lemma_vector
    assert RECIPES["R7"].ema_decay == 0.999 and RECIPES["R5b"].bt_lambda == 0.3


def test_recipe_chain_builds_on_previous_arm():
    assert RECIPES["R4"].aux_lambda == 0.5 and RECIPES["R4"].init_from
    assert RECIPES["R6b"].bt_lambda == 0.1 and RECIPES["R6b"].rdrop_alpha == 4.0
    assert RECIPES["R7"].rdrop_alpha == 1.0 and RECIPES["R3b"].aux_lambda == 1.0


def test_apply_overrides_casts_and_rejects_unknown():
    r = apply_overrides(RECIPES["R1"], ["epochs=1", "llrd=None", "lemma_vector=True"])
    assert (r.epochs, r.llrd, r.lemma_vector) == (1, None, True)
    with pytest.raises(ValueError):
        apply_overrides(RECIPES["R1"], ["nope=1"])


def test_llrd_param_group_lrs():  # tiny: L = 2
    opt = make_optimizer(tiny_scorer(), Recipe("t", lr=1.0, llrd=0.5))
    lrs = {g["name"]: g["lr"] for g in opt.param_groups}
    assert lrs == {"head": 1.0, "layer1": 0.5, "layer0": 0.25, "embeddings": 0.125}


def test_no_decay_for_bias_and_layernorm():
    groups = make_optimizer(tiny_scorer(), Recipe("t")).param_groups
    assert {g["weight_decay"] for g in groups} == {0.0, 0.01}


def test_ambiguous_exact_counts_out_of_candidate_as_wrong():
    s = torch.tensor([[[2.0, 1.0], [2.0, 1.0]]])
    correct = torch.tensor([[[True, False], [False, False]]])
    assert ambiguous_exact_counts(s, correct, torch.tensor([[True, True]])) == (1, 2)


def test_soup_averages_weights(tmp_path):
    a, b = tiny_scorer(), tiny_scorer()
    with torch.no_grad():
        for p in a.parameters():
            p.fill_(0.0)
        for p in b.parameters():
            p.fill_(2.0)
    a.save(tmp_path / "a")
    b.save(tmp_path / "b")
    soup([tmp_path / "a", tmp_path / "b"], tmp_path / "s")
    souped = CandidateScorer.load(tmp_path / "s")
    assert all(torch.allclose(p, torch.ones_like(p)) for p in souped.parameters())


def test_soup_rejects_runs_with_different_vocab(tmp_path):
    for name, vocab in (("a", "{}"), ("b", '{"x": 1}')):
        tiny_scorer().save(tmp_path / name)
        (tmp_path / name / "vocab.json").write_text(vocab)
    with pytest.raises(ValueError, match="vocab.json differs"):
        soup([tmp_path / "a", tmp_path / "b"], tmp_path / "s")


def test_soup_allows_runs_with_different_metrics(tmp_path):
    for name in ("a", "b"):
        tiny_scorer().save(tmp_path / name)
        (tmp_path / name / "metrics.json").write_text(name)
    soup([tmp_path / "a", tmp_path / "b"], tmp_path / "s")


def test_loss_for_finite_with_all_terms():
    m = tiny_scorer(aux=AuxSizes.of(tiny_vocab()))
    r = Recipe("t", aux_lambda=1.0, bt_lambda=0.1, rdrop_alpha=1.0)
    assert torch.isfinite(SelectorTrainer.loss_for(m, tiny_batch(), r))


def test_loss_for_aux_uses_collator_label_keys():
    m = tiny_scorer(aux=AuxSizes.of(tiny_vocab())).eval()
    base = SelectorTrainer.loss_for(m, tiny_batch(), Recipe("t"))
    with_aux = SelectorTrainer.loss_for(m, tiny_batch(), Recipe("t", aux_lambda=1.0))
    assert with_aux > base + 1e-3  # upos head contributes only if "upos_label" is mapped


def test_loss_for_no_trainable_row_is_finite_and_backprops():
    m = tiny_scorer()
    batch = tiny_batch()
    batch["train_mask"] = torch.zeros_like(batch["train_mask"])
    loss = SelectorTrainer.loss_for(m, batch, Recipe("t", rdrop_alpha=1.0, bt_lambda=0.1))
    loss.backward()
    assert torch.isfinite(loss)


def test_train_writes_run_files(tmp_path):
    run = tiny_run_dir(tmp_path)
    assert {"model.safetensors", "scorer.json", "encoder_config.json", "vocab.json", "recipe.json",
            "metrics.json"} <= {p.name for p in run.iterdir()}
    metrics = json.loads((run / "metrics.json").read_text())
    assert 0.0 <= metrics["dev_ambiguous_exact"] <= 1.0 and metrics["best_epoch"] == 1.0
    recipe = json.loads((run / "recipe.json").read_text())
    assert recipe["name"] == "tiny" and "encoder_id" in recipe and "revision" in recipe
    assert not (run / "checkpoints").exists()


def _run(tmp_path, r):
    from tests.training.helpers import FakeTokenizer, sent_2_words, tiny_encoder
    from training.data.examples import write_examples
    from training.train.loop import train

    (tmp_path / "d").mkdir(exist_ok=True)
    for split in ("train", "dev"):
        write_examples(tmp_path / "d" / f"examples_{split}.jsonl.gz", [sent_2_words()])
    return train(r, 0, tmp_path / "d", tmp_path / "run", encoder_factory=tiny_encoder,
                 tokenizer=FakeTokenizer())


def test_train_missing_init_from_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        _run(tmp_path, Recipe("t", epochs=1, batch_sentences=1, init_from=str(tmp_path / "nope.safetensors")))


def test_train_all_options_runs(tmp_path):
    r = Recipe("t", epochs=2, batch_sentences=1, llrd=0.8, patience=3, reinit_layers=1, aux_lambda=0.5,
               bt_lambda=0.1, rdrop_alpha=1.0, ema_decay=0.9, word_vector="first_last", lemma_vector=True)
    assert _run(tmp_path, r)["epochs_run"] >= 1


def _saved_init(tmp_path, scale):
    src = tiny_scorer()
    with torch.no_grad():
        for p in src.encoder.parameters():
            p.fill_(scale)
    src.save(tmp_path / "src")
    return tmp_path / "src" / "model.safetensors"


def test_load_encoder_weights_changes_encoder(tmp_path):
    from training.train.loop import _load_encoder_weights

    path = _saved_init(tmp_path, 0.5)
    m = tiny_scorer()
    _load_encoder_weights(m, str(path))
    assert all(torch.allclose(p, torch.full_like(p, 0.5)) for p in m.encoder.parameters())


def test_load_encoder_weights_rejects_bad_keys(tmp_path):
    from safetensors.torch import load_file, save_file

    from training.train.loop import _load_encoder_weights

    state = load_file(_saved_init(tmp_path, 0.5))
    no_enc = {k: v for k, v in state.items() if not k.startswith("encoder.")}
    renamed = {k.replace("encoder.", "encoder.x.", 1): v for k, v in state.items()}
    save_file(no_enc, tmp_path / "a.safetensors")
    save_file(renamed, tmp_path / "b.safetensors")
    for f in ("a", "b"):
        with pytest.raises(ValueError):
            _load_encoder_weights(tiny_scorer(), str(tmp_path / f"{f}.safetensors"))


def test_ema_update_and_swap_restore():
    from training.train.loop import EmaCallback

    m = tiny_scorer()
    ema = EmaCallback(0.5)
    ema.on_train_begin(None, None, None, model=m)
    with torch.no_grad():
        for p in m.parameters():
            p.add_(2.0)
    ema.on_step_end(None, None, None, model=m)
    live = {k: v.clone() for k, v in m.state_dict().items() if v.dtype.is_floating_point}
    key = "q.bias"
    assert torch.allclose(ema.shadow[key], live[key] - 1.0)  # 0.5*old + 0.5*(old+2)
    with ema.swap(m):
        assert torch.allclose(m.state_dict()[key], ema.shadow[key])
    assert all(torch.equal(m.state_dict()[k], v) for k, v in live.items())


def test_checkpoint_saved_with_ema_weights(tmp_path):
    from safetensors.torch import load_file
    from transformers import TrainingArguments

    from training.data.examples import Collator
    from training.train.loop import SelectorTrainer

    m = tiny_scorer()
    args = TrainingArguments(output_dir=str(tmp_path), report_to=[], remove_unused_columns=False)
    opt = make_optimizer(m, Recipe("t"))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda _: 1.0)
    t = SelectorTrainer(model=m, args=args, data_collator=Collator(0), optimizers=(opt, sched),
                        recipe=Recipe("t", ema_decay=0.9))
    t.ema.on_train_begin(None, None, None, model=m)
    for v in t.ema.shadow.values():
        v.fill_(7.0)
    before = m.q.weight.detach().clone()
    t._save_checkpoint(m, None)
    saved = load_file(next(tmp_path.glob("checkpoint-*")) / "model.safetensors")
    assert torch.all(saved["q.weight"] == 7.0)
    assert torch.equal(m.q.weight, before)
