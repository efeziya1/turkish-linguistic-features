"""T19 — registry tabloları ve ``describe_feature``.

Bu testler registry'nin **eksiksiz** ve **tutarlı** olduğunu denetler: her
anahtarın açıklaması, formülü ve ölçüm şartı var mı; ölçekler kapalı kümeden mi
geliyor; grup kayıtları gerçekten okunan alanları mı söylüyor.

Değerlerin doğruluğu burada değil, her modülün kendi test dosyasında.
"""

import re
from collections import Counter
from dataclasses import fields
from pathlib import Path

import pytest

from turkish_linguistic_features.features.registry import (
    BIBLIOGRAPHY,
    DYNAMIC_PREFIXES,
    FEATURE_CITATIONS,
    FEATURE_DESCRIPTIONS,
    FEATURE_FORMULAS,
    FEATURE_INPUTS,
    FEATURE_PARAMS,
    FEATURE_REQUIRES,
    FEATURE_SCALES,
    GROUP_INPUTS,
    GROUP_LABELS,
    GROUP_SCALES,
    SCALES,
    STATIC_GROUP_KEYS,
    UNVERIFIED_CONSTANTS,
    describe_feature,
    get_group,
)
from turkish_linguistic_features.params import FeatureParams

TUM_STATIK = [k for ks in STATIC_GROUP_KEYS.values() for k in ks]


# ── kapsam: tablolar eksiksiz mi ──────────────────────────────────────


def test_grup_sayilari():
    """13 statik + 2 dinamik = 15 grup (`syntactic` 2026-10-26'da dağıtıldı; `cohesion` ve
    `entities` 2026-12-23'te eklendi)."""
    assert len(STATIC_GROUP_KEYS) == 13
    assert len(DYNAMIC_PREFIXES) == 2
    assert len(GROUP_LABELS) == 15


def test_statik_anahtar_sayisi():
    """Statik anahtar sayısı (taban şema TR 265, EN 210, 32 `char_*` ile)."""
    assert len(TUM_STATIK) == 241


def test_anahtarlar_gruplar_arasi_tekrarlanmaz():
    tekrar = [k for k, n in Counter(TUM_STATIK).items() if n > 1]
    assert not tekrar, f"Birden fazla grupta olan anahtarlar: {tekrar}"


def test_her_grubun_etiketi_var():
    for grup in list(STATIC_GROUP_KEYS) + list(DYNAMIC_PREFIXES):
        assert grup in GROUP_LABELS


def test_her_statik_anahtarin_aciklamasi_var():
    eksik = [k for k in TUM_STATIK if k not in FEATURE_DESCRIPTIONS]
    assert not eksik, f"Açıklaması olmayan anahtarlar: {eksik}"


def test_her_statik_anahtarin_formulu_var():
    eksik = [k for k in TUM_STATIK if k not in FEATURE_FORMULAS]
    assert not eksik, f"Formülü olmayan anahtarlar: {eksik}"


def test_her_dinamik_grubun_formulu_var():
    eksik = [g for g in DYNAMIC_PREFIXES if g not in FEATURE_FORMULAS]
    assert not eksik, f"Formülü olmayan dinamik gruplar: {eksik}"


def test_her_statik_anahtarin_sarti_var():
    eksik = [k for k in TUM_STATIK if k not in FEATURE_REQUIRES]
    assert not eksik, f"Ölçüm şartı olmayan anahtarlar: {eksik}"


def test_her_dinamik_grubun_sarti_var():
    assert set(DYNAMIC_PREFIXES) <= set(FEATURE_REQUIRES)


def test_her_grubun_inputs_kaydi_var():
    eksik = [g for g in GROUP_LABELS if g not in GROUP_INPUTS]
    assert not eksik, f"GROUP_INPUTS'ta olmayan gruplar: {eksik}"


# ── get_group ─────────────────────────────────────────────────────────


def test_get_group_statik():
    assert get_group("mattr") == "lexical"
    assert get_group("arc_len_mean") == "syntactic"


def test_get_group_dinamik():
    assert get_group("char_a_ratio") == "chars"
    assert get_group("ngram_ve_bir_count") == "custom_ngrams"


def test_get_group_bilinmeyen_anahtar():
    with pytest.raises(KeyError):
        get_group("boyle_bir_sey_yok")


@pytest.mark.parametrize("anahtar", ["char_a_ratio", "char_ş_ratio", "char_ı_ratio", "char_ğ_ratio",
                                     "char_q_ratio", "char_w_ratio", "char_x_ratio"])
def test_char_iki_alfabenin_harfini_kabul_eder(anahtar):
    """İki dilde aynı 32 harf: TR 29 harf + q, w, x (2026-11-26, Efe)."""
    assert get_group(anahtar) == "chars"
    assert describe_feature(anahtar)["group"] == "chars"


@pytest.mark.parametrize("anahtar", ["char_zzz_ratio", "char__ratio", "char_A_ratio", "char_1_ratio",
                                     "char_ab_ratio", "char_é_ratio", "char_a"])
def test_char_gecersiz_son_ek_keyerror(anahtar):
    """🔴 Regresyon: ``startswith`` yalnız öneki denetliyordu, ``char_zzz`` kabul ediliyordu."""
    with pytest.raises(KeyError):
        describe_feature(anahtar)


def test_ng_oneki_serbest():
    """Kullanıcı n-gramı istediği kelimeyi seçer; yalnız ``_count`` son eki doğrulanır."""
    assert get_group("ngram_herhangi_bir_obek_count") == "custom_ngrams"


def test_kullanici_ngrami_registryde_kayitli():
    """custom_ngrams grubu yoksa ``analyze(custom_ngrams=...)`` T20'yi kırar."""
    assert DYNAMIC_PREFIXES["custom_ngrams"] == "ngram_"
    assert "custom_ngrams" in GROUP_LABELS
    assert describe_feature("ngram_ve_bir_count")["group"] == "custom_ngrams"


def test_cumle_sonu_anahtarlari_vocab_ile_uyumlu():
    from turkish_linguistic_features.vocab import SENT_FINAL_POS
    son = [k for k in STATIC_GROUP_KEYS["syntactic"] if k.startswith("sentfinal_")]
    assert len(son) == len(SENT_FINAL_POS) + 1 == 14   # + sentfinal_other_ratio


# ── describe_feature ──────────────────────────────────────────────────


def test_describe_on_uc_alan():
    d = describe_feature("mattr")
    assert set(d) == {"key", "group", "group_label", "description",
                      "formula", "interpretation", "scale", "inputs", "params", "requires",
                      "citation", "references", "definitions"}


def test_interpretation_keys_exist_and_are_not_empty():
    """A typo in FEATURE_INTERPRETATIONS would never be shown (2026-12-03, Efe)."""
    from turkish_linguistic_features.features._registry_texts import FEATURE_INTERPRETATIONS
    for k, metin in FEATURE_INTERPRETATIONS.items():
        get_group(k)                                  # KeyError if not a key
        assert metin.strip(), k
    assert describe_feature("mtld")["interpretation"].startswith("Higher")
    assert describe_feature("pos_noun_ratio")["interpretation"] is None


def test_describe_statik_anahtar():
    d = describe_feature("mattr")
    assert d["group"] == "lexical"
    assert d["params"] == ("mattr_window",)
    assert d["inputs"] == ("raw_text",)      # öznitelik başına: pos_data, lemma_tokens okumaz
    assert d["citation"] is not None
    assert d["scale"] == "ratio_0_1"


def test_describe_dinamik_anahtar_grup_formulunu_alir():
    """``char_a_ratio``'nın kendi formülü yok, grubunki dönmeli."""
    d = describe_feature("char_a_ratio")
    assert d["group"] == "chars"
    assert d["formula"] == FEATURE_FORMULAS["chars"]
    assert d["inputs"] == ("raw_text",)


def test_describe_literatur_olcusu_degilse_citation_none():
    """Adlandırılmış literatür ölçüsü olmayanlarda ``citation`` None — K10.

    ``None`` ölçünün bize ait olduğunu **söylemez**; yalnız adlandırılmış bir
    literatür ölçüsü olmadığını söyler (2026-09-19, Efe).
    """
    assert describe_feature("lemma_type_count")["citation"] is None


def test_describe_ayarlanamayan_ozellik_bos_params():
    assert describe_feature("vowel_ratio")["params"] == ()


def test_describe_bilinmeyen_anahtar():
    with pytest.raises(KeyError):
        describe_feature("boyle_bir_sey_yok")


def test_her_statik_anahtar_describe_edilebiliyor():
    """241 statik anahtarın hiçbiri boş alan döndürmemeli."""
    for k in TUM_STATIK:
        d = describe_feature(k)
        assert d["description"], f"{k}: açıklama boş"
        assert d["formula"], f"{k}: formül boş"
        assert d["requires"], f"{k}: şart boş"


# ── ölçek ─────────────────────────────────────────────────────────────


def test_her_grubun_scale_varsayilani_var():
    """GROUP_SCALES eksiksiz olmalı — 14 grubun hepsi."""
    assert set(GROUP_SCALES) == set(GROUP_LABELS)


def test_scale_degerleri_kapali_kumeden():
    for k, v in list(GROUP_SCALES.items()) + list(FEATURE_SCALES.items()):
        assert v in SCALES, f"{k} geçersiz ölçek: {v}"


def test_feature_scales_grup_varsayiliyla_ayni_deger_icermez():
    """Çift kayıt yasak — biri güncellenip diğeri unutulur."""
    for k, v in FEATURE_SCALES.items():
        assert v != GROUP_SCALES[get_group(k)], (
            f"{k} zaten grup varsayılanı ({v}) — FEATURE_SCALES'ten sil"
        )


def test_feature_inputs_grup_varsayiliyla_ayni_deger_icermez():
    """Çift kayıt yasak — biri güncellenip diğeri unutulur."""
    for k, v in FEATURE_INPUTS.items():
        assert v != GROUP_INPUTS[get_group(k)], (
            f"{k} zaten grup varsayılanı ({v}) — FEATURE_INPUTS'tan sil"
        )
        assert k in TUM_STATIK, f"{k} registry'de kayıtlı değil"


def test_feature_scales_anahtarlari_registryde_kayitli():
    """Yazım hatası yakalar: olmayan bir anahtara ölçek atanamaz."""
    for k in FEATURE_SCALES:
        get_group(k)          # bilinmiyorsa KeyError


def test_scale_gruptan_miras_alinir():
    assert describe_feature("pos_noun_ratio")["scale"] == GROUP_SCALES["pos"]
    assert describe_feature("char_a_ratio")["scale"] == "ratio_0_1"


def test_scale_istisnalari_gruptan_farkli():
    assert describe_feature("entropy")["scale"] == "nats"
    assert describe_feature("lemma_type_count")["scale"] == "count"
    assert describe_feature("h_point")["scale"] == "score"
    assert describe_feature("verb_dist_mean")["scale"] == "length"


def test_olcek_ilkesi_taniminda_0_1_olmayanlar_ratio_degil():
    """2026-09-18 kararları: bunların hepsi 1'i aşabiliyor → ``score``."""
    for k in ("thematic_concentration", "secondary_thematic_concentration", "heaps_beta"):
        assert describe_feature(k)["scale"] == "score", k


# ── FEATURE_PARAMS ────────────────────────────────────────────────────


def test_feature_params_alanlari_gercekten_var():
    """FEATURE_PARAMS'ta yazım hatası olmasın — FeatureParams'ta olmalı."""
    gecerli = {f.name for f in fields(FeatureParams)}
    for anahtar, alanlar in FEATURE_PARAMS.items():
        bilinmeyen = set(alanlar) - gecerli
        assert not bilinmeyen, f"{anahtar}: FeatureParams'ta yok: {bilinmeyen}"


def test_feature_params_anahtarlari_registryde_kayitli():
    bilinmeyen = set(FEATURE_PARAMS) - set(TUM_STATIK)
    assert not bilinmeyen, f"Registry'de olmayan anahtarlar: {bilinmeyen}"


# ── künye ─────────────────────────────────────────────────────────────


def test_citation_anahtarlari_registryde_kayitli():
    bilinmeyen = set(FEATURE_CITATIONS) - set(TUM_STATIK) - set(DYNAMIC_PREFIXES)
    assert not bilinmeyen, f"Registry'de olmayan anahtarlar: {bilinmeyen}"


def test_dogrulanmamis_sabit_kunyeye_yaziliyor():
    """K12 Kademe D — liste şu an boş, mekanizma yine de çalışmalı."""
    assert isinstance(UNVERIFIED_CONSTANTS, frozenset)
    for k in UNVERIFIED_CONSTANTS:
        assert describe_feature(k)["citation"].endswith(" [unverified constant]")


def test_inputs_kaydi_gercekten_okunan_alanlari_iceriyor():
    """🔴 Kaydın VAR olması yetmez, DOĞRU olması gerekir.

    ``frequency_structure`` (2026-08-25) ve eski ``syntactic`` grubu (2026-08-26) iki kez
    eksik kaydedildi; ikisi de "kaydı var mı" testinden geçiyordu.
    """
    bilinen = {
        "activity_ratio":          "pos_data",   # pos grubu (eski syntactic)
        "lexical_density":         "pos_data",
        "posdiv":              "pos_data",
        "noun_variation":          "pos_data",   # lexical grubu
        "lemma_type_count":             "lemma_tokens",
        "sent_count":              "surface_tokens",  # cümle tokenlardan bölünür
        "thematic_concentration":  "pos_data",   # frequency_structure grubu
    }
    for anahtar, beklenen in bilinen.items():
        assert beklenen in describe_feature(anahtar)["inputs"], (
            f"{anahtar} {beklenen} okuyor ama inputs kaydı söylemiyor"
        )


# ── kaynakça ──────────────────────────────────────────────────────────


def test_her_kunye_kaynakcada_karsiligi_olan_bir_esere_atif_yapiyor():
    """🔴 Uydurma kaynak adına karşı tek güvenlik ağı (2026-09-19, Efe).

    Künye dizeleri kısa işaretçidir (``"Lu (2012) Tablo 2"``); tam kayıt
    ``BIBLIOGRAPHY``de durur. Her künye **en az bir** kaynakça anahtarını
    birebir içermeli — içermiyorsa ya yazım hatası vardır ya da hiç
    doğrulanmamış bir kaynak uydurulmuştur.

    Bu testten önce böyle bir denetim yoktu: yanlış bir künye sessizce
    geçiyordu (kaynaklarda altı hata bulunmuştu).
    """
    eksik = {
        anahtar: kunye
        for anahtar, kunye in FEATURE_CITATIONS.items()
        if not any(eser in kunye for eser in BIBLIOGRAPHY)
    }
    assert not eksik, f"Kaynakçada karşılığı olmayan künyeler: {eksik}"


def _belgede_anilir(eser: str, metin: str) -> bool:
    """``Kalyoncu et al. (2026)`` as the docs write it: ``Kalyoncu vd. 2026``,
    ``Kalyoncu et al. 2026``, ``Kalyoncu & Memiş (2024)``."""
    m = re.fullmatch(r"(.+) \(([\d/]+)\)", eser)
    if m is None:
        return False
    yazar, yil = m.groups()
    kalip = (re.escape(yazar).replace(re.escape(" et al."), r" (?:et al\.|vd\.)")
             .replace(re.escape("&"), "(?:&|ve|and)"))
    return re.search(rf"{kalip},? \(?{re.escape(yil)}", metin) is not None


def test_kaynakcadaki_her_eser_en_az_bir_kunyede_kullaniliyor():
    """Ölü kayıt bırakma — kullanılmayan kaynakça girdisi eskir.

    Bir eser bir künyede ya da bir belge sayfasında anılır (2026-12-05, Efe): doğrulama
    karşılaştırmalarının kaynağı (Kalyoncu & Memiş 2024) künye değildir ama belgede anılır.
    Kaynakçanın kendisi (``features.md``) sayılmaz."""
    kok = Path(__file__).resolve().parents[1] / "docs"
    belgeler = "\n".join(p.read_text(encoding="utf-8") for p in sorted(kok.rglob("*.md"))
                         if p.name != "features.md")
    kullanilmayan = {
        eser for eser in BIBLIOGRAPHY
        if not any(eser in kunye for kunye in FEATURE_CITATIONS.values())
        and not _belgede_anilir(eser, belgeler)
    }
    assert not kullanilmayan, f"Hiçbir künyede ya da belgede geçmeyen eserler: {kullanilmayan}"


# Belgede yazar-yıl biçiminde anılan eser: "Lu (2012)", "Lu 2012", "Kincaid vd. (1975)",
# "Göksel & Kerslake'tendir (2005)", "(Čech, Garabík & Altmann 2015, s.218)".
# Soyadından önceki büyük harfli sözcük ayrı yakalanır: iki sözcüklü soyadı ("Bağcı Dağdeviren")
# kaynakçada varsa öyle okunur, yoksa sözcük atılır ("Örneğin Ateşman (1997)").
# İkinci sıradaki iki sözcüklü soyadı ("Keleş & Dinçtopal Deniz") burada adıyla yazılır.
_AD = r"(?:Dinçtopal Deniz|(?:de |van )?[A-ZÇĞİÖŞÜČ][\w\-]*)(?:['’]\w+)?"
_BAG = r"(?:,\s+|\s+&\s+|\s+ve\s+|\s+and\s+)"
_ANILAN_ESER = re.compile(
    r"(?<![\w.])(?:([A-ZÇĞİÖŞÜČ][\w\-]*) )?"
    rf"({_AD}(?:{_BAG}{_AD})*(?:\s+(?:et al\.|vd\.|ve ark\.))?),?\s+"
    r"\(?((?:1[89]|20)\d\d)\b")


def _bilinen_eserler() -> set[str]:
    """Kaynakçanın anahtarları; ``Herdan (1960/1964)`` iki yılla da."""
    bilinen = set(BIBLIOGRAPHY)
    for eser in BIBLIOGRAPHY:
        m = re.fullmatch(r"(.+) \(([\d/]+)\)", eser)
        if m:
            bilinen |= {f"{m.group(1)} ({yil})" for yil in m.group(2).split("/")}
    return bilinen


def _anilan_eserler(metin: str) -> set[str]:
    """Metinde anılan eserler, kaynakçanın anahtar biçiminde: ``Lu (2012)``.

    Kod (``` bloğu ve `satır içi`) taranmaz: ``Yıl 1953.`` bir örnek tümcedir.
    İyelik ve durum ekleri atılır (``Kalyoncu'nun`` → ``Kalyoncu``)."""
    metin = re.sub(r"```.*?```", " ", metin, flags=re.S)
    metin = re.sub(r"`[^`\n]*`", " ", metin)
    eserler = set()
    bilinen = _bilinen_eserler()
    for m in _ANILAN_ESER.finditer(metin):
        on, yazar, yil = m.groups()
        yazar = re.sub(r"['’]\w+", "", re.sub(r"\s+", " ", yazar))
        yazar = re.sub(r" (?:vd\.|ve ark\.)$", " et al.", yazar)
        yazar = re.sub(r" (?:ve|and) ", " & ", yazar)
        iki_sozcuk = f"{on} {yazar} ({yil})"
        eserler.add(iki_sozcuk if on and iki_sozcuk in bilinen else f"{yazar} ({yil})")
    return eserler


def test_belgede_anilan_her_eser_kaynakcada():
    """Belgede anılan eser kaynakçada olmalı (2026-12-08, Efe): üstteki testin tersi.

    ``Herdan (1960/1964)`` iki yılla da anılabilir. ``features.md`` kaynakçanın kendisi."""
    bilinen = _bilinen_eserler()
    kok = Path(__file__).resolve().parents[1]
    sayfalar = [p for p in sorted((kok / "docs").rglob("*.md")) if p.name != "features.md"]
    eksik = {f"{eser} — {p.relative_to(kok).as_posix()}"
             for p in sayfalar + [kok / "README.md"]
             for eser in _anilan_eserler(p.read_text(encoding="utf-8"))
             if eser not in bilinen}
    assert not eksik, f"Belgede anılan ama kaynakçada olmayan eserler: {sorted(eksik)}"


@pytest.mark.parametrize("metin, beklenen", [
    ("Lu (2012) der.", {"Lu (2012)"}),
    ("(Čech, Garabík & Altmann 2015, s.218)", {"Čech, Garabík & Altmann (2015)"}),
    ("Kincaid vd. (1975) ve Göksel &\n  Kerslake'tendir (2005)",
     {"Kincaid et al. (1975)", "Göksel & Kerslake (2005)"}),
    ("Kalyoncu'nun (2025) listesi", {"Kalyoncu (2025)"}),
    ("`Yıl 1953. Bunun` okunur", set()),
    # İki sözcüklü soyadı kaynakçada varsa bütün okunur; yoksa önceki sözcük atılır.
    ("Bağcı Dağdeviren (2024) Table 3.7", {"Bağcı Dağdeviren (2024)"}),
    ("Keleş ve Dinçtopal Deniz (2025, s.221)", {"Keleş & Dinçtopal Deniz (2025)"}),
    ("Örneğin Ateşman (1997) der.", {"Ateşman (1997)"}),
    ("Yalnız Dağdeviren (2024) yazılırsa", {"Dağdeviren (2024)"}),
])
def test_anilan_eser_bulucu(metin, beklenen):
    assert _anilan_eserler(metin) == beklenen


def test_describe_feature_tam_kaydi_dondurur():
    """``references`` künyedeki eserlerin tam bibliyografik kayıtları."""
    d = describe_feature("hdd")
    assert d["references"], "hdd'nin künyesi var, tam kaydı da olmalı"
    assert any("Behavior Research Methods" in r for r in d["references"])


def test_citation_yoksa_references_bos():
    d = describe_feature("lemma_type_count")
    assert d["citation"] is None
    assert d["references"] == ()


# ── definitions: formüldeki terimlerin tanımları ──────────────────────

from turkish_linguistic_features.features._registry_definition_texts import (  # noqa: E402
    DEFINITION_INFO,
    SOURCES,
)
from turkish_linguistic_features.features._registry_definitions import (  # noqa: E402
    LANGUAGE_NAMES,
    PER_LANGUAGE,
    TERM_VALUES,
    TERMS,
)

HER_ANAHTAR = TUM_STATIK + ["char_a_ratio", "ngram_ve_bir_count"]


def _kayitlar(d):
    """``definitions`` değerini düz ``(terim, kayıt)`` listesine açar (dile göre bölünmüş dahil)."""
    for terim, v in d.items():
        if "name" in v:
            yield terim, v
        else:
            yield from ((terim, k) for k in v.values())


def _adlar(anahtar, lang="tr"):
    return {t: v["name"] for t, v in describe_feature(anahtar, lang=lang)["definitions"].items()}


def test_definitions_kayit_biciminde_ve_kapali_kumeden():
    for k in HER_ANAHTAR:
        for terim, kayit in _kayitlar(describe_feature(k)["definitions"]):
            assert set(kayit) == {"name", "source", "description"}, (k, terim)
            assert kayit["name"] in TERM_VALUES[terim], (k, terim, kayit["name"])
            assert kayit["source"] in SOURCES, (k, terim)
            assert 0 < len(kayit["description"].split()) <= 25, (k, terim)


def test_definitions_her_ad_icin_aciklama_var_ve_tersi():
    beklenen = {(t, a) for t, adlar in TERM_VALUES.items() for a in adlar}
    assert beklenen == set(DEFINITION_INFO)


def test_definitions_tablolari_kapali_kumeden_ve_anahtarlar_gecerli():
    for terim, (grup_tablosu, ozellik_tablosu) in TERMS.items():
        gecerli = TERM_VALUES[terim] | {PER_LANGUAGE}
        for g, ad in grup_tablosu.items():
            assert g in GROUP_LABELS, (terim, g)
            assert ad in gecerli, (terim, g, ad)
        for k, ad in ozellik_tablosu.items():
            assert k in TUM_STATIK, (terim, k)
            assert ad is None or ad in gecerli, (terim, k, ad)


def test_definitions_ozel_kayit_grup_varsayilaniyla_ayni_degil():
    for terim, (grup_tablosu, ozellik_tablosu) in TERMS.items():
        for k, ad in ozellik_tablosu.items():
            assert ad != grup_tablosu.get(get_group(k)), f"{terim}/{k}: grup varsayılanıyla aynı"


def test_definitions_dile_gore_terim():
    tr = describe_feature("syllable_mean", lang="tr")["definitions"]["syllable"]
    en = describe_feature("syllable_mean", lang="en")["definitions"]["syllable"]
    assert tr["name"] == LANGUAGE_NAMES["syllable"]["tr"] == "vowel_count"
    assert en["name"] == LANGUAGE_NAMES["syllable"]["en"] == "textstat_cmudict"
    assert en["source"] == "textstat"
    ikisi = describe_feature("syllable_mean")["definitions"]["syllable"]
    assert set(ikisi) == {"tr", "en"} and ikisi["tr"] == tr and ikisi["en"] == en


def test_definitions_tek_dilli_ozellik_dili_kendisi_secer():
    """`atesman` yalnız Türkçe: `lang` verilmese de hece kaydı tek ve Türkçe."""
    assert describe_feature("atesman")["definitions"]["syllable"]["name"] == "vowel_count"
    assert describe_feature("flesch_reading_ease")["definitions"]["syllable"]["name"] == "textstat_cmudict"
    assert describe_feature("coleman_liau")["definitions"].get("syllable") is None


def test_definitions_gecersiz_dil():
    with pytest.raises(ValueError):
        describe_feature("syllable_mean", lang="de")


# Formül metni bu anahtar sözcüklerden birini içeriyorsa terim `definitions`'ta olmak zorunda.
# Tek yönlü: formülde adı geçmeyen ama tanımı gereken terim (ör. `ttr` formülü "V / N") bu testle
# yakalanmaz, yukarıdaki tablolarla elle kayıtlıdır.
_FORMUL_ANAHTARLARI = {
    "sentence": r"sentenc",
    "syllable": r"syllable",
    "polysyllable": r"polysyllables|3\+ syllable",
    "paragraph": r"paragraph",
    "mark": r"marks / |/ marks|mark types",   # "final mark" (question_sent_ratio) başka şey
    "long_word": r"long word",
    "letter": r"letter",
    "character": r"characters|strokes|len\(",
}


@pytest.mark.parametrize("anahtar", HER_ANAHTAR)
def test_definitions_formulde_gecen_terim_kayitli(anahtar):
    d = describe_feature(anahtar)
    for terim, kalip in _FORMUL_ANAHTARLARI.items():
        if re.search(kalip, d["formula"]):
            assert terim in d["definitions"], f"{anahtar}: formül '{terim}' diyor, definitions'ta yok"


@pytest.mark.parametrize("anahtar, beklenen", [
    ("sent_len_mean", {"sentence": "default", "word": "space_unit"}),
    ("arc_len_mean", {"sentence": "spacy_parser", "word": "pos_token", "dependency": "spacy_head"}),
    ("long_word_ratio", {"word": "space_unit", "letter": "unicode_letter",
                         "long_word": "min_letters"}),
    ("sents_per_para_mean", {"sentence": "default", "paragraph": "blank_line"}),
    ("cetinkaya_uzun", {"sentence": "cetinkaya", "word": "space_unit_with_symbols",
                        "syllable": "vowel_count"}),
    ("ari", {"sentence": "default", "word": "space_unit_with_symbols",
             "character": "non_space_character"}),
    ("lix", {"sentence": "default", "word": "space_unit", "letter": "unicode_letter",
             "long_word": "7_plus_letters"}),
    ("ttr", {"word": "space_unit", "type": "lowercase_surface"}),
    # Tek kelime tanımı ve Türkçe Akana lemması (2026-10-07, Efe); `type` dile göre.
    ("lemma_type_count", {"word": "space_unit", "type": "akana_lemma"}),
    ("pos_noun_ratio", {"word": "space_unit", "pos_tag": "spacy_upos"}),
    ("case_acc_ratio", {"word": "space_unit", "morph_feature": "spacy_morph"}),
    ("akana_case_acc_ratio", {"word": "akana_analysed_word", "akana_tag": "akana_tag"}),
    ("wordfreq_mean", {"word": "space_unit", "type": "akana_lemma",
                       "lexical_word": "noun_propn_verb_adj_adv", "pos_tag": "spacy_upos",
                       "zipf_score": "wordfreq_zipf"}),
    ("vowel_ratio", {"letter": "shared_letter"}),
    ("char_a_ratio", {"letter": "shared_letter"}),
    ("question_sent_ratio", {"sentence": "default"}),
])
def test_definitions_ornekler(anahtar, beklenen):
    assert _adlar(anahtar) == beklenen


def test_lemma_turu_dile_gore():
    """Türkçe lemma Akana'dan, İngilizce spaCy'den (2026-10-07, Efe)."""
    assert _adlar("lemma_type_count", lang="en")["type"] == "spacy_lemma"
    assert _adlar("ttr", lang="en")["type"] == "lowercase_surface"


def test_definitions_hece_dile_gore_adlandirilir():
    assert _adlar("atesman", lang="tr")["syllable"] == "vowel_count"
    assert _adlar("flesch_reading_ease", lang="en")["syllable"] == "textstat_cmudict"


def test_cumle_kullanan_ozellikler_kayitli():
    """`sentence` grubunun 7'si, `question_sent_ratio`, `posdiv` ve cümle hecesi 'default'."""
    default = {k for k in TUM_STATIK
               if _adlar(k).get("sentence") == "default"}
    assert set(STATIC_GROUP_KEYS["sentence"]) <= default
    assert {"question_sent_ratio", "posdiv", "sent_syllable_mean"} <= default
