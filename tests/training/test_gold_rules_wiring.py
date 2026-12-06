from pathlib import Path

from training.data.examples import build_examples

HEADER = "bank form upos deprel feats_has no_analysis_tag set_upos set_feats drop_feats note".split()
ROW = "1\töyküler\töykü\tNOUN\t_\tCase=Acc|Number=Plur|Person=3\t0\tobj\t_\t_\n\n"


def _correct_tags(path: Path, rules: Path | None) -> set[str]:
    [sent] = build_examples("BOUN", path, rules_path=rules)
    [w] = sent.words
    return {t for i in w.correct for t in w.cand_ud[i]}


def test_build_examples_gold_rules_change_the_correct_candidate(tmp_path):
    conllu = tmp_path / "x.conllu"
    conllu.write_text("# sent_id = s1\n# text = öyküler\n" + ROW, encoding="utf-8")
    rules = tmp_path / "rules.tsv"
    rules.write_text("\t".join(HEADER) + "\nBOUN\t*\tNOUN\tobj\tCase=Acc\tAcc\t*\tCase=Nom\t*\tEfe, test\n",
                     encoding="utf-8")
    assert "0:Case=Acc" in _correct_tags(conllu, None)
    assert "0:Case=Nom" in _correct_tags(conllu, rules)
