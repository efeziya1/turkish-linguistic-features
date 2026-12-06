"""Selector training loop: recipes, optimizer, Trainer subclass, weight soup (spec 4.4, 4.4b)."""

import contextlib
import json
import shutil
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path
from typing import Any, get_type_hints

import torch
from safetensors.torch import load_file, save_file
from torch import Tensor, nn
from transformers import (
    AutoModel,
    AutoTokenizer,
    EarlyStoppingCallback,
    PreTrainedModel,
    Trainer,
    TrainerCallback,
    TrainingArguments,
    set_seed,
)

from training.data.examples import Collator, build_vocab, encode, read_examples
from training.model.scorer import (
    AuxSizes,
    CandidateScorer,
    aux_loss,
    hard_negative_loss,
    marginal_loss,
    rdrop_loss,
)
from training.train.modal_app import ELECTRA_ID, ELECTRA_REVISION


@dataclass(frozen=True)
class Recipe:
    name: str
    lr: float = 3e-4
    warmup_ratio: float = 0.1
    weight_decay: float = 0.01
    batch_sentences: int = 32
    epochs: int = 10
    llrd: float | None = None
    patience: int | None = None
    reinit_layers: int = 0
    aux_lambda: float = 0.0
    bt_lambda: float = 0.0
    rdrop_alpha: float = 0.0
    ema_decay: float | None = None
    word_vector: str = "first"
    lemma_vector: bool = False
    init_from: str | None = None
    max_train_sentences: int | None = None


def _chain() -> dict[str, Recipe]:
    r1 = Recipe("R1")
    r2 = replace(r1, name="R2", llrd=0.8, epochs=20, patience=3)
    r3a = replace(r2, name="R3a", aux_lambda=0.5)
    r4 = replace(r3a, name="R4", init_from="/data/init/ud-heads/model.safetensors")
    r5a = replace(r4, name="R5a", bt_lambda=0.1)
    r6a = replace(r5a, name="R6a", rdrop_alpha=1.0)
    recipes = [
        r1, r2,
        replace(r2, name="R2-reinit1", reinit_layers=1), replace(r2, name="R2-reinit2", reinit_layers=2),
        replace(r2, name="R2-firstlast", word_vector="first_last"),
        replace(r2, name="R2-lemma", lemma_vector=True),
        r3a, replace(r2, name="R3b", aux_lambda=1.0),
        r4, r5a, replace(r4, name="R5b", bt_lambda=0.3),
        r6a, replace(r5a, name="R6b", rdrop_alpha=4.0),
        replace(r6a, name="R7", ema_decay=0.999),
    ]
    return {r.name: r for r in recipes}


RECIPES = _chain()


def _cast(value: str, tp: Any) -> Any:
    if value == "None":
        return None
    args = [a for a in getattr(tp, "__args__", ()) if a is not type(None)]
    base = args[0] if args else tp
    if base is bool:
        if value not in ("True", "False"):
            raise ValueError(f"not a bool: {value!r}")
        return value == "True"
    return base(value)


def apply_overrides(r: Recipe, overrides: list[str]) -> Recipe:
    hints = get_type_hints(Recipe)
    changes = {}
    for item in overrides:
        name, sep, value = item.partition("=")
        if not sep or name not in {f.name for f in fields(Recipe)}:
            raise ValueError(f"bad override: {item!r}")
        changes[name] = _cast(value, hints[name])
    return replace(r, **changes)


def make_optimizer(model: CandidateScorer, r: Recipe) -> torch.optim.AdamW:
    n_layers = model.encoder.config.num_hidden_layers

    def group_of(name: str) -> tuple[str, float]:
        if not name.startswith("encoder."):
            return "head", r.lr
        scale = (lambda k: 1.0) if r.llrd is None else (lambda k: r.llrd**k)
        parts = name.split(".")
        if parts[1] == "encoder" and parts[2] == "layer":
            i = int(parts[3])
            return f"layer{i}", r.lr * scale(n_layers - i)
        return "embeddings", r.lr * scale(n_layers + 1)

    buckets: dict[tuple[str, float, bool], list[nn.Parameter]] = {}
    for name, p in model.named_parameters():
        group, lr = group_of(name)
        no_decay = name.endswith(".bias") or "LayerNorm" in name
        buckets.setdefault((group, lr, no_decay), []).append(p)
    return torch.optim.AdamW([
        {"name": g, "lr": lr, "params": ps, "weight_decay": 0.0 if no_decay else r.weight_decay}
        for (g, lr, no_decay), ps in buckets.items()
    ])


def ambiguous_exact_counts(scores: Tensor, correct_mask: Tensor, eval_mask: Tensor) -> tuple[int, int]:
    """(words whose argmax candidate is correct, evaluated words); out-of-candidate words count as wrong."""
    hit = correct_mask.gather(-1, scores.argmax(-1, keepdim=True)).squeeze(-1) & eval_mask
    return int(hit.sum()), int(eval_mask.sum())


_FORWARD_KEYS = ("input_ids", "attention_mask", "word_first", "word_last", "tag_ids", "ud_ids", "group_ids",
                 "cand_lemma_ids", "cand_mask")


def _forward(model: CandidateScorer, batch: dict[str, Tensor]) -> tuple[Tensor, dict[str, Tensor]]:
    return model(**{k: batch[k] for k in _FORWARD_KEYS})


class EmaCallback(TrainerCallback):
    def __init__(self, decay: float) -> None:
        self.decay = decay
        self.shadow: dict[str, Tensor] = {}

    def _floats(self, model: nn.Module) -> dict[str, Tensor]:
        return {k: v for k, v in model.state_dict().items() if v.dtype.is_floating_point}

    def on_train_begin(self, args, state, control, model=None, **kw) -> None:
        self.shadow = {k: v.detach().clone() for k, v in self._floats(model).items()}

    def on_step_end(self, args, state, control, model=None, **kw) -> None:
        with torch.no_grad():
            for k, v in self._floats(model).items():
                self.shadow[k].mul_(self.decay).add_(v.detach(), alpha=1 - self.decay)

    @contextlib.contextmanager
    def swap(self, model: nn.Module) -> Iterator[None]:
        live = self._floats(model)
        backup = {k: v.detach().clone() for k, v in live.items()}
        with torch.no_grad():
            for k, v in live.items():
                v.copy_(self.shadow[k])
        try:
            yield
        finally:
            with torch.no_grad():
                for k, v in live.items():
                    v.copy_(backup[k])


class SelectorTrainer(Trainer):
    def __init__(self, *a: Any, recipe: Recipe, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.recipe = recipe
        self.ema = EmaCallback(recipe.ema_decay) if recipe.ema_decay else None
        if self.ema:
            self.add_callback(self.ema)

    @staticmethod
    def loss_for(model: CandidateScorer, batch: dict[str, Tensor], r: Recipe) -> Tensor:
        scores, aux = _forward(model, batch)
        train_mask, correct = batch["train_mask"], batch["correct_mask"]
        marginal = marginal_loss(scores, correct, train_mask)
        extra = torch.zeros((), device=scores.device)
        if r.rdrop_alpha > 0:
            scores2, _ = _forward(model, batch)
            marginal = (marginal + marginal_loss(scores2, correct, train_mask)) / 2
            extra = extra + r.rdrop_alpha * rdrop_loss(scores, scores2, batch["cand_mask"], train_mask)
        if r.aux_lambda > 0:
            labels = {k: v for k, v in batch.items() if k.startswith("feats:")}
            labels["upos"], labels["lemma"] = batch["upos_label"], batch["lemma_label"]
            extra = extra + r.aux_lambda * aux_loss(aux, labels)
        if r.bt_lambda > 0:
            extra = extra + r.bt_lambda * hard_negative_loss(scores, correct, batch["cand_mask"], train_mask)
        return marginal + extra

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        return self.loss_for(model, inputs, self.recipe)

    def _save_checkpoint(self, model, trial) -> None:
        with self.ema.swap(self.model) if self.ema and self.model else contextlib.nullcontext():
            super()._save_checkpoint(model, trial)

    def evaluate(self, eval_dataset=None, ignore_keys=None, metric_key_prefix="eval") -> dict[str, float]:
        model: Any = self.model
        model.eval()
        right = total = 0
        with torch.no_grad(), self.ema.swap(model) if self.ema else contextlib.nullcontext():
            for batch in self.get_eval_dataloader(eval_dataset):
                batch = self._prepare_inputs(batch)
                scores, _ = _forward(model, batch)
                r, t = ambiguous_exact_counts(scores, batch["correct_mask"], batch["eval_mask"])
                right, total = right + r, total + t
        metrics = {f"{metric_key_prefix}_ambiguous_exact": right / total if total else 0.0}
        self.log(metrics)
        self.control = self.callback_handler.on_evaluate(self.args, self.state, self.control, metrics)
        return metrics


def soup(run_dirs: list[Path], out: Path) -> None:
    """Average model.safetensors over runs; every other file comes from the first run.

    vocab.json, scorer.json and recipe.json must be byte-identical across runs (metrics.json is per run).
    """
    for name in ("vocab.json", "scorer.json", "recipe.json"):
        blobs = {(d / name).read_bytes() if (d / name).exists() else None for d in run_dirs}
        if len(blobs) > 1:
            raise ValueError(f"{name} differs between runs; cannot soup them")
    states = [load_file(d / "model.safetensors") for d in run_dirs]
    mean = {k: torch.stack([s[k].float() for s in states]).mean(0).to(states[0][k].dtype) for k in states[0]}
    out.mkdir(parents=True, exist_ok=True)
    for f in run_dirs[0].iterdir():
        if f.is_file() and f.name != "model.safetensors":
            shutil.copy2(f, out / f.name)
    save_file({k: v.contiguous() for k, v in mean.items()}, out / "model.safetensors")


def _reinit_top_layers(encoder: PreTrainedModel, n: int) -> None:
    layers: Any = encoder.encoder.layer  # type: ignore[union-attr]
    for layer in layers[len(layers) - n:]:
        layer.apply(encoder._init_weights)


def _load_encoder_weights(model: CandidateScorer, path: str) -> None:
    state = {k: v for k, v in load_file(path).items() if k.startswith("encoder.")}
    if not state:
        raise ValueError(f"no 'encoder.' keys in {path}")
    result = model.load_state_dict(state, strict=False)
    missing = [k for k in result.missing_keys if k.startswith("encoder.")]
    if missing or result.unexpected_keys:
        raise ValueError(f"encoder keys do not match {path}: missing {missing[:3]}, "
                         f"unexpected {result.unexpected_keys[:3]}")


def train(r: Recipe, seed: int, data_dir: Path, out_dir: Path,
          encoder_factory: Callable[[], PreTrainedModel] | None = None,
          tokenizer: Any = None) -> dict[str, float]:
    train_sents = read_examples(data_dir / "examples_train.jsonl.gz")[:r.max_train_sentences]
    dev_sents = read_examples(data_dir / "examples_dev.jsonl.gz")
    vocab = build_vocab(train_sents)
    if r.init_from and not Path(r.init_from).is_file():  # before the encoder download
        raise FileNotFoundError(r.init_from)
    if tokenizer is None:
        tokenizer = AutoTokenizer.from_pretrained(ELECTRA_ID, revision=ELECTRA_REVISION)

    torch.manual_seed(0)  # model and heads are identical across seeds (needed for the weight soup)
    encoder = (encoder_factory or (lambda: AutoModel.from_pretrained(
        ELECTRA_ID, revision=ELECTRA_REVISION)))()
    if r.reinit_layers:
        _reinit_top_layers(encoder, r.reinit_layers)
    model = CandidateScorer(
        encoder, n_tags=len(vocab.tags), n_ud_tags=len(vocab.ud_tags),
        n_lemmas=len(vocab.lemmas_in) if r.lemma_vector else 0,
        word_vector=r.word_vector,  # type: ignore[arg-type]
        aux=AuxSizes.of(vocab) if r.aux_lambda > 0 else None)
    if r.init_from:
        _load_encoder_weights(model, r.init_from)
    set_seed(seed)  # seed only changes data order and dropout

    def records(sents: list) -> list[dict]:
        return [rec for s in sents for rec in encode(s, tokenizer, vocab)]

    args = TrainingArguments(
        output_dir=str(out_dir / "checkpoints"), remove_unused_columns=False, eval_strategy="epoch",
        save_strategy="epoch", load_best_model_at_end=True, metric_for_best_model="ambiguous_exact",
        greater_is_better=True, save_total_limit=1, per_device_train_batch_size=r.batch_sentences,
        num_train_epochs=r.epochs, lr_scheduler_type="linear", warmup_ratio=r.warmup_ratio,
        max_grad_norm=1.0, fp16=torch.cuda.is_available(), report_to=[], seed=seed,
        dataloader_pin_memory=False)
    trainer = SelectorTrainer(
        model=model, args=args, train_dataset=records(train_sents), eval_dataset=records(dev_sents),
        data_collator=Collator(tokenizer.pad_token_id), optimizers=(make_optimizer(model, r), None),
        callbacks=[EarlyStoppingCallback(r.patience)] if r.patience else None, recipe=r)
    trainer.train()

    evals = [(e["epoch"], e["eval_ambiguous_exact"]) for e in trainer.state.log_history
             if "eval_ambiguous_exact" in e]
    best_epoch, best = max(evals, key=lambda e: e[1])  # first maximum, like the Trainer's own choice
    model.save(out_dir)
    vocab.save(out_dir / "vocab.json")
    tokenizer.save_pretrained(out_dir)
    (out_dir / "recipe.json").write_text(json.dumps(
        {**asdict(r), "encoder_id": ELECTRA_ID, "revision": ELECTRA_REVISION}, indent=1), encoding="utf-8")
    metrics = {"dev_ambiguous_exact": best, "best_epoch": best_epoch, "epochs_run": len(evals), "seed": seed}
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    shutil.rmtree(out_dir / "checkpoints", ignore_errors=True)
    return metrics
