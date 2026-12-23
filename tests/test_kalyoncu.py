"""Kalyoncu (2025) K1–K4 ve bileşenleri: elle kurulmuş Akana çözümlemeleriyle (model gerekmez)."""

import math
from collections import Counter

import pytest

from turkish_linguistic_features.features.kalyoncu import (
    KALYONCU_KEYS,
    _bir_kez_oran,
    _turevi_listede,
    fiilimsi_mi,
    kalyoncu_features,
    kalyoncu_list,
    okunus_sozcukleri,
    ozel_ad_mi,
    sayi_mi,
)
from turkish_linguistic_features.features.phonetic import birim_hecesi
from turkish_linguistic_features.features.registry import STATIC_GROUP_KEYS, describe_feature
from turkish_linguistic_features.params import FeatureParams
from turkish_linguistic_features.units.pekistirme import pekistirme_tabani
from turkish_linguistic_features.units.stems import (
    govde,
    govde_gecmisi,
    govde_turleri,
    govde_zinciri,
)

EV = (("Noun", "ev", False), ("A3sg", "", False))
EVE = (("Noun", "ev", False), ("A3sg", "", False), ("Dat", "e", False))
GELDI = (("Verb", "gel", False), ("Past", "di", False), ("A3sg", "", False))
GITTI = (("Verb", "git", False), ("Past", "ti", False), ("A3sg", "", False))
GELEBILDI = (("Verb", "gel", False), ("Able", "ebil", True), ("Verb", "", False),
             ("Past", "di", False), ("A3sg", "", False))
KITAPCILAR = (("Noun", "kitap", False), ("A3sg", "", False), ("Agt", "çı", True),
              ("Noun", "", False), ("A3pl", "lar", False))
OGRETMENLIGI = (("Noun", "öğretmen", False), ("A3sg", "", False), ("Ness", "liğ", True),
                ("Noun", "", False), ("A3sg", "", False), ("Acc", "i", False))
KUCULTULMEK = (("Verb", "küçül", False), ("Caus", "t", True), ("Verb", "", False),
               ("Pass", "ül", True), ("Verb", "", False), ("Inf1", "mek", True),
               ("Noun", "", False), ("A3sg", "", False))
OKUYARAK = (("Verb", "oku", False), ("ByDoingSo", "yarak", True), ("Adv", "", False))
OKURKEN = (("Verb", "oku", False), ("Aor", "r", False), ("While", "ken", True), ("Adv", "", False))
OGRENCIYKEN = (("Noun", "öğrenci", False), ("A3sg", "", False), ("Zero", "", True),
               ("Verb", "", False), ("While", "yken", True), ("Adv", "", False))
EVDEYDI = (("Noun", "ev", False), ("A3sg", "", False), ("Loc", "de", False),
           ("Zero", "", True), ("Verb", "", False), ("Past", "ydi", False), ("A3sg", "", False))
HIKAYE = (("Noun", "hikâye", False), ("A3sg", "", False))
AHMET = (("Noun", "Ahmet", False), ("A3sg", "", False))
BILINMEYEN = (("Unk", "xqzt", False),)
# Kökü listede olmayan türev (uydurma kök + -çı).
XQZTCILAR = (("Noun", "xqzt", False), ("A3sg", "", False), ("Agt", "çı", True),
             ("Noun", "", False), ("A3pl", "lar", False))
YAZICILAR = (("Verb", "yaz", False), ("Agt", "ıcı", True), ("Noun", "", False),
             ("A3pl", "lar", False))


def _girdi(*cumleler):
    """Tümce tümce (sözcük, etiket, sözlükbirim, morfemler) → kalyoncu_features girdileri."""
    words, pos, lemmas, morphemes, sentences = [], [], [], [], []
    for cumle in cumleler:
        sentences.append([w for w, *_ in cumle])
        for w, etiket, lem, m in cumle:
            words.append(w)
            pos.append((w, etiket))
            lemmas.append(lem)
            morphemes.append(m)
    return words, pos, lemmas, morphemes, sentences


# ── liste ─────────────────────────────────────────────────────────────

def test_liste_4600_sozcuk_kaynaktaki_yazimla():
    """s.71 "toplam 4600 kelime"; şapka ayırt edici (hala ≠ hâlâ), Çita kaynaktaki gibi."""
    liste = kalyoncu_list()
    assert len(liste) == 4600
    assert len(set(liste)) == 4600
    assert {"a", "aa", "aaa", "o", "iş", "be", "hala", "hâlâ", "çita", "kılmak",
            "hoşçakal", "yurtdışı"} <= set(liste)
    assert "çıta" not in liste
    assert all(w == w.lower() and "*" not in w and "(" not in w for w in liste)


# ── sayıların okunuşu ─────────────────────────────────────────────────

@pytest.mark.parametrize(("birim", "sayi"), [
    ("1968", 5),          # bin dokuz yüz altmış sekiz (s.xiii)
    ("1999'da", 5),       # ek okunuşa yapışır
    ("%50", 2),           # yüzde elli
    ("10:30", 2),         # on otuz
    ("3.", 1),            # üçüncü
    ("3,5", 3),           # üç virgül beş
    ("100m", 2),          # yüz metre
    ("1990lar", 4),       # bin dokuz yüz doksanlar
    ("4-5", 2),
])
def test_rakamli_sozcuk_okunusunun_sozcukleriyle_sayilir(birim, sayi):
    assert len(okunus_sozcukleri(birim)) == sayi


@pytest.mark.parametrize("birim, okunus", [
    ("2-Işık", ["iki", "ışık"]),     # I is ı in Turkish, not i
    ("3İ", ["üç", "i"]),             # İ is i, with no combining dot
])
def test_spoken_words_use_turkish_lowercase(birim, okunus):
    assert okunus_sozcukleri(birim) == okunus


@pytest.mark.parametrize("birim, okunus", [
    ("5km", ["beş", "kilometre"]),          # listedeki ölçü birimi okunur
    ("10cm'lik", ["on", "santimetre"]),
    ("2kg", ["iki", "kilogram"]),
    ("5KM", ["beş", "kilometre"]),
    ("4x4", ["dört", "çarpı", "dört"]),
    ("4*5", ["dört", "çarpı", "beş"]),
    ("15/07/2016", ["on", "beş", "sıfır", "yedi", "iki", "bin", "on", "altı"]),
    ("15.07.2016", ["on", "beş", "sıfır", "yedi", "iki", "bin", "on", "altı"]),
    ("15.07.2016'da", ["on", "beş", "sıfır", "yedi", "iki", "bin", "on", "altı"]),
])
def test_okunus_hece_sayaciyla_ayni(birim, okunus):
    """Birim, çarpı ve noktalı tarih hece sayacındaki gibi okunur (2026-12-17, Efe)."""
    assert okunus_sozcukleri(birim) == okunus
    kok = birim.split("'")[0]
    assert birim_hecesi(kok, "tr") == sum(birim_hecesi(s, "tr") for s in okunus)


@pytest.mark.parametrize("birim, okunus", [
    # Bitişik para birimi sayı + birim adı (Kalyoncu 2025 s.xiii; 2026-12-17, Efe)
    ("5tl", ["beş", "lira"]),
    ("5TL", ["beş", "lira"]),
    ("5TL'lik", ["beş", "lira"]),
    ("5$", ["beş", "dolar"]),
    ("1.000TL", ["bin", "lira"]),
    ("5,5TL", ["beş", "virgül", "beş", "lira"]),
    ("4×4", ["dört", "çarpı", "dört"]),
    # değişmeyenler: kesir iki sözcük, tarih parça parça, küçük harfli ek atılır
    ("1/2", ["bir", "iki"]),
    ("15/07/2016", ["on", "beş", "sıfır", "yedi", "iki", "bin", "on", "altı"]),
    ("1990lar", ["bin", "dokuz", "yüz", "doksan"]),
])
def test_para_birimi_ve_carpi_isareti(birim, okunus):
    assert okunus_sozcukleri(birim) == okunus


# ── gövde ve fiilimsi ─────────────────────────────────────────────────

@pytest.mark.parametrize(("m", "lemma", "kelime", "beklenen"), [
    (EVE, "ev", "eve", ("ev", False)),                          # çekim atılır
    (KITAPCILAR, "kitap", "kitapçılar", ("kitapçı", False)),    # yapım eki kalır
    (OGRETMENLIGI, "öğretmen", "öğretmenliği", ("öğretmenlik", False)),  # yumuşama geri alınır
    (KUCULTULMEK, "küçül", "küçültülmek", ("küçül", True)),     # çatıda durulur
    (GELEBILDI, "gel", "gelebildi", ("gel", True)),             # birleşik fiilde durulur
    (EVDEYDI, "ev", "evdeydi", ("ev", False)),                  # ek eylemde durulur
    (BILINMEYEN, "xqzt", "Xqzt", ("xqzt", False)),
])
def test_govde(m, lemma, kelime, beklenen):
    assert govde(m, lemma, kelime) == beklenen


GAZETECILIGI = (("Noun", "gazete", False), ("A3sg", "", False), ("Agt", "ci", True),
                ("Noun", "", False), ("A3sg", "", False), ("Ness", "liğ", True),
                ("Noun", "", False), ("A3sg", "", False), ("Acc", "i", False))


def test_govde_zinciri_ve_gecmisi():
    """Türeme zinciri: her adımda bir yapım eki, ekle biten adım sertleşir (2026-11-29, Efe)."""
    assert govde_zinciri("gazete", ["ci", "liğ"]) == ("gazete", "gazeteci", "gazetecilik")
    assert govde(GAZETECILIGI, "gazete", "gazeteciliği") == ("gazetecilik", False)
    assert govde_gecmisi(GAZETECILIGI, "gazetecilik") == ("gazete", "gazeteci", "gazetecilik")
    assert govde_gecmisi(EVE, "ev") == ("ev",)
    assert govde_gecmisi(BILINMEYEN, "xqzt") == ("xqzt",)
    assert govde_gecmisi(None, "house") == ("house",)


def test_govde_turleri_her_ara_govdenin_turu():
    """Türeme zincirindeki her gövde türüyle: ``yaz`` fiil, ``yazıcı`` ad (2026-12-23, Efe)."""
    assert govde_turleri(YAZICILAR, "yazıcı") == (("yaz", True), ("yazıcı", False))
    assert govde_turleri(GAZETECILIGI, "gazetecilik") == (
        ("gazete", False), ("gazeteci", False), ("gazetecilik", False))
    assert govde_turleri(GELDI, "gel") == (("gel", True),)
    assert govde_turleri(BILINMEYEN, "xqzt") == (("xqzt", False),)

ORADAKI = (("Noun", "ora", False), ("A3sg", "", False), ("Loc", "da", False),
           ("Rel", "ki", True), ("Adj", "", False))
YAKASINDAKI = (("Noun", "yaka", False), ("A3sg", "", False), ("P3sg", "sı", False),
               ("Loc", "nda", False), ("Rel", "ki", True), ("Adj", "", False))
EVLERDEKI = (("Noun", "ev", False), ("A3pl", "ler", False), ("Loc", "de", False),
             ("Rel", "ki", True), ("Adj", "", False))


@pytest.mark.parametrize(("m", "lemma", "kelime", "beklenen"), [
    (ORADAKI, "ora", "oradaki", "ora"),                   # çekimden sonraki -ki gövdeye girmez
    (YAKASINDAKI, "yaka", "yakasındaki", "yaka"),
    (EVLERDEKI, "ev", "evlerdeki", "ev"),
    (KITAPCILAR, "kitap", "kitapçılar", "kitapçı"),       # yüzeyi boş A3sg çekim sayılmaz
])
def test_govde_ilk_cekimden_sonra_biter(m, lemma, kelime, beklenen):
    assert govde(m, lemma, kelime)[0] == beklenen


def test_fiilimsi_ek_eylemli_ad_ken_de_sayilir():
    """0.4.0: ek eylemli adın -ken'i de fiilimsi (kaynak kapsamı belirtmiyor; Efe, 2026-11-25)."""
    assert fiilimsi_mi(OKUYARAK)
    assert fiilimsi_mi(OKURKEN)
    assert fiilimsi_mi(OGRENCIYKEN)
    assert not fiilimsi_mi(EVDEYDI)
    assert not fiilimsi_mi(GELDI)
    assert not fiilimsi_mi(BILINMEYEN)


def test_fiilimsi_ası_sayilir_ve_govde_onda_biter():
    """-ası ortaçtır: Akana'nın ``FeelLike``'ı fiilimsi, gövde fiilde kalır (2026-12-08, Efe)."""
    gelesi = (("Verb", "gel", False), ("FeelLike", "esi", True), ("Adj", "", False))
    assert fiilimsi_mi(gelesi)
    assert govde(gelesi, "gel", "gelesi") == ("gel", True)


# ── ölçüler ───────────────────────────────────────────────────────────

def test_ocu_sayiyi_okunusuyla_sayar_harfsiz_tumceyi_de_sayar():
    """"Bu bir tümce. 1999! Bitti." → 3 + 5 + 1 = 9 sözcük, 3 tümce, OCU 3 (2026-11-26, Efe:
    harfsiz tümce de tümcedir; 2026-10-27'den beri sayılmıyordu)."""
    girdi = _girdi(
        [("Bu", "DET", "bu", (("Det", "bu", False),)),
         ("bir", "DET", "bir", (("Det", "bir", False),)),
         ("tümce", "NOUN", "tümce", (("Noun", "tümce", False), ("A3sg", "", False)))],
        [("1999", "NUM", "1999", (("Num", "1999", False),))],
        [("Bitti", "VERB", "bit", (("Verb", "bit", False), ("Past", "ti", False),
                                   ("A3sg", "", False)))],
    )
    sonuc = kalyoncu_features(*girdi)
    assert sonuc["kalyoncu_ocu"] == 3.0


def test_kl_ozel_ad_ve_sayi_liste_ici_sapka_silinir():
    """Ahmet (PROPN) ve sayı paya girmez; "hikaye" listedeki "hikâye" ile eşleşir."""
    def kl(sozcuk, lemma, m):
        return kalyoncu_features(*_girdi([("Ahmet", "PROPN", "ahmet", AHMET),
                                          ("eve", "NOUN", "ev", EVE),
                                          ("hikaye", "NOUN", "hikâye", HIKAYE),
                                          ("12", "NUM", "12", (("Num", "12", False),)),
                                          (sozcuk, "NOUN", lemma, m),
                                          ("geldi", "VERB", "gel", GELDI)]))["kalyoncu_kl"]
    # 7 sözcük (12 = on iki); liste dışı yalnız "xqztçılar" (kökü xqzt listede yok).
    assert kl("xqztçılar", "xqztçı", XQZTCILAR) == round(100 / 7, 4)
    # "kitapçılar" kitap'tan türer, kitap listede: 3. kural (2026-12-23, Efe).
    assert kl("kitapçılar", "kitapçı", KITAPCILAR) == 0.0


def test_kl_kaliplasmis_bicimin_cekimli_koku_liste_ici():
    """Akana "içinde"yi tek parça belirteç çözümler; çekimli okumanın kökü "iç" listede: 2. kural
    çekimli hâli liste içi sayar (2026-12-01, Efe). Kök verilmezse liste dışıdır."""
    icinde = (("Adv", "içinde", False),)
    girdi = _girdi([("içinde", "ADV", "içinde", icinde), ("geldi", "VERB", "gel", GELDI)])
    assert kalyoncu_features(*girdi)["kalyoncu_kl"] == 50.0
    assert kalyoncu_features(*girdi, None, [("iç",), ()])["kalyoncu_kl"] == 0.0
    assert kalyoncu_features(*girdi, None, [("xqzt",), ()])["kalyoncu_kl"] == 50.0


@pytest.mark.tr_model
def test_kl_kaliplasmis_bicim_uctan_uca():
    """Ön işleme "içinde"nin çekimli kökünü verir; KL'de liste içi sayılır (2026-12-01, Efe)."""
    import turkish_linguistic_features as tlf
    from turkish_linguistic_features._analyze import _get_preprocessor
    p = _get_preprocessor("tr", None).process("Evin içinde oturduk.")
    i = list(p.surface_tokens).index("içinde")
    assert "iç" in p.inflected_roots[i]
    assert tlf.analyze("Evin içinde oturduk.", lang="tr")["kalyoncu_kl"] == 0.0


def test_kl_fiil_mastarla_ve_yumusamis_unsuz_sertlesmis_bulunur():
    girdi = _girdi([("gelebildi", "VERB", "gel", GELEBILDI),
                    ("küçültülmek", "VERB", "küçül", KUCULTULMEK),
                    ("öğretmenliği", "NOUN", "öğretmenlik", OGRETMENLIGI)])
    assert kalyoncu_features(*girdi)["kalyoncu_kl"] == 0.0


def test_kl_emir_mastarla_bulunur():
    """Sözcük gövdeyle aynı olsa da fiilin mastarı denenir: "bak" → "bakmak" (2026-12-23, Efe)."""
    bak = (("Verb", "bak", False), ("Imp", "", False), ("A2sg", "", False))
    girdi = _girdi([("bak", "VERB", "bak", bak)])
    assert kalyoncu_features(*girdi)["kalyoncu_kl"] == 0.0


def test_kl_turev_koku_listedeyse_liste_ici():
    """2. ve 3. kural (2026-12-23, Efe): türeme zincirindeki gövdelerden biri listede ve sözcük
    onunla başlıyorsa liste içi; kökü listede olmayan türev liste dışı kalır."""
    yazicilar = _girdi([("yazıcılar", "NOUN", "yazıcı", YAZICILAR)])
    assert kalyoncu_features(*yazicilar)["kalyoncu_kl"] == 0.0          # yaz → yazmak
    gazeteciligi = _girdi([("gazeteciliği", "NOUN", "gazetecilik", GAZETECILIGI)])
    assert kalyoncu_features(*gazeteciligi)["kalyoncu_kl"] == 0.0       # gazete
    xqzt = _girdi([("xqztçılar", "NOUN", "xqztçı", XQZTCILAR)])
    assert kalyoncu_features(*xqzt)["kalyoncu_kl"] == 100.0


def test_kl_turev_ad_govdesi_yalniz_mastariyla_eslesmez():
    """Fiil olmayan gövde yalın aranır: "bak" listede yok, "bakmak" var. Ad gövdesi "bak"
    eşleşmez, fiil gövdesi "bak" eşleşir. Seçilen çözümleme Unk olsa da öbürlerine bakılır."""
    girdi = _girdi([("bakx", "NOUN", "bakx", BILINMEYEN)])
    assert kalyoncu_features(*girdi, None, None, [(("bak", False),)])["kalyoncu_kl"] == 100.0
    assert kalyoncu_features(*girdi, None, None, [(("bak", True),)])["kalyoncu_kl"] == 0.0


def test_turev_sozcuk_govdeyle_baslamali_yumusama_kabul():
    assert _turevi_listede("kitabı", (("kitap", False),))           # p → b
    assert _turevi_listede("rengi", (("renk", False),))             # k → g
    assert _turevi_listede("hikayeci", (("hikâye", False),))        # şapka iki tarafta silinir
    assert not _turevi_listede("zkitap", (("kitap", False),))       # gövdeyle başlamıyor
    assert not _turevi_listede("kitapçı", (("xqzt", False),))       # gövde listede yok


@pytest.mark.tr_model
@pytest.mark.parametrize("metin", [
    "Simitçi geldi.",                 # Akana simitçi'yi seçer, öbür çözümlemede simit + -çi
    "Gazetecilik zor.",
    "Bak!",                           # emir: bakmak
    "Doğanın eşsiz manzarası.",       # seçilen doğan, öbür çözümleme doğa
])
def test_kl_turev_ve_emir_uctan_uca(metin):
    """Gerçek Akana çözümlemesiyle liste içi (2026-12-23, Efe)."""
    import turkish_linguistic_features as tlf
    assert tlf.analyze(metin, lang="tr", groups=["readability"])["kalyoncu_kl"] == 0.0


PEKISEN = [("büsbüyük", "büyük"), ("bembeyaz", "beyaz"), ("tertemiz", "temiz"),
           ("koskocaman", "kocaman"), ("sapasağlam", "sağlam"), ("çırılçıplak", "çıplak"),
           ("apaçık", "açık"), ("güpegündüz", "gündüz"), ("düpedüz", "düz")]
PEKISMEYEN = ["serseri", "araba", "aralık", "birebir", "esen", "asabi", "tıpatıp", "emel",
              "paspas"]


@pytest.mark.parametrize(("sozcuk", "taban"), PEKISEN)
def test_pekistirme_tabani(sozcuk, taban):
    """6. kural (2026-12-24, Efe): baş + p/m/s/r + (ara ses) + asıl sözcük."""
    assert pekistirme_tabani(sozcuk) == taban


@pytest.mark.parametrize("sozcuk", PEKISMEYEN)
def test_pekistirme_olmayan_bicim(sozcuk):
    """Ünlüyle başlayan sözcükte yalnız p (araba, esen, emel); bağlayıcı asıl sözcüğün ilk iki
    ünsüzünden biri olamaz (serseri, tıpatıp, paspas); r'den sonra -e ara sesi yok (birebir)."""
    assert pekistirme_tabani(sozcuk) is None


def test_kl_pekistirmenin_asil_sozcugu_listedeyse_liste_ici():
    """Ön işlemenin verdiği asıl sözcük listedeyse liste içi, değilse liste dışı."""
    girdi = _girdi([("büsbüyük", "NOUN", "büsbüyük", (("Unk", "büsbüyük", False),))])
    assert kalyoncu_features(*girdi)["kalyoncu_kl"] == 100.0
    assert kalyoncu_features(*girdi, None, None, None, [("büyük",)])["kalyoncu_kl"] == 0.0
    assert kalyoncu_features(*girdi, None, None, None, [("xqzt",)])["kalyoncu_kl"] == 100.0


@pytest.mark.tr_model
@pytest.mark.parametrize("sozcuk", [s for s, _ in PEKISEN] + ["tertemizdi", "yapyakınımda"])
def test_kl_pekistirme_uctan_uca(sozcuk):
    """Gerçek Akana çözümlemesiyle liste içi: çözümlenen sözcükte lemmadan (tertemizdi →
    tertemiz → temiz), çözümlenemeyende kalan parçadan (yapyakınımda → yakın)."""
    import turkish_linguistic_features as tlf
    assert tlf.analyze(f"{sozcuk}.", lang="tr", groups=["readability"])["kalyoncu_kl"] == 0.0


@pytest.mark.tr_model
def test_pekismeyen_sozcuge_taban_verilmez():
    from turkish_linguistic_features._analyze import _get_preprocessor
    p = _get_preprocessor("tr", None).process(" ".join(PEKISMEYEN) + ".")
    assert all(not t for t in p.reduplication_bases)


def test_kco_fiilimsi_ya_da_iki_fiil():
    """Tek fiil basit; fiilimsi ya da iki fiil karmaşık; ek eylemli ad -ken de fiilimsi."""
    girdi = _girdi(
        [("Geldi", "VERB", "gel", GELDI)],
        [("Okuyarak", "VERB", "oku", OKUYARAK), ("geldi", "VERB", "gel", GELDI)],
        [("Geldi", "VERB", "gel", GELDI), ("gitti", "VERB", "git", GITTI)],
        [("Öğrenciyken", "NOUN", "öğrenci", OGRENCIYKEN), ("geldi", "VERB", "gel", GELDI)],
    )
    sonuc = kalyoncu_features(*girdi)
    assert sonuc["kalyoncu_kco"] == 75.0
    assert sonuc["kalyoncu_yco"] == 5.0          # 2 fiilimsi / 4 tümce × 10


def test_ttr_bir_kez_gecen_govde_cekim_ayni_sozcuk():
    """ev, eve, evdeydi tek gövde (ev); geldi bir kez → 1/4 × 100."""
    girdi = _girdi([("ev", "NOUN", "ev", EV), ("eve", "NOUN", "ev", EVE),
                    ("evdeydi", "VERB", "ev", EVDEYDI), ("geldi", "VERB", "gel", GELDI)])
    assert kalyoncu_features(*girdi)["kalyoncu_ttr"] == 25.0


def test_ttr_kayan_pencere_dogrudan_tanimla_ayni():
    govdeler = [f"g{i % 7}" if i % 3 else f"t{i}" for i in range(40)]
    pencere = 10
    beklenen = sum(
        sum(1 for s in Counter(govdeler[i:i + pencere]).values() if s == 1)
        for i in range(len(govdeler) - pencere + 1)
    ) * 100 / ((len(govdeler) - pencere + 1) * pencere)
    assert _bir_kez_oran(govdeler, pencere) == pytest.approx(beklenen)
    assert _bir_kez_oran(govdeler[:pencere], pencere) == pytest.approx(
        100 * sum(1 for s in Counter(govdeler[:pencere]).values() if s == 1) / pencere)


def test_formuller_tablo_katsayilariyla():
    girdi = _girdi([("Ahmet", "PROPN", "ahmet", AHMET), ("eve", "NOUN", "ev", EVE),
                    ("geldi", "VERB", "gel", GELDI)])
    s = kalyoncu_features(*girdi)
    kl, ttr, kco, yco, ocu = (s[k] for k in KALYONCU_KEYS[:5])
    assert s["kalyoncu_k1"] == pytest.approx(-29.829 + 0.508 * kl + 1.191 * ttr + 0.733 * kco
                                             - 0.66 * ocu, abs=1e-4)
    assert s["kalyoncu_k2"] == pytest.approx(25.457 + 0.877 * kl + 0.668 * ttr + 0.333 * ocu,
                                             abs=1e-4)
    assert s["kalyoncu_k3"] == pytest.approx(25.153 + 0.834 * kl + 0.686 * ttr + 0.226 * yco,
                                             abs=1e-4)
    assert s["kalyoncu_k4"] == pytest.approx(43.368 + 1.008 * kl + 0.624 * ocu, abs=1e-4)


def test_bos_metin_nan_ve_harfsiz_tumce():
    assert all(math.isnan(v) for v in kalyoncu_features(*_girdi()).values())
    sadece_sayi = kalyoncu_features(*_girdi([("1999", "NUM", "1999", (("Num", "1999", False),))]))
    assert sadece_sayi["kalyoncu_kl"] == 0.0
    assert sadece_sayi["kalyoncu_ocu"] == 5.0          # "bin dokuz yüz doksan dokuz", 1 tümce


def test_pencere_parametresi_dogrulanir():
    with pytest.raises(ValueError, match="kalyoncu_ttr_window"):
        kalyoncu_features(*_girdi(), FeatureParams(kalyoncu_ttr_window=0))


def test_kayit_yalniz_turkce_ve_readability_grubunda():
    assert set(KALYONCU_KEYS) <= set(STATIC_GROUP_KEYS["readability"])
    for k in KALYONCU_KEYS:
        assert describe_feature(k)["citation"].startswith(("Kalyoncu (2025) p.", "Kalyoncu (2025) pp."))
    assert describe_feature("kalyoncu_ttr")["params"] == ("kalyoncu_ttr_window",)


# ── 0.3.0 düzeltmeleri: yazıyla sayı, özel ad, çözümleme seçimi ──────

IKI = (("Num", "iki", False), ("A3sg", "", False))
IKISI = (("Num", "iki", False), ("A3sg", "", False), ("P3pl", "si", False), ("Noun", "", False))
UCUNCU = (("Num", "üç", False), ("Ord", "üncü", True), ("Adj", "", False))
BESER = (("Num", "beş", False), ("Distrib", "er", True), ("Adv", "", False))
BESER_AD = (("Noun", "beşer", False), ("A3sg", "", False))
ONUN_ZAMIR = (("Pron", "o", False), ("A3sg", "", False), ("Gen", "nun", False))
XQZT_FIIL = (("Verb", "xqzt", False), ("Imp", "", False), ("A2sg", "", False))
XQZT_AD = (("Noun", "xqzt", False), ("A3sg", "", False))


@pytest.mark.parametrize(("etiket", "m", "beklenen"), [
    ("NUM", IKI, True),                                 # spaCy NUM
    ("NUM", IKISI, True),                               # çekimli
    ("ADJ", UCUNCU, True),                              # sıra: seçilen çözümlemenin kökü Num
    ("ADV", BESER, True),                               # üleştirme: seçilen çözümlemenin kökü Num
    # 0.4.0 (Efe): yalnız seçilen çözümlemeye bakılır. 0.3.0'da çözümlemesi ad olan "beşer"
    # öbür çözümlemesindeki Num kökü yüzünden sayı sayılıyordu; bu dal Kalyoncu'nun 9.
    # kuralında yok, aracın eklemesiydi ve kaldırıldı.
    ("NOUN", BESER_AD, False),
    ("PRON", ONUN_ZAMIR, False),                        # onun ≠ on
    ("VERB", GELDI, False),
    ("NOUN", EV, False),
])
def test_sayi_mi_yazili_sayi(etiket, m, beklenen):
    assert sayi_mi(etiket, m) is beklenen


def test_kl_yazili_sayi_paya_girmez_paydada_kalir():
    """"xqzt" liste dışı; "iki", "ikisi", "üçüncü", "beşer" sayı: payda 5, pay 1."""
    girdi = _girdi([("iki", "NUM", "iki", IKI), ("ikisi", "NUM", "iki", IKISI),
                    ("üçüncü", "ADJ", "üç", UCUNCU), ("beşer", "ADV", "beş", BESER),
                    ("xqzt", "NOUN", "xqzt", XQZT_AD)])
    assert kalyoncu_features(*girdi)["kalyoncu_kl"] == 20.0


@pytest.mark.parametrize(("etiket", "beklenen"), [
    # 0.4.0 (Efe, 2026-11-25): özel ad yalnız PROPN etiketi. Türkçede ön işleme Akana'nın ad
    # tanıyıcısının (NER) kişi, yer, kurum dediği sözcükleri PROPN yapar; büyük harf kuralı kalktı.
    ("PROPN", True),
    ("NOUN", False),
    ("X", False),
])
def test_ozel_ad_mi(etiket, beklenen):
    assert ozel_ad_mi(etiket) is beklenen


def test_kl_ozel_ad_paya_girmez():
    """"Ben Derya'yı gördüm": Derya'yı özel ad (PROPN; pay dışı). "Xqzt geldi": liste dışı, pay içi."""
    girdi = _girdi(
        [("Ben", "PRON", "ben", (("Pron", "ben", False), ("A1sg", "", False))),
         ("Derya'yı", "PROPN", "Derya", AHMET), ("geldi", "VERB", "gel", GELDI)],
        [("Xqzt", "NOUN", "xqzt", XQZT_AD), ("geldi", "VERB", "gel", GELDI)],
    )
    assert kalyoncu_features(*girdi)["kalyoncu_kl"] == 20.0     # 1 / 5


def test_secilen_cozumleme_kullanilir_spacy_turu_secmez():
    """Akana'nın seçtiği çözümleme fiil; spaCy ad dese de o çözümleme kalır (2026-11-10, Efe)."""
    cumle = [("geldi", "VERB", "gel", GELDI), ("xqzt", "NOUN", "xqzt", XQZT_FIIL)]
    girdi = _girdi(cumle)
    assert kalyoncu_features(*girdi)["kalyoncu_kco"] == 100.0              # iki fiil
