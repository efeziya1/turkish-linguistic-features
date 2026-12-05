import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "plan/data/scripts"))

from secici_olc import Candidate  # noqa: E402

from tests.training.helpers import FakeTokenizer, tiny_run_dir  # noqa: E402
from training.predict.selector import make_model_selector  # noqa: E402


def test_model_selector_picks_candidate_and_minus_one_without(tmp_path):
    sel = make_model_selector(tiny_run_dir(tmp_path), tokenizer=FakeTokenizer())
    picks = sel(["Yüzünü", "."], [[Candidate("[yüz:Noun] yüz:Noun+A3sg+ü:P3sg+nü:Acc", ()),
                                   Candidate("[yüz:Noun] yüz:Noun+A3sg+ün:P2sg+ü:Acc", ())], []])
    assert picks[1] == -1 and picks[0] in (0, 1)
