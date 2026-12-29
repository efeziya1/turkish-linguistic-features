"""Biçimbilim: spaCy'nin UD etiketlerinden ve Akana çözümlemelerinden.

İki grup, iki kaynak (K11) — biri öbürünü tamamlamaz:

- ``morphological`` (19, T15, spaCy): ``spacy_morph_ratios`` (18) ·
  ``surface_per_lemma`` (1)
- ``morphological_akana`` (28, T16, yalnız Türkçe): ``akana_morfoloji``;
  kararlar aşağıda, "T16" bölümünde.

T15 kararları (2026-09-17, Efe):

- Payda, o kategorinin etiketini taşıyan tokenlerdir (``Case=Acc`` / ``Case``
  taşıyan). Listede anahtarı olmayan değerler (``Case=Ins``) paydaya girer.
- İstisna ``voice_pass_ratio``: UD'de etken fiile çoğunlukla ``Voice`` yazılmaz;
  payda VERB etiketli tokenlerdir (AUX sayılmaz).
- Kategoriden hiç etiket yoksa (fiil yoksa) oranlar NaN (K4).
- ``Person[psor]`` gibi iyelik özellikleri ayrı özelliktir, sayılmaz.
"""

from __future__ import annotations

import math
import random
from collections import Counter

from ..alphabet import _kucuk_harf
from ..params import DEFAULT_PARAMS, FeatureParams
from ..units.stems import TURLER
from ..vocab import ASPECT_TAGS, NON_WORD_POS
from .lexical import _hizala

# (UD özelliği, anahtar öneki, [(UD değeri, anahtar soneki)])
_KATEGORILER: tuple[tuple[str, str, tuple[tuple[str, str], ...]], ...] = (
    ("Tense", "tense", (("Past", "past"), ("Pres", "pres"), ("Fut", "fut"))),
    ("Aspect", "aspect", tuple((d, d.lower()) for d in ASPECT_TAGS)),
    ("Case", "case", (("Nom", "nom"), ("Acc", "acc"), ("Dat", "dat"),
                      ("Loc", "loc"), ("Abl", "abl"), ("Gen", "gen"))),
    ("Person", "person", (("1", "1"), ("2", "2"), ("3", "3"))),
    ("Number", "number", (("Sing", "sing"), ("Plur", "plur"))),
)


def _parse_morph(morph_str: str) -> dict[str, str]:
    """'Case=Acc|Number=Sing' → {'Case': 'Acc', 'Number': 'Sing'}; bozuk parça atlanır."""
    if not morph_str:
        return {}
    return dict(parca.split("=", 1) for parca in morph_str.split("|") if "=" in parca)


def _oran(pay: int, payda: int) -> float:
    return round(pay / payda, 5) if payda else math.nan


def spacy_morph_ratios(morph_tags: list[tuple[str, str]],
                       pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """18 UD morfoloji oranı: zaman, görünüş, durum, kişi, sayı, çatı.

    ``morph_tags`` ve ``pos_data`` aynı tokenleri taşır; uzunluklar tutmuyorsa
    ``ValueError``. Örnek: ``case_acc_ratio`` = ``Case=Acc`` token / ``Case``
    taşıyan token. ``voice_pass_ratio`` = ``Voice=Pass`` taşıyan VERB / VERB.
    """
    if len(morph_tags) != len(pos_data):
        raise ValueError(
            f"morph_tags ({len(morph_tags)}) is not aligned with pos_data "
            f"({len(pos_data)}) — preprocessing error"
        )
    ozellikler = [_parse_morph(m) for _, m in morph_tags]
    sonuc: dict[str, float] = {}
    for ozellik, onek, degerler in _KATEGORILER:
        tasiyan = [o[ozellik] for o in ozellikler if ozellik in o]
        for deger, sonek in degerler:
            sonuc[f"{onek}_{sonek}_ratio"] = _oran(tasiyan.count(deger), len(tasiyan))
    fiiller = [o for o, (_, p) in zip(ozellikler, pos_data, strict=False) if p == "VERB"]
    edilgen = sum(1 for o in fiiller if o.get("Voice") == "Pass")
    sonuc["voice_pass_ratio"] = _oran(edilgen, len(fiiller))
    return sonuc


def surface_per_lemma(surface_tokens: list[str], pos_data: list[tuple[str, str]],
                      lemma_tokens: list[str], lang: str = "tr") -> dict[str, float]:
    """Kök başına düşen farklı yüzey biçimi sayısı.

    Türkçede yüksektir (gel → geldim, geliyor, gelmiş = 3): eklemeli yapının
    doğrudan ölçüsü. Hesap: farklı (kök, biçim) çifti / farklı kök; tekrar eden
    biçim bir kez sayılır. Biçim ve kök küçük harfe indirilir (``Kitabı`` =
    ``kitabı``). Kelime dışı tokenler (``NON_WORD_POS``) atılır; ``lemma_tokens``
    kalan tokenlerle hizalı olmalı, değilse ``ValueError``. Kelime yoksa NaN.
    """
    if len(surface_tokens) != len(pos_data):
        raise ValueError(
            f"surface_tokens ({len(surface_tokens)}) is not aligned with pos_data "
            f"({len(pos_data)}) — preprocessing error"
        )
    _hizala(lemma_tokens, pos_data)
    kelimeler = [s for s, (_, p) in zip(surface_tokens, pos_data, strict=False) if p not in NON_WORD_POS]
    ciftler = {(_kucuk_harf(lem, lang), _kucuk_harf(s, lang))
               for lem, s in zip(lemma_tokens, kelimeler, strict=False)}
    kokler = {lem for lem, _ in ciftler}
    return {"surface_per_lemma": _oran(len(ciftler), len(kokler))}


# ── T16: Akana ───────────────────────────────────────────────────────
#
# Girdi ``morpheme_lists``: token başına ``(etiket, yüzey, türetimsel_mi)``
# listesi; ilk öge kök. Akana türetmeden sonraki türü ayrı öge olarak yazar
# (``yaz|ıl:Pass→Verb`` → ``("Pass", "ıl", True), ("Verb", "", False)``);
# yazıda görünmeyen ekler boş yüzeyle gelir (``A3sg``); çözümsüz kelime
# ``[("Unk", kelime, False)]``.
#
# Kararlar (2026-09-17, Efe):
# - Kelime: noktalama/sembol (``pos_data``) ve ``Unk`` hiçbir paydaya girmez.
# - Fiil: Akana'nın genel (son) türü ``Verb``. ``yazılan`` (→Adj) fiil
#   değil; ``evdeydi`` (Noun→Zero→Verb) fiil. Fiil oranlarının paydası budur.
# - Ek sayan ölçüler (derinlik, karakter, zincir, yapım, çeşitlilik) yalnız
#   yazıda görünen ekleri sayar; tür etiketleri ek değildir. Etiket oranları
#   görünmeyen etiketi de okur (``gelmem``: görünmeyen ``Aor``).
# - Yapım eki: Akana'nın türetimsellik işareti (çatı ve ``-ebil`` dahil).
# - Birleşik zamanda son zaman eki sayılır (``gidiyordum`` → geçmiş). Geniş zaman ve şimdiki
#   zaman oranları da bu kuralla sayılır; toplamları ``akana_tense_present_ratio`` (2026-12-09,
#   Efe; 0.5.0'da yeniden bakılacak).
# - ``-eme`` (``Unable``) hem olumsuzluk hem yeterlilik.
# - Çoğul: ``A3pl`` isim parçasına bağlıysa (``öğrencilerdi``), fiil
#   parçasına bağlıysa kişi eki (``geldiler``).

Morpheme = tuple[str, str, bool]

_AKANA_TURLER = TURLER
_KELIME_DISI_KOK = frozenset({"Unk"})
_ZAMANLAR: dict[str, str] = {
    "Past": "akana_tense_past_def_ratio", "Narr": "akana_tense_past_nar_ratio",
    "Fut": "akana_tense_future_ratio", "Prog1": "akana_tense_present_ratio",
    "Prog2": "akana_tense_present_ratio", "Aor": "akana_tense_present_ratio",
}
_ZAMAN_ANAHTARLARI = ("akana_tense_past_def_ratio", "akana_tense_past_nar_ratio",
                      "akana_tense_present_ratio", "akana_tense_future_ratio")
# Şimdiki zamanın iki parçası (2026-12-09, Efe): geniş zaman ve -yor / -makta.
_SIMDIKI_ALT: dict[str, str] = {"Aor": "akana_tense_aorist_ratio",
                                "Prog1": "akana_tense_prog_ratio", "Prog2": "akana_tense_prog_ratio"}
_IYELIK = frozenset({"P1sg", "P2sg", "P3sg", "P1pl", "P2pl", "P3pl"})
_DURUMLAR = (("Acc", "akana_case_acc_ratio"), ("Dat", "akana_case_dat_ratio"),
             ("Loc", "akana_case_loc_ratio"), ("Abl", "akana_case_abl_ratio"),
             ("Gen", "akana_case_gen_ratio"), ("Ins", "akana_case_ins_ratio"))


def _kelime_morfemleri(morpheme_lists: list[list[Morpheme]],
                       pos_data: list[tuple[str, str]]) -> list[list[Morpheme]]:
    """Kelime olan ve çözümlenebilen tokenlerin morfemleri; hizasızlıkta ``ValueError``."""
    if len(morpheme_lists) != len(pos_data):
        raise ValueError(
            f"morpheme_lists ({len(morpheme_lists)}) is not aligned with pos_data "
            f"({len(pos_data)}) — preprocessing error"
        )
    return [m for m, (_, p) in zip(morpheme_lists, pos_data, strict=False)
            if m and p not in NON_WORD_POS and m[0][0] not in _KELIME_DISI_KOK]


def _ekler(m: list[Morpheme]) -> list[Morpheme]:
    """Kök ve tür etiketleri dışındaki ögeler (görünmeyenler dahil)."""
    return [e for e in m[1:] if e[0] not in _AKANA_TURLER]


def _gorunen_ekler(m: list[Morpheme]) -> list[Morpheme]:
    return [e for e in _ekler(m) if e[1]]


def _etiketler(m: list[Morpheme]) -> set[str]:
    return {e[0] for e in _ekler(m)}


def _genel_tur(m: list[Morpheme]) -> str:
    """Akana'nın genel sözcük türü: listedeki son tür etiketi."""
    return next((e[0] for e in reversed(m) if e[0] in _AKANA_TURLER), m[0][0])


def _fiiller(kelimeler: list[list[Morpheme]]) -> list[list[Morpheme]]:
    return [m for m in kelimeler if _genel_tur(m) == "Verb"]


def _fiil_orani(fiiller: list[list[Morpheme]], etiketler: set[str]) -> float:
    """Etiketlerden birini taşıyan fiil / fiil; fiil yoksa NaN."""
    return _oran(sum(1 for m in fiiller if _etiketler(m) & etiketler), len(fiiller))


def akana_agglutination_depth(morpheme_lists: list[list[Morpheme]],
                        pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Kelime başına ortalama görünen ek sayısı."""
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    if not kelimeler:
        return {"akana_agglutination_depth": math.nan}
    ortalama = sum(len(_gorunen_ekler(m)) for m in kelimeler) / len(kelimeler)
    return {"akana_agglutination_depth": round(ortalama, 5)}


def akana_suffix_char_length_ratio(morpheme_lists: list[list[Morpheme]],
                             pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Ek harfleri / kelime harfleri (kök + ekler, Akana yüzeyleriyle)."""
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    ek = sum(len(e[1]) for m in kelimeler for e in _ekler(m))
    toplam = sum(len(e[1]) for m in kelimeler for e in m)
    return {"akana_suffix_char_length_ratio": _oran(ek, toplam)}


def suffix_ngrams(morpheme_lists: list[list[Morpheme]],
                  pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Ek zinciri: kelime içi ardışık ek çiftlerinin entropisi (nat).

    Çift yoksa NaN. ``suffix_chain_cv`` 2026-10-08'de kaldırıldı (Efe).
    """
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    zincirler = [[e[0] for e in _gorunen_ekler(m)] for m in kelimeler]
    ciftler = Counter(c for z in zincirler for c in zip(z, z[1:], strict=False))
    entropi = math.nan
    if ciftler:
        n = sum(ciftler.values())
        entropi = round(-sum(k / n * math.log(k / n) for k in ciftler.values()), 5) + 0.0
    return {"akana_suffix_bigram_entropy": entropi}


def akana_derivational_suffix_ratio(morpheme_lists: list[list[Morpheme]],
                              pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Yapım eki / görünen ek (Akana'nın türetimsellik işareti)."""
    ekler = [e for m in _kelime_morfemleri(morpheme_lists, pos_data) for e in _gorunen_ekler(m)]
    return {"akana_derivational_suffix_ratio": _oran(sum(1 for e in ekler if e[2]), len(ekler))}


def suffix_load_ratios(morpheme_lists: list[list[Morpheme]],
                       pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Yapım eki almamış, çekim eki almamış ve 0, 1, 2, 3+ görünen ekli sözcük / sözcük.

    Ek yalnız yazıda görünen ektir, yapım eki Akana'nın türetimsellik işaretidir
    (``akana_derivational_suffix_ratio`` ile aynı; 2026-12-29, Efe). Ek sayısının dört oranı
    1'e toplanır; ağırlıklı ortalaması ``akana_agglutination_depth``'in dağılımıdır.
    """
    ekler = [_gorunen_ekler(m) for m in _kelime_morfemleri(morpheme_lists, pos_data)]
    n = len(ekler)
    sayilar = Counter(min(len(e), 3) for e in ekler)
    return {
        "akana_no_derivation_ratio": _oran(sum(1 for e in ekler if not any(x[2] for x in e)), n),
        "akana_no_inflection_ratio": _oran(sum(1 for e in ekler if all(x[2] for x in e)), n),
        "akana_suffix_0_ratio": _oran(sayilar[0], n),
        "akana_suffix_1_ratio": _oran(sayilar[1], n),
        "akana_suffix_2_ratio": _oran(sayilar[2], n),
        "akana_suffix_3plus_ratio": _oran(sayilar[3], n),
    }


def akana_verb_suffix_diversity(morpheme_lists: list[list[Morpheme]], pos_data: list[tuple[str, str]],
                          params: FeatureParams = DEFAULT_PARAMS) -> dict[str, float]:
    """Rastgele fiil örneklemlerinde farklı görünen ek türü sayısının ortalaması.

    Brezina ve Pallotti (2019) s.107-108 (2026-10-26, Efe): metnin fiillerinden
    ``params.verb_suffix_num_samples`` (100) örneklem çekilir, her biri
    ``params.verb_suffix_window`` (10) fiil, örneklem içinde tekrar yok; her örneklemde
    görünen farklı ek türleri sayılır, sonuç örneklemlerin ortalamasıdır. Yalnız örneklem
    içi çeşitlilik ölçülür (MC10a'ya yakın; MC10'un örneklemler arası bileşeni yok).
    Tohum ``params.verb_suffix_random_seed``; aynı metin hep aynı sonucu verir. Fiil
    sayısı örneklem boyundan azsa NaN. Örneklem boyu ya da sayısı pozitif değilse ``ValueError``
    (2026-11-29, Efe).
    """
    boy, n = params.verb_suffix_window, params.verb_suffix_num_samples
    if boy <= 0 or n <= 0:
        raise ValueError(f"verb_suffix_window and verb_suffix_num_samples must be positive: "
                         f"{boy}, {n}")
    fiiller = _fiiller(_kelime_morfemleri(morpheme_lists, pos_data))
    if len(fiiller) < boy:
        return {"akana_verb_suffix_diversity": math.nan}
    rng = random.Random(params.verb_suffix_random_seed)
    turler = [len({e[0] for m in rng.sample(fiiller, boy) for e in _gorunen_ekler(m)})
              for _ in range(n)]
    return {"akana_verb_suffix_diversity": round(sum(turler) / len(turler), 5)}


def tense_ratios(morpheme_lists: list[list[Morpheme]],
                 pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Zaman eki taşıyan fiil / fiil; fiilin son zaman eki sayılır.

    Şimdiki/geniş = ``Prog1`` (-yor), ``Prog2`` (-makta), ``Aor`` (-r). Bunun iki parçası
    ayrıca verilir: ``akana_tense_aorist_ratio`` (``Aor``) ve ``akana_tense_prog_ratio``
    (``Prog1``, ``Prog2``).
    """
    fiiller = _fiiller(_kelime_morfemleri(morpheme_lists, pos_data))
    sayac: Counter[str] = Counter()
    for m in fiiller:
        zamanlar = [e[0] for e in _ekler(m) if e[0] in _ZAMANLAR]
        if zamanlar:
            sayac[_ZAMANLAR[zamanlar[-1]]] += 1
            if zamanlar[-1] in _SIMDIKI_ALT:
                sayac[_SIMDIKI_ALT[zamanlar[-1]]] += 1
    return {k: _oran(sayac[k], len(fiiller))
            for k in _ZAMAN_ANAHTARLARI + ("akana_tense_aorist_ratio", "akana_tense_prog_ratio")}


def modal_suffix_ratios(morpheme_lists: list[list[Morpheme]],
                        pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Kip eki oranları — payda fiil, ``tense_ratios`` ile aynı.

    Öngörü kipi için ayrı anahtar yok — ``akana_tense_future_ratio`` onu ölçüyor.
    """
    fiiller = _fiiller(_kelime_morfemleri(morpheme_lists, pos_data))
    return {"akana_modal_possibility_ratio": _fiil_orani(fiiller, {"Able", "Unable"}),
            "akana_modal_necessity_ratio": _fiil_orani(fiiller, {"Neces"})}


def akana_negation_ratio(morpheme_lists: list[list[Morpheme]],
                   pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Olumsuz fiil (``-me``, ``-eme``) / fiil."""
    fiiller = _fiiller(_kelime_morfemleri(morpheme_lists, pos_data))
    return {"akana_negation_ratio": _fiil_orani(fiiller, {"Neg", "Unable"})}


def akana_passive_ratio(morpheme_lists: list[list[Morpheme]],
                  pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Edilgen fiil / fiil."""
    fiiller = _fiiller(_kelime_morfemleri(morpheme_lists, pos_data))
    return {"akana_passive_ratio": _fiil_orani(fiiller, {"Pass"})}


def mood_suffix_ratios(morpheme_lists: list[list[Morpheme]],
                       pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Şart (``-se``), ettirgen (``-dır``, ``-t``), emir (``gel``) ve istek (``-e``) fiil / fiil."""
    fiiller = _fiiller(_kelime_morfemleri(morpheme_lists, pos_data))
    return {"akana_conditional_suffix_ratio": _fiil_orani(fiiller, {"Cond"}),
            "akana_causative_suffix_ratio": _fiil_orani(fiiller, {"Caus"}),
            "akana_mood_imp_ratio": _fiil_orani(fiiller, {"Imp"}),
            "akana_mood_opt_ratio": _fiil_orani(fiiller, {"Opt"})}


def _isim_cogulu(m: list[Morpheme]) -> bool:
    """Fiil olmayan bir parçaya bağlı ``A3pl`` var mı?"""
    tur = m[0][0]
    for e in m[1:]:
        if e[0] in _AKANA_TURLER:
            tur = e[0]
        elif e[0] == "A3pl" and tur != "Verb":
            return True
    return False


def akana_plural_ratio(morpheme_lists: list[list[Morpheme]],
                 pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Çoğul (``-ler`` isim parçasında) kelime / kelime."""
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    return {"akana_plural_ratio": _oran(sum(1 for m in kelimeler if _isim_cogulu(m)), len(kelimeler))}


def akana_possessive_ratio(morpheme_lists: list[list[Morpheme]],
                           pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """İyelik eki (``P1sg``–``P3pl``) taşıyan kelime / kelime; ``Pnon`` sayılmaz."""
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    return {"akana_possessive_ratio": _oran(sum(1 for m in kelimeler if _etiketler(m) & _IYELIK),
                                            len(kelimeler))}


def case_suffix_ratios(morpheme_lists: list[list[Morpheme]],
                       pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Hâl eki taşıyan kelime / kelime (altı hâl)."""
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    etiketler = [_etiketler(m) for m in kelimeler]
    return {anahtar: _oran(sum(1 for e in etiketler if hal in e), len(kelimeler))
            for hal, anahtar in _DURUMLAR}


def akana_question_particle_ratio(morpheme_lists: list[list[Morpheme]],
                            pos_data: list[tuple[str, str]]) -> dict[str, float]:
    """Soru eki (Akana türü ``Ques``, çekimliler dahil) / kelime."""
    kelimeler = _kelime_morfemleri(morpheme_lists, pos_data)
    return {"akana_question_particle_ratio": _oran(sum(1 for m in kelimeler if m[0][0] == "Ques"),
                                             len(kelimeler))}


def akana_morfoloji(morpheme_lists: list[list[Morpheme]], pos_data: list[tuple[str, str]],
                     params: FeatureParams = DEFAULT_PARAMS) -> dict[str, float]:
    """``morphological_akana`` grubunun 34 anahtarı."""
    sonuc: dict[str, float] = {}
    for fonksiyon in (akana_agglutination_depth, akana_suffix_char_length_ratio, suffix_ngrams,
                      akana_derivational_suffix_ratio, suffix_load_ratios, tense_ratios, modal_suffix_ratios,
                      akana_negation_ratio, akana_passive_ratio, akana_plural_ratio, akana_possessive_ratio,
                      case_suffix_ratios,
                      mood_suffix_ratios, akana_question_particle_ratio):
        sonuc.update(fonksiyon(morpheme_lists, pos_data))
    sonuc.update(akana_verb_suffix_diversity(morpheme_lists, pos_data, params))
    return sonuc
