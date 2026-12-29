"""``analyze()`` — ham metinden öznitelik sözlüğüne, tek çağrıda (T24).

Ön işleme (``Preprocessor``, T21) ile öznitelik çıkarımını
(``_extract_features``, T18) birleştirir. Kütüphanenin ana giriş noktası;
kullanıcıların çoğu yalnız bunu çağırır.
"""

from __future__ import annotations

import warnings
from numbers import Integral
from typing import TYPE_CHECKING

from ._checks import (
    _as_phrase,
    _as_phrases,
    _check_groups,
    _check_params,
    _check_positive_int,
    _check_text,
    _is_list_like,
)
from ._warnings import MissingDependencyWarning, ParagraphStructureWarning
from .alphabet import _dil_denetle
from .features.extractor import (
    TextUnits,
    _extract_features,
    _gruplari_denetle,
    _metin_birimleri,
    _ngram_cumleleri,
)
from .features.phonetic import _cmudict_denetle
from .features.predictability import modelleri_denetle
from .features.syntactic import _obekleri_denetle
from .params import DEFAULT_PARAMS
from .units.sentences import SENTENCE_RULES

if TYPE_CHECKING:
    from .params import FeatureParams
    from .pipeline.spacy_pipeline import Preprocessor

__all__ = ["analyze", "ngram_matches", "text_units"]

# 🔴 Model önbelleği. spaCy modelini yüklemek 2–5 saniye sürüyor; önbelleksiz
# 1000 metinlik bir korpus yalnız yükleme yaparak saatler harcardı.
#
# Anahtar ``(lang, model)``. ``chunk_chars`` 2026-08-25'te iç sabite
# dönüştüğü için anahtarın parçası değil — anahtar uzayı pratikte 1–2 girdi.
#
# ``clear_cache()`` YAZILMIYOR: iki önbellek de sınırlı. Bu sözlük 1–2 girdi,
# Çözümleyicinin kelime memo'su ``lru_cache(50_000)`` ile sınırlı (Akana'da 39,3 MB ölçüldü). Soğuk
# başlangıç isteyen test bu sözlüğü doğrudan ``clear()`` eder; public bir
# fonksiyon gerekmiyor.
_preprocessor_cache: dict[tuple[str, str | None], Preprocessor] = {}


def _kume(params: FeatureParams | None) -> str:
    """The sentence rule's key in ``units.sentences`` for ``params.sentence_rule``."""
    return SENTENCE_RULES[(params or DEFAULT_PARAMS).sentence_rule]


def _get_preprocessor(lang: str, model: str | None) -> Preprocessor:
    """Önbellekten preprocessor getirir, yoksa oluşturur.

    ``Preprocessor.__init__`` tembeldir — modeli ilk ``process()`` çağrısında
    yükler. Bu yüzden bu fonksiyon model kurulu olmadan da çalışır ve önbellek
    testleri modele bağlı değildir.
    """
    anahtar = (lang, model)
    if anahtar not in _preprocessor_cache:
        from .pipeline.spacy_pipeline import Preprocessor
        _preprocessor_cache[anahtar] = Preprocessor(lang=lang, model=model)
    return _preprocessor_cache[anahtar]


# İngilizce hece sayan gruplar; yalnız bunlar istenince cmudict gerekir.
_HECE_GRUPLARI = frozenset({"phonological", "readability"})


def _girdileri_denetle(lang: str, groups: list[str] | None) -> list[str] | None:
    """Dil, grup adları ve İngilizce hece verisi; model yüklenmeden, metin ya da korpus
    okunmadan denetlenir (2026-11-29, Efe).

    Desteklenmeyen dil ya da bilinmeyen grup ``ValueError``; İngilizce hece verisi eksikse
    ``ModelNotFoundError``. Türkçe hece sayımı dış veri kullanmaz.
    """
    _dil_denetle(lang)
    groups = _check_groups(groups)
    _gruplari_denetle(groups)
    if lang == "en" and (groups is None or _HECE_GRUPLARI & set(groups)):
        _cmudict_denetle()
    return groups


def analyze(text: str, lang: str = "tr", model: str | None = None,
            groups: list[str] | None = None,
            params: FeatureParams | None = None,
            custom_ngrams: list[list[str]] | None = None,
            show_progress: bool = False,
            warn: bool = False) -> dict[str, float]:
    """Bir metinden nicel dilsel öznitelikleri çıkarır.

    Model ilk çağrıda yüklenip önbelleğe alınır; aynı ayarlarla sonraki
    çağrılar onu yeniden kullanır.

    Parameters
    ----------
    text
        Analiz edilecek ham metin. Boş metin çökmez; ölçülemeyen öznitelikler
        ``NaN`` döner.
    lang
        ``"tr"`` ya da ``"en"``. Dil şemayı belirler.
    model
        Belirli bir spaCy modeli. ``None`` ise dilin varsayılanı.
    groups
        Yalnız bu öznitelik grupları üretilir. Grup seçmek yalnız çıkarım adımını
        kısaltır; ön işleme her durumda bir kez yapılır.
    params
        Metrik sabitleri. ``None`` ise ``DEFAULT_PARAMS``.
    custom_ngrams
        Kendi sözcük, lemma (``EV``) ya da etiket öbekleriniz → ``ngram_{...}_count``
        sütunları. Taban şemayı **genişletir**; taban bir tavan değildir. ``groups``
        verilmiş ve ``custom_ngrams`` içinde yazılmamış olsa da sayılır.
    show_progress
        Uzun metin parçalanırken ve dil modelleri çalışırken ilerleme yazdırılsın mı. Varsayılan
        ``False`` — kütüphane kendiliğinden ekrana yazmaz.
    warn
        ``True`` ise bu kütüphanenin kendi uyarıları gösterilir: eksik
        opsiyonel paket (``wordfreq``) ve paragraf sınırı bulunamadı. Varsayılan
        ``False``. Üçüncü taraf uyarıları bu ayardan etkilenmez.

    Returns
    -------
    dict[str, float]
        Öznitelik anahtarı → değer. Taban şema Türkçede 265, İngilizcede 210
        anahtar; ``custom_ngrams`` verilirse üstüne sütun eklenir.

    Raises
    ------
    ValueError
        Desteklenmeyen dil, bilinmeyen öznitelik grubu ya da boş öbek.
    TypeError
        ``custom_ngrams`` sözcük listelerinin listesi değilse (``["diye"]`` değil ``[["diye"]]``).
    ModelNotFoundError
        spaCy modeli kurulu değilse ya da ``params`` ile açılan bir özniteliğin paketi ya da
        modeli eksikse; mesaj kurulum komutunu içerir.
    LinguisticFeaturesError
        ``FeatureParams(gpu=True)`` verildi ama ekran kartı kullanılamıyorsa.

    Examples
    --------
    >>> feats = analyze("Bu bir deneme metnidir. İkinci tümce.", lang="tr")
    >>> feats["sent_len_mean"]
    3.0
    """
    _check_text(text)
    groups = _girdileri_denetle(lang, groups)
    _check_params(params)
    if custom_ngrams is not None:
        custom_ngrams = _as_phrases(custom_ngrams)
        _obekleri_denetle(custom_ngrams, lang)
    if lang == "tr":
        modelleri_denetle(groups, params or DEFAULT_PARAMS)

    # İngilizce ad tanıyıcı yalnız ad öznitelikleri istenince çalışır (2026-12-23, Efe).
    ner = groups is None or "entities" in groups
    islenmis = _get_preprocessor(lang, model).process(text, show_progress=show_progress,
                                                      kume=_kume(params), ner=ner)
    with warnings.catch_warnings():
        if not warn:
            warnings.simplefilter("ignore", MissingDependencyWarning)
            warnings.simplefilter("ignore", ParagraphStructureWarning)
        sonuc = _extract_features(**islenmis.to_dict(), entities=islenmis.entities,
                                  analysis_stems=islenmis.analysis_stems,
                                  reduplication_bases=islenmis.reduplication_bases,
                                  analysis_lemmas=islenmis.analysis_lemmas,
                                  partial_reduplications=islenmis.partial_reduplications,
                                  groups=groups, params=params,
                                  custom_ngrams=custom_ngrams, show_progress=show_progress)
    # NumPy numbers in FeatureParams made some values np.float64 (2026-12-03, Efe).
    return {k: float(v) for k, v in sonuc.items()}


def ngram_matches(text: str, phrase: list[str] | int, lang: str = "tr",
                  model: str | None = None, top: int | None = None,
                  params: FeatureParams | None = None) -> dict[str, int]:
    """Bir ``custom_ngrams`` öbeğinin metinde neyle eşleştiği, sıklıklarıyla.

    When ``phrase`` is a whole number ``n`` instead of a list, every run of ``n`` words in
    the text is listed with its frequency (``2``: all two-word sequences), counted the same
    way. ``top`` keeps only the ``top`` most frequent entries; ties at the cut-off keep the
    order of first occurrence.

    Eşleştirme ``analyze(..., custom_ngrams=[phrase])`` ile aynıdır: sözcükler küçük harfe
    indirilir, BÜYÜK harfle yazılmış bir UD etiketi (``NOUN``, ``VERB`` …) o etiketi taşıyan
    herhangi bir sözcükle, tamamı BÜYÜK harfle yazılmış öteki bir öge (``EV``) lemması ``ev``
    olan herhangi bir sözcükle (``eve``, ``evdeki``) eşleşir; sonuna ``+`` konursa (``EV+``)
    ``ev``'den türemiş sözcüklerle de (``evli``). Eşleşme tümce sınırını aşmaz.
    Değerlerin toplamı o öbeğin ``ngram_{...}_count`` değeridir. ``params``: yalnız
    ``sentence_rule`` okunur; eşleşmeler ``analyze``'ınkiyle aynı tümcelerde aranır.

    Returns
    -------
    dict[str, int]
        Eşleşen sözcükler (küçük harfle, boşlukla birleştirilmiş) → sayı, en sık olan önce;
        eşit sayıda ilk geçiş sırası korunur. Hiç eşleşme yoksa boş.

    Raises
    ------
    ValueError
        Desteklenmeyen dil ya da boş öbek; ``n`` or ``top`` below 1.
    TypeError
        ``phrase`` sözcük listesi değilse (``"diye"`` değil ``["diye"]``); ``top`` not a
        whole number.

    Examples
    --------
    >>> ngram_matches("Eski ev yıkıldı. Büyük bahçe kaldı.", ["ADJ", "NOUN"])  # doctest: +SKIP
    {'eski ev': 1, 'büyük bahçe': 1}
    >>> ngram_matches("Eve gittim. Evden çıktık.", ["EV", "VERB"])  # doctest: +SKIP
    {'eve gittim': 1, 'evden çıktık': 1}
    >>> ngram_matches("Bir gün geldi. Bir gün gitti.", 2, top=1)  # doctest: +SKIP
    {'bir gün': 2}
    """
    from .features.syntactic import _obek_denetle, word_ngram_frequencies, word_ngram_matches

    _check_text(text)
    _dil_denetle(lang)
    # A NumPy whole number counts as n too (np.arange, a pandas column; 2026-12-03, Efe).
    uzunluk = None
    if isinstance(phrase, Integral) and not isinstance(phrase, bool):
        _check_positive_int(phrase, "n")
        uzunluk = int(phrase)
    elif isinstance(phrase, str) or _is_list_like(phrase):
        phrase = _as_phrase(phrase)
        _obek_denetle(phrase)
    else:
        raise TypeError("phrase must be a list of words, e.g. ['diye'], or a whole number "
                        f"such as 2 for every two-word sequence, not {phrase!r}")
    if top is not None:
        _check_positive_int(top, "top")
    _check_params(params)
    islenmis = _get_preprocessor(lang, model).process(text, kume=_kume(params))
    cumleler = _ngram_cumleleri(**islenmis.to_dict(), kume=_kume(params))
    if uzunluk is not None:
        sonuc = word_ngram_frequencies(cumleler, uzunluk, lang)
    else:
        sonuc = word_ngram_matches(cumleler, phrase, lang)
    return sonuc if top is None else dict(list(sonuc.items())[:int(top)])


def text_units(text: str, lang: str = "tr", model: str | None = None,
               params: FeatureParams | None = None) -> TextUnits:
    """Metnin sözcükleri, sözlükbirimleri, sözcük türleri, seslemleri ve tümceleri, ayrı listeler.

    Birimler ``analyze``'ın saydığı birimlerin kendisidir: ``len(units["words"])``
    ``word_count``'a, ``len(units["sentences"])`` ``sent_count``'a eşittir.

    Returns
    -------
    dict[str, list]
        ``"words"``: sözcükler, metindeki yazılışıyla. ``"lemmas"``: sözlükbirimleri, küçük
        harfle (Türkçede Akana'dan, İngilizcede spaCy'den). ``"pos"``: sözcük türü etiketleri
        (spaCy; Türkçe özel adlar Akana'nın ad tanıyıcısından). ``"lemmas"`` ve ``"pos"``
        ``"words"`` ile sıra sıra eşleşir. ``"syllables"``: her sözcüğün seslem sayısı,
        seslem özniteliklerinin saydığı gibi; okunuşu yazıdan çıkarılamayan sözcükte NaN
        (``1.5``, e-posta). NaN olmayanların toplamı ``syllable_count``'tır. ``"sentences"``:
        her tümcenin sözcükleri; art arda eklenince ``"words"`` olur. Boş metinde beş liste de
        boş.

    ``params``: yalnız ``sentence_rule`` okunur; tümceler ``analyze``'ınkiyle aynı olsun diye
    (``FeatureParams(sentence_rule="basic")``).

    Raises
    ------
    ValueError
        Desteklenmeyen dil.

    Examples
    --------
    >>> units = text_units("Kitabı okudu. Sonra uyudu.")  # doctest: +SKIP
    >>> units["lemmas"]  # doctest: +SKIP
    ['kitap', 'oku', 'sonra', 'uyu']
    >>> units["sentences"]  # doctest: +SKIP
    [['Kitabı', 'okudu'], ['Sonra', 'uyudu']]
    """
    _check_text(text)
    _dil_denetle(lang)
    _check_params(params)
    islenmis = _get_preprocessor(lang, model).process(text, kume=_kume(params))
    return _metin_birimleri(**islenmis.to_dict(), kume=_kume(params))
