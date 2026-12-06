import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "plan/data/scripts"))

from secici_olc import Candidate  # noqa: E402

from tests.training.helpers import FakeTokenizer, tiny_run_dir  # noqa: E402
from training.predict.selector import make_model_selector  # noqa: E402


def test_model_selector_picks_reading_and_minus_one_without(tmp_path):
    sel = make_model_selector(tiny_run_dir(tmp_path), tokenizer=FakeTokenizer())
    picks = sel(["Yüzünü", "."], [[
        Candidate("[yüz:Noun] yüz:Noun+A3sg+ü:P3sg+nü:Acc", ((("yüz", "NOUN", "Case=Acc"),),)),
        Candidate("[yüz:Noun] yüz:Noun+A3sg+ün:P2sg+ü:Acc", ((("yüz", "NOUN", "Case=Acc|Person[psor]=2"),),)),
    ], []])
    assert picks[1] == -1 and picks[0] in (0, 1)


def test_model_selector_feeds_ud_ids_to_model(tmp_path, monkeypatch):
    from training.model.scorer import CandidateScorer

    seen = {}
    real = CandidateScorer.forward

    def spy(self, *a, **kw):
        seen.update(kw)
        return real(self, *a, **kw)

    monkeypatch.setattr(CandidateScorer, "forward", spy)
    sel = make_model_selector(tiny_run_dir(tmp_path), tokenizer=FakeTokenizer())
    ud = ((("yüz", "NOUN", "Case=Acc"),),)
    sel(["Yüzünü"], [[Candidate("[yüz:Noun] yüz:Noun+A3sg+ü:P3sg+nü:Acc", ud),
                      Candidate("[yüz:Noun] yüz:Noun+A3sg+ün:P2sg+ü:Acc", ud)]])
    assert seen["ud_ids"].numel() > 0 and (seen["ud_ids"] != 0).any()
