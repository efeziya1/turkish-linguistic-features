"""Korpus yükleme, parçalama ve CSV yazma (T27).

``_load_corpus`` klasördeki ya da CSV'deki metinleri okur, ``segment_text``
onları eşit büyüklükte parçalara böler. Parçalama **çıkarımdan ayrıdır**:
kayıtlara öznitelik iliştirilmez (K10); birleştirme ``_corpus.py``'de,
``analyze_corpus`` içinde olur.

``_load_corpus`` 2026-09-23'te public yüzeyden çıktı (alt çizgi aldı). Tek
başına çağrılınca "elimde kayıt listesi var, şimdi ne yapacağım?" sorusunu
bırakıyordu; ``analyze_corpus`` zinciri kapatıyor. Kod ve testleri duruyor —
üç dosya düzeni algılaması ve CSV başlık eşlemesi hâlâ çalışıyor.

Her parça bir **etiket** taşır. Etiketin ne anlama geldiğine kullanıcı karar
verir — kaynak, dönem, tür, yazar, dil seviyesi. Kütüphane yorumlamaz.
"""

from __future__ import annotations

import csv
import warnings
from pathlib import Path

from ._checks import _check_params, _check_segmenting, _check_text, _is_list_like
from .alphabet import _dil_denetle, _gorunmezleri_sil, _kucuk_harf
from .exceptions import LinguisticFeaturesError
from .params import DEFAULT_PARAMS, FeatureParams
from .units.sentences import SENTENCE_RULES, VARSAYILAN_KURAL, kural_cumleleri
from .units.words import tumce_kesimleri, word_units

__all__ = ["segment_text", "save_csv"]

# Büyük-küçük harf ve kenar boşluğu fark etmez (``TEXT``, `` label ``; 2026-12-08, Efe).
_LABEL_KEYS = ("label", "etiket", "author", "yazar", "kategori", "category")
_TEXT_KEYS = ("text", "metin", "content")
_TITLE_KEYS = ("source", "kaynak", "başlık", "title", "book", "file")


def segment_text(text: str, segment_size: int = 1000, min_fill: float = 1.0,
                 unit: str = "word", lang: str = "tr",
                 params: FeatureParams | None = None) -> list[str]:
    """Metni sabit büyüklükte parçalara böler.

    ``unit="word"`` kütüphanenin **varsayılan sözcüğünü** sayar: boşlukla ayrılan,
    kenar noktalaması atılan, harf ya da rakam içeren birim. ``analyze`` aynı sözcüğü
    saydığı için ``segment_size=1000`` parça ``analyze``'da tam 1000 sözcük eder.

    Parça, ilk sözcüğün boşluk biriminin başından son sözcüğünkinin sonuna
    kadar **ham metin dilimidir**; kenar noktalaması ve aradaki satır sonları
    olduğu gibi kalır.

    Where the sentence rule ends a sentence inside a whitespace unit (``geldi.Sonra``), the
    unit counts as two words, as in ``analyze``. Finding sentence ends needs spaCy's tokens,
    so ``unit="word"`` loads the language model and runs its tokenizer (not tagging or
    parsing).

    Parameters
    ----------
    text
        Bölünecek metin.
    segment_size
        Parça başına sözcük (``unit="word"``) ya da karakter (``"char"``).
    min_fill
        Son parça bu orandan az doluysa atılır. ``1.0`` (varsayılan) yalnız
        tam parçaları tutar; ``0.5`` en az yarısı dolu son parçayı da tutar.

        Sözcüksel zenginlik öznitelikleri metin uzunluğuna duyarlıdır. 1000
        sözcüklük parçalarla 50 sözcüklük bir artığı aynı tabloda toplarsanız
        ölçtüğünüz fark metin değil parça uzunluğu olur.
    unit
        ``"word"`` ya da ``"char"``.
    lang
        Metnin dili. Sözcük kuralı dile göre küçük farklar taşır (Türkçede
        ``3.`` sıra sayısı tek sözcüktür).
    params
        Yalnız ``sentence_rule`` okunur: sözcüğün içine düşen tümce sonları ``analyze``'daki
        kuralla bulunur (``FeatureParams(sentence_rule="basic")``).

    Returns
    -------
    list[str]
        Parçalar. Hiçbiri ``min_fill`` eşiğinin altında değildir.

    Raises
    ------
    ModelNotFoundError
        ``unit="word"`` and the spaCy model for ``lang`` is not installed; the message
        gives the install command.
    """
    _check_text(text)
    _check_params(params)
    return _segment(text, segment_size, min_fill, unit, lang, None,
                    SENTENCE_RULES[(params or DEFAULT_PARAMS).sentence_rule])


def _sentence_cuts(text: str, lang: str, model: str | None,
                   kume: str = VARSAYILAN_KURAL) -> list[int]:
    """Where the sentence rule ends a sentence inside a whitespace unit, as ``analyze`` finds
    them (``units.words.tumce_kesimleri``). ``model`` is the spaCy model ``analyze`` will use.

    ``analyze`` reads the text with invisible characters removed (``_gorunmezleri_sil``), so the
    cuts are found on that text too and mapped back to ``text``: ``geldi\\u200b.Sonra`` is cut
    where ``geldi.Sonra`` is, as in ``analyze`` (2026-12-05, Efe)."""
    if not text.strip():
        return []
    from ._analyze import _get_preprocessor

    temiz = _gorunmezleri_sil(text)
    tokens = _get_preprocessor(lang, model).tokenize(temiz)
    kesimler = tumce_kesimleri(temiz, kural_cumleleri(tokens, lang, metin=temiz, kume=kume))
    if temiz == text:
        return kesimler
    konum = [i for i, c in enumerate(text) if _gorunmezleri_sil(c)]    # text index of each kept char
    return [konum[k] for k in kesimler]


def _segment(text: str, segment_size: int, min_fill: float, unit: str, lang: str,
             model: str | None, kume: str = VARSAYILAN_KURAL) -> list[str]:
    """``segment_text`` with the spaCy ``model`` to read sentence ends with; ``analyze_corpus``
    passes the model it analyses with."""
    _check_segmenting(segment_size, min_fill, unit)
    _dil_denetle(lang)
    if unit == "char":
        parcalar = [(text[i:i + segment_size], len(text[i:i + segment_size]))
                    for i in range(0, len(text), segment_size)]
    else:
        kesimler = _sentence_cuts(text, lang, model, kume)
        kelimeler = [(bas, son) for _, kelime_mi, bas, son in word_units(text, lang, kesimler)
                     if kelime_mi]
        parcalar = []
        for i in range(0, len(kelimeler), segment_size):
            parca = kelimeler[i:i + segment_size]
            parcalar.append((text[parca[0][0]:parca[-1][1]], len(parca)))

    esik = segment_size * min_fill
    return [metin for metin, n in parcalar if n >= esik and metin.strip()]


# Girdi UTF-8 olmalı. `utf-8-sig` baştaki BOM'u atar (Not Defteri ve Excel
# ekler); yoksa BOM ilk kelimeye ya da ilk CSV başlığına yapışırdı. BOM'suz
# UTF-8 dosyada `utf-8` ile birebir aynı sonucu verir.
_KODLAMA = "utf-8-sig"


def _kodlama_hatasi(hatalar: list[tuple[Path, UnicodeDecodeError]]) -> LinguisticFeaturesError:
    """Okunamayan dosyaların HEPSİNİ tek mesajda listeler — kullanıcı birini
    düzeltip yeniden çalıştırınca bir sonrakine takılmasın."""
    liste = "\n".join(f"  {yol} (byte {h.start})" for yol, h in hatalar)
    return LinguisticFeaturesError(
        f"{len(hatalar)} file(s) are not valid UTF-8:\n{liste}\n"
        "Re-save them as UTF-8 (in most editors: Save As -> Encoding: UTF-8)."
    )


def _csv_kayitlari(yol: Path) -> list[tuple[str, str, str]]:
    """CSV/TSV'den ``(etiket, kaynak, metin)`` üçlüleri.

    pandas ile okunur (2026-11-27, Efe): standart ``csv`` modülünün hücre sınırı (131.072
    karakter) uzun metni okutmuyordu. Her hücre metin olarak alınır, pandas'ın tür ve eksik
    değer tahmini kapalıdır: ``001`` etiketi ``1`` olmaz, ``NA`` yazısı boşalmaz. Kapanmamış
    tırnak gibi bozuk dosya ``ValueError`` verir.
    """
    import pandas as pd

    ayirac = "\t" if yol.suffix.lower() == ".tsv" else ","
    try:
        tablo = pd.read_csv(yol, sep=ayirac, encoding=_KODLAMA, dtype=str,
                            keep_default_na=False, index_col=False)
    except UnicodeDecodeError as h:
        raise _kodlama_hatasi([(yol, h)]) from h
    except pd.errors.EmptyDataError:
        return []
    except pd.errors.ParserError as h:
        raise ValueError(f"{yol.name}: not a valid CSV file: {h}") from h
    if tablo.empty:
        return []
    sutunlar = list(tablo.columns)
    satirlar = tablo.fillna("").to_dict("records")

    def bicimler(sutun: str) -> set[str]:
        # Türkçe küçültme BAŞLIK'ı, İngilizce küçültme TITLE ve ETIKET'i bulur.
        yalin = sutun.strip()
        return {_kucuk_harf(yalin, "tr"), _kucuk_harf(yalin, "en")}

    def bul(adaylar: tuple[str, ...]) -> str | None:
        return next((s for a in adaylar for s in sutunlar if a in bicimler(s)), None)

    metin_sutunu = bul(_TEXT_KEYS)
    if metin_sutunu is None:
        raise ValueError(
            f"{yol.name}: no text column found. Expected one of these headers "
            f"(upper or lower case): {list(_TEXT_KEYS)}"
        )
    etiket_sutunu = bul(_LABEL_KEYS)
    kaynak_sutunu = bul(_TITLE_KEYS)
    out = []
    # Without a source column, or with an empty source cell, the rows could only be told apart by
    # their order: such a row gets the file name and its row number, header not counted
    # (2026-12-03, Efe).
    for sira, satir in enumerate(satirlar, 1):
        etiket = (satir.get(etiket_sutunu) or "") if etiket_sutunu else ""
        kaynak = (satir.get(kaynak_sutunu) or "") if kaynak_sutunu else ""
        kaynak = kaynak or f"{yol.stem}-{sira}"
        out.append((etiket, kaynak, satir[metin_sutunu] or ""))
    return out


def _klasor_kayitlari(kok: Path) -> list[tuple[str, str, str]]:
    """Klasörden ``(etiket, kaynak, metin)`` — iki düzen otomatik algılanır.

    Okunamayan dosyada durmaz: hepsini dener, bozukları toplar ve sonunda tek
    hata verir. Bozuk dosyayı atlayıp sürmek korpusu sessizce eksiltirdi.

    Adı nokta ile başlayan klasör ve dosya atlanır (2026-11-28, Efe):
    ``.ipynb_checkpoints`` her metni ikinci bir etiketle çoğaltıyor, macOS'un
    ``._dosya.txt`` eşleri metin olmadığı için okumayı durduruyordu.
    """
    out: list[tuple[str, str, str]] = []
    hatalar: list[tuple[Path, UnicodeDecodeError]] = []

    def oku(dosya: Path) -> str:
        try:
            return dosya.read_text(encoding=_KODLAMA)
        except UnicodeDecodeError as h:
            hatalar.append((dosya, h))
            return ""

    def txtler(klasor: Path) -> list[Path]:
        return sorted(d for d in klasor.glob("*.txt") if not d.name.startswith("."))

    # Düzen 2: etiket alt klasörü
    for alt in sorted(p for p in kok.iterdir() if p.is_dir() and not p.name.startswith(".")):
        for dosya in txtler(alt):
            out.append((alt.name, dosya.stem, oku(dosya)))
    # Düzen 1: düz dosya, "Etiket_Başlık.txt"
    for dosya in txtler(kok):
        etiket, _, baslik = dosya.stem.partition("_")
        # Alt çizgi yoksa etiket bilgisi yok demektir; uydurmuyoruz.
        out.append((etiket if baslik else "", baslik or dosya.stem, oku(dosya)))
    if hatalar:
        raise _kodlama_hatasi(hatalar) from hatalar[0][1]
    return out


def _load_corpus(path: str | Path, segment_size: int | None = None,
                 min_fill: float = 1.0, unit: str = "word",
                 lang: str = "tr", model: str | None = None,
                 kume: str = VARSAYILAN_KURAL) -> list[dict[str, object]]:
    """Klasördeki ya da CSV'deki metinleri okur, istenirse parçalara böler.

    ``segment_size=None`` (varsayılan) **bölmez**: her kaynak dosya tek kayıt
    olur, ``segment_id`` her zaman ``0``. 2026-09-23'e kadar varsayılan
    ``1000``'di ve bu sessiz veri kaybına yol açıyordu — ``min_fill=1.0``
    ile 1500 kelimelik dosyanın son 500 kelimesi atılıyor, 1000'den kısa
    dosya ise hiç kayıt üretmiyordu. Parçalama artık açıkça istenmeli.

    Üç düzen otomatik algılanır::

        korpus/Etiket_Başlık.txt      düz dosya
        korpus/Etiket/dosya.txt       etiket alt klasörü
        korpus.csv                    etiket + metin sütunu

    CSV başlıkları Türkçe ve İngilizce kabul edilir (``etiket``/``label``,
    ``metin``/``text``…). Geriye dönük uyumluluk için ``yazar``/``author`` da
    etikete haritalanır, ama dönen kayıtta anahtar **her zaman** ``label``.

    Parameters
    ----------
    segment_size
        ``None`` ise bölme yok, dosya başına tek kayıt. Sayı verilirse parça
        başına sözcük (``unit="word"``) ya da karakter (``"char"``).
    min_fill, unit
        Yalnız ``segment_size`` verildiğinde anlamlı; ``None`` iken yok
        sayılır. Ayrıntı → ``segment_text``.
    model
        The spaCy model whose tokenizer finds sentence ends while words are counted, the
        same model ``analyze`` uses. ``None`` is the language's default.

    Returns
    -------
    list[dict]
        ``{"label": ..., "source": ..., "segment_id": ..., "text": ...}``

    Notes
    -----
    Parçalama **kaynak başına** yapılır: dosyalar birbirine eklenmez, her
    dosya kendi ``segment_id`` sayacıyla sıfırdan başlar. A dosyasının artığı
    B'nin başına karışmaz.

    ``max_files`` **yok**: ``Path.iterdir()`` sırası işletim sistemine göre
    değişir, yani iki koşu karşılaştırılamazdı. Deneme koşusu için dilimleyin —
    ``analyze_corpus("korpus/")[:200]``.

    Yalnız ``.txt`` okunur. ``.epub``/``.pdf`` kapsam dışı (2026-08-25);
    kullanıcı metni kendisi çıkarır. Yol bir dosyaysa ``.csv`` ya da ``.tsv`` olmalı, değilse
    ``ValueError``: tek metin ``analyze()`` ile ölçülür.
    """
    kok = Path(path)
    if not kok.exists():
        raise FileNotFoundError(f"Path not found: {kok}")
    # Tek bir .txt dosyası CSV sanılıp sessizce boş liste veriyordu (2026-11-29, Efe).
    if kok.is_file() and kok.suffix.lower() not in (".csv", ".tsv"):
        raise ValueError(
            f"{kok.name}: a corpus path must be a folder or a .csv/.tsv file. "
            "For a single text, read it and call analyze()."
        )

    ham = _csv_kayitlari(kok) if kok.is_file() else _klasor_kayitlari(kok)

    kayitlar: list[dict[str, object]] = []
    for etiket, kaynak, metin in ham:
        if segment_size is None:
            kayitlar.append({"label": etiket, "source": kaynak,
                             "segment_id": 0, "text": metin})
            continue
        parcalar = _segment(metin, segment_size, min_fill, unit, lang, model, kume)
        for i, parca in enumerate(parcalar):
            kayitlar.append({"label": etiket, "source": kaynak,
                             "segment_id": i, "text": parca})
    return kayitlar


def save_csv(records: list[dict[str, object]], output_path: str | Path) -> None:
    """Kayıt listesini UTF-8 CSV olarak yazar.

    ``analyze_corpus()`` zincirinin son halkası::

        rows = analyze_corpus("korpus/")
        save_csv(rows, "sonuc.csv")

    Sütunlar ilk kaydın anahtarlarından alınır. Boş liste dosya yazmaz, ``UserWarning`` verir.

    ``csv.DictWriter`` etrafında ince bir sarmalayıcı; tek işi kodlamayı ve
    satır sonlarını doğru ayarlamak.

    Parameters
    ----------
    records
        Yazılacak kayıtlar. Hepsi aynı anahtarlara sahip olmalı.
    output_path
        Hedef dosya. Üst klasörü varsayılmaz, çağıran oluşturur.
    """
    if not _is_list_like(records) or not all(isinstance(r, dict) for r in records):
        raise TypeError(
            "records must be a list of rows, e.g. the output of analyze_corpus() or "
            f"[analyze(text)], not {type(records).__name__}"
        )
    records = list(records)
    if not records:
        # Nothing to write, but say so: the caller may be looking for the file (2026-12-03, Efe).
        warnings.warn(f"save_csv: no rows, so {output_path} was not written. If the rows come "
                      "from analyze_corpus(segment_size=...), every text may be shorter than "
                      "segment_size.", UserWarning, stacklevel=2)
        return
    with Path(output_path).open("w", encoding="utf-8", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=list(records[0]))
        yazici.writeheader()
        yazici.writerows(records)
