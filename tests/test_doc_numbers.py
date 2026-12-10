"""Numbers written in the docs match the code (2026-12-04, Efe).

The docs state counts by hand: 226 features, 212 citations, 23 verified… Each new feature
changed some of them and one place was always missed ("81 features", "11 without a
citation", "118 computed with the tool's own rules" all outlived the three emoji keys).
Here every such number is computed from the registry, the verification report's rows or
``analyze`` itself, and compared with what the docs say.

``CLAIMS`` lists each sentence by a regex whose named groups are fact names; a group
named ``tr_keys__b`` is the fact ``tr_keys`` again. A claim that is no longer found also
fails: when a sentence is rewritten, update its regex here, or delete the claim with the
number.

Generated files (``docs/reference/features.md``, the verification reports) are left out:
``test_kaynak_esligi.py`` already checks that they are current.
"""

import dataclasses
import math
import re
import warnings
from collections import Counter
from pathlib import Path

import pytest

import turkish_linguistic_features as tlf
from scripts import generate_verification_report as G

pytestmark = [pytest.mark.tr_model, pytest.mark.en_model, pytest.mark.cmudict]

KOK = Path(__file__).resolve().parents[1]

COZUMLEYICI_GIRDILERI = {"pos_data", "lemma_tokens", "morph_tags", "morpheme_lists", "dep_data"}


def _durumlar(lang: str) -> tuple[Counter, dict[str, set[str]], dict[str, str], list[dict]]:
    """Per-feature status as the report counts it: the count per status, the comparison kinds
    of ✅ features, each feature's status, and the report rows themselves."""
    satirlar = G.rapor_satirlari(lang)
    durumlar: dict[str, set[str]] = {}
    turler: dict[str, set[str]] = {}
    for s in satirlar:
        durumlar.setdefault(s["anahtar"], set()).add(s["durum"])
        if s["durum"] == G.BIREBIR:
            turler.setdefault(s["anahtar"], set()).add(s["tur"])
    oncelik = (G.UYUSMAZLIK, G.BIREBIR, G.SAPMA, G.ACIK)
    durum = {k: next((d for d in oncelik if d in ds), next(iter(ds)))
             for k, ds in durumlar.items()}
    return Counter(durum.values()), turler, durum, satirlar


# Counts written as words: "twelve public names", "on iki adı".
_SAYI_SOZCUKLERI = {
    **{w: n for n, w in enumerate(("one two three four five six seven eight nine ten eleven "
                                   "twelve thirteen fourteen fifteen sixteen seventeen eighteen "
                                   "nineteen twenty").split(), 1)},
    **{w: n for n, w in enumerate(("bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz",
                                   "dokuz", "on"), 1)},
    **{f"on {w}": 10 + n for n, w in enumerate(("bir", "iki", "üç", "dört", "beş", "altı",
                                                "yedi", "sekiz", "dokuz"), 1)},
}


def _yazili_sayi(yazili: str) -> float:
    """A number as the docs write it: digits (`229`), a decimal (`3.4`, `3,4`) or a word."""
    sozcuk = yazili.strip().lower()
    if sozcuk in _SAYI_SOZCUKLERI:
        return _SAYI_SOZCUKLERI[sozcuk]
    return float(sozcuk.replace(",", ".")) if re.search(r"[.,]", sozcuk) else int(sozcuk)


@pytest.fixture(scope="module")
def facts() -> dict[str, float]:
    f: dict[str, float] = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for lang in ("tr", "en"):
            anahtarlar = list(tlf.analyze(G.ORNEK_METIN[lang], lang=lang))
            tanim = {k: tlf.describe_feature(k) for k in anahtarlar}
            kunyeler = [d["citation"] for d in tanim.values() if d["citation"]]
            sayim, turler, durum, rapor = _durumlar(lang)
            gruplar = Counter(d["group"] for d in tanim.values())
            okunabilirlik = {k for k in anahtarlar if tanim[k]["group"] == "readability"}
            f.update({
                f"{lang}_keys": len(anahtarlar),
                f"{lang}_csv_columns": len(anahtarlar) + 3,     # source, segment_id, label
                f"{lang}_cited": len(kunyeler),
                f"{lang}_uncited": len(anahtarlar) - len(kunyeler),
                f"{lang}_secondary": sum(1 for k in kunyeler if "as cited in" in k),
                f"{lang}_candidates": sum(sayim[d] for d in G.ADAY_DURUMLAR),
                f"{lang}_non_candidates": sum(sayim[d] for d in G.ADAY_OLMAYAN),
                f"{lang}_matched": sayim[G.BIREBIR],
                f"{lang}_deviation": sayim[G.SAPMA],
                f"{lang}_tested": sayim[G.BIREBIR] + sayim[G.SAPMA],
                f"{lang}_open": sayim[G.ACIK],
                f"{lang}_tag_ratio": sayim[G.SEMA],
                f"{lang}_plain": sayim[G.KAYNAK_YOK],
                f"{lang}_tool_specific": sayim[G.ARACA_OZGU],
                f"{lang}_calibrated": sayim[G.KALIBRE],
                # Cited but not a candidate: ⚫ tag ratio, 🔧 tool-specific, 📐 calibrated.
                f"{lang}_cited_non_candidates": sayim[G.SEMA] + sayim[G.ARACA_OZGU]
                + sayim[G.KALIBRE],
                f"{lang}_matched_by_formula": sum(1 for t in turler.values() if t == {G.FORMUL}),
                f"{lang}_needs_analyser": sum(
                    1 for d in tanim.values() if set(d["inputs"]) & COZUMLEYICI_GIRDILERI),
                f"{lang}_readability": len(okunabilirlik),
                **{f"{lang}_group_{g}": n for g, n in gruplar.items()},
            })
            f[f"{lang}_own_rules"] = f[f"{lang}_keys"] - f[f"{lang}_needs_analyser"]
            # ✅ and 🔍 per group, for the table in the verification pages.
            for k, d in durum.items():
                for ad, aranan in (("matched_in", G.BIREBIR), ("open_in", G.ACIK)):
                    if d == aranan:
                        olgu = f"{lang}_{ad}_{tlf.describe_feature(k)['group']}"
                        f[olgu] = f.get(olgu, 0) + 1
            # 🟡 rows: how far the tool is from the published value (% of it, and points).
            for s in rapor:
                if s["durum"] == G.SAPMA:
                    f[f"{lang}_{s['anahtar']}_dev_pct"] = round(
                        abs(s["fark"]) / abs(s["beklenen"]) * 100, 1)
                    f[f"{lang}_{s['anahtar']}_dev_points"] = round(abs(s["fark"]), 2)
            f[f"_{lang}_readability_keys"] = okunabilirlik          # for the set differences
            f.setdefault("_secondary_keys", set()).update(
                k for k, d in tanim.items() if d["citation"] and "as cited in" in d["citation"])
        f["tr_only_readability"] = len(f.pop("_tr_readability_keys") - f["_en_readability_keys"])
        f["en_only_readability"] = len(f.pop("_en_readability_keys")
                                       - set(tlf.analyze(G.ORNEK_METIN["tr"],
                                                         groups=["readability"])))
        f["secondary"] = len(f.pop("_secondary_keys"))       # both languages together
        f["tr_extra_keys"] = f["tr_keys"] - f["en_keys"]
        f["tr_extra_readability"] = f["tr_only_readability"] - f["en_only_readability"]
        # Groups of a Turkish analysis; `custom_ngrams` is the 13th, only when asked for.
        f["groups"] = sum(1 for k in f if k.startswith("tr_group_"))
        f["params"] = len(dataclasses.fields(tlf.FeatureParams))
        from turkish_linguistic_features.features._registry_texts import BIBLIOGRAPHY
        from turkish_linguistic_features.features.registry import STATIC_GROUP_KEYS
        f["bibliography"] = len(BIBLIOGRAPHY)
        f["static_keys"] = len({k for ks in STATIC_GROUP_KEYS.values() for k in ks})
        f["public_names"] = len(tlf.__all__)
        f["readability_lexical"] = len(tlf.analyze("Kısa bir tümce. " * 5,
                                                   groups=["readability", "lexical"]))
        f["tr_short_nan"] = sum(math.isnan(v) for v in tlf.analyze("Kısa bir tümce.").values())
        f["en_short_nan"] = sum(math.isnan(v) for v in
                                tlf.analyze("A short sentence.", lang="en").values())
    return f


# (file, regex). Named groups are fact names; `__x` repeats a fact.
CLAIMS = [
    # ── front pages ────────────────────────────────────────────────────
    ("README.md", r"Extracts (?P<tr_keys>\d+) quantitative linguistic features from Turkish "
                  r"text and (?P<en_keys>\d+) from\s+English"),
    ("README.md", r"(?P<tr_cited>\d+) of the Turkish features\s+and (?P<en_cited>\d+) of the "
                  r"English ones cite"),
    ("README.md", r"# (?P<tr_keys>\d+) features \(TR\) / (?P<en_keys>\d+) \(EN\)"),
    ("CITATION.cff", r"(?P<tr_keys>\d+) features for Turkish, (?P<en_keys>\d+) for English\. "
                     r"(?P<tr_cited>\d+) of the Turkish"),
    ("docs/index.md", r"Türkçe metinden \*\*(?P<tr_keys>\d+)\*\*, İngilizce metinden "
                      r"\*\*(?P<en_keys>\d+) nicel"),
    ("docs/index.md", r"Türkçedeki (?P<tr_keys>\d+) özniteliğin (?P<tr_cited>\d+)'\w+,\s+"
                      r"İngilizcedeki (?P<en_keys>\d+) özniteliğin (?P<en_cited>\d+)'\w+"),
    ("docs/index.md", r"Extracts (?P<tr_keys>\d+) quantitative linguistic features from Turkish "
                      r"text and (?P<en_keys>\d+) from\s+English"),
    ("docs/index.md", r"(?P<tr_cited>\d+) of the Turkish features\s+and (?P<en_cited>\d+) of the "
                      r"English ones"),
    # Table rows are labelled in both languages ("Öznitelik · Features"); [^|]* skips the label.
    ("docs/index.md", r"\| Öznitelik · Features \| (?P<tr_keys>\d+) \| (?P<en_keys>\d+) \|"),
    ("docs/index.md", r"\| Künyesi olan öznitelik[^|]*\| (?P<tr_cited>\d+) \| (?P<en_cited>\d+) \|"),
    ("docs/index.md", r"\| Künyesi olmayan, yalın tanım[^|]*\| (?P<tr_uncited>\d+) \| "
                      r"(?P<en_uncited>\d+) \|"),
    ("docs/index.md", r"sınanan öznitelik[^|]*\| (?P<tr_tested>\d+) \| (?P<en_tested>\d+) \|"),
    ("docs/index.md", r"örtüşen \(✅\)[^|]*\| (?P<tr_matched>\d+) \| (?P<en_matched>\d+) \|"),
    ("docs/index.md", r"\(🟡\)[^|]*\| (?P<tr_deviation>\d+) \| (?P<en_deviation>\d+) \|"),
    ("docs/index.md", r"\(🔍\)[^|]*\| (?P<tr_open>\d+) \| (?P<en_open>\d+) \|"),
    ("docs/index.md", r"\(⚫ 🔧 📐\)[^|]*\| (?P<tr_cited_non_candidates>\d+) \| "
                      r"(?P<en_cited_non_candidates>\d+) \|"),
    ("docs/index.md", r"Kaynakçada (?P<bibliography>\d+) eser"),
    ("docs/index.md", r"bibliography has (?P<bibliography>\d+) works"),
    ("mkdocs.yml", r"Türkçe metinden (?P<tr_keys>\d+), İngilizce metinden (?P<en_keys>\d+) nicel"),
    ("mkdocs.yml", r"extracts (?P<tr_keys>\d+) quantitative\s+linguistic features from Turkish "
                   r"text and (?P<en_keys>\d+) from English"),
    ("docs/tr/index.md", r"len\(oz\)\s+# (?P<tr_keys>\d+)"),
    ("docs/en/index.md", r"len\(oz\)\s+# (?P<en_keys>\d+)"),
    # ── public names (written as a word) ───────────────────────────────
    ("README.md", r"(?P<public_names>[A-Z][a-z]+) public names:"),
    ("docs/en/index.md", r"The library has \*\*(?P<public_names>[a-z]+)\*\* public names"),
    ("docs/tr/index.md", r"çağrılan \*\*(?P<public_names>[a-zçğıöşü ]+)\*\* adı var"),
    ("docs/reference/api.md", r"(?m)^(?P<public_names>[A-Z][a-z]+) names\. Everything else"),
    ("docs/reference/index.md", r"The (?P<public_names>[a-z]+) public names"),
    # ── reference ──────────────────────────────────────────────────────
    ("docs/reference/index.md", r"\((?P<static_keys>\d+) keys written out one by one, the 32 `char_`"),
    ("docs/reference/api.md", r"Changes the feature set \((?P<tr_keys>\d+) vs (?P<en_keys>\d+)\)"),
    # ── getting started ────────────────────────────────────────────────
    ("docs/tr/baslangic.md", r"```text\n(?P<tr_keys>\d+)\n```"),
    ("docs/tr/baslangic.md", r"\(`Kısa bir tümce\.`\) (?P<tr_keys>\d+)\s+öznitelikten "
                             r"\*\*(?P<tr_short_nan>\d+)'\w+\*\*"),
    ("docs/tr/baslangic.md", r"(?P<tr_csv_columns>\d+) sütun\. (?P<tr_csv_columns__b>\d+) sütun = "
                             r"(?P<tr_keys>\d+) öznitelik"),
    ("docs/en/getting-started.md", r"```text\n(?P<en_keys>\d+)\n```"),
    ("docs/en/getting-started.md", r"\(`A short sentence\.`\) \*\*(?P<en_short_nan>\d+) of\s+"
                                   r"(?P<en_keys>\d+)\*\*"),
    ("docs/en/getting-started.md", r"(?P<en_csv_columns>\d+) columns \((?P<en_keys>\d+) "
                                   r"features plus three"),
    # ── how-to ─────────────────────────────────────────────────────────
    ("docs/tr/nasil/tek-metin.md", r"len\(tr\)\s+# (?P<tr_keys>\d+)\nlen\(en\)\s+# "
                                   r"(?P<en_keys>\d+)"),
    ("docs/en/how-to/single-text.md", r"len\(tr\)\s+# (?P<tr_keys>\d+)\nlen\(en\)\s+# "
                                      r"(?P<en_keys>\d+)"),
    ("docs/tr/nasil/tek-metin.md", r"Türkçedeki (?P<tr_extra_keys>\d+) fazla öznitelik"),
    ("docs/en/how-to/single-text.md", r"The (?P<tr_extra_keys>\d+) extra Turkish features"),
    ("docs/tr/nasil/tek-metin.md", r"\*\*\+(?P<tr_group_morphological_akana>\d+)\*\* Akana"),
    ("docs/en/how-to/single-text.md", r"\*\*\+(?P<tr_group_morphological_akana>\d+)\*\* Akana"),
    ("docs/tr/nasil/tek-metin.md", r"\*\*\+(?P<tr_extra_readability>\d+)\*\* okunabilirlik\.\s+"
                                   r"Türkçeye özgü (?P<tr_only_readability>\d+) öznitelik"),
    ("docs/tr/nasil/tek-metin.md", r"İngilizceye özgü (?P<en_only_readability>\d+) öznitelik"),
    ("docs/en/how-to/single-text.md", r"\*\*\+(?P<tr_extra_readability>\d+)\*\* readability: "
                                      r"(?P<tr_only_readability>\d+) Turkish-only"),
    ("docs/en/how-to/single-text.md", r"(?P<en_only_readability>\d+) English-only features"),
    ("docs/tr/nasil/tek-metin.md", r"`phonological` grubu Türkçede (?P<tr_group_phonological>\d+), "
                                   r"İngilizcede (?P<en_group_phonological>\d+) öznitelik"),
    ("docs/en/how-to/single-text.md", r"`phonological` group has (?P<tr_group_phonological>\d+) "
                                      r"features in Turkish and (?P<en_group_phonological>\d+) "
                                      r"in English"),
    ("docs/tr/nasil/tek-metin.md", r"(?P<tr_keys>\d+) özniteliğin hepsi gerekmiyorsa"),
    ("docs/en/how-to/single-text.md", r"all (?P<tr_keys>\d+) features, pick groups"),
    ("docs/tr/nasil/tek-metin.md", r"\"lexical\"\]\)\nlen\(oz\)\s+# (?P<readability_lexical>\d+)"),
    ("docs/en/how-to/single-text.md", r"\"lexical\"\]\)\nlen\(oz\)\s+# "
                                      r"(?P<readability_lexical>\d+)"),
    ("docs/tr/nasil/korpus.md", r"(?P<tr_csv_columns>\d+) sütun\. (?P<tr_csv_columns__b>\d+) "
                                r"sütun = (?P<tr_keys>\d+) öznitelik"),
    ("docs/en/how-to/corpus.md", r"(?P<tr_csv_columns>\d+) columns\. (?P<tr_csv_columns__b>\d+) "
                                 r"columns = (?P<tr_keys>\d+) features"),
    ("docs/tr/nasil/kunye.md", r"Türkçedeki (?P<tr_keys>\d+) anahtarın \*\*(?P<tr_uncited>\d+)'"),
    ("docs/en/how-to/citations.md", r"\*\*(?P<tr_uncited>\d+) of the (?P<tr_keys>\d+)\*\* Turkish "
                                    r"keys"),
    ("docs/tr/nasil/kunye.md", r"İki dilde \*\*(?P<secondary>\d+)\*\* künye böyledir \(Türkçede "
                               r"(?P<tr_secondary>\d+);"),
    ("docs/en/how-to/citations.md", r"\*\*(?P<secondary>\d+)\*\* citations are like this across "
                                    r"both languages \((?P<tr_secondary>\d+) in"),
    ("docs/tr/aciklama/sinirliliklar.md", r"\*\*(?P<secondary>\d+)\*\* künye \(Türkçede "
                                          r"(?P<tr_secondary>\d+)\) `as cited in`"),
    ("docs/en/explanation/limitations.md", r"\*\*(?P<secondary>\d+)\*\* citations \("
                                           r"(?P<tr_secondary>\d+) in Turkish\) carry"),
    ("docs/tr/nasil/kunye.md", r"kaynakçasını verir — (?P<bibliography>\d+)"),
    ("docs/en/how-to/citations.md", r"not all (?P<bibliography>\d+) works"),
    ("docs/tr/nasil/parametreler.md", r"araçta (?P<params>\d+) parametre var"),
    ("docs/en/how-to/parameters.md", r"the tool has (?P<params>\d+), and"),
    # ── explanation ────────────────────────────────────────────────────
    ("docs/tr/aciklama/kavramlar.md", r"Türkçedeki (?P<tr_keys>\d+) öznitelik, dayandıkları"),
    ("docs/en/explanation/concepts.md", r"the (?P<tr_keys>\d+) Turkish features fall into"),
    ("docs/tr/aciklama/kavramlar.md", r"\*\*Alanyazın ölçüsü\*\* \(İng\. \*literature measure\*\) "
                                      r"\| (?P<tr_candidates>\d+) \|"),
    ("docs/en/explanation/concepts.md", r"\*\*Literature measure\*\* \| (?P<tr_candidates>\d+) \|"),
    ("docs/tr/aciklama/kavramlar.md", r"\*\*Etiket oranı\*\* \(İng\. \*tag ratio\*\) "
                                      r"\| (?P<tr_tag_ratio>\d+) \|"),
    ("docs/en/explanation/concepts.md", r"\*\*Tag ratio\*\* \| (?P<tr_tag_ratio>\d+) \|"),
    ("docs/tr/aciklama/kavramlar.md", r"\*\*Yalın tanım\*\* \(İng\. \*plain definition\*\) "
                                      r"\| (?P<tr_plain>\d+) \|"),
    ("docs/en/explanation/concepts.md", r"\*\*Plain definition\*\* \| (?P<tr_plain>\d+) \|"),
    ("docs/tr/aciklama/kavramlar.md", r"\*\*Araca özgü\*\* \(İng\. \*tool-specific\*\) "
                                      r"\| (?P<tr_tool_specific>\d+) \|"),
    ("docs/en/explanation/concepts.md", r"\*\*Tool-specific\*\* \| (?P<tr_tool_specific>\d+) \|"),
    ("docs/tr/aciklama/kavramlar.md", r"\*\*Kalibre edilmiş\*\* \(İng\. \*calibrated\*\) "
                                      r"\| (?P<tr_calibrated>\d+) \|"),
    ("docs/en/explanation/concepts.md", r"\*\*Calibrated\*\* \| (?P<tr_calibrated>\d+) \|"),
    ("docs/tr/aciklama/kavramlar.md", r"(?P<tr_keys>\d+) anahtarın (?P<tr_cited>\d+)'\w+ "
                                      r"künyesi vardır, (?P<tr_uncited>\d+)'\w+ yoktur"),
    ("docs/en/explanation/concepts.md", r"Of (?P<tr_keys>\d+) keys, (?P<tr_cited>\d+) have a "
                                        r"citation and (?P<tr_uncited>\d+) do not"),
    ("docs/tr/aciklama/kavramlar.md", r"Öznitelikler (?P<groups>\d+) gruba ayrılır"),
    ("docs/en/explanation/concepts.md", r"organized into (?P<groups>\d+) groups"),
    ("docs/tr/aciklama/kavramlar.md", r"(?P<tr_keys>\d+) sayı \(İngilizcede (?P<en_keys>\d+)\)"),
    ("docs/en/explanation/concepts.md", r"(?P<tr_keys>\d+) numbers \((?P<en_keys>\d+) in English\)"),
    ("docs/tr/aciklama/kavramlar.md", r"Türkçedeki (?P<tr_keys>\d+) öznitelikten "
                                      r"(?P<tr_needs_analyser>\d+)'\w+ bu iki çözümleyiciden en az "
                                      r"birine dayanır; kalan\s+(?P<tr_own_rules>\d+)'"),
    ("docs/en/explanation/concepts.md", r"Of the (?P<tr_keys>\d+) Turkish features, "
                                        r"(?P<tr_needs_analyser>\d+) depend on at least one of the "
                                        r"two\s+analyzers; the other (?P<tr_own_rules>\d+) are"),
    ("docs/tr/aciklama/dogrulama.md", r"Türkçede (?P<tr_secondary>\d+) künyede ikincildir"),
    ("docs/en/explanation/verification.md", r"secondary in (?P<tr_secondary>\d+) Turkish "
                                            r"citations"),
    ("docs/tr/aciklama/dogrulama.md", r"Künyesi olmayan (?P<tr_uncited>\d+) öznitelik yalın"),
    ("docs/en/explanation/verification.md", r"The (?P<tr_uncited>\d+) features without a "
                                            r"citation"),
    ("docs/tr/aciklama/dogrulama.md", r"Doğrulama adayı olan (?P<tr_candidates>\d+)\s+özniteliğin "
                                      r"(?P<tr_matched>\d+)'\w+"),
    ("docs/en/explanation/verification.md", r"(?P<tr_matched>\d+) of the (?P<tr_candidates>\d+) "
                                            r"candidate features are\s+verified in this layer"),
    ("docs/tr/aciklama/dogrulama.md", r"(?P<tr_keys>\d+) özniteliğin bir kısmı"),
    ("docs/en/explanation/verification.md", r"some of the (?P<tr_keys>\d+) features"),
    ("docs/tr/aciklama/dogrulama.md", r"Türkçede \*\*(?P<tr_non_candidates>\d+) öznitelik\*\* bu "
                                      r"dört türden biridir; kalan \*\*(?P<tr_candidates>\d+) "
                                      r"öznitelik\*\*"),
    ("docs/en/explanation/verification.md", r"In Turkish, \*\*(?P<tr_non_candidates>\d+) "
                                            r"features\*\* are one of these four; the remaining "
                                            r"\*\*(?P<tr_candidates>\d+) features\*\*"),
    ("docs/tr/aciklama/dogrulama.md", r"\*\*(?P<tr_candidates>\d+) aday özniteliğin "
                                      r"(?P<tr_matched>\d+)'\w+ doğrulanmış\*\* \(✅\), "
                                      r"(?P<tr_open>\d+)'\w+ 🔍"),
    ("docs/en/explanation/verification.md", r"\*\*(?P<tr_matched>\d+) of the (?P<tr_candidates>\d+) "
                                            r"candidate features are verified\*\* \(✅\),\s+"
                                            r"(?P<tr_open>\d+) are 🔍"),
    ("docs/tr/aciklama/dogrulama.md", r"`ari` kaynaktan %(?P<en_ari_dev_pct>[\d,]+) "
                                      r"\((?P<en_ari_dev_points>[\d,]+) puan\), "
                                      r"`flesch_kincaid_grade`\s+%(?P<en_flesch_kincaid_grade_dev_pct>"
                                      r"[\d,]+)\s+\((?P<en_flesch_kincaid_grade_dev_points>"
                                      r"[\d,]+) puan\)"),
    ("docs/en/explanation/verification.md", r"`ari` deviates from the\s+source by "
                                            r"(?P<en_ari_dev_pct>[\d.]+)% "
                                            r"\((?P<en_ari_dev_points>[\d.]+) points\), "
                                            r"`flesch_kincaid_grade` by "
                                            r"(?P<en_flesch_kincaid_grade_dev_pct>[\d.]+)% "
                                            r"\((?P<en_flesch_kincaid_grade_dev_points>[\d.]+) "
                                            r"points\)"),
    ("docs/tr/aciklama/dogrulama.md", r"Türkçede doğrulanan (?P<tr_matched>\d+) özniteliğin "
                                      r"(?P<tr_matched_by_formula>\d+)'"),
    ("docs/en/explanation/verification.md", r"Of the (?P<tr_matched>\d+) verified Turkish features, "
                                            r"(?P<tr_matched_by_formula>\d+) were tested"),
    ("docs/tr/aciklama/dogrulama.md", r"## Neden (?P<tr_open>\d+) öznitelik"),
    ("docs/en/explanation/verification.md", r"## Why (?P<tr_open>\d+) features"),
    ("docs/tr/aciklama/dogrulama.md", r"Türkçedeki (?P<tr_candidates>\d+) alanyazın ölçüsünün "
                                      r"yalnız (?P<tr_matched>\d+)'"),
    ("docs/en/explanation/verification.md", r"Only (?P<tr_matched>\d+) of the "
                                            r"(?P<tr_candidates>\d+) Turkish literature measures"),
    ("docs/tr/aciklama/sinirliliklar.md", r"`morphological_akana` grubundaki "
                                          r"(?P<tr_group_morphological_akana>\d+) öznitelik"),
    ("docs/en/explanation/limitations.md", r"The (?P<tr_group_morphological_akana>\d+) features "
                                           r"in the `morphological_akana` group"),
    ("docs/tr/aciklama/sinirliliklar.md", r"\*\*(?P<tr_candidates>\d+) aday özniteliğin "
                                          r"(?P<tr_matched>\d+)'\w+\*\* yayımlanmış bir örnekle "
                                          r"karşılaştırıldı ve hepsi örtüştü \(✅\)\. "
                                          r"\*\*(?P<tr_open>\d+)'\w+\*\*"),
    ("docs/en/explanation/limitations.md", r"\*\*(?P<tr_candidates>\d+) candidate features, "
                                           r"(?P<tr_matched>\d+) were compared with a published "
                                           r"example and all matched\*\* \(✅\)\. For "
                                           r"\*\*(?P<tr_open>\d+)\*\*"),
    ("docs/tr/aciklama/nan.md", r"\((?P<tr_keys>\d+), (?P<tr_short_nan>\d+)\)"),
    ("docs/tr/aciklama/nan.md", r"(?P<tr_keys>\d+) öznitelikten \*\*(?P<tr_short_nan>\d+)'\w+\*\*"),
    ("docs/en/explanation/nan.md", r"\((?P<en_keys>\d+), (?P<en_short_nan>\d+)\)"),
    ("docs/en/explanation/nan.md", r"\*\*(?P<en_short_nan>\d+) of (?P<en_keys>\d+)\*\*"),
]

# The group table in both single-text pages: | `group` | … | count |
GRUP_TABLOSU = ["docs/tr/nasil/tek-metin.md", "docs/en/how-to/single-text.md"]


def _kimlik(iddia: tuple[str, str]) -> str:
    return f"{iddia[0]}: {iddia[1][:40]}"


@pytest.mark.parametrize("iddia", CLAIMS, ids=_kimlik)
def test_doc_number_matches_the_code(facts, iddia):
    dosya, kalip = iddia
    metin = (KOK / dosya).read_text(encoding="utf-8")
    eslesmeler = list(re.finditer(kalip, metin))
    assert eslesmeler, (f"{dosya}: sentence not found — rewritten? Update its regex in "
                        f"CLAIMS.\n  {kalip}")
    for m in eslesmeler:
        for ad, yazili in m.groupdict().items():
            olgu = ad.split("__")[0]
            assert _yazili_sayi(yazili) == facts[olgu], (
                f"{dosya}: says {yazili} for {olgu}, the code gives {facts[olgu]}\n"
                f"  …{m.group(0)}…")


@pytest.mark.parametrize("dosya", GRUP_TABLOSU)
def test_group_table_counts(facts, dosya):
    metin = (KOK / dosya).read_text(encoding="utf-8")
    satirlar = re.findall(r"^\| `(\w+)` \|.*\| (\d+) \|$", metin, flags=re.M)
    assert len(satirlar) >= 12, f"{dosya}: group table not found"
    yanlis = [f"{g}: {n} ≠ {facts.get(f'tr_group_{g}')}" for g, n in satirlar
              if int(n) != facts.get(f"tr_group_{g}")]
    assert not yanlis, f"{dosya}: " + "; ".join(yanlis)


# The ✅/🔍 table by group in both verification pages (Turkish features).
DOGRULAMA_GRUP_TABLOSU = ["docs/tr/aciklama/dogrulama.md", "docs/en/explanation/verification.md"]


@pytest.mark.parametrize("dosya", DOGRULAMA_GRUP_TABLOSU)
def test_verification_group_table(facts, dosya):
    """Each row gives the group's ✅ and 🔍 as the report counts them, and every group with a
    ✅ has a row, so the ✅ column adds up to the verified count."""
    metin = (KOK / dosya).read_text(encoding="utf-8")
    tablo = re.search(r"^\| (?:Group|Grup) \| ✅ \| 🔍 \|\n\|[-:| ]+\|\n((?:\|.*\|\n)+)", metin,
                      flags=re.M)
    assert tablo, f"{dosya}: the ✅/🔍 table by group not found"
    satirlar = re.findall(r"^\| `(\w+)` \| (\d+) \| (\d+) \|$", tablo.group(1), flags=re.M)
    yanlis = [f"{g}: {ok}/{acik} ≠ {facts.get(f'tr_matched_in_{g}', 0)}/"
              f"{facts.get(f'tr_open_in_{g}', 0)}" for g, ok, acik in satirlar
              if (int(ok), int(acik)) != (facts.get(f"tr_matched_in_{g}", 0),
                                          facts.get(f"tr_open_in_{g}", 0))]
    eksik = sorted({k.removeprefix("tr_matched_in_") for k in facts
                    if k.startswith("tr_matched_in_")} - {g for g, _, _ in satirlar})
    assert not yanlis and not eksik, f"{dosya}: wrong {yanlis}; groups with a ✅ missing {eksik}"


def test_every_count_in_the_docs_is_claimed():
    """A written count of features/keys/citations/works that no claim covers is a number nobody
    checks: list it in CLAIMS (or reword it without the number)."""
    kalip = re.compile(r"\b(\d{2,3})\b(?=[^\n]{0,3}(?:'\w+)?\s*\**\s*(?:fixed |sabit )?"
                       r"(?:öznitelik|anahtar|künye|eser|feature|key|citation|works))")
    kapsanan: dict[str, set[int]] = {}
    for dosya, iddia_kalibi in CLAIMS:
        metin = (KOK / dosya).read_text(encoding="utf-8")
        for m in re.finditer(iddia_kalibi, metin):
            kapsanan.setdefault(dosya, set()).update(range(m.start(), m.end()))
    atlanan = {"docs/reference/features.md", "docs/dogrulama-raporu.md",
               "docs/verification-report.md"}
    dosyalar = ["README.md", "CITATION.cff", "mkdocs.yml",
                *(str(p.relative_to(KOK)).replace("\\", "/")
                  for p in sorted((KOK / "docs").rglob("*.md")))]
    acik = []
    for dosya in dosyalar:
        if dosya in atlanan:
            continue
        metin = (KOK / dosya).read_text(encoding="utf-8")
        for m in kalip.finditer(metin):
            if m.start(1) not in kapsanan.get(dosya, set()):
                satir = metin.count("\n", 0, m.start()) + 1
                acik.append(f"{dosya}:{satir}: {metin[m.start():m.start() + 40]!r}")
    assert not acik, "counts not covered by CLAIMS:\n" + "\n".join(acik)


# ── Turkish suffix after a count ──────────────────────────────────────

_BIRLER = dict(zip("123456789", ["bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz",
                                 "dokuz"], strict=True))
_ONLAR = dict(zip("123456789", ["on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş",
                                "seksen", "doksan"], strict=True))
_DAR = {"a": "ı", "ı": "ı", "e": "i", "i": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}


def _okunus_son_sozcugu(sayi: str) -> str:
    """The last word of the number read aloud: 124 → dört, 120 → yirmi, 200 → yüz."""
    s = sayi.lstrip("0") or "0"
    if s[-1] != "0":
        return _BIRLER[s[-1]]
    if len(s) > 1 and s[-2] != "0":
        return _ONLAR[s[-2]]
    return "yüz" if len(s) == 3 else "bin"


def _ek_uyuyor_mu(sayi: str, ek: str) -> bool:
    """A possessive suffix after a numeral: buffer s after a vowel, high vowel by harmony
    (17'si, 124'ü, 119'u, 23'ü, 212'si). Only the first vowel of the suffix is checked."""
    sozcuk = _okunus_son_sozcugu(sayi)
    son_unlu = [c for c in sozcuk if c in _DAR][-1]
    if (sozcuk[-1] in _DAR) != ek.startswith("s"):
        return False
    return next((c for c in ek if c in _DAR), None) == _DAR[son_unlu]


def test_turkish_suffix_after_each_count():
    """When a count changes, its suffix must follow (120'si → 119'u): every Turkish claim."""
    yanlis = []
    for dosya, kalip in CLAIMS:
        if "/en/" in dosya or dosya.endswith((".cff", "README.md")):
            continue
        metin = (KOK / dosya).read_text(encoding="utf-8")
        for m in re.finditer(kalip, metin):
            for ad in m.groupdict():
                sonrasi = re.match(r"'([a-zçğıöşü]+)", metin[m.end(ad):])
                if sonrasi and not _ek_uyuyor_mu(m.group(ad), sonrasi.group(1)):
                    yanlis.append(f"{dosya}: {m.group(ad)}'{sonrasi.group(1)}")
    assert not yanlis, "wrong suffix: " + ", ".join(yanlis)


@pytest.mark.parametrize("sayi, ek", [("17", "si"), ("124", "ü"), ("119", "u"), ("23", "ü"),
                                      ("212", "si"), ("120", "si"), ("105", "i"), ("44", "ü"),
                                      ("20", "si"), ("17", "sinin"), ("200", "ü")])
def test_suffix_rule(sayi, ek):
    assert _ek_uyuyor_mu(sayi, ek)


@pytest.mark.parametrize("sayi, ek", [("17", "ünün"), ("119", "si"), ("124", "i")])
def test_suffix_rule_refuses(sayi, ek):
    assert not _ek_uyuyor_mu(sayi, ek)


def _tablodan_sonra_bitisik(metin: str) -> list[int]:
    """Bir tablo satırının hemen ardından boş satırsız gelen metin satırları (1'den sayılır).

    Markdown böyle bir satırı tablonun son satırına hücre olarak katar. Kod blokları taranmaz."""
    satirlar = metin.splitlines()
    kodda, bulunan = False, []
    for i in range(1, len(satirlar)):
        if satirlar[i - 1].lstrip().startswith("```"):
            kodda = not kodda
        onceki, simdiki = satirlar[i - 1].strip(), satirlar[i].strip()
        if (not kodda and onceki.startswith("|") and onceki.endswith("|")
                and simdiki and not simdiki.startswith("|")):
            bulunan.append(i + 1)
    return bulunan


def test_tables_are_followed_by_a_blank_line():
    """A line right after a table is swallowed into its last row (2026-12-08, Efe)."""
    sayfalar = sorted((KOK / "docs").rglob("*.md")) + [
        KOK / "README.md", KOK / "examples" / "README.md", KOK / "examples" / "README.tr.md"]
    yanlis = [f"{p.relative_to(KOK).as_posix()}:{n}" for p in sayfalar
              for n in _tablodan_sonra_bitisik(p.read_text(encoding="utf-8"))]
    assert not yanlis, f"add a blank line after the table: {yanlis}"


def test_table_check_finds_a_swallowed_line():
    assert _tablodan_sonra_bitisik("| a |\n|---|\n| b |\nmetin\n") == [4]
    assert _tablodan_sonra_bitisik("| a |\n|---|\n| b |\n\nmetin\n") == []
    assert _tablodan_sonra_bitisik("```\n| a |\nmetin\n```\n") == []


# The table of which feature each parameter affects, in both parameter pages.
PARAMETRE_TABLOSU = ["docs/tr/nasil/parametreler.md", "docs/en/how-to/parameters.md"]


def _anahtarlar(hucre: str) -> set[str]:
    """`a`, `b` and ranges `kalyoncu_k1`–`kalyoncu_k3` as a set of keys."""
    anahtarlar = set()
    for parca in re.split(r",\s*", hucre):
        aralik = re.fullmatch(r"`(\w+?)(\d+)`–`(\w+?)(\d+)`", parca.strip())
        if aralik and aralik.group(1) == aralik.group(3):
            anahtarlar |= {f"{aralik.group(1)}{i}"
                           for i in range(int(aralik.group(2)), int(aralik.group(4)) + 1)}
        else:
            anahtarlar |= set(re.findall(r"`(\w+)`", parca))
    return anahtarlar


@pytest.mark.parametrize("dosya", PARAMETRE_TABLOSU)
def test_parameter_table_matches_the_registry(dosya):
    """Every parameter row lists exactly the features the registry says it affects (2026-12-08)."""
    from turkish_linguistic_features.features.registry import FEATURE_PARAMS
    metin = (KOK / dosya).read_text(encoding="utf-8")
    satirlar = dict(re.findall(r"^\| `(\w+)` \| [^|]+ \| (.+?) \|$", metin, flags=re.M))
    etkilenen: dict[str, set[str]] = {}
    for anahtar, parametreler in FEATURE_PARAMS.items():
        for parametre in parametreler:
            etkilenen.setdefault(parametre, set()).add(anahtar)
    yanlis = {p: (sorted(_anahtarlar(satirlar.get(p, ""))), sorted(etkilenen[p]))
              for p in etkilenen if _anahtarlar(satirlar.get(p, "")) != etkilenen[p]}
    assert not yanlis, f"{dosya}: table ≠ registry (table, registry): {yanlis}"
    # The other way: a row for a parameter that affects no feature is stale.
    fazla = sorted(p for p in satirlar if p not in etkilenen and _anahtarlar(satirlar[p]))
    assert not fazla, f"{dosya}: rows the registry does not know: {fazla}"


def test_parameter_cell_ranges():
    assert _anahtarlar("`kalyoncu_ttr`, `kalyoncu_k1`–`kalyoncu_k3`") == {
        "kalyoncu_ttr", "kalyoncu_k1", "kalyoncu_k2", "kalyoncu_k3"}
