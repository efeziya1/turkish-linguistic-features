import math

import pytest

from turkish_linguistic_features.features.phonetic import (
    _syllabify_tr,
    birim_heceleri_sirayla,
    birim_hecesi,
    hece_say,
    open_closed_syllable_ratios,
    sentence_syllable_stats,
    syllable_count,
    syllable_count_stats,
    syllable_length_distribution,
    vowel_harmony_ratios,
    vowel_ratios,
)

# ── ünlü oranları ─────────────────────────────────────────────────────


def test_ince_kalin_unlu_orani():
    """'okul' → 4 harf, 2 ünlü: ince 0/2, kalın 2/2 (payda ünlüler, 2026-12-04)."""
    assert vowel_ratios("okul", "tr") == {
        "vowel_ratio": 0.5, "front_vowel_ratio": 0.0, "back_vowel_ratio": 1.0,
        "vowel_count": 2.0, "consonant_count": 2.0, "consonant_ratio": 0.5,
    }


def test_unlu_ve_unsuz_sayimi():
    """'ev, 12 ev!' → 4 harf: 2 ünlü, 2 ünsüz; rakam ve noktalama sayılmaz. 'sky' → y ünsüz."""
    sonuc = vowel_ratios("ev, 12 ev!", "tr")
    assert (sonuc["vowel_count"], sonuc["consonant_count"]) == (2.0, 2.0)
    assert sonuc["vowel_ratio"] + sonuc["consonant_ratio"] == 1.0
    sonuc = vowel_ratios("sky", "en")
    assert (sonuc["vowel_count"], sonuc["consonant_count"], sonuc["consonant_ratio"]) == (
        0.0, 3.0, 1.0)
    sonuc = vowel_ratios("12 !", "tr")
    assert (sonuc["vowel_count"], sonuc["consonant_count"]) == (0.0, 0.0)
    assert math.isnan(sonuc["consonant_ratio"])


def test_ince_ve_kalin_toplami_bir():
    """'kitaplık' → i ince; a, ı kalın: 1/3 ve 2/3."""
    sonuc = vowel_ratios("kitaplık", "tr")
    assert sonuc["front_vowel_ratio"] == round(1 / 3, 5)
    assert sonuc["back_vowel_ratio"] == round(2 / 3, 5)
    sonuc = vowel_ratios("Kitaplığımızdaki gözlükler", "tr")
    assert sonuc["front_vowel_ratio"] + sonuc["back_vowel_ratio"] == pytest.approx(1, abs=1e-4)


def test_unlusuz_metin():
    """Harf var, ünlü yok: ünlü oranı 0, ince ve kalın NaN."""
    sonuc = vowel_ratios("sky", "en")
    assert sonuc["vowel_ratio"] == 0.0
    assert math.isnan(sonuc["front_vowel_ratio"]) and math.isnan(sonuc["back_vowel_ratio"])


def test_payda_yalniz_harfler():
    """Boşluk, rakam, noktalama paydaya girmez: 'ev, 12 ev!' → 4 harf, 2 ünlü."""
    assert vowel_ratios("ev, 12 ev!", "tr")["vowel_ratio"] == 0.5


def test_turkce_buyuk_harf_i():
    """'IŞIK' → ı, ı (kalın); Türkçe küçük harf kuralı I → ı."""
    sonuc = vowel_ratios("IŞIK", "tr")
    assert sonuc["back_vowel_ratio"] == 1.0
    assert sonuc["front_vowel_ratio"] == 0.0


def test_ingilizce_unluler_yaziya_gore():
    """'boat' → o, a kalın; 'see' → e, e ince; y ünsüz sayılır."""
    assert vowel_ratios("boat", "en")["back_vowel_ratio"] == 1.0
    assert vowel_ratios("see", "en")["front_vowel_ratio"] == 1.0
    assert vowel_ratios("sky", "en")["vowel_ratio"] == 0.0


def test_aksanli_harf_duz_karsiligiyla_sayilir():
    """``kâr`` = k, a, r; ``café`` = c, a, f, e; ``w`` paydada (2026-11-29, Efe)."""
    assert vowel_ratios("kâr", "tr") == {"vowel_ratio": round(1 / 3, 5),
                                         "front_vowel_ratio": 0.0,
                                         "back_vowel_ratio": 1.0,
                                         "vowel_count": 1.0, "consonant_count": 2.0,
                                         "consonant_ratio": round(2 / 3, 5)}
    assert vowel_ratios("café", "en")["vowel_ratio"] == 0.5
    assert vowel_ratios("Show", "tr")["vowel_ratio"] == 0.25
    assert vowel_ratios("Müller", "en")["front_vowel_ratio"] == 1.0


def test_unlu_uyumu_aksanli_unlu():
    """``kâğıt`` a, ı → kalın, uyumlu; önce tek ünlülü sayılıp dışarıda kalıyordu."""
    assert vowel_harmony_ratios(["kâğıt"])["harmony_fronting_ratio"] == 1.0


# ── ünlü uyumu ────────────────────────────────────────────────────────


def test_unlu_uyumu_uyumlu_kelime():
    """'okullar' → o, u, a hepsi kalın → uyumlu."""
    assert vowel_harmony_ratios(["okullar"])["harmony_fronting_ratio"] == 1.0


def test_unlu_uyumu_uyumsuz_kelime():
    """'televizyon' → e, i (ince) + o (kalın) → uyumsuz."""
    assert vowel_harmony_ratios(["televizyon"])["harmony_fronting_ratio"] == 0.0


def test_unlu_uyumu_kitap_alinti():
    """Plan örneği düzeltildi: 'kitaplar' → i (ince), a, a → uyumsuz."""
    assert vowel_harmony_ratios(["kitaplar"])["harmony_fronting_ratio"] == 0.0


def test_unlu_uyumu_duz_kural_yor_ekini_de_sayar():
    """Bilinen sınır (2026-09-16, Efe): 'geliyor' yerli ama e, i, o → uyumsuz."""
    assert vowel_harmony_ratios(["geliyor"])["harmony_fronting_ratio"] == 0.0


def test_unlu_uyumu_tek_unlulu_kelime_sayilmaz():
    """'ev' tek ünlü — uyum tanımsız, paydaya girmemeli."""
    sonuc = vowel_harmony_ratios(["ev", "okullar", "televizyon"])
    assert sonuc["harmony_fronting_ratio"] == 0.5


def test_unlu_uyumu_buyuk_harf_ve_kesme():
    """'IŞIKLI' → ı, ı, ı kalın; 'Ankara'da' → a, a, a, a kalın; noktalama yok sayılır."""
    sonuc = vowel_harmony_ratios(["IŞIKLI", "Ankara'da", ","])
    assert sonuc["harmony_fronting_ratio"] == 1.0


def test_unlu_uyumu_ingilizce():
    """'mountain' → o, u, a, i → karışık; 'garden' → a, e → karışık; 'about' → a, o, u kalın."""
    sonuc = vowel_harmony_ratios(["mountain", "garden", "about"], "en")
    assert sonuc["harmony_fronting_ratio"] == pytest.approx(1 / 3, abs=1e-4)


def _nan(x) -> bool:
    return isinstance(x, float) and math.isnan(x)


def test_unlu_uyumu_sayilacak_kelime_yoksa_nan():
    assert _nan(vowel_harmony_ratios(["!!!", "123", "ev"])["harmony_fronting_ratio"])


def test_bos_metin():
    """No letter: the ratios are NaN, the counts 0 (``analyze`` turns an empty text into NaN)."""
    for metin in ("", "123 !"):
        sonuc = vowel_ratios(metin, "tr")
        assert sonuc.pop("vowel_count") == 0.0 and sonuc.pop("consonant_count") == 0.0
        assert all(_nan(v) for v in sonuc.values())
    assert _nan(vowel_harmony_ratios([])["harmony_fronting_ratio"])


def test_bilinmeyen_dil():
    with pytest.raises(ValueError):
        vowel_ratios("ev", "de")


# ── T10: heceleme ─────────────────────────────────────────────────────


@pytest.mark.parametrize("kelime,beklenen", [
    ("kitap",          ["ki", "tap"]),
    ("kitaplarımızda", ["ki", "tap", "la", "rı", "mız", "da"]),
    ("ev",             ["ev"]),
    ("a",              ["a"]),
    ("türkçe",         ["türk", "çe"]),
    ("tren",           ["tren"]),
    ("saat",           ["sa", "at"]),
])
def test_heceleme(kelime, beklenen):
    assert _syllabify_tr(kelime) == beklenen


def test_heceleme_unlusuz_kelime():
    """Ünlü yoksa tek parça döner, sonsuz döngüye girmez."""
    assert _syllabify_tr("krş") == ["krş"]


def test_heceleme_tdk_bati_kokenli():
    """TDK (2019): "prog-ram, kont-rol"; kelime başı öbek ilk hecede kalır."""
    assert _syllabify_tr("program") == ["prog", "ram"]
    assert _syllabify_tr("kontrol") == ["kont", "rol"]
    assert _syllabify_tr("elektrik") == ["e", "lekt", "rik"]
    assert _syllabify_tr("strateji") == ["stra", "te", "ji"]


@pytest.mark.parametrize("kelime,beklenen", [
    ("başöğretmen",    ["ba", "şöğ", "ret", "men"]),
    ("ilkokul",        ["il", "ko", "kul"]),
    ("karaosmanoğlu",  ["ka", "ra", "os", "ma", "noğ", "lu"]),
    ("müdafaa",        ["mü", "da", "fa", "a"]),
    ("santral",        ["sant", "ral"]),
    ("sürpriz",        ["sürp", "riz"]),
    ("portre",         ["port", "re"]),
])
def test_heceleme_tdk_ornekleri(kelime, beklenen):
    """TDK, Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi (2019) örnekleri."""
    assert _syllabify_tr(kelime) == beklenen


def test_heceleme_sapkali_unlu():
    assert _syllabify_tr("kâğıt") == ["kâ", "ğıt"]
    assert _syllabify_tr("millî") == ["mil", "lî"]


@pytest.mark.parametrize("kelime,beklenen", [
    ("Araba",    ["A", "ra", "ba"]),
    ("Ahmet",    ["Ah", "met"]),
    ("Elektrik", ["E", "lekt", "rik"]),
    ("İstanbul", ["İs", "tan", "bul"]),
    ("IŞIK",     ["I", "ŞIK"]),
])
def test_heceleme_buyuk_harf(kelime, beklenen):
    """Büyük harfli kelime küçük harfliyle aynı yerlerden bölünür; yazımı korunur."""
    assert _syllabify_tr(kelime) == beklenen


# ── T10: hece sayacı ──────────────────────────────────────────────────


def test_hece_say_turkce():
    assert hece_say("Kitaplarımızda", "tr") == 6
    assert hece_say("İSTANBUL", "tr") == 3          # büyük harf, Türkçe küçük harf kuralı
    assert hece_say("Ankara'da", "tr") == 4         # kesme işaretli ek kelimeye bitişik
    assert hece_say("kâğıt", "tr") == 2


def test_hece_say_buyuk_harf_unsuz_kisaltma():
    """TBMM → te-be-me-me: Türkçe harf adları tek heceli (2026-09-16, Efe)."""
    assert hece_say("TBMM", "tr") == 4
    assert hece_say("PTT", "tr") == 3


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_hece_say_sayilamayan_tokenler():
    """Adresler ve noktalama hecelenmez.
    Ünlüsüz kısaltma her yazımda harf harf okunur: ``xyz`` → 3 (2026-11-26, Efe)."""
    for token in ("www.x.com", "ad@x.com", "%", ".", "", "..."):
        assert hece_say(token, "tr") is None, token
    assert hece_say("xyz", "tr") == 3
    assert hece_say("3G", "en") is None


def test_hece_say_sayilar_okunusuyla():
    """Çetinkaya-Uzun protokolü: "1916: yedi hece" (Güven 2014) (2026-09-16, Efe)."""
    beklenen = {
        "1916": 7,          # bin do-kuz yüz on al-tı
        "0": 2,             # sı-fır
        "100": 1,           # yüz — "bir yüz" değil
        "1000": 1,          # bin — "bir bin" değil
        "101": 2,           # yüz bir
        "2001": 4,          # i-ki bin bir
        "1000000": 3,       # bir mil-yon
        "1.916": 7,         # binlik nokta
        "12.500.000": 8,    # on i-ki mil-yon beş yüz bin
        "3,5": 4,           # üç vir-gül beş
        "3,05": 6,          # üç vir-gül sı-fır beş
        "1916'da": 8,       # sayı + ek
        "0532": 6,          # başta sıfır → rakam rakam: sı-fır beş üç i-ki
    }
    for token, hece in beklenen.items():
        assert hece_say(token, "tr") == hece, token


def test_hece_say_cok_buyuk_sayi_okunmaz():
    assert hece_say("1" + "0" * 15, "tr") is None


def test_hece_say_kisaltmalar_acilir():
    """Sabit liste; büyük/küçük harf ve noktalar önemsiz (2026-09-16, Efe)."""
    beklenen = {
        "cm": 4, "CM": 4, "Kg": 3, "kg.": 3,        # san-ti-met-re · ki-lo-gram
        "km/s": 8, "m²": 4,                          # ki-lo-met-re bö-lü sa-at · met-re-ka-re
        "vb.": 4, "vs": 4, "bkz.": 3, "Dr.": 2,      # ve ben-ze-ri · ve-sa-i-re
        "T.C.": 8, "TL": 4, "ABD": 3,                # liste büyük harf kuralından önce gelir
        "M.Ö.": 5, "MÖ": 5, "mö": 5,                 # mi-lat-tan ön-ce
    }
    for token, hece in beklenen.items():
        assert hece_say(token, "tr") == hece, token


def test_hece_say_buyuk_kucuk_harf_ayrilan_kisaltmalar():
    """MS milattan sonra, ms milisaniye; Sn sayın, sn saniye (2026-09-16, Efe)."""
    assert hece_say("MS", "tr") == 5
    assert hece_say("M.S.", "tr") == 5
    assert hece_say("ms", "tr") == 5                # mi-li-sa-ni-ye
    assert hece_say("Sn.", "tr") == 2               # sa-yın
    assert hece_say("sn", "tr") == 3                # sa-ni-ye
    assert hece_say("SN", "tr") == 3


def test_hece_say_gercek_kelimeyle_ayni_kisaltma_acilmaz():
    """tel, sok, av, no gerçek kelime; listede yok (2026-09-16, Efe)."""
    assert hece_say("tel", "tr") == 1
    assert hece_say("sok", "tr") == 1


def test_hece_say_kesmeli_ek_kisaltmaya_eklenir():
    assert hece_say("TBMM'de", "tr") == 5
    assert hece_say("cm'lik", "tr") == 5


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_hece_say_ingilizce_textstat():
    assert hece_say("make", "en") == 1              # sessiz e — ünlü öbeği sayımı 2 derdi
    assert hece_say("beautiful", "en") == 3


@pytest.mark.cmudict            # İngilizce hece sayımı
@pytest.mark.parametrize(("sozcuk", "hece"), [
    ("Galileo's", 4), ("Galileo’s", 4), ("Elena’s", 3), ("it's", 1), ("students'", 2),
    ("James's", 1),                 # s sesinden sonraki ek hecesi sayılmaz (2026-11-29, Efe)
])
def test_hece_say_ingilizce_iyelik(sozcuk, hece):
    """İyelik ``'s`` ayrılır, yalnız sözcük sayılır."""
    assert hece_say(sozcuk, "en") == hece


@pytest.mark.cmudict            # İngilizce hece sayımı
@pytest.mark.parametrize(("sozcuk", "hece"), [
    ("1st", 1), ("2nd", 2), ("3rd", 1), ("21st", 3), ("80th", 3), ("100th", 3), ("12TH", 1),
    ("1990s", 4), ("80s", 2), ("1990's", 4), ("2000s", 3), ("18s", 2), ("2008's", 4),
    ("6s", 2), ("2006's", 5),
])
def test_hece_say_ingilizce_sira_sayisi_ve_onyil(sozcuk, hece):
    """Sıra sayısı ve on yıl sayının okunuşundan (2026-11-29, Efe)."""
    assert hece_say(sozcuk, "en") == hece


@pytest.mark.cmudict            # İngilizce hece sayımı
@pytest.mark.parametrize(("birim", "hece"), [
    ("and/or", 2), ("Hypothesize/Predict", 6),          # eğik çizgi okunmaz
    ("X1", 2), ("H0", 3),                                # harf + sayı
    ("1/2", 4), ("45/224", 11),                          # kesir: "over"
    ("2008/09", 7), ("2011/2012", 8),                    # yıl aralığı
    ("3/13/2008", 7),                                    # tarih
    ("3:15", 3), ("2:1", 2),                             # saat, skor
    ("4x4", 3), ("4+4", 3),                              # "by", "plus"
    ("https://x.org/a/b", None),
    ("DF", 2), ("NHS", 3), ("NASA", 2),                  # ünlüsüz büyük harf: harf harf
    ("kg", 3), ("cm", 4), ("mph", 4),                    # birim kısaltması
    ("100m", 5), ("5kg", 4), ("10p", 2), ("2.5l", 5),    # sayıya bitişik birim
    ("£500m", 6), ("$5bn", 5), ("£50k", 5),              # tutar
    ("30s", 2), ("5G", None),                            # 30s = thirties; 5G okunmaz
])
def test_ingilizce_yazimdan_okunabilen_bicimler(birim, hece):
    """Türkçedeki yazım kurallarının İngilizce karşılıkları (2026-11-29, Efe)."""
    assert birim_hecesi(birim, "en") == hece


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_hece_say_ingilizce_unlusuz_kelime():
    """textstat 0 verirse 1 sayılır (2026-09-16, Efe)."""
    assert hece_say("shh", "en") == 1


# ── T10: kelime başına hece ───────────────────────────────────────────


def test_hece_ortalamasi_elle():
    """ki-tap (2) + ev (1) → ortalama 1.5."""
    assert syllable_count_stats(["kitap", "ev"], "tr") == {"syllable_mean": 1.5}


def test_hece_istatistigi_sayilamayanlari_atlar():
    assert syllable_count_stats(["ad@x.com", "www.x.com", "kitap", "masa"], "tr")["syllable_mean"] == 2.0


def test_hece_istatistigi_bos_ve_tek():
    assert all(_nan(v) for v in syllable_count_stats([], "tr").values())
    assert all(_nan(v) for v in syllable_count_stats(["www.x.com", "."], "tr").values())
    assert syllable_count_stats(["ev"], "tr")["syllable_mean"] == 1.0


def test_hece_sayisi_hecelenemeyeni_atlar():
    """ki-tap (2) + ma-sa (2); adresler hecelenmez → 4. Kelime yoksa 0."""
    assert syllable_count(["ad@x.com", "www.x.com", "kitap", "masa"], "tr") == {"syllable_count": 4.0}
    assert syllable_count([], "tr") == {"syllable_count": 0.0}


# ── T10: hece uzunluğu dağılımı ───────────────────────────────────────


def test_hece_dagilimi_toplami_bir():
    """Altı kova bir bölüşüm; round(x, 6) kovalara ayrı uygulandığı için tolerans 1e-5."""
    tokens = ["ev", "kitap", "kitaplar", "kitaplarım",
              "kitaplarımız", "kitaplarımızda", "kitaplarımızdakiler"]
    sonuc = syllable_length_distribution(tokens, "tr")
    assert abs(sum(sonuc.values()) - 1.0) < 1e-5


def test_hece_dagilimi_elle():
    sonuc = syllable_length_distribution(["ev", "kitap", "kitaplar", "kitaplarım", "."], "tr")
    assert sonuc == {
        "syllable_1_ratio": 0.25, "syllable_2_ratio": 0.25, "syllable_3_ratio": 0.25,
        "syllable_4_ratio": 0.25, "syllable_5_ratio": 0.0, "syllable_6plus_ratio": 0.0,
    }


def test_hece_dagilimi_6plus_ustten_toplar():
    sonuc = syllable_length_distribution(
        ["kitaplarımızda", "kitaplarımızdaki", "kitaplarımızdakiler"], "tr")
    assert sonuc["syllable_6plus_ratio"] == 1.0


def test_hece_dagilimi_bos_girdi():
    sonuc = syllable_length_distribution([], "tr")
    assert len(sonuc) == 6 and all(_nan(v) for v in sonuc.values())


# ── T10: cümle başına hece ────────────────────────────────────────────


def test_cumle_hecesi_elle():
    """7, 8, 13 hece → ortalama 9.3333. Noktalama sayılmaz."""
    cumleler = [["Ali", "okula", "gitti", "."],
                ["Öğretmen", "dersi", "anlattı", "."],
                ["Kitaplarımızdaki", "resimler", "güzeldi", "."]]
    sonuc = sentence_syllable_stats(cumleler, "tr")
    assert sonuc == {"sent_syllable_mean": pytest.approx(28 / 3, abs=1e-4)}


def test_cumle_hecesi_hecesiz_cumle_sayilmaz():
    """Hecesi ölçülemeyen cümle (yalnız adres) hesaba girmez."""
    sonuc = sentence_syllable_stats([["ev", "."], ["www.x.com", "."], ["okul", "."]], "tr")
    assert sonuc["sent_syllable_mean"] == 1.5


def test_cumle_hecesi_bos_ve_tek():
    assert all(_nan(v) for v in sentence_syllable_stats([], "tr").values())
    assert sentence_syllable_stats([["kitap", "okudu"]], "tr")["sent_syllable_mean"] == 5.0


# ── küçük ünlü uyumu (T?? — 2026-09-19) ───────────────────────────────


def test_rounding_uyumlu_kelimeler():
    """Göksel & Kerslake (2005) s.22: yuvarlak ünlü ancak yuvarlaktan sonra."""
    for kelime in ("okudum", "çocuk", "güzel", "kalem", "kitap"):
        d = vowel_harmony_ratios([kelime])
        assert d["harmony_rounding_ratio"] == 1.0, kelime


def test_rounding_uyumsuz_kelimeler():
    """``sabun`` düzden yuvarlağa geçiyor; ``horoz``/``otobüs``te 'o' ilk hecede değil."""
    for kelime in ("sabun", "horoz", "otobüs"):
        d = vowel_harmony_ratios([kelime])
        assert d["harmony_rounding_ratio"] == 0.0, kelime


def test_iki_uyum_bagimsiz():
    """``kitap`` büyük uyuma uymaz ama küçük uyuma uyar — ayrı ölçüler."""
    d = vowel_harmony_ratios(["kitap"])
    assert d["harmony_fronting_ratio"] == 0.0
    assert d["harmony_rounding_ratio"] == 1.0


def test_fronting_eski_davranisi_koruyor():
    """Yeniden adlandırma davranışı değiştirmemeli."""
    assert vowel_harmony_ratios(["okullar"])["harmony_fronting_ratio"] == 1.0
    assert vowel_harmony_ratios(["televizyon"])["harmony_fronting_ratio"] == 0.0
    assert vowel_harmony_ratios(["geliyor"])["harmony_fronting_ratio"] == 0.0


def test_rounding_ayni_paydayi_kullaniyor():
    """İki ünlüden az kelime ikisinde de paydaya girmez."""
    d = vowel_harmony_ratios(["ev", "okudum", "sabun"])
    assert d["harmony_rounding_ratio"] == 0.5


def test_rounding_bos_girdi_nan():
    assert _nan(vowel_harmony_ratios([])["harmony_rounding_ratio"])


# ── yazımdan okunabilen biçimler (2026-11-26, Efe) ────────────────────


@pytest.mark.parametrize(("birim", "hece"), [
    ('siyaset"i', 4),            # sözcük içindeki tırnak kesme sayılır
    ("demokrasi“yi", 5),
    ('mısınız?"diye', 5),        # işaretle bitişmiş iki sözcük: parçaların toplamı
    ("ve/veya", 3),              # / sözcükler arasında okunmaz
    ("1/2", 5), ("3/4", 4),      # iki sayı arasında kesir: bir bölü iki, üç bölü dört
    ("12/05/2020", 11),          # üç sayı: tarih, / okunmaz
    ("1.5", 4), ("1.60", 5),     # nokta + 1-2 basamak, saat olamıyorsa ondalık: "nokta" (2026-11-27)
    ("8.15", 4), ("1.34", 4), ("6.00'da", 3),   # saat 0-24, dakika 00-59: saat
    ("0.25", 7), ("00.25", 5),   # tek "0" saat değil, ondalık; gece yarısı 00.25
    ("25.30", 7), ("12.5", 6),   # yirmi beş nokta otuz · on iki nokta beş
    ("12.30", 5), ("10.30", 3),  # saat olabiliyorsa saat: on iki otuz
    ("2.850", 8),                # üç basamak binlik
    ("13.3.2008", 8), ("13.3.2008'de", 9),   # noktalı tarih: on üç üç iki bin sekiz (2026-11-27)
    ("4x4", 4), ("73x92", 9), ("4*5", 4),    # sayılar arasında x, *: çarpı
    ("F1", 2), ("A2'den", 4), ("TR325", 7), ("meselâ12", 6),   # harf + rakam bitişik
    ("n'olmuş", 2), ("n’olmuş", 2), ("Ankara´da", 4), ("70`ini", 4),   # kesme benzerleri
    ("Dersim’38", 6),                        # kesme + kısaltılmış yıl
    ("5N1K", 4), ("M354J", 7),               # 3-4 parçalı harf-rakam: parça parça
    ("Tarihi—Orhan", 5), ('hakaret-"tırmıklama"-itaatsizlik', 12), ("Leyla_Ipekci", 5),
    ("4+4+4", 7),                # + okunur: dört artı dört artı dört
    ("konul(a)mayan", 5),        # ayraç atılır
    ("tv", 2), ("Hz", 2), ("Cgt", 3),   # ünlüsüz kısaltma her yazımda harf harf
    ("G.Saray", 3),              # noktalı baş harf + sözcük: ge + saray (doğrusu 5, kabul)
    ("F.Bahçe'nin", 4), ("T.S.K.'leri", 5),
    ("2013/2014", 10), ("2010/11", 6), ("5281/14", 12),    # yıl aralığı; kanun numarası kesir
])
def test_yazimdan_okunabilen_bicimler(birim, hece):
    assert birim_hecesi(birim, "tr") == hece


@pytest.mark.parametrize("birim", ["ad@gazete.com", "ad@x.com", "www.x.com", "http://x.org/a"])
def test_okunusu_belirsiz_bicim_sayilmaz(birim):
    """E-posta ve web adresi: okunuş yazıdan çıkmaz."""
    assert birim_hecesi(birim, "tr") is None


@pytest.mark.parametrize("birim", ["s", "b", "m", "x"])
def test_tek_kucuk_unsuz_harf_harf_adiyla(birim):
    """Tek başına küçük ünsüz harf adıyla okunur, 1 hece (2026-11-29, Efe; önce okunmuyordu).
    Sayıdan sonraki birim (``10 m``) ``birim_heceleri_sirayla`` ile okunur."""
    assert birim_hecesi(birim, "tr") == 1


@pytest.mark.parametrize(("birim", "hece"), [
    ("ğ", 4), ("w", 3), ("W", 3), ("WWF", 7), ("W.", 3), ("b", 1),
])
def test_uzun_harf_adlari_turkce(birim, hece):
    """Türkçede ğ yumuşak ge, w dabılyu: 3 hece; öteki harf adları 1 (2026-11-30, Efe)."""
    assert birim_hecesi(birim, "tr") == hece


@pytest.mark.parametrize("birim", ["rhythm", "ntvmsnbc"])
def test_dort_harften_uzun_unsuz_sozcuk_sayilmaz(birim):
    """Küçük harf içeren ünlüsüz biçim en çok 4 harfse harf harf okunur, daha uzunsa
    yabancı sözcüktür ve sayılmaz (2026-11-26, Efe)."""
    assert birim_hecesi(birim, "tr") is None
    assert birim_hecesi("Mszp", "tr") == 4 and birim_hecesi("TBMMKK", "tr") == 6


@pytest.mark.cmudict            # İngilizce hece sayımı
@pytest.mark.parametrize(("birim", "tr", "en"), [
    ("m/s", 7, 5), ("m/s2", 9, 6), ("kg/m3", 8, 7), ("km/h", 8, 7), ("J/kg", 6, 5),
    ("m2", 4, 3), ("m³", 3, 3),
    ("h2", 3, 2),                                        # tek başına h2 değişken: ha iki
    ("m/s’dir", 8, 2), ("m2'lik", 5, None),              # Türkçede ek de okunur
])
def test_bilesik_birimler_iki_dilde(birim, tr, en):
    """Bileşik birim: metre bölü saniye, meters per second (2026-11-29, Efe)."""
    assert (birim_hecesi(birim, "tr"), birim_hecesi(birim, "en")) == (tr, en)


@pytest.mark.parametrize(("birim", "hece"), [
    ("III", 1), ("IX", 2), ("XIX", 3), ("III’teki", 3), ("XIX'uncu", 5),   # sayı gibi
    ("II.", 3), ("XVI.", 4),                                              # sıra sayısı
    ("V", 1), ("I.", 1),                                                  # tek harf aynı kalır
])
def test_roma_rakami_turkcede_sayi_gibi(birim, hece):
    """İki ve daha çok harfli Roma rakamı sayı, noktalısı sıra sayısı (2026-11-29, Efe)."""
    assert birim_hecesi(birim, "tr") == hece


@pytest.mark.cmudict            # İngilizce hece sayımı
@pytest.mark.parametrize(("birimler", "lang", "heceler"), [
    (["10", "m", "yol"], "tr", [1, 2, 1]),               # sayıdan sonra birim: metre
    (["06", "J", "0749"], "tr", [4, 1, 7]),              # büyük harf: harf adı (plaka)
    (["2", "s"], "en", [1, 2]),                          # seconds
    (["b", "bendi"], "tr", [1, 2]),                      # tek harf: harf adı
    (["kütle", "m"], "tr", [2, 1]),                      # sayıdan sonra değil: harf adı
])
def test_sayidan_sonra_ayri_birim_ve_tek_harf(birimler, lang, heceler):
    """Sayıdan sonra ayrı yazılmış birim okunur; tek harf harf adıyla (2026-11-29, Efe)."""
    assert birim_heceleri_sirayla(birimler, lang) == heceler


@pytest.mark.parametrize("kelime,beklenen", [
    ("AKP", 3), ("AB", 2), ("İTÜ", 2), ("RTÜK", 2), ("GSYİH", 5), ("AKP'nin", 4),
    ("ABD", 3),                       # okunuş listesinden (a be de)
    ("NATO", 2), ("YÖK", 1), ("AŞK", 1), ("TBMM", 4),   # listede yok: bugünkü kural
    ("aş", 1), ("ab", 1),             # küçük harfli sözcük etkilenmez
])
def test_unlulu_kisaltma_listesi(kelime, beklenen):
    """Ünlülü ama harf harf okunan kısaltmalar listeden (2026-12-15, Efe)."""
    assert hece_say(kelime, "tr") == beklenen


@pytest.mark.parametrize("kelime,beklenen", [
    ("ÖTV", 3), ("İETT", 4), ("AP", 2), ("ÖTV'nin", 4),
    ("AŞK", 1), ("İLK", 1),           # genel kural yok: sözcük gibi okunur
])
def test_unlulu_kisaltma_listesi_2026_12_23(kelime, beklenen):
    """Listeye eklenen 24 kısaltma (2026-12-23, Efe)."""
    assert hece_say(kelime, "tr") == beklenen


@pytest.mark.parametrize("kelime,beklenen", [
    ("CEO", 3), ("UK", 2), ("WTO", 5), ("UK's", 2),
    ("MPs", 2), ("DVDs", 3), ("CEOs", 3),        # çoğul -s hece eklemez
    ("NATO", 2), ("us", 1), ("Us", 1),           # listede yok ya da küçük harfli
])
def test_en_harf_harf_okunan_kisaltmalar(kelime, beklenen):
    """İngilizcede ünlülü ama harf harf okunan kısaltmalar listeden (2026-12-29, Efe)."""
    assert hece_say(kelime, "en") == beklenen


@pytest.mark.parametrize("sozcukler,beklenen", [
    (["kitabı"], 1.0),                      # ki-ta-bı
    (["kitap"], 0.5),                       # ki-tap
    (["Ahmet'in"], 1 / 3),                  # Ah-me-tin: kesme işareti sınır değildir
    (["Ankara’ya"], 0.75),                  # An-ka-ra-ya
    (["dağ", "O"], 0.5),                    # ğ ünsüz; büyük harf
    (["program"], 0.0),                     # prog-ram
    (["el-kol", "oda"], 0.5),               # el, kol, o-da
    (["kitap", "3'ü", "AKP'de", "TBMM", "cm"], 0.5),    # rakamlı ve okunuşuyla sayılanlar dışarıda
])
def test_acik_seslem_orani(sozcukler, beklenen):
    """Göksel & Kerslake (2005) s. xl kuralıyla bölünür (2026-12-29, Efe)."""
    sonuc = open_closed_syllable_ratios(sozcukler)
    assert sonuc["open_syllable_ratio"] == pytest.approx(beklenen, abs=1e-5)
    assert sonuc["closed_syllable_ratio"] == pytest.approx(1 - beklenen, abs=1e-5)


def test_acik_seslem_orani_seslem_yoksa_nan():
    assert all(_nan(v) for v in open_closed_syllable_ratios(["123", "TBMM"]).values())


def test_goksel_kerslake_xl_ornekleri():
    """s. xl'deki heceleme örnekleri."""
    for bolunmus in ("a-ta-ma-dım", "at-tım", "park-tan", "ba-ğı-ra-ma-ya-ca-ğım", "par-ka",
                     "gi-di-le-me-ye-ce-ği-ne"):
        assert "-".join(_syllabify_tr(bolunmus.replace("-", ""))) == bolunmus
