import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("transformers")

from training.data.examples import (  # noqa: E402
    UPOS,
    Collator,
    SentenceExample,
    WordExample,
    assign_window,
    build_vocab,
    cand_tags,
    encode,
    is_evaluated,
    is_trained,
    read_examples,
    windows,
    write_examples,
)

from .helpers import FakeTokenizer, sent_2_words, tiny_vocab  # noqa: E402


def test_cand_tags_groups_after_derivation():
    m = [["Num", "yüz", False], ["Zero", "", True], ["Noun", "", False], ["A3sg", "", False]]
    assert cand_tags(m) == (("Num", 0), ("Zero", 1), ("Noun", 1), ("A3sg", 1))


def test_is_trained_needs_two_candidates_and_a_correct_one():
    t = (("Noun", 0),)
    assert is_trained(WordExample("x", (t, t), ("x", "x"), (1,), "NOUN", "_", "x"))
    assert not is_trained(WordExample("x", (t, t), ("x", "x"), (), "NOUN", "_", "x"))  # out of candidates
    assert not is_trained(WordExample("x", (t,), ("x",), (0,), "NOUN", "_", "x"))  # single candidate
    assert is_evaluated(WordExample("x", (t, t), ("x", "x"), (), "NOUN", "_", "x"))


def test_examples_jsonl_roundtrip(tmp_path):
    write_examples(tmp_path / "e.jsonl.gz", [sent_2_words()])
    assert read_examples(tmp_path / "e.jsonl.gz") == [sent_2_words()]


def test_windows_cover_with_overlap():
    assert windows(10) == [(0, 10)]
    assert windows(1000) == [(0, 510), (382, 892), (764, 1000)]


def test_assign_window_prefers_most_context():
    wins = [(0, 510), (382, 892)]
    assert assign_window(100, wins) == 0 and assign_window(450, wins) == 1


def test_encode_first_and_last_subword():
    enc = encode(sent_2_words(), FakeTokenizer(), tiny_vocab())
    assert len(enc) == 1 and enc[0]["word_first"] == [1, 3] and enc[0]["word_last"] == [2, 4]
    assert enc[0]["input_ids"][0] == 1 and enc[0]["input_ids"][-1] == 2
    assert enc[0]["train_mask"] == [True, False] and enc[0]["eval_mask"] == [True, False]


def test_build_vocab_reserves_pad_and_unk_and_feats_none():
    v = tiny_vocab()
    assert v.tags["<pad>"] == 0 and v.tags["<unk>"] == 1 and list(v.upos) == list(UPOS)
    assert "_none" in v.feats["Case"] and "Acc" in v.feats["Case"]


def test_collator_pads_with_false_masks():
    one = encode(sent_2_words(), FakeTokenizer(), tiny_vocab())[0]
    short = {**one, **{k: v[:1] for k, v in one.items() if k != "input_ids"}}  # W = 1
    b = Collator(pad_id=0)([one, short])
    assert b["cand_mask"].shape == (2, 2, 2) and b["cand_mask"].dtype == torch.bool
    assert not b["cand_mask"][1, 1].any() and b["upos_label"][1, 1] == -100


def test_encode_long_sentence_scores_every_word_in_one_window():
    words = tuple(WordExample(f"w{i}", ((("Noun", 0),),) * 2, ("a", "a"), (0,), "NOUN", "_", "a")
                  for i in range(700))
    sent = SentenceExample("BOUN", "long", words)
    enc = encode(sent, FakeTokenizer(), build_vocab([sent]))
    assert len(enc) == 2
    assert sum(sum(r["train_mask"]) for r in enc) == 700
    assert all(len(r["input_ids"]) <= 512 for r in enc)


def test_build_vocab_counts_lemma_once_per_word():
    t = (("Noun", 0),)
    twin = WordExample("x", (t, t), ("yüz", "yüz"), (0,), "NOUN", "_", "x")  # two candidates, same lemma
    v = build_vocab([SentenceExample("BOUN", "s", (twin,))])
    assert "yüz" not in v.lemmas_in
    v = build_vocab([SentenceExample("BOUN", "s", (twin, twin))])
    assert "yüz" in v.lemmas_in
