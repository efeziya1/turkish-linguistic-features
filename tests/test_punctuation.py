import math

import pytest

from turkish_linguistic_features.features.punctuation import (
    _isaretler,
    all_caps_word_ratio,
    char_freq_vector,
    consecutive_punct_ratio,
    digit_ratio,
    emoji_features,
    punct_char_ratio,
    punct_count,
    punct_entropy,
    punct_variety,
    punctuation_ratios,
    uppercase_ratio,
    whitespace_ratio,
)

# ── harf vektörü ──────────────────────────────────────────────────────


def test_karakter_vektoru_iki_dilde_ayni_32_harf():
    """İki dil aynı 32 harfi sayar: iki alfabenin birleşimi (2026-11-26, Efe)."""
    tr = char_freq_vector("merhaba dünya", lang="tr")
    en = char_freq_vector("hello world", lang="en")
    assert len(tr) == len(en) == 32
    assert list(tr) == list(en)
    assert {"char_ç_ratio", "char_ğ_ratio", "char_q_ratio", "char_w_ratio", "char_x_ratio"} <= set(tr)


def test_karakter_oranlari_toplami_bire_yakin():
    sonuc = char_freq_vector("merhaba", lang="tr")
    assert abs(sum(sonuc.values()) - 1.0) < 0.01


def test_ingilizce_q_w_x_sayilir():
    """"wax" → w, a, x üçte bir."""
    sonuc = char_freq_vector("wax", lang="en")
    assert sonuc["char_w_ratio"] == sonuc["char_a_ratio"] == sonuc["char_x_ratio"] == 0.333333


def test_turkce_buyuk_harf_kurali():
    """TR: I → ı, İ → i. Python'un lower()'ı ikisini de 'i' yapardı."""
    sonuc = char_freq_vector("Iİ", lang="tr")
    assert sonuc["char_ı_ratio"] == 0.5 and sonuc["char_i_ratio"] == 0.5


def test_turkce_metinde_w_ingilizce_metinde_s_sayilir():
    """"wa" Türkçede de w + a; "şa" İngilizcede de ş + a (2026-11-26, Efe)."""
    assert char_freq_vector("wa", lang="tr")["char_w_ratio"] == 0.5
    assert char_freq_vector("şa", lang="en")["char_ş_ratio"] == 0.5


def test_aksanli_harf_duz_karsiligiyla_sayilir():
    """``â`` → a, ``é`` → e (2026-11-29, Efe); düz karşılığı 32 harfte olmayan ``ø`` sayılmaz."""
    assert char_freq_vector("kâr", lang="tr")["char_a_ratio"] == round(1 / 3, 6)
    assert char_freq_vector("éa", lang="tr")["char_e_ratio"] == 0.5
    assert char_freq_vector("øa", lang="en")["char_a_ratio"] == 1.0


# ── noktalama oranları (işaretler içindeki pay, 2026-10-08) ───────────


def test_noktalama_orani_elle_hesap():
    # 2 virgül + 1 nokta = 3 işaret → virgül 2/3
    sonuc = punctuation_ratios("a, b, c.")
    assert sonuc["punct_comma_ratio"] == round(2 / 3, 6)
    assert sonuc["punct_period_ratio"] == round(1 / 3, 6)


def test_on_anahtar():
    """On tür; `punct_total_ratio` 2026-10-08'de kaldırıldı (Efe)."""
    assert len(punctuation_ratios("")) == 10


def test_paylarin_toplami_bir():
    sonuc = punctuation_ratios("Geldi, gitti... Sonra? (Hayır!)")   # , … ? ( ! ) = 6 işaret
    assert sum(sonuc.values()) == pytest.approx(1.0, abs=1e-5)
    assert sonuc["punct_paren_ratio"] == round(2 / 6, 6)


def test_uc_nokta_tek_isaret_ve_nokta_sayilmaz():
    """"..." ve "…" ikisi de bir üç nokta; içindeki noktalar nokta değil. Sondaki "." bir nokta."""
    sonuc = punctuation_ratios("Bekledi... Sonra… gitti.")
    assert sonuc["punct_ellipsis_ratio"] == round(2 / 3, 6)
    assert sonuc["punct_period_ratio"] == round(1 / 3, 6)


def test_tire_uc_bicim():
    assert punctuation_ratios("a-b – c — d.")["punct_dash_ratio"] == 0.75


def test_parantez_iki_isaret():
    assert punctuation_ratios("(a) (b).")["punct_paren_ratio"] == 0.8


def test_tirnak_genis_kume_kesme_isareti_haric():
    """“ ” « » ve kelime sınırındaki ' ' tırnak: 6, artı , ve . → 6/8. Ankara’ya'daki ’ kesme işareti."""
    metin = "“Ankara’ya” dedi, «evet» 'hayır'."
    assert punctuation_ratios(metin)["punct_quote_ratio"] == 0.75


def test_rakamdan_sonra_kesme_isareti():
    """Rakamdan sonra harften önce gelen ' ya da ’ kesme işaretidir (2026-11-28, Efe)."""
    for metin in ["1990'da", "5'i", "%50'si", "F1'de", "1990’larda", "the 1990's"]:
        assert "quote" not in [tur for _, _, tur in _isaretler(metin)], metin
    assert [tur for _, _, tur in _isaretler("Dersim'38")] == ["quote"]   # sağda rakam: tırnak


def test_soru_unlem_iki_nokta_noktali_virgul():
    sonuc = punctuation_ratios("a? b! c: d;")
    assert (sonuc["punct_question_ratio"], sonuc["punct_exclamation_ratio"],
            sonuc["punct_colon_ratio"], sonuc["punct_semicolon_ratio"]) == (0.25, 0.25, 0.25, 0.25)


# ── karakter düzeyi oranlar ───────────────────────────────────────────


def test_digit_ratio_elle():
    assert digit_ratio("a1b2")["digit_ratio"] == 0.5


def test_whitespace_ratio_elle():
    assert whitespace_ratio("a b")["whitespace_ratio"] == 0.333333


def test_punct_char_ratio_uc_nokta_tek_isaret():
    """"a...b": 1 işaret / 5 karakter."""
    assert punct_char_ratio("a...b")["punct_char_ratio"] == 0.2


def test_punct_count_uc_nokta_tek_isaret():
    """"Ne... Gel!": üç nokta bir işaret + ünlem = 2. Boş metinde NaN."""
    assert punct_count("Ne... Gel!")["punct_count"] == 2.0
    assert punct_count("ev")["punct_count"] == 0.0
    assert math.isnan(punct_count("")["punct_count"])


def test_punct_char_ratio_kesme_isareti_sayilmaz():
    assert punct_char_ratio("Ankara’ya")["punct_char_ratio"] == 0.0


def test_punct_entropy_elle():
    """Virgül + nokta eşit → ln 2 nat (1 bit); hep üç nokta → 0."""
    assert punct_entropy("a, b.")["punct_entropy"] == round(math.log(2), 6)
    assert punct_entropy("a... b…")["punct_entropy"] == 0.0


def test_punct_entropy_tirnak_bicimi_etkilemez():
    """Düz ve kıvrık tırnak aynı tür: tipografi entropiyi değiştirmemeli.

    İkisinde de 4 tırnak + 1 virgül + 1 nokta → aynı dağılım, sıfırdan büyük.
    """
    duz = punct_entropy('"a", "b".')["punct_entropy"]
    assert duz > 0.0
    assert duz == punct_entropy("“a”, «b».")["punct_entropy"]


def test_ardisik_noktalama():
    """'!!!' üç işaretin hepsi bir dizide → oran 1.0"""
    assert consecutive_punct_ratio("Ne!!!")["consecutive_punct_ratio"] == 1.0


def test_uc_nokta_tek_basina_ardisik_degil():
    assert consecutive_punct_ratio("Bekledi...")["consecutive_punct_ratio"] == 0.0
    assert consecutive_punct_ratio("a, b. c")["consecutive_punct_ratio"] == 0.0


def test_noktalama_cesitliligi():
    """3 farklı işaret kullanılmış."""
    assert punct_variety("a. b, c!")["punct_variety"] == 3.0


def test_cesitlilik_tur_duzeyinde():
    """“ ” ve « » hepsi tırnak türü → 1."""
    assert punct_variety("“a” «b»")["punct_variety"] == 1.0


# ── büyük harf ────────────────────────────────────────────────────────


def test_uppercase_ratio_payda_harfli_tokenler():
    """Harfli tokenler: Ali, geldi → 1/2. "." ve "123" paydaya girmez."""
    assert uppercase_ratio(["Ali", "geldi", ".", "123"])["uppercase_ratio"] == 0.5


def test_all_caps_en_az_iki_harf():
    """NATO sayılır; tek harfli A ve I sayılmaz → 1/4."""
    assert all_caps_word_ratio(["NATO", "A", "ev", "I"])["all_caps_word_ratio"] == 0.25


def test_turkce_buyuk_harf_isupper():
    assert all_caps_word_ratio(["İZMİR", "IŞIK"])["all_caps_word_ratio"] == 1.0


# ── boş girdi ─────────────────────────────────────────────────────────


def _hepsi_nan(d: dict) -> bool:
    return bool(d) and all(isinstance(v, float) and math.isnan(v) for v in d.values())


def test_bos_girdiler_hepsi_nan():
    for sonuc in (punctuation_ratios("a b"), punct_char_ratio(""),
                  digit_ratio(""), whitespace_ratio(""), punct_entropy(""),
                  consecutive_punct_ratio(""), punct_variety(""), uppercase_ratio([]),
                  all_caps_word_ratio([".", "1"]), char_freq_vector("", "tr"),
                  char_freq_vector("123 !", "en")):
        assert _hepsi_nan(sonuc)


def test_isaretsiz_metinde():
    """İşaret yok: entropi ve bitişiklik paydası boş → NaN; çeşit sayısı gerçekten 0."""
    assert _hepsi_nan(punct_entropy("bir iki"))
    assert _hepsi_nan(consecutive_punct_ratio("bir iki"))
    assert punct_variety("bir iki")["punct_variety"] == 0.0
    assert punct_char_ratio("bir iki")["punct_char_ratio"] == 0.0


# ── emoji (2026-12-03, Efe) ───────────────────────────────────────────


def test_emoji_one_per_picture():
    """👍🏽, 🇹🇷, 👨‍👩‍👧 and 1️⃣ are one emoji each; plain ❤ © ™ display as text."""
    metin = "Çok güzel😀😀 👍 👍🏽 🇹🇷 seni❤️ ❤ © ™ 1️⃣ 👨\u200d👩\u200d👧"
    sonuc = emoji_features(metin, 3)
    assert sonuc["emoji_count"] == 8.0
    # 😀 👍 🇹🇷 ❤ 1⃣ 👨‍👩‍👧: skin tone and U+FE0F do not make another emoji
    assert sonuc["emoji_variety"] == 6.0
    assert sonuc["emoji_ratio"] == pytest.approx(8 / 3, abs=1e-6)


def test_emoji_none_and_empty():
    assert emoji_features("Bugün hava güzel.", 3) == {
        "emoji_count": 0.0, "emoji_ratio": 0.0, "emoji_variety": 0.0}
    assert all(math.isnan(v) for v in emoji_features("", 0).values())
    sonuc = emoji_features("😀", 0)          # no words: the ratio cannot be measured
    assert sonuc["emoji_count"] == 1.0 and math.isnan(sonuc["emoji_ratio"])
