"""Shared fixtures for the training tests (tasks 6-9). Needs torch and transformers."""

from pathlib import Path

from transformers import ElectraConfig, ElectraModel

from training.data.examples import Collator, SentenceExample, WordExample, build_vocab, encode


class FakeTokenizer:
    cls_token_id, sep_token_id, pad_token_id = 1, 2, 0
    _PIECES = {"Yüzünü": ["Yü", "zünü"], "yıkadı": ["yıka", "dı"]}

    def __init__(self) -> None:
        self._ids: dict[str, int] = {}

    def __call__(self, words, is_split_into_words=True, add_special_tokens=False):
        ids: list[int] = []
        word_ids: list[int] = []
        for i, w in enumerate(words):
            for piece in self._PIECES.get(w, [w]):
                ids.append(self._ids.setdefault(piece, 5 + len(self._ids)))
                word_ids.append(i)
        return _Encoding(ids, word_ids)

    def save_pretrained(self, path) -> None:
        pass


class _Encoding(dict):
    def __init__(self, ids: list[int], word_ids: list[int]) -> None:
        super().__init__(input_ids=ids)
        self._word_ids = word_ids

    def word_ids(self) -> list[int]:
        return self._word_ids


def sent_2_words() -> SentenceExample:
    yuz = (("Noun", 0), ("A3sg", 0), ("P3sg", 0), ("Acc", 0))
    yuz2 = (("Noun", 0), ("A3sg", 0), ("P2sg", 0), ("Acc", 0))
    yika = (("Verb", 0), ("Past", 0), ("A3sg", 0))
    return SentenceExample("BOUN", "t1", (
        WordExample("Yüzünü", (yuz, yuz2), ("yüz", "yüz"), (0,), "NOUN",
                    "Case=Acc|Number[psor]=Sing|Person[psor]=3", "yüz",
                    (("0:UPOS=NOUN", "0:Case=Acc"), ("0:UPOS=NOUN", "0:Case=Acc", "0:Person[psor]=2"))),
        WordExample("yıkadı", (yika,), ("yıkamak",), (0,), "VERB", "Tense=Past", "yıka",
                    (("0:UPOS=VERB", "0:Tense=Past"),)),
    ))


def tiny_encoder() -> ElectraModel:
    return ElectraModel(ElectraConfig(vocab_size=50, embedding_size=16, hidden_size=32,
                                      num_hidden_layers=2, num_attention_heads=2, intermediate_size=64))


def tiny_vocab():
    # The extra word lifts candidate lemma "yüz" to the count-2 threshold; its gold lemma is unique,
    # so lemmas_out stays empty (no lemma aux head in the tiny model).
    t = (("Noun", 0),)
    word = WordExample("yüzü", (t, t), ("yüz", "yüz"), (0,), "NOUN", "_", "zz",
                       (("0:UPOS=NOUN",), ("0:UPOS=NOUN", "0:Case=Acc")))
    extra = SentenceExample("BOUN", "t2", (word,))
    return build_vocab([sent_2_words(), extra])


def tiny_batch():
    return Collator(0)(encode(sent_2_words(), FakeTokenizer(), tiny_vocab()))


def tiny_scorer(**kw):
    from training.model.scorer import CandidateScorer  # Task 7

    return CandidateScorer(tiny_encoder(), n_tags=len(tiny_vocab().tags),
                           n_ud_tags=len(tiny_vocab().ud_tags), **kw)


def tiny_run_dir(tmp_path: Path) -> Path:
    from training.data.examples import write_examples
    from training.train.loop import Recipe, train

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    for split in ("train", "dev"):
        write_examples(data_dir / f"examples_{split}.jsonl.gz", [sent_2_words()])
    train(Recipe("tiny", epochs=1, batch_sentences=1), 0, data_dir, tmp_path / "run",
          encoder_factory=tiny_encoder, tokenizer=FakeTokenizer())
    return tmp_path / "run"
