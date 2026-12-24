"""T13 — okunabilirlik. Sayım kuralları kaynaklara göre (2026-09-17, Efe).

Testler spaCy modeli gerektirmez: ``surface_tokens`` boş dil nesnesinin
tokenizer'ından gelir; kısaltma kuralları modelle aynıdır.
"""

import math

import pytest
import spacy

from turkish_linguistic_features.features.phonetic import birim_hecesi, hece_say
from turkish_linguistic_features.features.readability import (
    english_readability_formulas,
    general_readability_formulas,
    turkish_readability_formulas,
)
from turkish_linguistic_features.units.sentences import cumle_sayisi, kural_cumleleri
from turkish_linguistic_features.units.words import kelime_birimleri

_NLP = {lang: spacy.blank(lang) for lang in ("tr", "en")}


def _tok(metin: str, lang: str) -> list[str]:
    return [t.text for t in _NLP[lang](metin) if not t.is_space]


def _nan(x: float) -> bool:
    return isinstance(x, float) and math.isnan(x)


# ── kelime birimi ─────────────────────────────────────────────────────


def test_kelime_bosluk_arasi_birim_kenar_noktalama_atilir():
    """Flesch 1948, Kincaid 1975, Kalyoncu 2025: iki boşluk arası."""
    kelimeler, semboller = kelime_birimleri('"Ali," dedi (kısaca) - evet.', "tr")
    assert kelimeler == ["Ali", "dedi", "kısaca", "evet"]
    assert semboller == []


def test_kisaltmali_ve_tireli_bicim_tek_kelime():
    """Kincaid: couldn't, second-grade, 32,008 birer kelime."""
    kelimeler, _ = kelime_birimleri("I couldn't pay 32,008 for second-grade F.O.B. goods.", "en")
    assert kelimeler == ["I", "couldn't", "pay", "32,008", "for", "second-grade", "F.O.B", "goods"]


def test_tek_basina_sembol_ayri_tutulur():
    kelimeler, semboller = kelime_birimleri("Fiyat % 50 ve $ ile # işareti", "tr")
    assert kelimeler == ["Fiyat", "50", "ve", "ile", "işareti"]
    assert semboller == ["%", "$"]           # # listede yok, sayılmaz


# ── birim hecesi ──────────────────────────────────────────────────────


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_tireli_kelime_parcalarin_toplami():
    assert birim_hecesi("Türk-İslam", "tr") == 3
    assert birim_hecesi("well-known", "en") == 2


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_sembollu_birim_okunusuyla():
    assert birim_hecesi("%50", "tr") == 4        # yüz-de el-li
    assert birim_hecesi("50%", "en") == 4        # fif-ty per-cent
    assert birim_hecesi("$", "en") == 2          # dol-lars
    assert birim_hecesi("¢", "en") == 1          # Kincaid: "¢ (cent) 1 syllable"


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_noktali_bas_harfler_harf_harf():
    assert birim_hecesi("F.O.B", "en") == 3
    assert birim_hecesi("A.Ş", "tr") == 2
    assert birim_hecesi("W.H.O", "en") == 5      # double-u


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_kisaltmali_bicim_ingilizce():
    assert birim_hecesi("couldn't", "en") == hece_say("couldnt", "en")


def test_hecelenemeyen_birim():
    assert birim_hecesi("3x", "tr") is None


def test_turkish_ordinal_keeps_its_dot_when_a_word_or_comma_follows():
    """Ordinal 3. = üçüncü; a sentence-final 3. is the cardinal (2026-10-01, Efe)."""
    kelimeler, _ = kelime_birimleri("3. kat, 4., 5. ve 6. sınıf. Sonuç 3.", "tr")
    assert kelimeler == ["3.", "kat", "4.", "5.", "ve", "6.", "sınıf", "Sonuç", "3"]
    assert birim_hecesi("3.", "tr") == 3


@pytest.mark.parametrize(("metin", "kelimeler", "cumle"), [
    ("Yıl 1953. Bunun üzerine geldi.", ["Yıl", "1953", "Bunun", "üzerine", "geldi"], 2),
    ('Yıl 1977. "Taksim’de miting vardı.', ["Yıl", "1977", "Taksim’de", "miting", "vardı"], 2),
    ("1990. yılda geldi.", ["1990.", "yılda", "geldi"], 1),          # küçük harf: sıra sayısı
    ("2. Dünya Savaşı bitti.", ["2.", "Dünya", "Savaşı", "bitti"], 1),  # ad: sıra sayısı
    ("Oran yüzde 26. Genç işsiz çok.", ["Oran", "yüzde", "26", "Genç", "işsiz", "çok"], 2),
    ("Oran yüzde – 26. Genç işsiz çok.",                            # işaret atlanır
     ["Oran", "yüzde", "26", "Genç", "işsiz", "çok"], 2),
    ("Sayı 372 bin 262. Kayıtlı olan az.",
     ["Sayı", "372", "bin", "262", "Kayıtlı", "olan", "az"], 2),
    ("Toplam 2 milyon 5. Sonra arttı.",
     ["Toplam", "2", "milyon", "5", "Sonra", "arttı"], 2),
    ("Tanıyanların sayısı 19. Bazıları iki kez tanıdı.",             # değer: tümce sonu
     ["Tanıyanların", "sayısı", "19", "Bazıları", "iki", "kez", "tanıdı"], 2),
    ("Yaş ortalaması 24. Erkeklerde 27.",
     ["Yaş", "ortalaması", "24", "Erkeklerde", "27"], 2),
    ("İstanbul 6. Ağır Ceza Mahkemesi karar verdi.",                 # ad: sıra sayısı
     ["İstanbul", "6.", "Ağır", "Ceza", "Mahkemesi", "karar", "verdi"], 1),
])
def test_sayi_buyuk_harften_once_tumce_bitirir(metin, kelimeler, cumle):
    """Sözcük ve tümce kuralı aynı kararı verir: ``_sayi_tumce_sonu`` (2026-11-29, Efe)."""
    assert kelime_birimleri(metin, "tr")[0] == kelimeler
    assert cumle_sayisi(_tok(metin, "tr"), ".?!", "tr") == cumle


@pytest.mark.parametrize(("metin", "cumle"), [
    ("Padişahlar (III. Selim, II. Mahmut) spor yaptı.", 1),
    ("İnanıyorum (2. maddenin devamı). Nasıl bir çocuk?", 2),
    ('"1. Şube\'dekiler duysa gülerdi."', 1),
    ("Yıl (1953. Bunun) bitti.", 2),                         # four digits: still a sentence end
])
def test_ordinal_after_quote_or_bracket_is_not_a_sentence_end(metin, cumle):
    """After ``(`` or ``"`` spaCy splits ``III.`` into ``III`` and ``.``; the split dot gets the
    unsplit ordinal's decision (2026-12-05)."""
    assert cumle_sayisi(_tok(metin, "tr"), ".?!", "tr") == cumle


@pytest.mark.parametrize(("metin", "cumle"), [
    ("We have scars. 2. Obama could go.", 2),
    ("The options are many, including: 1. Go to Washington.", 1),
    ("Clothes.\n4. She might do it.", 2),
    ("1. Write your goals down.", 1),
    ("He won in 1997. The economy grew.", 2),                # sayıdan önce sözcük: tümce sonu
])
def test_ingilizce_liste_numarasi_tumce_bitirmez(metin, cumle):
    """Tümce sonu ya da ``:`` ardından gelen ``2.`` sonraki tümceyi açar (2026-11-29, Efe)."""
    assert cumle_sayisi(_tok(metin, "en"), ".?!", "en") == cumle


@pytest.mark.parametrize(("metin", "lang", "cumle"), [
    ("Cevap tek: o. Başka yok.", "tr", 2),                     # o zamir, liste işareti değil
    ("Why? ii. Compare them.", "en", 3),
    ("World War II. Then it ended.", "en", 2),
    ("J. Smith came. A. Brown left.", "en", 2),
])
def test_harf_ve_roma_rakami_liste_isareti_degil(metin, lang, cumle):
    """Harf ve Roma rakamı liste işareti sayılmaz; noktası tümce bitirir (2026-11-30, Efe)."""
    assert cumle_sayisi(_tok(metin, lang), ".?!", lang) == cumle


def test_roma_rakami_noktasiyla_sozcuk():
    """``XVI. yüzyıl``: Roma rakamı ``3.`` gibi noktasını tutar; tek harf (``V.``) tutmaz."""
    assert kelime_birimleri("XVI. yüzyılda Mustafa V. Koç", "tr")[0] == [
        "XVI.", "yüzyılda", "Mustafa", "V", "Koç"]

@pytest.mark.parametrize("metin", [
    "Node.js", "site.io", "rapor.docx", "bbc.co.uk", "Ph.D", "G.Saray", "1.5",
    "Prof.Dr.", "Mrs.Smith", "ad@gazete.Com", "İstanbul.sonra",
])
def test_noktali_birim_bolunmez(metin):
    """Sözcük boşlukla ayrılır; içindeki nokta onu bölmez (2026-11-28, Efe)."""
    assert kelime_birimleri(metin, "tr")[0] == [metin.rstrip(".")]


@pytest.mark.parametrize("kume", ["basic", "complex"])
@pytest.mark.parametrize("metin", ["Ali geldi.Sonra uyudu.", 'Ali geldi."Sonra" uyudu.'])
def test_bosluksuz_birimde_tumce_bitmez(kume, metin):
    """Boşluksuz birim tek sözcüktür, tümce de onun içinde bitmez (2026-12-16, Efe)."""
    assert len(kural_cumleleri(_tok(metin, "tr"), "tr", metin=metin, kume=kume)) == 1
    assert len(kelime_birimleri(metin, "tr")[0]) == 3
    bosluklu = metin.replace(".", ". ")
    assert len(kural_cumleleri(_tok(bosluklu, "tr"), "tr", metin=bosluklu, kume=kume)) == 2


def test_english_number_with_dot_is_not_an_ordinal():
    kelimeler, _ = kelime_birimleri("Chapter 3. Next", "en")
    assert kelimeler == ["Chapter", "3", "Next"]


def test_turkish_time_and_number_unit_units():
    assert birim_hecesi("10:30", "tr") == 3     # on o-tuz
    assert birim_hecesi("3kg", "tr") == 4       # üç ki-lo-gram


# ── cümle sayısı ──────────────────────────────────────────────────────


def test_cumle_nokta_soru_unlem():
    """McLaughlin 1969: . ? ! ile biten dizi."""
    tok = _tok("Geldi mi? Evet! Gitti. Son", "tr")
    assert cumle_sayisi(tok, ".?!", "tr") == 4        # işaretsiz son +1


def test_ardisik_isaretler_tek_sinir():
    """?!, ... ve ." birer sınır."""
    tok = _tok('Ne?! Gitti... Bitti."', "tr")
    assert cumle_sayisi(tok, ".?!", "tr") == 3


def test_noktali_virgul_ve_iki_nokta_formule_gore():
    """Kincaid'in Flesch talimatı: ; ve : genellikle bağımsız cümle bitirir."""
    tok = _tok("They won; we lost: badly.", "en")
    assert cumle_sayisi(tok, ".?!", "en") == 1
    assert cumle_sayisi(tok, ".?!;:", "en") == 3      # fonksiyon işaret kümesini olduğu gibi uygular


@pytest.mark.parametrize("lang", ["tr", "en"])
@pytest.mark.parametrize("kume", ["complex", "kincaid", "cetinkaya"])
def test_uc_nokta_iki_yazimda_ayni_sayilir(lang, kume):
    """2026-10-06 (Efe): "..." ve "…" aynı işaret; ikisi de her kuralda cümle bitirir."""
    from turkish_linguistic_features.units.sentences import _CUMLE_SONU

    uc = cumle_sayisi(_tok("Geldi... Gitti. Kaldı.", lang), _CUMLE_SONU[kume], lang)
    tek = cumle_sayisi(_tok("Geldi… Gitti. Kaldı.", lang), _CUMLE_SONU[kume], lang)
    assert uc == tek == 3


@pytest.mark.parametrize("lang,metin,beklenen", [
    ("tr", 'Ali dedi ki: "Geliyorum." Sonra çıktı.', 3),     # tırnak: iki nokta bitirir
    ("tr", "Bir şey fark ettim: Hava çok soğuk.", 2),        # büyük harf
    ("tr", "Şunları aldım: elma, armut.", 1),                # küçük harf: liste
    ("tr", "Saat 10:30 oldu. Gittik.", 2),                   # rakamlar arası: sınır değil
    ("tr", "Ayşe şöyle dedi: -Bence gitmeliyiz.", 2),        # bitişik konuşma çizgisi (2026-10-26)
    ("tr", "Ayşe şöyle dedi: - Bence gitmeliyiz.", 2),       # ayrık çizgi: zaten bitiriyordu
    ("en", "They won: we lost.", 1),
    ("en", "He said: \"Go home.\" Then left.", 3),
    ("en", "Items: apples, oranges.", 1),
])
def test_varsayilan_kosullu_iki_nokta(lang, metin, beklenen):
    """2026-10-06 (Efe): varsayılan (``basic``) kuralda ":" yalnız sonrası yeni cümle gibi
    başlıyorsa cümle bitirir. ``complex``te hiç bitirmez (2026-12-16, ``test_sentence_rule``)."""
    from turkish_linguistic_features.features.readability import _sayim

    assert _sayim(_tok(metin, lang), "basic", lang) == beklenen


def test_cetinkaya_iki_noktayi_kosulsuz_bitirir():
    """Çetinkaya (2010, s.93) iki nokta için koşul koymuyor."""
    from turkish_linguistic_features.features.readability import _sayim

    assert _sayim(_tok("Şunları aldım: elma, armut.", "tr"), "cetinkaya", "tr") == 2


def test_kisaltma_noktasi_cumle_bitirmez():
    assert cumle_sayisi(_tok("Dr. Smith paid on Jan. 3. Then left.", "en"), ".?!", "en") == 2
    # spaCy TR "bkz." kısaltmasını böler; ardından küçük harf geliyorsa sınır değil
    assert cumle_sayisi(_tok("Tabloya bkz. ekte var. Sonra bitti.", "tr"), ".?!", "tr") == 2


def test_gonderme_kisaltmasi_buyuk_harften_once_de_bitirmez():
    """``bkz. Ek 2``: gönderme kısaltması ardındakini gösterir, tümce bitmez (2026-11-26, Efe)."""
    assert cumle_sayisi(_tok("Konuyu bkz. Ek 2'de anlattık. Sonra bitti.", "tr"), ".?!", "tr") == 2
    assert cumle_sayisi(_tok("Konuyu Bkz. Ek 2'de anlattık. Sonra bitti.", "tr"), ".?!", "tr") == 2
    assert cumle_sayisi(_tok("Konuyu bknz. Tablo 2'de anlattık.", "tr"), ".?!", "tr") == 1


def test_kucuk_harfli_kisaltma_buyuk_harften_once_tumce_bitirir():
    """spaCy'nin tek token tuttuğu ``vb.``, ``dk.``: ardından büyük harf gelirse tümce biter;
    büyük harfli ``Dr.``, ``Cad.``, ``Ltd.`` bitirmez (2026-11-26, Efe)."""
    def say(metin: str) -> int:
        return cumle_sayisi(_tok(metin, "tr"), ".?!", "tr")

    assert say("Elma, armut vb. Sonra eve döndük.") == 2
    assert say("Toplantı 5 dk. Sonra bitti.") == 2
    assert say("Elma, armut vb. aldık.") == 1
    assert say("Dr. Ayşe geldi.") == 1
    assert say("Bağdat Cad. Kadıköy şubesine gitti.") == 1
    assert say("Yılmaz Ltd. Şti. kuruldu.") == 1


def test_bos_metin_sifir_cumle():
    assert cumle_sayisi([], ".?!", "tr") == 0


# ── K12: Kalyoncu & Memiş (2024) Metin 2 ─────────────────────────────

# Ana Dili Eğitimi Dergisi 12(2), 414-436, Ek-1.
# 100 kelime · 4 cümle · 275 hece · H3=7.75 · H4=4.25 · H5=1.25 · H6=0.75
METIN2 = (
    "Atatürk, okul programlarıyla bizzat meşgul olur, okutulan kitapları "
    "gözden geçirir ve özellikle tarih derslerinin, ulusun bilincini "
    "yükselteceğine inanır ve Türklük dünyasının tarihini bir bütün olarak, "
    "uygarlık unsurlarına daha çok önem verilerek incelenmesini ve "
    "okutulmasını isterdi. O, Türk büyüklerinden Alparslanlar, Fatihler, "
    "Yavuz ve Kanunilerin hayranı olmakla beraber, bizzat uygarlık eserleri "
    "vücuda getirmiş olan Mimar Sinanlar ve Piri Reislere de ayrı bir değer "
    "verirdi. Çünkü devlet başında ordular yönetmiş kişiler, tarihte Türk "
    "şanını ne kadar yükseltmişlerse diğerleri de Türk dünyasına ölmez "
    "eserler vermişlerdir. Atatürk, her devirde Türk'ün uygarlık yapısına "
    "hizmet eden her bireyin değerini takdir etmenin zorunlu olduğunu "
    "prensip olarak kabul etmişti."
)


def test_metin2_sayilari_makaleyle_ayni():
    kelimeler, _ = kelime_birimleri(METIN2, "tr")
    assert len(kelimeler) == 100
    assert sum(birim_hecesi(k, "tr") for k in kelimeler) == 275
    assert cumle_sayisi(_tok(METIN2, "tr"), ".?!", "tr") == 4


def test_turkce_formuller_metin2():
    """Makale Tablo 9: Ateşman 23,094 · Çetinkaya 23,084. Bezirci-Yılmaz'da makale
    30,4231 (H6'yı 26,35 diye yanlış aktarmış); birincil katsayı 26.25 ile 30.3922."""
    sonuc = turkish_readability_formulas(METIN2, _tok(METIN2, "tr"))
    assert set(sonuc) == {"atesman", "cetinkaya_uzun", "bezirci_yilmaz",
                          "bezirci_h3", "bezirci_h4", "bezirci_h5", "bezirci_h6",
                          "dagdeviren_kucuktepe"}
    assert sonuc["atesman"] == pytest.approx(23.094, abs=0.01)
    assert sonuc["cetinkaya_uzun"] == pytest.approx(23.084, abs=0.01)
    assert sonuc["bezirci_yilmaz"] == pytest.approx(30.3922, abs=0.01)


def test_bezirci_yilmaz_katsayilari():
    """Bezirci & Yılmaz 2010 s.370: EKOK 21000'den türetilmiş katsayılar.
    Tek kelimelik tek cümle: OKS = 1, puan = √katsayı."""
    for kelime, katsayi in [
        ("kitaplar", 0.84), ("kitaplarım", 1.50),
        ("kitaplarımız", 3.50), ("kitaplarımızda", 26.25), ("kitap", 0.0),
    ]:
        metin = kelime + "."
        sonuc = turkish_readability_formulas(metin, _tok(metin, "tr"))
        assert sonuc["bezirci_yilmaz"] == pytest.approx(math.sqrt(katsayi), abs=1e-4), kelime


def test_bezirci_bilesenleri():
    """H3–H6 (Bezirci & Yılmaz 2010 s.370): tümce başına 3, 4, 5 ve 6+ heceli sözcük;
    formüldeki sayımın aynısı (2026-12-17, Efe)."""
    metin = "Kitaplar okundu. Kitaplarım kitaplarımız kitaplarımızdan geldi. Kitaplarımızdaki."
    sonuc = turkish_readability_formulas(metin, _tok(metin, "tr"))
    # 3 tümce; 3 heceli: kitaplar, okundu · 4: kitaplarım · 5: kitaplarımız ·
    # 6+: kitaplarımızdan (6), kitaplarımızdaki (7)
    assert sonuc["bezirci_h3"] == pytest.approx(2 / 3, abs=1e-4)
    assert sonuc["bezirci_h4"] == pytest.approx(1 / 3, abs=1e-4)
    assert sonuc["bezirci_h5"] == pytest.approx(1 / 3, abs=1e-4)
    assert sonuc["bezirci_h6"] == pytest.approx(2 / 3, abs=1e-4)
    oks = 7 / 3
    braket = (0.84 * 2 + 1.5 + 3.5 + 26.25 * 2) / 3
    assert sonuc["bezirci_yilmaz"] == pytest.approx(math.sqrt(oks * braket), abs=1e-4)


def test_bezirci_bilesenleri_bos_metinde_nan():
    sonuc = turkish_readability_formulas("", [])
    assert all(math.isnan(sonuc[f"bezirci_h{k}"]) for k in (3, 4, 5, 6))


def test_bezirci_yilmaz_formul_sekli():
    """Makalenin Tablo 5'i: puan = √(OKS · braket), dokuz hücrenin dokuzu."""
    for oks, braket, beklenen in [
        (7, 3.03, 4.61), (10, 3.03, 5.50), (14, 3.03, 6.51),
        (7, 8.30, 7.62), (10, 8.30, 9.11), (14, 8.30, 10.78),
        (7, 18.82, 11.48), (10, 18.82, 13.72), (14, 18.82, 16.23),
    ]:
        assert math.sqrt(oks * braket) == pytest.approx(beklenen, abs=0.005)


def test_cetinkaya_sembolu_ve_iki_noktayi_sayar_atesman_saymaz():
    """Çetinkaya protokolü sembolü kelime, iki noktayı cümle sonu sayar."""
    metin = "Sonuç: fiyat % elli arttı."
    sonuc = turkish_readability_formulas(metin, _tok(metin, "tr"))
    # Ateşman: 4 kelime (so-nuç fi-yat el-li art-tı), 1 cümle, 8 hece
    assert sonuc["atesman"] == pytest.approx(198.825 - 40.175 * 8 / 4 - 2.610 * 4, abs=1e-3)
    # Çetinkaya: 5 kelime (+ %), 2 cümle, 10 hece (+ yüz-de)
    assert sonuc["cetinkaya_uzun"] == pytest.approx(118.823 - 25.987 * 10 / 5 - 0.971 * 5 / 2, abs=1e-3)


@pytest.mark.parametrize("metin, cumle", [
    ("Ali geldi (dün akşam) ve oturdu.", 3),
    ("Ali geldi (dün akşam).", 2),
    ("Ali geldi. (Dün akşamdı.)", 2),
])
def test_cetinkaya_parantez_ici_ayri_cumle(metin, cumle):
    """Çetinkaya (2010, s.93): "iki parantez ( ) bitirilmiş bir tümce" — açılan ve
    kapanan parantez sınır (2026-09-17, Efe). Ateşman parantezi saymaz."""
    sonuc = turkish_readability_formulas(metin, _tok(metin, "tr"))
    kelimeler = kelime_birimleri(metin, "tr")[0]
    hece = sum(birim_hecesi(k, "tr") for k in kelimeler)
    n = len(kelimeler)
    assert sonuc["cetinkaya_uzun"] == pytest.approx(
        118.823 - 25.987 * hece / n - 0.971 * n / cumle, abs=1e-3)
    ates_cumle = cumle_sayisi(_tok(metin, "tr"), ".?!", "tr")
    assert sonuc["atesman"] == pytest.approx(
        198.825 - 40.175 * hece / n - 2.610 * n / ates_cumle, abs=1e-3)


def test_cetinkaya_unlem_cumle_sonu():
    """Ünlem yönergenin listesinde yok ama "bağımsız birim" ölçütüne girer."""
    metin = "Ne güzel! Geldik."
    sonuc = turkish_readability_formulas(metin, _tok(metin, "tr"))
    assert sonuc["cetinkaya_uzun"] == pytest.approx(118.823 - 25.987 * 5 / 3 - 0.971 * 3 / 2, abs=1e-3)


# ── Dağdeviren-Küçüktepe (Bağcı Dağdeviren 2024) ──────────────────────

# Tablo 3.7 (s.55–56): X1, X2, X3, X4, puan. Tabloda X3 sütununun başlığı X4 basılmış.
_DK_TABLO_3_7 = [
    ("Köstebek Köri 1", 1.409, 0.221, 0.640996, 0.92073, 41.8),
    ("Köstebek Köri 2", 1.289, 0.373, 0.715189, 0.93339, 34.5),
    ("Köstebek Köri 3", 1.174, 0.646, 0.827872, 0.89484, 26.1),
    ("Köstebek Köri 4", 1.057, 0.907, 0.961121, 0.90916, 12.8),
    ("Bıcır'ın Kırmızı Hırkası 1", 1.350, 0.282, 0.654587, 0.93111, 39.6),
    ("Bıcır'ın Kırmızı Hırkası 2", 1.206, 0.516, 0.785770, 0.90125, 30.5),
    ("Bıcır'ın Kırmızı Hırkası 3", 1.202, 0.736, 0.886273, 0.92669, 17.7),
    ("Bıcır'ın Kırmızı Hırkası 4", 1.169, 0.900, 0.919027, 0.92851, 12.2),
    ("Kınalı ve Fırtına 1", 1.287, 0.282, 0.654587, 0.97944, 37.3),
    ("Kınalı ve Fırtına 2", 1.146, 0.540, 0.814296, 0.89861, 29.3),
    ("Kınalı ve Fırtına 3", 1.120, 0.755, 0.877419, 0.93332, 18.1),
    ("Kınalı ve Fırtına 4", 1.068, 0.959, 0.959309, 0.88943, 13.5),
    ("Yavru Karga 1", 1.209, 0.410, 0.819286, 0.83425, 36.1),
    ("Yavru Karga 2", 1.244, 0.545, 0.819782, 0.87248, 29.8),
    ("Yavru Karga 3", 1.180, 0.795, 0.912336, 0.89049, 18.4),
    ("Yavru Karga 4", 1.079, 0.980, 0.979944, 0.92287, 8.4),
]


@pytest.mark.parametrize("metin, x1, x2, x3, x4, puan", _DK_TABLO_3_7,
                         ids=[r[0] for r in _DK_TABLO_3_7])
def test_dagdeviren_kucuktepe_tablo_3_7(metin, x1, x2, x3, x4, puan):
    """Kaynağın X1–X4'ü, kaynağın puanını verir; "100 −" basılı formülde yok (s.53)."""
    from turkish_linguistic_features.features.readability import _dagdeviren_kucuktepe_puani
    assert _dagdeviren_kucuktepe_puani(x1, x2, x3, x4) == pytest.approx(puan, rel=0.01)
    assert round(_dagdeviren_kucuktepe_puani(x1, x2, x3, x4), 1) == puan


def _dk(metin: str) -> float:
    return turkish_readability_formulas(metin, _tok(metin, "tr"))["dagdeviren_kucuktepe"]


def _dk_beklenen(sozcuk: int, tur: int, tumce: int, hece_sozcuk: float) -> float:
    x1 = 1.57 * tur / sozcuk
    x2 = math.sin(1.57 * sozcuk / 275)
    x3 = math.sin(1.57 * sozcuk / tumce / 11)
    x4 = math.sin(1.57 * hece_sozcuk ** 2 / 9)
    return 100 - 100 * x4 * (5 * x3 + 2 * x2 + x1) / 8


def test_dagdeviren_kucuktepe_sozcuk_siniri():
    """275 sözcük hesaplanır, 276 NaN (s.53). Tümce başına sözcük 11'in altında kalır."""
    tumce = "Ev " + "ev " * 9 + "ev."                       # 11 sözcük
    metin = " ".join([tumce] * 25)                          # 275 sözcük, 25 tümce
    assert _dk(metin) == pytest.approx(_dk_beklenen(275, 1, 25, 1), abs=1e-3)
    assert math.isnan(_dk(metin + " Ev."))                   # 276 sözcük, 26 tümce


def test_dagdeviren_kucuktepe_tumce_siniri():
    """Tümce başına 11 sözcük hesaplanır, 12 NaN (s.53)."""
    on_bir = "Ev " + "ev " * 9 + "ev."
    assert _dk(on_bir) == pytest.approx(_dk_beklenen(11, 1, 1, 1), abs=1e-3)
    assert math.isnan(_dk("Ev " + "ev " * 10 + "ev."))


def test_dagdeviren_kucuktepe_hece_siniri():
    """Sözcük başına 3 hece hesaplanır, 3'ün üstü NaN (s.53)."""
    assert _dk("Kitaplar.") == pytest.approx(_dk_beklenen(1, 1, 1, 3), abs=1e-3)
    assert math.isnan(_dk("Kitaplar kitapları."))           # 3.5 hece


def test_dagdeviren_kucuktepe_buyuk_kucuk_harf_tek_tur():
    """``Yavru`` ve ``yavru`` tek tür (2026-12-22, Efe); ``Irmak`` ve ``ırmak`` da."""
    assert _dk("Yavru yavru geldi.") == pytest.approx(_dk_beklenen(3, 2, 1, 2), abs=1e-3)
    assert _dk("Irmak ırmak aktı.") == pytest.approx(_dk_beklenen(3, 2, 1, 2), abs=1e-3)


def test_dagdeviren_kucuktepe_bos_metinde_nan():
    assert math.isnan(_dk(""))


def test_dagdeviren_kucuktepe_yalniz_turkcede():
    """Türkçe ilkokul metinleri için kuruldu (ilke D); İngilizce ve genel formüllerde yok."""
    from turkish_linguistic_features.features.registry import describe_feature
    metin = "The cat sat."
    assert "dagdeviren_kucuktepe" not in english_readability_formulas(metin, _tok(metin, "en"))
    assert "dagdeviren_kucuktepe" not in general_readability_formulas(metin, _tok(metin, "en"), "en")
    assert describe_feature("dagdeviren_kucuktepe")["definitions"]["syllable"]["name"] == "vowel_count"


# ── İngilizce formüller ───────────────────────────────────────────────


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_flesch_ve_fkgl_kincaid_sayimi():
    """Kelime: sembol dahil; cümle: . ? ! ; (Kincaid ve ark. 1975; iki nokta
    yargı gerektirdiği için cümle sonu sayılmaz — 2026-09-17, Efe)."""
    metin = "The cat ate a banana; the dog ate $ 5."
    sonuc = english_readability_formulas(metin, _tok(metin, "en"))
    kelime, cumle = 10, 2
    hece = sum(hece_say(k, "en") for k in "The cat ate a banana the dog ate".split()) + 2 + 1
    assert sonuc["flesch_reading_ease"] == pytest.approx(
        206.835 - 1.015 * kelime / cumle - 84.6 * hece / kelime, abs=1e-3)
    assert sonuc["flesch_kincaid_grade"] == pytest.approx(
        0.39 * kelime / cumle + 11.8 * hece / kelime - 15.59, abs=1e-3)


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_flesch_iki_noktayi_cumle_sonu_saymaz():
    metin = "They won: we lost."
    sonuc = english_readability_formulas(metin, _tok(metin, "en"))
    hece = sum(hece_say(k, "en") for k in "They won we lost".split())
    assert sonuc["flesch_reading_ease"] == pytest.approx(
        206.835 - 1.015 * 4 / 1 - 84.6 * hece / 4, abs=1e-3)


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_smog_30_cumleden_kisada_nan():
    metin = "Comprehension matters. " * 29
    assert _nan(english_readability_formulas(metin, _tok(metin, "en"))["smog"])


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_smog_mclaughlin_denklem_d():
    """30 cümlede 30 çok heceli kelime → 3.1291 + 1.0430·√30."""
    metin = "Comprehension matters. " * 30
    assert english_readability_formulas(metin, _tok(metin, "en"))["smog"] == pytest.approx(
        3.1291 + 1.0430 * math.sqrt(30), abs=1e-3)


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_smog_30_cumleye_olceklenir():
    metin = "Comprehension matters. " * 30 + "The cat sat. " * 30
    assert english_readability_formulas(metin, _tok(metin, "en"))["smog"] == pytest.approx(
        3.1291 + 1.0430 * math.sqrt(15), abs=1e-3)


@pytest.mark.cmudict            # İngilizce hece sayımı
def test_cok_heceli_kelime_orani():
    metin = "A beautiful cat and a banana."
    sonuc = english_readability_formulas(metin, _tok(metin, "en"))
    assert sonuc["polysyllabic_word_ratio"] == pytest.approx(2 / 6, abs=1e-4)


# ── iki dilde ────────────────────────────────────────────────────────


def test_ari_vurus_bosluk_disi_her_karakter():
    """Kincaid s.33: harf + sembol + noktalama; kelime = boşluk tuşu."""
    metin = "Ali, kitabı okudu."
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    assert sonuc["ari"] == pytest.approx(4.71 * 16 / 3 + 0.5 * 3 / 1 - 21.43, abs=1e-3)


def test_ari_sembolu_kelime_sayar():
    metin = "Fiyat % arttı."
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    assert sonuc["ari"] == pytest.approx(4.71 * 12 / 3 + 0.5 * 3 / 1 - 21.43, abs=1e-3)


def test_coleman_liau_yalniz_harf():
    metin = "Ali, kitabı okudu."
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    L, S = 100 * 14 / 3, 100 * 1 / 3
    assert sonuc["coleman_liau"] == pytest.approx(0.0588 * L - 0.296 * S - 15.8, abs=1e-3)


def test_coleman_liau_harfsiz_kelime_harf_ortalamasina_girmez():
    """L yalnız harfi olan, rakamı olmayan kelimelerden; ötekiler S'de kelime sayılır (2026-12-08)."""
    metin = "Ali read 451 COVID-19 books."
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    L, S = 100 * 12 / 3, 100 * 1 / 5          # Ali 3 + read 4 + books 5; 451 ve COVID-19 dışarıda
    assert sonuc["coleman_liau"] == pytest.approx(0.0588 * L - 0.296 * S - 15.8, abs=1e-3)


def test_coleman_liau_iki_denklemin_birlesimi():
    """Makalenin iki denklemi (cloze % → sınıf) birleşince CLI formülünü verir."""
    cloze = (141.8401 - 0.214590 * 300 + 1.079812 * 10) / 100
    sinif = -27.4004 * cloze + 23.06395
    assert sinif == pytest.approx(0.0588 * 300 - 0.296 * 10 - 15.8, abs=0.01)


def test_lix_ve_uzun_kelime():
    """Anderson 1983: uzun kelime = yedi veya daha fazla harf."""
    metin = "Uzunkelime kısa. A b c."
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    assert sonuc["lix"] == pytest.approx(5 / 2 + 100 * 1 / 5)
    assert sonuc["long_word_ratio"] == pytest.approx(1 / 5)


@pytest.mark.parametrize(("metin", "uzun", "cumle"), [
    ("The cat sat on the mat. It was happy.", 0, 2),
    # Anderson 1983 p.495: '"Where?" he asked.' and '"Go!" he ordered.' are single sentences.
    ('"Where?" he asked. "Go!" he ordered.', 1, 2),            # ordered. = 7 characters
    ("He came: we left; they stayed.", 0, 3),                  # : and ; end a sentence
    ("Results (1981-1982) were remarkable, extraordinary.", 4, 1),  # brackets, hyphen dropped
    ("The total was 1,461 people, then 10.2 percent.", 1, 1),  # 1,461 and 10.2 are short
    ('"Where?" Tom asked.', 0, 2),                             # capital: not told from a name
])
def test_rix_follows_anderson(metin, uzun, cumle):
    """Rix = long words / sentences with Anderson's own rules (1983 pp.495-496), 2 decimals."""
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    assert sonuc["rix"] == round(uzun / cumle, 2)


def test_rix_two_decimals():
    metin = "Remarkable thing. Short one. Small. Tiny."            # 1 long word / 4 sentences
    sonuc = general_readability_formulas(metin, _tok(metin, "en"), "en")
    assert sonuc["rix"] == 0.25
    metin = "Remarkable thing here. Short one there. Small bit."    # 1 / 3 = 0.33
    assert general_readability_formulas(metin, _tok(metin, "en"), "en")["rix"] == 0.33


def test_anderson_rule_only_for_rix():
    """The direct speech exception is not in the default rule (deferred, 2026-12-05)."""
    tok = _tok('"Where?" he asked.', "en")
    assert cumle_sayisi(tok, ".?!…", "en", ":") == 2
    assert cumle_sayisi(tok, ".?!:;…", "en", "", dogrudan_konusma=True) == 1


def test_turkcede_yalniz_kuruldugu_dilin_formulleri():
    """İlke D (2026-10-15, Efe): ARI, Coleman-Liau, LIX İngilizce için kuruldu, Türkçede yok."""
    metin = "Uzunkelime kısa. A b c."
    sonuc = general_readability_formulas(metin, _tok(metin, "tr"), "tr")
    assert set(sonuc) == {"long_word_ratio"}
    assert sonuc["long_word_ratio"] == pytest.approx(1 / 5)


def test_uzun_kelime_esigi_ve_harf_sayimi():
    metin = "kalemi kitapçı Türk'ün"                  # 6 · 7 · 6 harf
    sonuc = general_readability_formulas(metin, _tok(metin, "tr"), "tr")
    assert sonuc["long_word_ratio"] == pytest.approx(1 / 3, abs=1e-4)


@pytest.mark.parametrize(("sinir", "oran"), [(6, 1.0), (7, 0.33333), (8, 0.0)])
def test_uzun_kelime_siniri_parametre(sinir, oran):
    """long_word_min_letters (2026-12-24, Efe): sınıra eşit harf sayısı uzun sayılır."""
    metin = "kalemi kitapçı Türk'ün"                  # 6 · 7 · 6 harf
    sonuc = general_readability_formulas(metin, _tok(metin, "tr"), "tr",
                                         long_word_min_letters=sinir)
    assert sonuc["long_word_ratio"] == oran


def test_uzun_kelime_siniri_lix_ve_rixi_degistirmez():
    """lix ve rix tanımlarındaki 7 sınırıyla kalır; yalnız long_word_ratio değişir."""
    metin = "Uzunkelime kısa. A b c."
    taban = general_readability_formulas(metin, _tok(metin, "en"), "en")
    yeni = general_readability_formulas(metin, _tok(metin, "en"), "en", long_word_min_letters=11)
    assert yeni["long_word_ratio"] == 0.0 and taban["long_word_ratio"] == pytest.approx(1 / 5)
    assert {k: v for k, v in yeni.items() if k != "long_word_ratio"} == \
        {k: v for k, v in taban.items() if k != "long_word_ratio"}


# ── boş girdi (K4) ────────────────────────────────────────────────────


def test_bos_metinde_hepsi_nan():
    for sonuc in (turkish_readability_formulas("", []),
                  english_readability_formulas("", []),
                  general_readability_formulas("", [], "tr"),
                  general_readability_formulas("", [], "en")):
        assert all(_nan(v) for v in sonuc.values())


def test_yalniz_noktalama_nan():
    sonuc = general_readability_formulas("...", ["..."], "tr")
    assert all(_nan(v) for v in sonuc.values())


# ── kural_cumleleri (varsayılan kuralın cümle listesi) ────────────────

_KURAL_METINLERI = [
    "Geldi mi? Evet! Gitti. Son",
    'Ne?! Gitti... Bitti."',
    "Liste: elma, armut. Not: Yarın gelecek.",
    "Saat 10:30 oldu. Dr. Ali geldi.",
    "...",
    "",
]


@pytest.mark.parametrize("metin", _KURAL_METINLERI)
@pytest.mark.parametrize("lang", ["tr", "en"])
def test_kural_cumleleri_tokenlari_kaybetmez_ve_sayiyla_uyusur(metin, lang):
    """Birleştirilince girdiyi verir; uzunluğu ``cumle_sayisi`` ile aynı (alfasayısal varsa)."""
    from turkish_linguistic_features.units.sentences import (
        _CUMLE_KOSULLU,
        _CUMLE_SONU,
        kural_cumleleri,
    )

    tok = _tok(metin, lang)
    cumleler = kural_cumleleri(tok, lang, kume="complex")
    assert [t for c in cumleler for t in c] == tok
    if any(any(ch.isalnum() for ch in t) for t in tok):
        assert len(cumleler) == cumle_sayisi(tok, _CUMLE_SONU["complex"], lang,
                                             _CUMLE_KOSULLU["complex"])


def test_ust_simge_liste_numarasi_sayilmaz():
    """Üst simge (²) rakam değil: ardındaki nokta tümceyi bitirir (2026-12-08)."""
    assert len(kural_cumleleri(["²", ".", "Sonra", "geldi", "."], "tr", kume="complex")) == 2
    assert len(kural_cumleleri(["2", ".", "Sonra", "geldi", "."], "tr", kume="complex")) == 1


def test_kural_cumleleri_bos_girdi_bos_liste():
    from turkish_linguistic_features.units.sentences import kural_cumleleri

    assert kural_cumleleri([], "tr", kume="complex") == []


def test_kural_cumleleri_kapanis_tirnagi_onceki_cumlede_kalir():
    from turkish_linguistic_features.units.sentences import kural_cumleleri

    cumleler = kural_cumleleri(["Dedi", "“", "Gel", ".", "”", "Gitti", "."], "tr", kume="complex")
    assert cumleler == [["Dedi", "“", "Gel", ".", "”"], ["Gitti", "."]]


def test_kural_cumleleri_acilis_tirnagi_sonraki_cumleye_gecer():
    from turkish_linguistic_features.units.sentences import kural_cumleleri

    cumleler = kural_cumleleri(["Geldi", ".", "“", "Gel", "!", "”"], "tr", kume="complex")
    assert cumleler == [["Geldi", "."], ["“", "Gel", "!", "”"]]


def _tumce_sayisi(metin: str, lang: str = "tr") -> int:
    return len(kural_cumleleri(_tok(metin, lang), lang, metin=metin, kume="complex"))


@pytest.mark.parametrize("metin, lang, beklenen", [
    ('"Gel!" dedi ve gitti.', "tr", 1),
    ("Geliyor musun? diye sordu.", "tr", 1),
    ("Bilmem… belki gelir.", "tr", 1),
    ('"Yarın gelirim." dedi.', "tr", 1),
    ("Bilmiyorum... belki gelir.", "tr", 1),         # düz üç nokta da
    ("Bir peygamber . . . değil, bir deha.", "tr", 1),  # boşluklu üç nokta da
    ("high rates . . . but unless he fixes it.", "en", 1),
    ("Geldi. . Sonra gitti.", "tr", 2),              # büyük harf yine bitirir
    ('"Where?" he asked.', "en", 1),
    # kapanış tırnağından sonra virgül: harf büyük de olsa küçük de olsa tümce sürer
    ('"Gel!", dedi.', "tr", 1),
    ('"Yarın gelirim.", dedi.', "tr", 1),
    ('"Gel!", Ali dedi.', "tr", 1),
    # kapanan ayraçtan sonra da sürer (2026-12-09, Efe); tire atlanmaz
    ("Bu önemli(!) adamları zapt eder.", "tr", 1),
    ("Ben (ne yapalım?) devam ettim.", "tr", 1),
    ('("Yarın gelirim.") dedi.', "tr", 1),
    ("The collapse (or is it indifference?) is such that.", "en", 1),
    ("Gerçekten (vs.) bulundu.", "tr", 1),
    ("Bitti (sonunda!) Yarın başlarız.", "tr", 2),
    ("— Nasılsınız? — iyiyim.", "tr", 2),
    # büyük harf tümceyi bitirir, tırnaktan sonra da
    ('"Nereye?" Ali sordu.', "tr", 2),
    # tırnaksız nokta + küçük harf tümce içi bir yapı değil
    ("Geldi. sonra gitti.", "tr", 2),
])
def test_kucuk_harf_tumceyi_surdurur(metin, lang, beklenen):
    """Tümce büyük harfle başlar: ``? ! …``tan sonra küçük harf tümceyi sürdürür; ``.``tan sonra
    yalnız araya kapanış tırnağı girmişse. Kapanış tırnağından sonra virgül tümceyi sürdürür
    (2026-12-09, Efe)."""
    assert _tumce_sayisi(metin, lang) == beklenen


def test_kucuk_harf_paragraf_sinirini_asmaz():
    """Yeni paragraf yeni tümcedir: araya boş satır girince küçük harf tümceyi sürdürmez
    (2026-12-09, Efe)."""
    assert _tumce_sayisi("Yine en başa dönüyoruz!\n\ni) Koskoca general geldi.") == 2
    assert _tumce_sayisi("Bilmem…\n\nbelki gelir.") == 2
    # Küçük harften hemen önce satır sonu da tümceyi bitirir (2026-12-15, Efe; 2026-12-09'da 1'di).
    assert _tumce_sayisi("Bilmem…\nbelki gelir.") == 2
    assert _tumce_sayisi('"Gel!"\n\ndiye bağırdı.') == 2        # kapanış tırnağından sonra da


@pytest.mark.parametrize("metin, beklenen", [
    ("AKŞENER'İN MEDYA BASKISI\n\nGeçen hafta konuştu.", 2),  # ara başlık
    ("Yazı burada bitiyor\n\nYeni yazı başlıyor.", 2),         # noktası unutulmuş paragraf
    ("Gerekçeler şunlardır:\n\n1) Birinci gerekçe.", 1),       # iki nokta + rakam: sürer
    ("Gerekçeler şunlardır:\n\nBirinci gerekçe budur.", 1),    # iki nokta + büyük harf: sürer
    ("Gerekçeler şunlardır:\n\n* Birinci gerekçe.", 1),        # madde imi de sürer
    ("31 Aralık 2011 / 03:44\n\nYazı düşündürücü.", 2),        # saatteki iki nokta istisna değil
    ("Yasama şikâyetçi,\n\nYürütme şikâyetçi.", 1),            # virgül: sürer
    ("bu projenin hayata geçmesi adına\n\nbir ilktir.", 1),    # harf + küçük harf: sürer
    ("Yine en başa dönüyoruz!\n\ni) Koskoca general geldi.", 2),  # ünlem: karar değişmez
    ("Yazı burada bitiyor\nyeni satır sürüyor.", 1),           # tek satır sonu paragraf değil
])
def test_paragraf_sonu_tumce_sonudur(metin, beklenen):
    """Paragraf sonu tümce sonudur; iki nokta, virgül ve harf + küçük harf istisnaları
    (2026-12-09, Efe). İki noktayla biten paragrafta tümce her zaman sürer (2026-12-16, Efe)."""
    assert _tumce_sayisi(metin) == beklenen


def test_paragraf_kurali_formul_kurallarina_girmez():
    """Paragraf kuralı yalnız genel kurallarda (``basic``, ``complex``), formül kurallarında yok."""
    from turkish_linguistic_features.units.sentences import _CUMLE_SONU, _PARAGRAF_BITIRIR

    metin = "Yazı burada bitiyor\n\nYeni yazı başlıyor."
    for kume in ("kincaid", "cetinkaya", "anderson"):
        assert cumle_sayisi(_tok(metin, "tr"), _CUMLE_SONU[kume], "tr", metin=metin,
                            paragraf_biter=_PARAGRAF_BITIRIR[kume]) == 1


@pytest.mark.parametrize("metin, lang, beklenen", [
    ("Ford Motor Co., Detroit'te kuruldu.", "tr", 1),
    ("Anılarım (İş Bankası Yay., 2008) çıktı.", "tr", 1),
    ("Elma, armut vb., Ali de getirdi.", "tr", 1),
    ("Name, address, etc., are required.", "en", 1),
    ("Bitti. , Yarın başlarız.", "tr", 1),            # yazım hatası da birleşir
])
def test_virgulden_onceki_nokta_bitirmez(metin, lang, beklenen):
    """Virgülden önceki nokta tümce bitirmez (2026-12-09, Efe)."""
    assert _tumce_sayisi(metin, lang) == beklenen


@pytest.mark.parametrize("metin, beklenen", [
    ("General Electric Co. yöneticisi geldi.", 1),
    ("Grumman Corp. 12 uçak aldı.", 1),
    ("Sun Microsystems Inc. ve Tandem geldi.", 1),
    ("Grumman Corp. Bugün açıkladı.", 2),             # büyük harften önce karar değişmez
])
def test_sirket_kisaltmalari(metin, beklenen):
    """Co., Corp., Inc., Cos. kısaltma listesinde (2026-12-09, Efe)."""
    assert _tumce_sayisi(metin) == beklenen


@pytest.mark.parametrize("metin, beklenen", [
    ("İstanbul'da St. Joseph Lisesi'ne girmiş.", 1),
    ("Gogol'den, kışın St. Petersburg'da asla paltosuz dolaşmaz.", 1),
    ("Moskova-St. Petersburg hattı açıldı.", 1),
    ("Yolu St.\n\nPetersburg'a çıktı.", 2),                   # boş satır yine bitirir
])
def test_st_tumce_bitirmez(metin, beklenen):
    """``St.`` ardından büyük harf gelse de tümce bitirmez (2026-12-09, Efe)."""
    assert _tumce_sayisi(metin) == beklenen


def test_kisaltma_paragraf_sinirini_asmaz():
    """Kısaltmanın noktasından sonra boş satır geliyorsa tümce biter, formül kurallarında da
    (2026-12-09, Efe)."""
    from turkish_linguistic_features.units.sentences import _CUMLE_SONU

    assert _tumce_sayisi("Elma, armut vb.\n\n1999 yılında geldi.") == 2  # noktasıyla tek token
    assert _tumce_sayisi("Kapı No.\n\n5 numaralı oda.") == 2           # listedeki kısaltma
    assert _tumce_sayisi("Bkz.\n\nekler bölümü.") == 2                 # okunuş listesindeki
    assert _tumce_sayisi("Elma, armut vb. 1999 yılında geldi.") == 1
    metin = "Kapı No.\n\n5 numaralı oda."
    assert cumle_sayisi(_tok(metin, "tr"), _CUMLE_SONU["cetinkaya"], "tr", metin=metin) == 2
    assert cumle_sayisi(_tok(metin, "tr"), _CUMLE_SONU["cetinkaya"], "tr") == 1


def test_cumle_sayisi_metinden_yon_ve_paragraf_alir():
    """``cumle_sayisi(metin=...)`` düz tırnağın yönünü ve boş satırı ``kural_cumleleri`` gibi
    metinden çıkarır."""
    from turkish_linguistic_features.units.sentences import _CUMLE_KOSULLU, _CUMLE_SONU

    def say(metin: str, verilsin: bool) -> int:
        return cumle_sayisi(_tok(metin, "tr"), _CUMLE_SONU["complex"], "tr",
                            _CUMLE_KOSULLU["complex"], False, True,
                            metin=metin if verilsin else None)

    metin = 'Konu hassastır. "taş atan çocuklar" için kanun çıktı.'
    assert say(metin, True) == 2 and say(metin, False) == 1
    metin = "Bilmem…\n\nbelki gelir."
    assert say(metin, True) == 2 and say(metin, False) == 1


def test_kucuk_harf_kurali_formul_kurallarina_girmez():
    """Kincaid, Çetinkaya ve Anderson kendi kaynaklarının tanımında kalır (2026-12-09, Efe)."""
    from turkish_linguistic_features.units.sentences import _CUMLE_SONU, _KUCUK_HARF_SURER

    tok = _tok("Geliyor musun? diye sordu.", "tr")
    assert cumle_sayisi(tok, _CUMLE_SONU["kincaid"], "tr", ":", False,
                        _KUCUK_HARF_SURER["kincaid"]) == 2
    assert cumle_sayisi(tok, _CUMLE_SONU["complex"], "tr", ":", False,
                        _KUCUK_HARF_SURER["complex"]) == 1


def test_duz_tirnagin_yonu_bosluktan_anlasilir():
    """Önünde boşluk olup arkasında olmayan düz tırnak açılıştır, sonraki tümceye geçer; metin
    verilmezse bugünkü gibi önceki tümcede kalır (2026-12-09, Efe)."""
    from turkish_linguistic_features.units.sentences import duz_tirnak_acilislari

    metin = 'Konu hassastır. "taş atan çocuklar" için kanun çıktı.'
    tok = _tok(metin, "tr")
    cumleler = kural_cumleleri(tok, "tr", metin=metin, kume="complex")
    assert len(cumleler) == 2 and cumleler[1][0] == '"'
    # metin yoksa tırnak kapanış sayılır ve "nokta + kapanış tırnağı + küçük harf" birleştirir
    assert len(kural_cumleleri(tok, "tr", kume="complex")) == 1
    assert duz_tirnak_acilislari('dedi. "Gel," dedi.', ["dedi", ".", '"', "Gel", ",", '"',
                                                         "dedi", "."]) == frozenset({2})
    # tokenlar metinde bulunamazsa yön çıkarılmaz
    assert duz_tirnak_acilislari("başka bir metin", ['"', "Gel"]) == frozenset()


@pytest.mark.parametrize("metin, beklenen", [
    ("Kapı No. 5 açık.", 1),
    ("Ergun Özbudun, sf. 192 yazıyor.", 1),
    ("Bu sözcük Fr. pandémie sözünden gelir.", 1),
    ("Atatürk Cd. 5 numarada.", 1),                 # küçük harfli girdinin büyük harfli yazımı
    ("Promat San. ve Tic. tarafından basıldı.", 1),  # çok parçalının iç noktası
    ("Elma, armut vb. Sonra eve döndük.", 2),        # büyük harften önce karar değişmez
    ("500 ml. su içti.", 1),                         # okunuş listesi de tanınmaya devam eder
    ("Bunu M.Ö. 500 yılında yaptılar.", 1),          # tokenizer tek parça tutar
    ("Bunu M.S. 1453 yılında yaptılar.", 1),
    ("Kitabı X A.Ş. tarafından basıldı.", 1),
    ("T.C. vatandaşları geldi.", 1),
])
def test_kisaltma_listesi(metin, beklenen):
    """Listedeki kısaltmadan sonra küçük harf ya da rakam gelirse tümce bitmez (2026-12-09, Efe)."""
    assert _tumce_sayisi(metin) == beklenen


def test_kisaltma_listesi_harfe_duyarli_ve_cok_parcali_tam_sira():
    """``Org.`` tanınır, ``org.`` tanınmaz (``org`` bir sözcük); çok parçalının son parçası
    (``öz.`` ← ``Hz. öz.``) tek başına tanınmaz."""
    from turkish_linguistic_features.units.sentences import _kisaltma_turu

    assert _kisaltma_turu(["Org", ".", "5"], 1) == "tek"
    assert _kisaltma_turu(["bir", "org", ".", "5"], 2) is None
    assert _kisaltma_turu(["Özet", "öz", ".", "hulûskâr"], 2) is None
    assert _kisaltma_turu(["Hz", ".", "öz", ".", "belge"], 3) == "son"
    assert _kisaltma_turu(["Arş", ".", "Gör", ".", "Ali"], 1) == "ic"


def test_cok_parcali_kisaltma_butun_parcalariyla_taninir():
    """Üç parçalı kısaltma yalnız bütün parçaları sırasıyla yerindeyse tanınır: ``Dz. Kuv. K.``
    tanınır, ``Hava Kuv. K.`` tanınmaz (``K.`` tek harfli, listede değil)."""
    from turkish_linguistic_features.units.sentences import _kisaltma_turu

    dizi = ["Dz", ".", "Kuv", ".", "K", ".", "ahmet"]
    assert _kisaltma_turu(dizi, 1) == "ic"
    assert _kisaltma_turu(dizi, 3) == "ic"
    assert _kisaltma_turu(dizi, 5) == "son"
    assert _kisaltma_turu(["Hava", "Kuv", ".", "K", ".", "ahmet"], 4) is None
    assert _kisaltma_turu(["Hava", "Kuv", ".", "K", ".", "ahmet"], 2) == "tek"  # kuv. → Kuv.
    assert _kisaltma_turu(["Promat", "San", ".", "ve", "Tic", ".", "ltd"], 5) == "son"


# ── cümle başına kelime birimi: varsayılan kelime tanımı (2026-10-06, Efe) ──


def test_cumle_birimleri_cumleye_gore_boler():
    from turkish_linguistic_features.units.sentences import kural_cumleleri
    from turkish_linguistic_features.units.words import cumle_birimleri

    metin = "E-posta geldi. %50 indirim var mı?"
    tok = _tok(metin, "tr")
    birimler = cumle_birimleri(metin, kural_cumleleri(tok, "tr", kume="complex"), "tr")
    assert birimler == [["E-posta", "geldi"], ["%50", "indirim", "var", "mı"]]
    assert [b for c in birimler for b in c] == kelime_birimleri(metin, "tr")[0]


def test_cumle_birimleri_bosluk_birimini_bolmez():
    """Boşluk birimi bölünmez, başladığı tümcede sayılır (2026-12-16, Efe)."""
    from turkish_linguistic_features.units.words import cumle_birimleri

    cumleler = [["O", "geldi", "."], ["Sonra", "gitti", "."]]
    assert cumle_birimleri("O geldi.Sonra gitti.", cumleler, "tr") == [["O", "geldi.Sonra"],
                                                                        ["gitti"]]


def test_cumle_birimleri_hizasiz_girdi_hata():
    from turkish_linguistic_features.units.words import cumle_birimleri

    assert cumle_birimleri("", [], "tr") == []
    with pytest.raises(ValueError, match="preprocessing error"):
        cumle_birimleri("Ev.", [["Okul", "."]], "tr")


def test_coleman_liau_tumce_yoksa_nan():
    """Tümce sayısı 0 iken coleman_liau NaN, lix ve ari gibi (2026-12-10, Efe)."""
    from turkish_linguistic_features.features.extractor import _general_formulas
    assert math.isnan(_general_formulas("hello", ["hello"], [], [], "en")["coleman_liau"])
