"""Every value stays inside its scale, on varied real texts (2026-12-04, Efe).

``describe_feature(key)["scale"]`` is a promise that users' scaling code trusts.
``test_extractor.py`` checks it on one hand-made input; that input missed
``rr_mcintosh`` going a little over 1 and ``sentfinal_intj_ratio`` on emoji. These
tests run the real pipeline on short, long, odd and messy texts and check every key:

- every value is a float and never infinite (NaN is allowed: too short a text);
- ``ratio_0_1``: 0 ≤ v ≤ 1;
- ``count``: a whole number, ≥ 0;
- ``length`` and ``nats``: ≥ 0;
- ``score``: no bound beyond being finite.
"""

import math
import random
import warnings

import pytest

import turkish_linguistic_features as tlf

from .conftest import berturk_kurulu

# ── texts ─────────────────────────────────────────────────────────────

TR_TUMCELER = [
    "Sabah erkenden yola çıktık.",
    "Köyün girişindeki çeşmenin başında yaşlı bir adam oturuyordu.",
    "Bize uzun uzun baktı, sonra hiçbir şey söylemeden başını çevirdi.",
    "Yağmur yağacak mı?",
    "Hayır!",
    "Annem, “Şemsiyeni unutma,” demişti; ben yine unutmuştum.",
    "Okuldan dönen çocuklar bahçe duvarının üstünde yürüyorlardı.",
    "Dr. Kaya saat 14.30'da 3. kattaki odasına çıktı.",
    "Kitapların çoğunu 1998'de, geri kalanını 2005'te almıştı.",
    "Gerçekten mi... Bunu sen mi yaptın?",
    "Ah, ne güzel bir gün!",
    "Değerlendirilemeyeceklerinden emin olduklarını söylediler.",
    "Ev, araba, bahçe, tarla: hepsini kardeşine bırakmıştı.",
    "Bilgisayarımı www.ornek.com.tr adresinden aldım, faturası e-postayla geldi.",
    "Ankara'dan İstanbul'a giden tren iki saat gecikti.",
    "Ve o gün, hiç kimse kapıyı çalmadı.",
    "Çok sevindim 😊 gerçekten.",
    "Su kaynadıktan sonra çayı demlemeyi unutma.",
    "Kediler pencerenin önünde güneşleniyor, köpek ise kapının yanında uyuyordu.",
    "Yarın, belki de öbür gün, yeniden gelirim.",
    "Hıh.",
    "Toplantı ertelendi (yeni tarih henüz belli değil).",
    "Bütün gece okudu ama sınavdan yine de düşük not aldı.",
    "Küçük kız elindeki balonu sımsıkı tutuyordu.",
    "Neden bu kadar geç kaldın, diye sordu öğretmen.",
]

EN_SENTENCES = [
    "We left early in the morning.",
    "An old man was sitting by the fountain at the edge of the village.",
    "He looked at us for a long time, then turned away without a word.",
    "Will it rain?",
    "No!",
    "My mother had said, \"Don't forget your umbrella\"; I forgot it anyway.",
    "Dr. Smith went up to his office on the 3rd floor at 2:30 p.m.",
    "She bought most of the books in 1998 and the rest in 2005.",
    "Really... did you do this?",
    "Oh, what a lovely day!",
    "Notwithstanding the circumstances, the incomprehensibility remained.",
    "House, car, garden, field: he had left all of it to his brother.",
    "I ordered it from www.example.com and the invoice came by e-mail.",
    "The train from Boston to New York was two hours late.",
    "And that day, nobody knocked on the door.",
    "I'm so happy 😊 really.",
    "The cats were sunning themselves by the window while the dog slept.",
    "Tomorrow, or perhaps the day after, I will come again.",
    "Hmm.",
    "The meeting was postponed (no new date yet).",
    "She studied all night but still got a low mark.",
    "Why are you so late, asked the teacher.",
]


def _uzun(tumceler: list[str], adet: int, tohum: int) -> str:
    """``adet`` sentences drawn with a fixed seed, five per paragraph."""
    rng = random.Random(tohum)
    secilen = [rng.choice(tumceler) for _ in range(adet)]
    return "\n\n".join(" ".join(secilen[i:i + 5]) for i in range(0, adet, 5))


TR_METINLER = {
    "tek-sozcuk": "Ev",
    "tek-tumce": "Küçük çocuk bahçede top oynuyordu.",
    "yalniz-soru": "Ne? Nasıl? Neden?",
    "unlem-ve-emoji": "Harika!!! 😊😊 Çok güzel 🎉",
    "yalniz-emoji": "😊 🎉 👍",
    "sayilar": "1 2 3 4 5. 10, 20, 30. %50 arttı.",
    "buyuk-harf": "BU BİR DENEMEDİR. HER ŞEY BÜYÜK HARFLE YAZILDI.",
    "tirnakli-diyalog": "“Gel,” dedi. “Gelmem,” dedim. “Neden?” “Çünkü.”",
    "noktalama-yogun": "Evet... hayır; belki: (bilmiyorum) - bakarız!? Tamam.",
    "tekrar": "ev ev ev ev ev ev ev ev ev ev.",
    "orta": _uzun(TR_TUMCELER, 40, 1),
    "uzun": _uzun(TR_TUMCELER, 250, 2),
}

EN_TEXTS = {
    "one-word": "House",
    "one-sentence": "The little boy was playing in the garden.",
    "only-questions": "What? How? Why?",
    "emoji": "Great!!! 😊😊 So nice 🎉",
    "only-emoji": "😊 🎉 👍",
    "numbers": "1 2 3 4 5. 10, 20, 30. Up 50%.",
    "upper-case": "THIS IS A TEST. EVERYTHING IS IN CAPITALS.",
    "dialogue": "\"Come,\" he said. \"I won't,\" I said. \"Why?\" \"Because.\"",
    "repetition": "house house house house house house house house.",
    "medium": _uzun(EN_SENTENCES, 40, 1),
    "long": _uzun(EN_SENTENCES, 250, 2),
}

# Small windows so that windowed measures also give values on the medium text.
KUCUK_PENCERE = tlf.FeatureParams(
    mattr_window=10, msttr_segment_size=10, mtld_min_tokens=10, hdd_sample_size=10,
    vocd_sample_min=10, vocd_sample_max=15, vocd_num_samples=20, vocd_min_tokens=15,
    heaps_points=5, brevity_window=50, kalyoncu_ttr_window=50, verb_suffix_window=5,
)


# ── the check ─────────────────────────────────────────────────────────


def _olcege_aykirilar(ozellikler: dict) -> list[str]:
    """Keys whose value breaks its scale, with the value."""
    aykiri = []
    for k, v in ozellikler.items():
        if type(v) is not float:
            aykiri.append(f"{k} = {v!r} is not a float")
            continue
        if math.isnan(v):
            continue
        if math.isinf(v):
            aykiri.append(f"{k} = {v} is infinite")
            continue
        olcek = tlf.describe_feature(k)["scale"]
        if olcek == "ratio_0_1" and not 0.0 <= v <= 1.0:
            aykiri.append(f"{k} = {v!r} outside [0, 1]")
        elif olcek == "count" and (v < 0 or v != int(v)):
            aykiri.append(f"{k} = {v!r} is not a whole number ≥ 0")
        elif olcek in ("length", "nats") and v < 0:
            aykiri.append(f"{k} = {v!r} below 0 ({olcek})")
    return aykiri


def _analiz(metin: str, lang: str, params=None) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")          # short-text warnings are expected here
        return tlf.analyze(metin, lang=lang, params=params,
                           custom_ngrams=[["ve"], ["bir", "NOUN"]] if lang == "tr"
                           else [["the"], ["a", "NOUN"]])


@pytest.mark.tr_model
@pytest.mark.parametrize("ad", list(TR_METINLER))
def test_tr_values_stay_inside_their_scale(ad):
    aykiri = _olcege_aykirilar(_analiz(TR_METINLER[ad], "tr"))
    assert not aykiri, "\n".join(aykiri)


@pytest.mark.tr_model
def test_tr_values_stay_inside_their_scale_with_small_windows():
    aykiri = _olcege_aykirilar(_analiz(TR_METINLER["orta"], "tr", KUCUK_PENCERE))
    assert not aykiri, "\n".join(aykiri)


@pytest.mark.en_model
@pytest.mark.cmudict
@pytest.mark.parametrize("ad", list(EN_TEXTS))
def test_en_values_stay_inside_their_scale(ad):
    aykiri = _olcege_aykirilar(_analiz(EN_TEXTS[ad], "en"))
    assert not aykiri, "\n".join(aykiri)


@pytest.mark.en_model
@pytest.mark.cmudict
def test_en_values_stay_inside_their_scale_with_small_windows():
    aykiri = _olcege_aykirilar(_analiz(EN_TEXTS["medium"], "en", KUCUK_PENCERE))
    assert not aykiri, "\n".join(aykiri)


@pytest.mark.tr_model
def test_long_text_fills_most_keys():
    """The long text is long enough that windowed keys are not NaN: otherwise the range
    check above would pass on NaN without checking anything.

    ``dagdeviren_kucuktepe`` is NaN above 275 words by design (Bağcı Dağdeviren 2024 p.53;
    2026-12-22, Efe); the medium text (243 words) checks its range.

    ``berturk_similarity`` and ``kalyoncu_coherence`` need the optional ``berturk`` extra and
    the downloaded model. CI installs neither, so there exactly these two are NaN as well."""
    beklenen = {"dagdeviren_kucuktepe"}
    if not berturk_kurulu():
        beklenen |= {"berturk_similarity", "kalyoncu_coherence"}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        oz = tlf.analyze(TR_METINLER["uzun"])
    assert {k for k, v in oz.items() if math.isnan(v)} == beklenen
