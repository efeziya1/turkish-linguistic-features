"""spaCy boru hattı — ham metin → ``ProcessedText`` (T21).

``analyze()``'ın kullandığı tek ön işleme yolu, iki dil için de.
``surface_tokens``, ``sentences_as_tokens``, ``pos_data``, ``morph_tags`` ve
``dep_data`` eğitilmiş spaCy modelinden gelir; ``lemma_tokens`` İngilizcede de.

İki istisna Türkçede ``AkanaBackend``'den gelir: ``morpheme_lists`` (spaCy
morfolojik **ek bölütlemesi** üretmiyor, K11) ve ``lemma_tokens`` (2026-10-07, Efe;
2026-11-29'dan beri gövde: sözlük maddesi + yapım ekleri). İngilizcede ``morpheme_lists`` boş
kalır. Akana her sözcüğün çözümlemesini belirsizlik gidericisiyle seçer; gidericiye aracın
tümce kuralının tümceleri gider (``units.sentences.kural_cumleleri``; 0.4.0, Efe).

Katman **sessiz**: varsayılan çağrıda hiçbir şey yazdırmaz, uyarı vermez
(2026-08-25).
"""

from __future__ import annotations

import warnings
from typing import TYPE_CHECKING

import spacy

from ..alphabet import _gorunmezleri_sil, _harfleri_birlestir, _kucuk_harf
from ..exceptions import ModelNotFoundError
from ..units.ozel_adlar import ozel_ad_kayitlari
from ..units.sentences import VARSAYILAN_KURAL, kural_cumleleri
from ..vocab import NON_WORD_POS
from .preprocess import Entity, Morpheme, ProcessedText

if TYPE_CHECKING:
    from spacy.tokens import Doc

    from .akana_backend import AkanaBackend

__all__ = ["Preprocessor"]

_DEFAULT_MODEL = {"tr": "tr_core_news_md", "en": "en_core_web_sm"}

# Pipeline components that are not loaded. Turkish names come from Akana, so spaCy's Turkish
# ``ner`` is not needed; the English ``ner`` is loaded (``_DISABLE`` below).
# Turkish lemmas come from Akana (``_akana``), so spaCy's Turkish lemmatizer would only
# produce values that are thrown away; it took about half of spaCy's time (2026-12-05).
_EXCLUDE = {
    "tr": ["ner", "trainable_lemmatizer", "lemmatizer"],
    "en": [],
}
# İngilizce ``ner`` yüklenir ama kapalı başlar (2026-12-23, Efe): ad öznitelikleri istenince açılır
# (``enable_pipe``), istenmeyen çağrıda o çağrı için kapatılır. ``exclude`` ile dışarıda bırakılan
# bileşen sonradan açılamaz; model ``_preprocessor_cache``te paylaşıldığı için önce adsız, sonra
# adlı bir çağrı gelirse ``ner`` eksik kalırdı. Türkçe adlar Akana'dan (spaCy'nin Türkçe ``ner``'i
# tümce başındaki "Peki", "Tamam" gibi sözcükleri kişi sayıyor).
_DISABLE = {"tr": [], "en": ["ner"]}
# spaCy'nin İngilizce türleri → ad türleri: GPE ve LOC yer (2026-12-23, Efe).
_EN_ADLAR = {"PERSON": "PER", "GPE": "LOC", "LOC": "LOC", "ORG": "ORG"}

# İç sabit — hiçbir imzada geçmiyor (2026-08-25). Uzun metnin kaç karakterlik
# parçalara bölüneceği kullanıcının bilmesi gereken bir şey değil.
_DEFAULT_CHUNK_CHARS = 50_000

# Model kurulumu kullanıcıya bırakıldı (2026-09-18, Efe): `download_model()`
# çıkarıldı. Kütüphanenin çalışma anında kullanıcının ortamına paket kurması
# salt-okunur konteynerde, kısıtlı CI'da ve bazı conda kurulumlarında
# çalışmıyor; üstelik tek bir HuggingFace deposunun sabit sürümlü URL'ine
# bağlıydı. Komutlar hata mesajında ve README'de; kullanıcı elle çalıştırıyor.
#
# Kurulum komutu istenen modele göre verilir (2026-12-05, Efe): önceden dilin varsayılan
# modelinin komutu her modele veriliyordu. Türkçe modeller spaCy'nin kaydında yok;
# turkish-nlp-suite wheel'leri Hugging Face'te ve üçü de spaCy>=3.8 istiyor (wheel'lerin
# METADATA'sından okundu, 2026-12-05). Depo sayfalarındaki meta.json ("<3.5.0") ve model
# kartlarındaki "-any-py3" linkleri eski; dosya adı "-1.0-py3".
# Varsayılan modelin wheel'i bir commit'e sabit (2026-12-15, Efe): "main" adresi model sahibi yeni
# dosya yüklerse sessizce başka model kurdururdu. Wheel 2025-11-06'dan beri değişmedi
# (Hugging Face API). İsteğe bağlı lg ve trf "main"de kalır.
_HF_SURUM = {"tr_core_news_md": "51bc54edc1a83aec3c3dd05218ac46541c44f42c"}
_HF_WHEEL = "https://huggingface.co/turkish-nlp-suite/{ad}/resolve/{surum}/{ad}-1.0-py3-none-any.whl"
_BILINEN_MODELLER = {
    "tr": ("tr_core_news_md", "tr_core_news_lg", "tr_core_news_trf"),
    "en": ("en_core_web_sm", "en_core_web_md", "en_core_web_lg", "en_core_web_trf"),
}


def _kurulum_mesaji(ad: str) -> str:
    """Model yüklenemeyince iletinin kurulum kısmı.

    Bilinen modelse kurulum komutu; değilse (yazım hatası, kullanıcının kendi modeli, bulunamayan
    bir klasör yolu) bilinen modellerin listesi. Addan dil çıkarılmaz, iki dil de listelenir.
    """
    if ad in _BILINEN_MODELLER["tr"]:
        return ("To install it (this model is not in the spaCy registry; install the wheel directly):\n"
                f"  pip install {_HF_WHEEL.format(ad=ad, surum=_HF_SURUM.get(ad, 'main'))}")
    if ad in _BILINEN_MODELLER["en"]:
        return f"To install it:\n  python -m spacy download {ad}"

    def liste(lang: str) -> str:
        return ", ".join(m + (" (default)" if m == _DEFAULT_MODEL[lang] else "")
                         for m in _BILINEN_MODELLER[lang])

    return f"Known models:\n  Turkish: {liste('tr')}\n  English: {liste('en')}"


def _split_chunks(text: str, max_chars: int) -> list[str]:
    """Metni en fazla ``max_chars`` uzunluğunda parçalara böler.

    spaCy'nin varsayılan bellek sınırı ~1 MB; bir roman bunu aşar. Kesim
    noktası önceliği: paragraf sonu → satır sonu → cümle sonu → boşluk.
    Hiçbiri bulunamazsa sert kesim (çok uzun tek kelime).
    """
    if len(text) <= max_chars:
        return [text]

    parcalar: list[str] = []
    bas = 0
    while bas < len(text):
        son = min(bas + max_chars, len(text))
        if son == len(text):
            parcalar.append(text[bas:])
            break
        for ayirac in ("\n\n", "\n", ". ", " "):
            kesim = text.rfind(ayirac, bas, son)
            if kesim != -1:
                kesim += len(ayirac)
                break
        else:
            kesim = son                      # boşluk yok — sert kes
        # 🔴 `rfind` parça başlangıcından önce bir ayraç bulursa `kesim` geriye
        # gider ve döngü ilerlemez → program donar. Bu satır o korumadır.
        if kesim <= bas:
            kesim = son
        parcalar.append(text[bas:kesim])
        bas = kesim

    return [p for p in parcalar if p.strip()]


class Preprocessor:
    """Ham metni öznitelik katmanının beklediği yapıya çevirir.

    Parameters
    ----------
    lang
        ``"tr"`` ya da ``"en"``. Dil şemayı belirler (K11).
    model
        spaCy model adı. ``None`` ise dilin varsayılanı.
    """

    def __init__(self, lang: str = "tr", model: str | None = None) -> None:
        self.lang = lang
        self.model_name = model or _DEFAULT_MODEL.get(lang, _DEFAULT_MODEL["en"])
        self._nlp: spacy.language.Language | None = None
        self._morph_backend: AkanaBackend | None = None

    def _ensure_loaded(self) -> None:
        if self._nlp is not None:
            return
        try:
            # W094 yalnız Türkçe modelin künyesinde spaCy için üst sınır yazmadığını söyler; sorun
            # yokken her yüklemede çıkıyordu (2026-12-29, Efe). Gerçek uyumsuzluğun uyarısı W095 kalır.
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message=r"\[W094\] Model 'tr_core_news_")
                self._nlp = spacy.load(self.model_name,
                                       exclude=_EXCLUDE.get(self.lang, _EXCLUDE["en"]),
                                       disable=_DISABLE.get(self.lang, _DISABLE["en"]))
        except OSError:
            raise ModelNotFoundError(
                f"spaCy model '{self.model_name}' not found.\n\n"
                f"{_kurulum_mesaji(self.model_name)}\n\n"
                "Details and known quirks: see README, 'Language data'."
            ) from None

    @staticmethod
    def _tokens_from_doc(doc: Doc, lang: str) -> tuple:
        """Bir spaCy ``Doc``'undan altı alanı çıkarır.

        Returns
        -------
        (surface_tokens, pos_data, morph_tags, sentences_as_tokens,
         lemma_tokens, dep_data)
        """
        surface_tokens: list[str] = []
        pos_data: list[tuple[str, str]] = []
        morph_tags: list[tuple[str, str]] = []
        lemma_tokens: list[str] = []
        sentences_as_tokens: list[tuple[str, ...]] = []
        dep_data: list[tuple] = []

        for tok in doc:
            if tok.is_space:
                continue
            surface_tokens.append(tok.text)
            pos_data.append((tok.text, tok.pos_))
            morph_tags.append((tok.text, str(tok.morph)))
            # Noktalama ve sembol `lemma_tokens`'a GİRMEZ — kelime zenginliği
            # ölçüleri bunları saymamalı. `surface_tokens`'a girer: karakter ve
            # noktalama oranları için gerekli.
            if tok.pos_ not in NON_WORD_POS:
                # Dile göre küçük harf: `str.lower()` "İstanbul"u U+0307'li
                # "i̇stanbul" yapıyordu, "istanbul"la aynı lemma sayılmıyordu.
                lemma_tokens.append(_kucuk_harf(tok.lemma_, lang))

        for sent in doc.sents:
            toks = [t for t in sent if not t.is_space]
            if not toks:
                continue
            sentences_as_tokens.append(tuple(t.text for t in toks))
            # Belge içi index → cümle içi index. Baş göstergeleri cümle-yerel
            # uzaya çevrilir; böylece yay uzunluğu ve derinlik yürüyüşü asla
            # cümle sınırını aşmaz. Belge indeksi kalsaydı 500. cümledeki bir
            # token'ın yay uzunluğu binlerce çıkardı.
            yerel = {t.i: i for i, t in enumerate(toks)}
            dep_data.append(tuple(
                (i, t.pos_, t.dep_, yerel.get(t.head.i, i))
                for i, t in enumerate(toks)
            ))

        return (surface_tokens, pos_data, morph_tags, sentences_as_tokens,
                lemma_tokens, dep_data)

    def _akana(self, surface: list[str], pos: list[tuple[str, str]], metin: str | None = None,
               kume: str = VARSAYILAN_KURAL
               ) -> tuple[tuple[tuple[Morpheme, ...], ...], list[str], tuple[tuple[str, ...], ...],
                          tuple[tuple[tuple[str, bool], ...], ...], tuple[tuple[str, ...], ...],
                          tuple[tuple[tuple[str, str, bool], ...], ...], tuple[bool, ...]]:
        """Turkish ``morpheme_lists`` and ``lemma_tokens`` from Akana, sentence by sentence.

        Also the inflected roots of lexicalized forms, the stems of every analysis and the
        bases of reduplicated forms (``inflected_roots``, ``analysis_stems``,
        ``reduplication_bases``), all used only by Kalyoncu's list check, and the lemmas of
        every analysis and partial reduplications (``analysis_lemmas``,
        ``partial_reduplications``) for the two reduplication ratios.

        Akana's disambiguator picks each token's analysis within a sentence of the library's
        own sentence rule (``kural_cumleleri``), the same sentences every other group uses;
        not spaCy's parser sentences (0.4.0, Efe, 2026-11-24). On the 57 TOMA texts the two
        splits changed one analysis in 21,251 tokens and no feature value.

        ``morpheme_lists`` is aligned with ``surface_tokens``; ``lemma_tokens`` with
        its word tokens (punctuation and symbols left out, T21). spaCy's Turkish lemma left
        inflected forms as lemmas (15 % of words in TOMA); the stem from the analyser (dictionary
        entry plus derivational suffixes, ``units.stems.govde``) replaces it (2026-11-29, Efe).
        ``akana`` is a required dependency (K1).
        """
        cumleler = kural_cumleleri(surface, "tr", metin=metin, kume=kume)
        morf = self._morph()
        secilen = [a for c in cumleler for a in morf.analyze_sentence(c)]
        morfemler = tuple(m for m, _ in secilen)
        lemmas = [_kucuk_harf(lem, "tr")
                  for (_, lem), (_, p) in zip(secilen, pos, strict=True) if p not in NON_WORD_POS]
        return (morfemler, lemmas, tuple(morf.inflected_roots(surface, secilen)),
                tuple(morf.analysis_stems(surface, secilen)),
                tuple(morf.reduplication_bases(surface, secilen)),
                tuple(morf.analysis_lemmas(surface)),
                tuple(morf.partial_reduplications(surface, secilen)))

    def _morph(self) -> AkanaBackend:
        if self._morph_backend is None:
            from .akana_backend import AkanaBackend
            self._morph_backend = AkanaBackend()
            self._morph_backend._ensure_loaded()
        return self._morph_backend

    def _ozel_adlar(self, doc: Doc, pos: list[tuple[str, str]]) -> list[tuple[str, str]]:
        """Turkish: tokens inside a person, place or organisation name become ``PROPN``.

        Names come from Akana's named-entity recogniser (``AkanaBackend.proper_noun_spans``);
        spaCy's Turkish model leaves many of them ``NOUN`` or ``ADJ`` (``Derya``,
        ``Almanya'da``). Punctuation, symbols and tokens without a letter keep their tag
        (0.4.0, Efe, 2026-11-25). ``dep_data`` keeps spaCy's tags, so ``syntactic`` is
        unaffected. ``pos`` is aligned with the non-space tokens of ``doc``.
        """
        araliklar = self._morph().proper_noun_spans(doc.text)
        if not araliklar:
            return pos
        # A token [a, b) is inside a name when some span [s, e) has s < b and a < e. Tokens
        # come in text order, so the spans with s < b only grow: keep the largest end among
        # them and compare it with a. One pass instead of every token against every span.
        araliklar = sorted(araliklar)
        out = list(pos)
        i = j = 0
        largest_end = -1
        for tok in doc:
            if tok.is_space:
                continue
            a, b = tok.idx, tok.idx + len(tok.text)
            while j < len(araliklar) and araliklar[j][0] < b:
                largest_end = max(largest_end, araliklar[j][1])
                j += 1
            if (out[i][1] not in NON_WORD_POS and any(c.isalpha() for c in tok.text)
                    and largest_end > a):
                out[i] = (out[i][0], "PROPN")
            i += 1
        return out

    def _parca_adlari(self, doc: Doc, bas: int) -> list[Entity]:
        """Bir parçanın kişi, yer ve kurum adları, bütün metnin konumlarıyla (2026-12-23, Efe).

        Türkçe: Akana'nın ad tanıyıcısı (``ozel_ad_kayitlari``), parça metniyle; ``_ozel_adlar``
        hemen önce aynı çağrıyı yapar, sonuç önbellekten gelir, ad tanıyıcı ikinci kez çalışmaz.
        İngilizce: spaCy'nin ``ner``'i. ``bas`` parçanın ``raw_text``'teki başlangıcıdır."""
        if self.lang == "tr":
            return [(bas + a, bas + b, tur) for a, b, tur in ozel_ad_kayitlari(doc.text)]
        return [(bas + e.start_char, bas + e.end_char, _EN_ADLAR[e.label_])
                for e in doc.ents if e.label_ in _EN_ADLAR]

    def _birlestir(self, raw_text: str, dokumanlar: list,
                   kume: str = VARSAYILAN_KURAL, baslar: list[int] | None = None,
                   ner: bool = False) -> ProcessedText:
        """Parça ``Doc``'larını tek ``ProcessedText``te toplar."""
        surface: list[str] = []
        pos: list[tuple[str, str]] = []
        morph: list[tuple[str, str]] = []
        cumleler: list[tuple[str, ...]] = []
        lemma: list[str] = []
        dep: list[tuple] = []
        adlar: list[Entity] = []
        baslar = baslar if baslar is not None else [0] * len(dokumanlar)
        adli = self.lang == "tr" or ner

        for doc, bas in zip(dokumanlar, baslar, strict=True):
            s, p, m, c, lm, d = self._tokens_from_doc(doc, self.lang)
            if self.lang == "tr":
                p = self._ozel_adlar(doc, p)
            if adli:
                adlar += self._parca_adlari(doc, bas)
            surface += s
            pos += p
            morph += m
            cumleler += c
            lemma += lm
            dep += d

        morfemler: tuple[tuple[Morpheme, ...], ...] = ()
        kokler: tuple[tuple[str, ...], ...] = ()
        govdeler: tuple[tuple[tuple[str, bool], ...], ...] = ()
        tabanlar: tuple[tuple[str, ...], ...] = ()
        lemmalar: tuple[tuple[tuple[str, str, bool], ...], ...] = ()
        kismi: tuple[bool, ...] = ()
        if self.lang == "tr":
            # İngilizcede morpheme_lists boş (K11), lemma spaCy'nin.
            (morfemler, lemma, kokler, govdeler, tabanlar, lemmalar,
             kismi) = self._akana(surface, pos, raw_text, kume)

        return ProcessedText(
            raw_text=raw_text,
            surface_tokens=tuple(surface),
            lemma_tokens=tuple(lemma),
            pos_data=tuple(pos),
            sentences_as_tokens=tuple(cumleler),
            morpheme_lists=morfemler,
            morph_tags=tuple(morph),
            lang=self.lang,
            dep_data=tuple(dep),
            inflected_roots=kokler,
            analysis_stems=govdeler,
            reduplication_bases=tabanlar,
            analysis_lemmas=lemmalar,
            partial_reduplications=kismi,
            entities=tuple(adlar) if adli else None,
        )

    def process(self, text: str, show_progress: bool = False,
                kume: str = VARSAYILAN_KURAL, ner: bool = False) -> ProcessedText:
        """Tek metni işler. ``kume``: Akana'ya giden tümcelerin kuralı
        (``units.sentences.SENTENCE_RULES``; ``FeatureParams.sentence_rule``). ``ner``: İngilizcede
        spaCy'nin ad tanıyıcısı çalışsın mı (ad öznitelikleri; Türkçede adlar her zaman Akana'dan).

        Uzun metin ``_DEFAULT_CHUNK_CHARS`` sınırında cümle sınırından
        parçalanır, parçalar ayrı ayrı işlenip tek çıktıda birleştirilir. Önce anlam
        taşımayan görünmez karakterler silinir (yumuşak tire, sıfır genişlikli boşluk;
        ``alphabet._gorunmezleri_sil``, 2026-11-29, Efe), sonra ayrı kayıtlı harf ve işaretler
        birleştirilir (``alphabet._harfleri_birlestir``).
        """
        self._ensure_loaded()
        assert self._nlp is not None                   # _ensure_loaded doldurdu
        text = _harfleri_birlestir(_gorunmezleri_sil(text))

        parcalar = _split_chunks(text, _DEFAULT_CHUNK_CHARS) if text.strip() else []
        # Parçalar metinde sırayla durur (yalnız boşluktan oluşanlar atılır): başlangıçları sırayla
        # aranarak bulunur; ad konumları bütün metne göre olsun diye (2026-12-23, Efe).
        baslar, konum = [], 0
        for parca in parcalar:
            konum = text.index(parca, konum)
            baslar.append(konum)
            konum += len(parca)
        ner_acik = "ner" in self._nlp.pipe_names
        if ner and not ner_acik and "ner" in self._nlp.disabled:
            self._nlp.enable_pipe("ner")
            ner_acik = True
        kapali = ["ner"] if ner_acik and not ner else []
        dokumanlar = []
        for i, parca in enumerate(parcalar, 1):
            if show_progress:
                print(f"  chunk {i}/{len(parcalar)}", flush=True)
            dokumanlar.append(self._nlp(parca, disable=kapali))

        return self._birlestir(text, dokumanlar, kume, baslar, ner)
