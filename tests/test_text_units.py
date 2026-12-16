"""``text_units()`` — sözcükler, sözlükbirimler, sözcük türleri ve tümceler, ayrı listeler.

Sözleşme: listeler özniteliklerin saydığı birimlerin kendisidir. ``words`` uzunluğu
``word_count``, ``sentences`` uzunluğu ``sent_count``; ``lemmas`` ve ``pos`` ``words`` ile
sıra sıra eşleşir; ``sentences`` birleşince ``words`` olur.
"""

import math

import pytest

import turkish_linguistic_features as tlf

tr_model = pytest.mark.tr_model
en_model = pytest.mark.en_model

ANAHTARLAR = {"words", "lemmas", "pos", "syllables", "sentences"}


def _sozlesme(b: dict, oz: dict) -> None:
    assert set(b) == ANAHTARLAR
    assert len(b["words"]) == oz["word_count"]
    assert len(b["sentences"]) == oz["sent_count"]
    assert len(b["lemmas"]) == len(b["pos"]) == len(b["syllables"]) == len(b["words"])
    heceler = [h for h in b["syllables"] if not math.isnan(h)]
    assert sum(heceler) == oz["syllable_count"]
    assert [s for t in b["sentences"] for s in t] == b["words"]
    adlar = b["pos"].count("NOUN") / len(b["words"])
    assert oz["pos_noun_ratio"] == pytest.approx(adlar, abs=1e-5)
    # Öteki seslem anahtarları da aynı seslemlerden (2026-11-29, Efe).
    assert oz["syllable_mean"] == pytest.approx(sum(heceler) / len(heceler), abs=1e-4)
    assert oz["syllable_1_ratio"] == pytest.approx(heceler.count(1) / len(heceler), abs=1e-4)
    tumce_heceleri, i = [], 0
    for tumce in b["sentences"]:
        okunan = [h for h in b["syllables"][i:i + len(tumce)] if not math.isnan(h)]
        i += len(tumce)
        if okunan:
            tumce_heceleri.append(sum(okunan))
    assert oz["sent_syllable_mean"] == pytest.approx(
        sum(tumce_heceleri) / len(tumce_heceleri), abs=1e-4)


def test_public_api_de():
    assert "text_units" in tlf.__all__


@tr_model
def test_turkce_ornek():
    b = tlf.text_units("Ali kitapları okudu. Yarın İstanbul'a gidecek.", lang="tr")
    assert b["words"] == ["Ali", "kitapları", "okudu", "Yarın", "İstanbul'a", "gidecek"]
    assert b["lemmas"] == ["ali", "kitap", "oku", "yarın", "istanbul", "git"]
    assert b["sentences"] == [["Ali", "kitapları", "okudu"], ["Yarın", "İstanbul'a", "gidecek"]]
    assert b["pos"][0] == "PROPN" and b["pos"][2] == "VERB"
    assert b["syllables"] == [2.0, 4.0, 3.0, 2.0, 4.0, 3.0]


@tr_model
def test_okunusu_cikmayan_sozcukte_seslem_nan():
    """Web ve e-posta adresi okunmaz: NaN, toplam ``syllable_count`` ile yine aynı (2026-11-26, Efe)."""
    metin = "Fiyat www.x.com sitesinde değişti, ad@x.com adresine yazın."
    b = tlf.text_units(metin, lang="tr")
    _sozlesme(b, tlf.analyze(metin, lang="tr"))
    hece = dict(zip(b["words"], b["syllables"], strict=True))
    assert math.isnan(hece["www.x.com"]) and math.isnan(hece["ad@x.com"])
    assert hece["Fiyat"] == 2.0


@tr_model
def test_turkce_ozniteliklerle_ayni_birimler():
    """Kısaltma, sayı, tırnak ve üç nokta: sözcük ve tümce kuralı özniteliklerle aynı."""
    metin = ('Dr. Ayşe 3,5 km yürüdü... "Yoruldum!" dedi. Sonra eve, yani '
             'Kadıköy\'deki eve döndü: Akşam olmuştu.')
    _sozlesme(tlf.text_units(metin, lang="tr"), tlf.analyze(metin, lang="tr"))


@tr_model
def test_harfsiz_tumce_her_yerde_ayni_sayilir():
    """``1999!`` bir tümce: text_units, sent_count ve Kalyoncu aynı sayar (2026-11-26, Efe)."""
    metin = "Bu bir tümce. 1999! Bitti."
    b = tlf.text_units(metin, lang="tr")
    oz = tlf.analyze(metin, lang="tr")
    _sozlesme(b, oz)
    assert oz["sent_count"] == 3
    assert b["sentences"] == [["Bu", "bir", "tümce"], ["1999"], ["Bitti"]]


@tr_model
def test_cozumlenemeyen_sozcukte_hiza_bozulmaz():
    """Akana'nın tanımadığı sözcükte lemma boş kalmaz, listeler kaymaz (2026-11-26, Efe)."""
    metin = "Ali xqzptl'yi gördü. Sonra qwvbnm geldi ve zzkrt dedi."
    b = tlf.text_units(metin, lang="tr")
    _sozlesme(b, tlf.analyze(metin, lang="tr"))
    assert all(b["lemmas"])
    assert b["lemmas"][b["words"].index("xqzptl'yi")] == "xqzptl"
    assert b["lemmas"][b["words"].index("gördü")] == "gör"
    assert b["lemmas"][b["words"].index("geldi")] == "gel"


@en_model
@pytest.mark.cmudict            # İngilizce seslem sayımı (``syllables``)
def test_ingilizce_ozniteliklerle_ayni_birimler():
    metin = "Dr. Smith walked 3.5 km... \"I'm tired!\" she said. Then she went home."
    b = tlf.text_units(metin, lang="en")
    _sozlesme(b, tlf.analyze(metin, lang="en"))
    assert b["lemmas"][b["words"].index("walked")] == "walk"


@tr_model
def test_turkce_okunus_kurallari_ozniteliklerle_ayni():
    """Birim, tek harf, Roma rakamı, yıl aralığı, liste işareti: seslemler özniteliklerle aynı
    (2026-11-29, Efe)."""
    metin = ("Cisim 10 m yol aldı ve hızı 5 m/s oldu. Fıkranın (b) bendi ile x değişkeni "
             "değişti. XVI. yüzyılda III'teki kural 2013/2014 döneminde yüzde 26. Genç "
             "nüfus arttı. Şunlar: a. Bir. b. İki. 220 V ve 06 J 0749 plakası. Toplam 10! "
             "m harfi.")
    b = tlf.text_units(metin, lang="tr")
    oz = tlf.analyze(metin, lang="tr")
    _sozlesme(b, oz)
    heceler = [h for h in b["syllables"] if not math.isnan(h)]
    atesman = (198.825 - 40.175 * sum(heceler) / len(heceler)
               - 2.610 * len(b["words"]) / len(b["sentences"]))
    assert oz["atesman"] == pytest.approx(atesman, abs=1e-3)      # formül de aynı birimlerden
    hece = dict(zip(b["words"], b["syllables"], strict=False))
    assert hece["m/s"] == 7.0 and hece["XVI."] == 4.0 and hece["2013/2014"] == 10.0
    assert hece["b"] == 1.0 and hece["J"] == 1.0
    assert b["syllables"][b["words"].index("10") + 1] == 2.0      # 10 m: metre


@en_model
@pytest.mark.cmudict            # İngilizce seslem sayımı (``syllables``)
def test_ingilizce_okunus_kurallari_ozniteliklerle_ayni():
    """Possessive, ordinal, fraction, units, letter-name abbreviations (2026-11-29, Efe)."""
    metin = ("Galileo's 3rd test ran 10 m in 2 s at 5 m/s. The NHS paid £500m in 2008/09. "
             "About 1/2 of them came. Why? ii. Compare them.")
    b = tlf.text_units(metin, lang="en")
    _sozlesme(b, tlf.analyze(metin, lang="en"))
    hece = dict(zip(b["words"], b["syllables"], strict=False))
    assert hece["Galileo's"] == 4.0 and hece["NHS"] == 3.0 and hece["£500m"] == 6.0


@tr_model
def test_bos_metin():
    b = tlf.text_units("", lang="tr")
    assert b == {"words": [], "lemmas": [], "pos": [], "syllables": [], "sentences": []}
    assert math.isnan(tlf.analyze("", lang="tr")["word_count"])


def test_desteklenmeyen_dil():
    with pytest.raises(ValueError):
        tlf.text_units("metin", lang="de")


@tr_model
def test_bitisik_sozcuk_her_yerde_tek_sozcuk():
    """``geldi.Sonra``: word_count, tümce uzunluğu ve text_units aynı 4 sözcüğü tek tümcede sayar
    (2026-12-16, Efe)."""
    metin = "Ali eve geldi.Sonra uyudu."
    b = tlf.text_units(metin, lang="tr")
    oz = tlf.analyze(metin, lang="tr")
    _sozlesme(b, oz)
    assert b["sentences"] == [["Ali", "eve", "geldi.Sonra", "uyudu"]]
    assert oz["sent_len_mean"] == oz["word_count"] / oz["sent_count"]


@tr_model
def test_sozcuk_ve_tumce_ayni_sinirdan():
    """Bitişik yazılmış tümce sonu (tırnaklı da) ve satır başı liste numarası: text_units ile
    tümce öznitelikleri aynı sözcükleri aynı tümcelerde sayar (2026-11-30, Efe; köşe yazısı
    derleminden örnekler). Bitişik yazımda tümce bitmez, birim tek sözcüktür (2026-12-16, Efe)."""
    metin = ("Hakem etkilenir diye düşünürdüm.O zamanlar seyirci farklıydı. Şaşıp "
             "kalıyorum.'En' lafı çok iddialıdır. Golleri yedi.\n2- Del Bosque geldi.")
    b = tlf.text_units(metin, lang="tr")
    oz = tlf.analyze(metin, lang="tr")
    _sozlesme(b, oz)
    uz = [len(t) for t in b["sentences"]]
    assert oz["sent_len_mean"] == pytest.approx(sum(uz) / len(uz), abs=1e-4)
    ort = sum(uz) / len(uz)
    assert oz["sent_len_std"] == pytest.approx((sum((x - ort) ** 2 for x in uz) / len(uz)) ** 0.5,
                                               abs=1e-4)
    assert b["sentences"][0][3] == "düşünürdüm.O" and b["sentences"][1][1] == "kalıyorum.'En"
    assert len(b["sentences"]) == 4 and b["sentences"][-1][0] == "2"


# ── emoji at a word's edge (2026-12-03, Efe) ──────────────────────────


@pytest.mark.parametrize("birim, beklenen", [
    ("güzel😀", "güzel"), ("😀güzel", "güzel"), ("güzel!😀", "güzel"), ("güzel👍🏽", "güzel"),
    ("seni❤️", "seni"), ("Türkiye🇹🇷", "Türkiye"), ("Marka™", "Marka"),
    ("25°", "25°"), ("100₺", "100₺"), ("gü😀zel", "gü😀zel"), ("1️⃣", ""), ("#️⃣", ""),
])
def test_edge_emoji_is_stripped(birim, beklenen):
    from turkish_linguistic_features.units.words import strip_word_edges
    assert strip_word_edges(birim) == beklenen


def test_emoji_only_units_are_not_words():
    from turkish_linguistic_features.units.words import is_word_token, kelime_birimleri
    assert not is_word_token("😀") and not is_word_token("1️⃣") and is_word_token("1")
    assert kelime_birimleri("Çok güzel😀 1️⃣ madde 👨\u200d👩\u200d👧", "tr")[0] == [
        "Çok", "güzel", "madde"]
