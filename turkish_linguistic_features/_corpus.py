"""Korpustan öznitelik matrisi — ``_load_corpus`` ile ``analyze`` arasındaki köprü (L3).

Ayrı dosya, çünkü üç iş üç yerde durmalı: ``file_loader`` okur ve parçalar,
``_analyze`` tek metni ölçer, burası ikisini zincire bağlar.
"""

from __future__ import annotations

from os import PathLike
from typing import TYPE_CHECKING

from ._analyze import _girdileri_denetle, analyze
from ._checks import _as_phrases, _check_params, _check_segmenting
from .features.predictability import modelleri_denetle
from .features.syntactic import _obekleri_denetle
from .file_loader import _load_corpus, _yolu_denetle
from .params import DEFAULT_PARAMS

if TYPE_CHECKING:
    from pathlib import Path

    from .params import FeatureParams

__all__ = ["analyze_corpus"]


def analyze_corpus(path: str | Path, lang: str = "tr",
                   segment_size: int | None = None,
                   *, min_fill: float = 1.0, unit: str = "word",
                   model: str | None = None,
                   groups: list[str] | None = None,
                   params: FeatureParams | None = None,
                   custom_ngrams: list[list[str]] | None = None,
                   show_progress: bool = False,
                   warn: bool = False) -> list[dict[str, object]]:
    """Bir korpusu okur, parçalar ve her parçanın özniteliklerini çıkarır.

    Zincirin tamamı tek çağrıda::

        rows = analyze_corpus("korpus/", lang="tr")      # dosya başına bir satır
        save_csv(rows, "sonuc.csv")

    Parçalamak isterseniz açıkça söyleyin::

        rows = analyze_corpus("korpus/", segment_size=1000)

    Korpus düzeni üç biçimden biri::

        korpus/Etiket_Başlık.txt      düz dosya
        korpus/Etiket/dosya.txt       etiket alt klasörü
        korpus.csv                    etiket + metin sütunu

    Parameters
    ----------
    path
        Korpus klasörü ya da CSV dosyası.
    lang
        ``"tr"`` ya da ``"en"``. Hem parçalamaya hem analize geçer.
    segment_size
        ``None`` (varsayılan) **bölmez**: her dosya tek satır olur,
        ``segment_id`` hep ``0``. Sayı verilirse parça başına sözcük
        (``unit="word"``) ya da karakter (``"char"``).

        Parçalama **kaynak başına**: dosyalar birbirine eklenmez, her dosya
        kendi sayacıyla sıfırdan başlar.
    min_fill, unit
        Yalnız ``segment_size`` verildiğinde anlamlı. ``min_fill`` son
        parça bu orandan az doluysa atar — sözcüksel zenginlik ölçütleri
        uzunluğa duyarlı olduğu için var. Ayrıntı → ``segment_text``.
    model, groups, params, custom_ngrams, warn
        Olduğu gibi ``analyze()``'a geçer; anlamları orada.
    show_progress
        Parça sayacı yazdırılsın mı: ``[12/87] Başlık #3`` (kaynak adı, uzantısız;
        ``#`` parça numarası). ``segment_size`` verilmediyse parça numarası yazılmaz:
        ``[12/87] Başlık``.
        Varsayılan ``False`` — kütüphane kendiliğinden ekrana yazmaz.

        ``analyze()``'a **her zaman** ``show_progress=False`` geçilir:
        onunki tek metin ön işlenirken ilerleme gösteriyor, korpus
        koşusunda iki sayaç iç içe girip çıktıyı okunmaz hale getirirdi.

    Returns
    -------
    list[dict]
        Parça başına bir düz sözlük::

            {"label": ..., "source": ..., "segment_id": ..., **öznitelikler}

        Doğrudan ``save_csv()``'ye verilebilir. ``segment_size`` verilmişse
        varsayılan ``min_fill=1.0`` ile ondan kısa metinler parça üretmez; hepsi
        kısaysa liste boş döner.

    Raises
    ------
    FileNotFoundError
        ``path`` yoksa.
    ModelNotFoundError
        Dil modeli ya da (İngilizce) ``cmudict`` kurulu değilse; mesaj kurulum
        komutunu içerir. ``cmudict`` korpus okunmadan önce, dil modeli ilk metin
        işlenirken denetlenir. ``params`` ile açılan bir özniteliğin paketi ya da modeli
        eksikse de korpus okunmadan önce verilir.
    ValueError
        Desteklenmeyen dil ya da bilinmeyen öznitelik grubu; korpus okunmadan önce denetlenir.
        ``path`` klasör ya da ``.csv``/``.tsv`` olmayan bir dosyaysa (tek metin için ``analyze``).
        Bir parça analiz edilemezse ilk hatada durur; mesaj parçanın
        ``label``, ``source`` ve ``segment_id`` değerini söyler, asıl hata
        ``__cause__``'da.

    See Also
    --------
    analyze : Tek metin.
    segment_text : Yalnız parçalama, analiz yok.
    save_csv : Dönen kayıtları CSV'ye yazar.
    """
    groups = _girdileri_denetle(lang, groups)    # korpusu okumadan önce
    _check_params(params)
    if segment_size is not None:
        _check_segmenting(segment_size, min_fill, unit)
    if not isinstance(path, (str, PathLike)):
        raise TypeError(f"path must be a folder or a .csv/.tsv file path, not {path!r}")
    if custom_ngrams is not None:
        custom_ngrams = _as_phrases(custom_ngrams)
        _obekleri_denetle(custom_ngrams, lang)
    _yolu_denetle(path)                # model yüklenmeden önce
    if lang == "tr":
        modelleri_denetle(groups, params or DEFAULT_PARAMS)
    kayitlar = _load_corpus(path, segment_size=segment_size, min_fill=min_fill,
                            unit=unit, lang=lang)

    satirlar: list[dict[str, object]] = []
    for i, kayit in enumerate(kayitlar, 1):
        if show_progress:
            parca = f" #{kayit['segment_id']}" if segment_size is not None else ""
            print(f"  [{i}/{len(kayitlar)}] {kayit['source']}{parca}")
        # Parça parça `analyze`, toplu `nlp.pipe()` değil: ölçüldü (2026-10-09, Efe), toplam süreyi
        # TR'de %1,6, EN'de %4 kısaltıyordu; süre çözümlemede ve öznitelik hesabında. Bu yüzden
        # `Preprocessor.process_many` kaldırıldı.
        # Hata korpusu atlamadan durdurur (yarım tablo sessizce eksilmesin), ama
        # hangi parçada durduğunu söyler; tip aynı kalır (2026-10-09, Efe).
        try:
            oznitelikler = analyze(str(kayit["text"]), lang=lang, model=model,
                                   groups=groups, params=params,
                                   custom_ngrams=custom_ngrams,
                                   show_progress=False, warn=warn)
        except ValueError as hata:
            raise ValueError(
                f"while analyzing label={kayit['label']!r}, source={kayit['source']!r}, "
                f"segment {kayit['segment_id']}: {hata}"
            ) from hata
        satirlar.append({"label": kayit["label"], "source": kayit["source"],
                         "segment_id": kayit["segment_id"], **oznitelikler})
    return satirlar
