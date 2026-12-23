"""Akana morfolojik çözümleyici arka ucu (2026-11-10, Efe).

Akana (``altaidevorg/akana``, Rust çekirdek + Python bağlantısı, MIT/Apache-2.0)
Zemberek'in morfotaktiğini taşıyor. Akana burada **tokenizasyon yapmaz**: hazır türceleri
alır, türce sınırlarını spaCy belirler.

Üç işi var: ``morpheme_lists`` (``morphological_akana`` grubunun anahtarları), Türkçe
``lemma_tokens`` ve özel ad aralıkları (``proper_noun_spans``; Akana'nın ad tanıyıcısı).

**Seçim (0.4.0, Efe, 2026-11-24):** Akana'nın belirsizlik gidericisi
(``akana.Disambiguator``) her sözcüğün çözümlemesini **tümcesinin içinde** seçer.
Giderici ağaç bankalarından elde edilmiş sıklık puanına ve yakın sözcüklere bakan birkaç
sınırlı kurala dayanır (ilgi–iyelik uyumu, ilgecin istediği durum, hafif eylemler,
belirleyiciler; Akana README): ``Yüz kişi geldi`` → *yüz* sayı, tek başına çözümlenince
ilk çözümleme ad. Öğrenilmiş bir dil modeli yok. Tümceler aracın tümce kuralından gelir
(``Preprocessor._akana``). Seçilen çözümleme her zaman ``Morphology.analyze``'ın
adaylarından biridir; aynı sürümde aynı girdi her zaman aynı sonucu verir. Gerekçe UD ağaç
bankası sınamaları (sözlükbirim ve sözcük türü uyumu ilk çözümlemeden biraz daha iyi), TOMA
değil.
"""

from __future__ import annotations

import re

import akana

from ..alphabet import _kucuk_harf
from ..exceptions import LinguisticFeaturesError
from ..units.ozel_adlar import ozel_ad_araliklari
from ..units.pekistirme import pekistirme_tabani
from ..units.stems import govde as _govde
from ..units.stems import govde_turleri, govde_turu
from .preprocess import Morpheme

Analysis = tuple[tuple[Morpheme, ...], str]       # (morfemler, sözlükbirim)

__all__ = ["AkanaBackend"]

# Çözümsüz sözcüğün lemma yedeği kesmeden önceki kısım; düz ve eğri kesme. Akana eğri
# kesmeyi düz kesmeyle aynı çözümlüyor, sözcük ona çevrilmeden verilir.
_KESME = re.compile("['’‘]")

# Akana'nın çözümleme dizesi: "[sözlükbirim:Tür(,AltTür)] kök:Tür+ek:Etiket|ek:Etiket→Tür+…"
_BASLIK = re.compile(r"^\[(.+):([A-Za-z]+)(?:,([A-Za-z]+))?\] (.*)$")


def _oge(s: str) -> tuple[str, str]:
    """``'li:With'`` → ``('li', 'With')``; ``'A3sg'`` → ``('', 'A3sg')``."""
    if ":" in s:
        yuzey, etiket = s.rsplit(":", 1)
        return yuzey, etiket
    return "", s


def _morfemler(govde: str) -> tuple[Morpheme, ...]:
    """Çözümleme gövdesi → ``(etiket, yüzey, türetimsel_mi)`` üçlüleri.

    Türetme sınırı (``|``) sonrası: türetme eki ``(etiket, yüzey, True)``, ardından
    yeni tür ``(Tür, '', False)``. ``merkez:Noun+A3sg|li:With→Adj`` →
    ``Noun/merkez, A3sg, With/li (türetimsel), Adj``.
    """
    out: list[Morpheme] = []
    for i, kume in enumerate(govde.split("|")):
        parcalar = kume.split("+")
        if i == 0:
            yuzey, etiket = _oge(parcalar[0])
            out.append((etiket, yuzey, False))
        else:
            tureten, tur = parcalar[0].split("→")
            yuzey, etiket = _oge(tureten)
            out += [(etiket, yuzey, True), (tur, "", False)]
        for p in parcalar[1:]:
            yuzey, etiket = _oge(p)
            out.append((etiket, yuzey, False))
    return tuple(out)


def _dictionary_lemma(lemma: str, primary_pos: str) -> str:
    """Sözlük maddesi → lemma: fiilde mastar eki atılır (``gelmek`` → ``gel``)."""
    if primary_pos == "Verb" and lemma.endswith(("mak", "mek")):
        return lemma[:-3]
    return lemma


def _cevir(cozumleme: dict) -> Analysis:
    m = _BASLIK.match(cozumleme["analysis"])
    if m is None:
        raise LinguisticFeaturesError(
            f"Unexpected Akana analysis format: {cozumleme['analysis']!r}.\n"
            "Required: akana==0.12.0 — check the installed version."
        )
    lemma, tur, _alt, govde = m.groups()
    morfemler = _morfemler(govde)
    return morfemler, _govde(morfemler, _dictionary_lemma(lemma, tur), lemma)[0]


# Kalıplaşmış tek parça çözümleme türleri: Akana ``içinde``'yi ``içinde:Adv`` diye verir.
_KALIPLASMIS = frozenset({"Adv", "Postp", "Det", "Pron", "Conj"})
# Yalnız sıfat ve belirteç pekişir (Stachowski 2014 s.134; KL, 6. kural).
_PEKISEN = frozenset({"Adj", "Adv"})
# Kalıplaşmış biçimin çekimli okuması bu türlerden birinin kökünde aranır.
_CEKIMLI_KOK_TURU = frozenset({"Noun", "Adj", "Pron", "Adv"})


class AkanaBackend:
    """Tümce → türce başına kök ve ekler, Akana'nın belirsizlik gidericisiyle."""

    def __init__(self) -> None:
        self._secici: akana.Disambiguator | None = None
        self._morfoloji: akana.Morphology | None = None
        self._cozumleme_onbellek: dict[str, tuple[Analysis, ...]] = {}

    def _ensure_loaded(self) -> None:
        if self._secici is None:
            self._secici = akana.Disambiguator()
            # Sürüm duman testi: çözümleme dizesinin biçimi sürümler arasında değişebilir.
            ornek = self._secici.disambiguate(["kitap"])
            if not ornek or "analysis" not in ornek[0]:
                raise LinguisticFeaturesError(
                    "The installed akana version does not expose the expected API.\n"
                    "Required: akana==0.12.0 — check the installed version."
                )
            _cevir(ornek[0])

    def analyze_sentence(self, tokens: list[str]) -> list[tuple[tuple[Morpheme, ...], str]]:
        """Bir tümcenin sözcükleri için ``(morfemler, lemma)``, belirsizlik gidericisiyle.

        ``tokens`` bir tümcenin türceleri (boşluksuz). Morfemler ``(etiket, yüzey_ek,
        türetimsel_mi)`` üçlüleri; ilki kök, **etiket pozisyon 0'da**. Çözümlenemeyen türcede
        (noktalama dahil) boş demet değil ``(("Unk", türce, False),)``: ``akana_agglutination_depth``
        sözcük başına morfem sayıyor, kök etiketi ``Unk`` sözcüğü paydadan çıkarır
        (``_KELIME_DISI_KOK``). Lemma: gövde (``units.stems.govde``; ``gazetecilerin`` →
        ``gazeteci``); büyük/küçük harf korunur (küçük harfe çeviren çağıran), fiilde mastar
        ekisiz, şapka kalır (``millî``); çözümsüz sözcükte kesmeden önceki kısım.
        """
        if not tokens:
            return []
        self._ensure_loaded()
        assert self._secici is not None                # _ensure_loaded doldurdu
        secilen = self._secici.disambiguate(list(tokens))
        if len(secilen) != len(tokens):
            raise LinguisticFeaturesError(
                f"Akana's disambiguator returned {len(secilen)} readings for "
                f"{len(tokens)} tokens.\n"
                "Required: akana==0.12.0 — check the installed version."
            )
        out: list[tuple[tuple[Morpheme, ...], str]] = []
        for tok, c in zip(tokens, secilen, strict=True):
            if c.get("primary_pos") == "Unk":
                # Morphology.analyze bu türcelere hiç çözümleme vermiyor; aynı biçim.
                out.append(((("Unk", tok, False),), _KESME.split(tok, maxsplit=1)[0] or tok))
            else:
                out.append(_cevir(c))
        return out

    def inflected_roots(self, tokens: list[str],
                        analyses: list[tuple[tuple[Morpheme, ...], str]]) -> list[tuple[str, ...]]:
        """Kalıplaşmış tek parça çözümlenen türcenin çekimli okumalarının kökleri.

        Akana ``içinde``, ``sırasında``, ``dünyada`` gibi biçimleri tek parça belirteç ya da
        ilgeç olarak çözümler; sözlükbirimi biçimin kendisidir. Aynı biçimin yalnız çekim eki
        taşıyan öteki okumalarının kökleri döner (``içinde`` → ``iç``): Kalyoncu'nun 2. kuralı
        listedeki sözcüğün çekimli hâlini liste içi sayar (KL, 2026-12-01, Efe). Yapım ekli
        okuma alınmaz; yapım ekli türevleri ``analysis_stems`` verir. Öteki türcelerde boş
        demet. ``analyses`` ``analyze_sentence``'in çıktısıdır.
        """
        self._ensure_loaded()
        if self._morfoloji is None:
            self._morfoloji = akana.Morphology()
        out: list[tuple[str, ...]] = []
        for tok, (morfemler, lemma) in zip(tokens, analyses, strict=True):
            kucuk = _kucuk_harf(tok, "tr")
            if morfemler[0][0] not in _KALIPLASMIS or _kucuk_harf(lemma, "tr") != kucuk:
                out.append(())
                continue
            kokler: list[str] = []
            for okuma in self._morfoloji.analyze(tok):
                kok = _kucuk_harf(okuma["root"], "tr")
                if kok == kucuk or okuma.get("primary_pos") not in _CEKIMLI_KOK_TURU:
                    continue
                if any(turetim for _, _, turetim in _cevir(okuma)[0][1:]):
                    continue
                if kok not in kokler:
                    kokler.append(kok)
            out.append(tuple(kokler))
        return out

    def analysis_stems(self, tokens: list[str],
                       analyses: list[tuple[tuple[Morpheme, ...], str]]
                       ) -> list[tuple[tuple[str, bool], ...]]:
        """Türcenin Akana'daki bütün çözümlemelerinin gövdeleri ve fiil olup olmadıkları.

        Her çözümlemeden sözlük maddesi, ara gövdeler ve son gövde alınır (``gazetecilik`` →
        ``gazete``, ``gazeteci``, ``gazetecilik``; ``units.stems.govde_turleri``). Seçilen
        çözümleme de içindedir, ``Unk`` olsa da öbür çözümlemelere bakılır. Yalnız KL'nin liste
        denetimi kullanır: Kalyoncu'nun 2. ve 3. kuralı (2026-12-23, Efe). Harfsiz türcede boş
        demet. ``analyses`` ``analyze_sentence``'in çıktısıdır.
        """
        self._ensure_loaded()
        if self._morfoloji is None:
            self._morfoloji = akana.Morphology()
        out: list[tuple[tuple[str, bool], ...]] = []
        for tok, (morfemler, lemma) in zip(tokens, analyses, strict=True):
            if not any(c.isalpha() for c in tok):
                out.append(())
                continue
            govdeler = dict.fromkeys(govde_turleri(morfemler, _kucuk_harf(lemma, "tr")))
            govdeler.update(dict.fromkeys(self._tum_govdeler(tok)))
            out.append(tuple(govdeler))
        return out

    def _cozumlemeler(self, tok: str) -> tuple[Analysis, ...]:
        """``tok``'un Akana'daki bütün çözümlemeleri ``(morfemler, gövde)``, sözcük biçimine
        göre önbellekli."""
        bulunan = self._cozumleme_onbellek.get(tok)
        if bulunan is None:
            if self._morfoloji is None:
                self._morfoloji = akana.Morphology()
            bulunan = tuple(_cevir(okuma) for okuma in self._morfoloji.analyze(tok))
            if len(self._cozumleme_onbellek) < 100_000:
                self._cozumleme_onbellek[tok] = bulunan
        return bulunan

    def _tum_govdeler(self, tok: str) -> tuple[tuple[str, bool], ...]:
        """``tok``'un bütün çözümlemelerinin gövdeleri."""
        govdeler: dict[tuple[str, bool], None] = {}
        for morfemler, govde in self._cozumlemeler(tok):
            govdeler.update(dict.fromkeys(
                (_kucuk_harf(g, "tr"), fiil) for g, fiil in govde_turleri(morfemler, govde)))
        return tuple(govdeler)

    def analysis_lemmas(self, tokens: list[str]) -> list[tuple[tuple[str, str, bool], ...]]:
        """Türcenin Akana'daki bütün çözümlemelerinin ``(lemma, tür, eksiz_mi)`` üçlüleri.

        Lemma aracın Türkçe lemması (sözlük maddesi + yapım ekleri), tür gövdenin Akana türü
        (``units.stems.govde_turu``). Eksiz çözümlemede kökten sonra yüzeyi olan biçimbirim yoktur
        (``el``: ``Noun+A3sg``). Tam yineleme sayımı kullanır (2026-12-24, Efe). Harfsiz türcede
        boş demet.
        """
        self._ensure_loaded()
        out: list[tuple[tuple[str, str, bool], ...]] = []
        for tok in tokens:
            if not any(c.isalpha() for c in tok):
                out.append(())
                continue
            out.append(tuple(dict.fromkeys(
                (_kucuk_harf(govde, "tr"), govde_turu(morfemler),
                 not any(yuzey for _, yuzey, _ in morfemler[1:]))
                for morfemler, govde in self._cozumlemeler(tok))))
        return out

    def partial_reduplications(self, tokens: list[str],
                               analyses: list[tuple[tuple[Morpheme, ...], str]]) -> list[bool]:
        """Türce kısmi yineleme mi (``bembeyaz``, ``sapasağlam``; 2026-12-24, Efe).

        Biçim ``units.pekistirme.pekistirme_tabani``'den, KL'nin 6. kuralıyla ortak. Akana'nın
        çözümlediği türcede seçilen çözümlemenin lemması sıfat ya da belirteç olmalı, asıl sözcüğün
        Akana'da yapım eksiz (yalın) bir sıfat ya da belirteç çözümlemesi bulunmalı: türemiş asıl
        sözcük sayılmaz (``tumturaklı`` → ``turaklı``). Akana'nın hiç çözümleyemediği türcede
        (``büsbüyük``) baş kısım atılır, kalanın en az üç harfli bir sıfat ya da belirteç lemması
        olmalı. ``analyses`` ``analyze_sentence``'in çıktısıdır.
        """
        self._ensure_loaded()
        out: list[bool] = []
        for tok, (morfemler, lemma) in zip(tokens, analyses, strict=True):
            kismi = False
            if not any(c.isalpha() for c in tok):
                pass
            elif morfemler[0][0] != "Unk":
                taban = (pekistirme_tabani(lemma) if govde_turu(morfemler) in _PEKISEN
                         else None)
                kismi = taban is not None and self._yalin_pekisen(taban)
            elif not self._cozumlemeler(tok):
                kalan = pekistirme_tabani(tok)
                kismi = kalan is not None and any(len(g) >= 3
                                                  for g in self._pekisen_govdeler(kalan))
            out.append(kismi)
        return out

    def _yalin_pekisen(self, sozcuk: str) -> bool:
        """``sozcuk``'ün yapım eksiz bir sıfat ya da belirteç çözümlemesi var mı."""
        return any(govde_turu(morfemler) in _PEKISEN and _kucuk_harf(govde, "tr") == sozcuk
                   and not any(yuzey and turetim for _, yuzey, turetim in morfemler[1:])
                   for morfemler, govde in self._cozumlemeler(sozcuk))

    def reduplication_bases(self, tokens: list[str],
                            analyses: list[tuple[tuple[Morpheme, ...], str]]
                            ) -> list[tuple[str, ...]]:
        """Pekiştirilmiş türcenin listede aranacak asıl sözcükleri (``büsbüyük`` → ``büyük``).

        Kalyoncu'nun 6. kuralı (s.72; 2026-12-24, Efe); biçim ``units.pekistirme``'den.
        Akana'nın çözümlediği türcede seçilen çözümlemenin lemmasına bakılır. Lemma sıfat ya da
        belirteç olmalı, asıl sözcüğün de Akana'da sıfat ya da belirteç çözümlemesi bulunmalı
        (``tertemizdi`` → ``tertemiz`` → ``temiz``). Akana'nın hiç çözümleyemediği türcede baş
        kısım atılır, kalan parçanın sıfat ya da belirteç olan lemmaları döner (``yapyakınımda``
        → ``yakın``). Öteki türcelerde boş demet. ``analyses`` ``analyze_sentence``'in çıktısıdır.
        """
        self._ensure_loaded()
        if self._morfoloji is None:
            self._morfoloji = akana.Morphology()
        out: list[tuple[str, ...]] = []
        for tok, (morfemler, lemma) in zip(tokens, analyses, strict=True):
            tabanlar: tuple[str, ...] = ()
            if not any(c.isalpha() for c in tok):
                pass
            elif morfemler[0][0] != "Unk":
                taban = (pekistirme_tabani(lemma) if govde_turu(morfemler) in _PEKISEN
                         else None)
                if taban is not None and any(g == taban for g in self._pekisen_govdeler(taban)):
                    tabanlar = (taban,)
            elif not self._cozumlemeler(tok):
                kalan = pekistirme_tabani(tok)
                if kalan is not None:
                    tabanlar = tuple(dict.fromkeys(self._pekisen_govdeler(kalan)))
            out.append(tabanlar)
        return out

    def _pekisen_govdeler(self, sozcuk: str) -> list[str]:
        """``sozcuk``'ün sıfat ya da belirteç olan gövdeleri, bütün çözümlemelerinden."""
        return [_kucuk_harf(govde, "tr") for morfemler, govde in self._cozumlemeler(sozcuk)
                if govde_turu(morfemler) in _PEKISEN]

    def proper_noun_spans(self, text: str) -> list[tuple[int, int]]:
        """Kişi, yer ve kurum adlarının ``text`` içindeki karakter aralıkları (0.4.0, Efe).

        Tanım ``units.ozel_adlar.ozel_ad_araliklari``ta; tümce kuralı da onu kullanır
        (2026-12-23, Efe).
        """
        return list(ozel_ad_araliklari(text))
