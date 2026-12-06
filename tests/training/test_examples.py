import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("transformers")

from training.data.examples import (  # noqa: E402
    UPOS,
    Collator,
    SentenceExample,
    Vocab,
    WordExample,
    assign_window,
    build_vocab,
    cand_tags,
    encode,
    is_evaluated,
    is_trained,
    read_examples,
    ud_tags,
    windows,
    write_examples,
)

from .helpers import FakeTokenizer, sent_2_words, tiny_vocab  # noqa: E402


def test_cand_tags_groups_after_derivation():
    m = [["Num", "yüz", False], ["Zero", "", True], ["Noun", "", False], ["A3sg", "", False]]
    assert cand_tags(m) == (("Num", 0), ("Zero", 1), ("Noun", 1), ("A3sg", 1))


def test_is_trained_needs_two_candidates_and_a_correct_one():
    t = (("Noun", 0),)
    assert is_trained(WordExample("x", (t, t), ("x", "x"), (1,), "NOUN", "_", "x", ((), ())))
    assert not is_trained(WordExample("x", (t, t), ("x", "x"), (), "NOUN", "_", "x", ((), ())))  # no gold
    assert not is_trained(WordExample("x", (t,), ("x",), (0,), "NOUN", "_", "x", ((),)))  # single candidate
    assert is_evaluated(WordExample("x", (t, t), ("x", "x"), (), "NOUN", "_", "x", ((), ())))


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
    words = tuple(WordExample(f"w{i}", ((("Noun", 0),),) * 2, ("a", "a"), (0,), "NOUN", "_", "a", ((), ()))
                  for i in range(700))
    sent = SentenceExample("BOUN", "long", words)
    enc = encode(sent, FakeTokenizer(), build_vocab([sent]))
    assert len(enc) == 2
    assert sum(sum(r["train_mask"]) for r in enc) == 700
    assert all(len(r["input_ids"]) <= 512 for r in enc)


def test_build_vocab_counts_lemma_once_per_word():
    t = (("Noun", 0),)
    twin = WordExample("x", (t, t), ("yüz", "yüz"), (0,), "NOUN", "_", "x", ((), ()))  # same lemma twice
    v = build_vocab([SentenceExample("BOUN", "s", (twin,))])
    assert "yüz" not in v.lemmas_in
    v = build_vocab([SentenceExample("BOUN", "s", (twin, twin))])
    assert "yüz" in v.lemmas_in


def test_ud_tags_single_word():
    got = ud_tags((("iyi", "NOUN", "Case=Nom|Number=Sing"),))
    assert got == ("0:UPOS=NOUN", "0:Case=Nom", "0:Number=Sing")


def test_ud_tags_mwt_and_empty_feats():
    key = (("var", "ADJ", "_"), ("i", "AUX", "Tense=Pres"))
    assert ud_tags(key) == ("0:UPOS=ADJ", "1:UPOS=AUX", "1:Tense=Pres")


def test_examples_roundtrip_keeps_cand_ud(tmp_path):
    write_examples(tmp_path / "e.jsonl.gz", [sent_2_words()])
    got = read_examples(tmp_path / "e.jsonl.gz")[0].words[0]
    assert got.cand_ud == sent_2_words().words[0].cand_ud and isinstance(got.cand_ud[0], tuple)


def test_build_vocab_collects_ud_tags():
    v = tiny_vocab()
    assert v.ud_tags["<pad>"] == 0 and v.ud_tags["<unk>"] == 1
    assert {"0:UPOS=NOUN", "0:Case=Acc", "0:Person[psor]=2", "0:Tense=Past"} <= set(v.ud_tags)


def test_encode_emits_ud_ids_per_candidate():
    v = tiny_vocab()
    rec = encode(sent_2_words(), FakeTokenizer(), v)[0]
    t = v.ud_tags
    assert rec["ud_ids"][0] == [[t["0:UPOS=NOUN"], t["0:Case=Acc"]],
                                [t["0:UPOS=NOUN"], t["0:Case=Acc"], t["0:Person[psor]=2"]]]


def test_collator_pads_ud_ids():
    b = Collator(0)(encode(sent_2_words(), FakeTokenizer(), tiny_vocab()))
    assert b["ud_ids"].shape == (1, 2, 2, 3)
    assert b["ud_ids"][0, 0, 0, 2] == 0 and b["ud_ids"][0, 0, 1, 2] != 0


def test_read_examples_old_format_without_cand_ud_fails(tmp_path):
    import gzip
    import json
    from dataclasses import asdict

    row = asdict(sent_2_words())
    for w in row["words"]:
        del w["cand_ud"]
    with gzip.open(tmp_path / "old.jsonl.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match=r"old-format examples file .*old\.jsonl\.gz.*regenerate"):
        read_examples(tmp_path / "old.jsonl.gz")


def test_vocab_load_old_json_without_ud_tags_fails(tmp_path):
    import json
    from dataclasses import asdict

    d = asdict(tiny_vocab())
    del d["ud_tags"]
    (tmp_path / "v.json").write_text(json.dumps(d))
    with pytest.raises(ValueError, match=r"old-format vocab file .*v\.json.*ud_tags.*retrain"):
        Vocab.load(tmp_path / "v.json")


class _PiecelessTokenizer(FakeTokenizer):
    _PIECES = {**FakeTokenizer._PIECES, "​": []}


def test_encode_candidate_word_without_subword_pieces_raises():
    s = sent_2_words()
    w = s.words[0]
    zw = WordExample("\u200b", w.cands, w.cand_lemmas, (0,), "X", "_", "x", w.cand_ud)
    sent = SentenceExample("BOUN", "t2", (s.words[0], zw))
    with pytest.raises(ValueError, match="no subword pieces.*t2"):
        encode(sent, _PiecelessTokenizer(), tiny_vocab())


def test_encode_word_without_pieces_and_candidates_is_skipped():
    s = sent_2_words()
    zw = WordExample("\u200b", (), (), (), "X", "_", "x", ())
    recs = encode(SentenceExample("BOUN", "t3", (s.words[0], zw)), _PiecelessTokenizer(), tiny_vocab())
    assert recs[0]["cand_mask"][1] == []


def test_word_example_candidate_aligned_fields_must_match_length():
    w = sent_2_words().words[0]
    with pytest.raises(ValueError, match="Yüzünü.*2 candidates.*1 cand_ud"):
        WordExample(w.form, w.cands, w.cand_lemmas, w.correct, w.upos, w.feats, w.lemma, w.cand_ud[:1])
    with pytest.raises(ValueError, match="cand_lemmas"):
        WordExample(w.form, w.cands, w.cand_lemmas[:1], w.correct, w.upos, w.feats, w.lemma, w.cand_ud)
