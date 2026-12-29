"""Tümce kuralı: aracın tümce tanımı ve okunabilirlik formüllerinin tümce sayımı.

Tümce = formüle özel işaretlerden biriyle biten dizi (``_CUMLE_SONU``). İşaretler spaCy
türcelerinden okunur, böylece ``Dr.`` tümce bitirmez. Varsayılan kural (``kural_cumleleri``)
bütün aracın tümcesidir; Akana'nın belirsizlik gidericisine giden tümceler de bunlardır.
Yalnız ``syntactic`` spaCy'nin ayrıştırıcı tümcesini kullanır.

Saf hesap; paket içinden yalnız L0'ı ve ``units``i görür.
"""

from __future__ import annotations

import re
from bisect import bisect_left, bisect_right
from functools import lru_cache

from ..alphabet import _kucuk_harf
from ..params import DEFAULT_PARAMS
from .abbreviations import (
    BITIRMEZ,
    COK_PARCALI,
    EK_EN_BITIRMEZ,
    EK_EN_BUYUK_HARF,
    EK_EN_RAKAM,
    EK_EN_ROMA,
    EK_TR_BITIRMEZ,
    EK_TR_DOGUM_OLUM,
    EK_TR_NO_EKI,
    EK_TR_OR,
    EN_BITIRMEZ,
    EN_KUCUK_HARF,
    EN_RAKAM,
    TEK_PARCALI,
)
from .ozel_adlar import ozel_ad_araliklari
from .spoken_forms import kisaltma_oku, roma_sayi
from .words import _BOS_SATIR, _MADDE_ONCESI, _sayi_tumce_sonu, strip_word_edges

__all__ = ["SENTENCE_RULES", "VARSAYILAN_KURAL", "cumle_sayisi", "kural_cumle_sayisi",
           "kural_cumleleri"]

# Formüle göre cümle bitiren işaretler.
#
# Üç nokta (2026-10-06, Efe): "..." ve tek karakterli "…" aynı işarettir (noktalama modülü de öyle
# sayıyor) ve ikisi de cümle bitirir. Eskiden "..." tokenı "." içerdiği için bitiriyordu, "…"
# bitirmiyordu; aynı metin yazım biçimine göre farklı sayılıyordu. Bu yüzden "…" her kümede var.
#
# Varsayılan cümle tanımı (2026-10-06, Efe): . ? ! … her zaman, ":" KOŞULLU. Koşullu işaret yalnız
# sonrası yeni bir cümle gibi başlıyorsa (büyük harf, tırnak, tire ya da açılış parantezi) cümle
# bitirir; küçük harf ya da rakamla sürüyorsa (liste, açıklama, 10:30) bitirmez. Gerekçe ve veri:
# tez klasörü acik-konular.md §1. ``complex``te iki nokta tümce bitirmez (``_CUMLE_KOSULLU``).
_CUMLE_SONU = {
    "complex": ".?!…",       # McLaughlin 1969; Kincaid ARI; Coleman & Liau; kaynağı kural vermeyenler
    "basic": ".?!…",            # varsayılanın işaretleri; ayrım bağlamsal kurallarda
    # Kincaid ve ark. 1975 Flesch talimatı ; ve : sayıyor ama iki noktadan sonra tam cümle gelmiyorsa
    # saymıyor. "Tam cümle" yargısının yaklaşığı koşullu ":" (büyük harf/tırnak/tire/parantez).
    "kincaid": ".?!;…",
    # Çetinkaya (2010, s.93): nokta, soru, iki nokta ve "iki parantez ( ) bitirilmiş bir
    # tümce"; parantezin içi ayrı cümle. Ünlem listede yok ama "dilbilgisel olarak bağımsız
    # her birim tümcedir" ölçütüne girer (2026-09-17, Efe). Kaynak ":" için koşul koymuyor.
    "cetinkaya": ".?!:()…",
    # Anderson (1983) s.495, Rix yönergesi: nokta, soru, ünlem, iki nokta ya da noktalı virgül
    # tümce bitirir; iki nokta koşulsuz. Üç nokta noktalardan oluştuğu için tam durak sayılır.
    "anderson": ".?!:;…",
}
# Koşullu cümle bitiren işaretler (kümenin kendi işaretlerine ek). ``basic`` okunabilirlik
# kaynaklarının tümcesini izler: büyük harf, tırnak, çizgi ya da açılış ayracıyla süren iki nokta
# tümceyi bitirir (Kincaid vd. 1975, Çetinkaya 2010, Kalyoncu 2025; TOMA uzmanı da böyle sayar).
# ``complex`` dilbilgisel tümceyi izler: iki noktadan sonraki bölüm ana tümcenin açıkladığı ya da
# aktardığı sözdür, iki nokta virgül gibi tümce bitirmez (``Şöyle konuştu: Buradaki görüşmeler…``
# tek tümce; 2026-12-16, Efe). UD Turkish-IMST de iki noktada bölmez.
_CUMLE_KOSULLU = {"complex": "", "basic": ":", "kincaid": ":", "cetinkaya": "",
                  "anderson": ""}
# Doğrudan konuşma istisnasını uygulayan kurallar: Anderson (1983) s.495 ``"Where?" he asked.``
# ve ``"Go!" he ordered.`` dizilerini tek tümce sayar (2026-12-05, Efe).
_DOGRUDAN_KONUSMA = {"complex": False, "basic": False, "kincaid": False, "cetinkaya": False,
                     "anderson": True}
# Küçük harf tümceyi sürdürür (2026-12-09, Efe): tümce büyük harfle başlar, bu yüzden ``? ! …``tan
# sonra küçük harfli sözcük gelirse tümce bitmez, tırnak olsun olmasın (``Geliyor musun? diye
# sordu.``); ``.``tan sonra yalnız araya kapanış tırnağı girmişse bitmez (``"Yarın gelirim."
# dedi.``). Tırnaksız ``.`` + küçük harf tümce içi bir yapı değil, bu yüzden orada tümce biter.
# Yalnız ``complex`` kuralında; ``basic`` küçük harfe bakmaz, formül kuralları kaynaklarının
# tanımında kalır (Anderson'ın kendi doğrudan konuşma kuralı var). Köşe yazılarında ve UD ağaç
# bankalarında ölçüldü (denetim sistemi, depo dışında).
_KUCUK_HARF_SURER = {"complex": True, "basic": False, "kincaid": False, "cetinkaya": False,
                     "anderson": False}
# Paragraf sonu tümce sonudur (2026-12-09, Efe): boş satırdan önceki paragraf işaretsiz bitse de
# (ara başlık, imza) tümce orada biter. İstisnaları ``_paragraf_suruyor``da (iki nokta ya da
# virgül, harf + küçük harf). İki genel kuralda (``basic``e 2026-12-17'de eklendi, Efe); formül
# kuralları yalnız işarete bakar.
_PARAGRAF_BITIRIR = {"complex": True, "basic": True, "kincaid": False, "cetinkaya": False,
                     "anderson": False}
# Ayraçta yalnız işaret varsa tümce bitmez (2026-12-15; 2026-12-17, Efe): ``önemli(!) adamları``,
# ``Postmodern(!?) bir yorum``, ``bu iş (?) bitti``, ``(...)``; yazarın şaşkınlığını, kuşkusunu ya da
# atlanan bir bölümü gösterir; tek nokta ``(.)`` da (2026-12-17, Efe). Ardından satır sonu gelirse
# biter. Türkçede ardından aynı satırda, arada boşlukla, büyük harfle başlayan bir sözcük gelirse de
# biter (``Ne güzel (!) Aferin size.`` → 2; sözcükten önce açılış tırnağı olabilir; 2026-12-23,
# Efe). İki istisnada sürer: ayraç alıntının ya da satırın başındaysa ya da hemen önünde virgül,
# noktalı virgül, iki nokta, çizgi ya da nokta varsa; büyük harfli sözcük Akana'nın ad tanıyıcısına
# göre kişi, yer ya da kurum adıysa (``tüccarı (!) Adnan Kaşıkçı geldi`` → 1; ``ozel_adlar``). Beş
# derlemden okunan 463 yerde araçla ölçülen doğru sayısı eski kuralda 149, bu kuralla ``basic``te
# 339, ``complex``te 309. İngilizcede ardından gelen büyük harf tümceyi bitirmez (Akana Türkçe
# bir model). Ayraçtan sonra işaret gelirse karar o işaretindir (nokta bitirir, virgül sürdürür).
# Yalnız aynı satırda ve en çok 80 sözcük içinde kapanan ayraç sayılır; kapanmayan ayraç hiçbir
# şeyi etkilemez (``_ayrac_haritasi``). İki genel kuralda; formül kuralları işareti işaret olarak
# sayar (Çetinkaya'da ayraç zaten tümce bitirir).
_AYRAC_ISARETI = {"complex": True, "basic": True, "kincaid": False, "cetinkaya": False,
                  "anderson": False}
# Ayraçta sözcük varsa içindeki hiçbir işaret tümce bitirmez (2026-12-17, Efe). Ayraç tümce bitiren
# işaretle kapanıp ardından büyük harfle başlayan sözcük gelirse tümce ayraçtan sonra biter
# (``_ayracta_surer``; TDK Yazım Kuralları, Noktalama İşaretleri'ndeki iki örnek). Yalnız
# ``complex``te: ``basic`` okunabilirlik alanyazınına uyar ve ayraçtaki tümceyi ayrı sayar
# (Kalyoncu 2025 s.xii, "ara cümle olarak belirtilmiş, kendi anlam bütünlüğü olan cümleler").
_AYRAC_TUMCESI = {"complex": True, "basic": False, "kincaid": False, "cetinkaya": False,
                  "anderson": False}
# Çok tümceli alıntı tek tümcedir (2026-12-15, Efe): çift tırnak içindeki iç sınırlar kalkar, iki
# durumda. Kapanış tırnağından sonra tümce küçük harfle (ya da virgülle) sürüyorsa alıntı o tümcenin
# parçasıdır (``"Geldim. Gördüm." dedi.`` → 1). Alıntı iki noktadan hemen sonra açılıyorsa alıntının
# bütünü girişle birlikte bir tümcedir (``Ali şöyle dedi: "Geldim. Gördüm."`` → 1; iki nokta
# ``complex``te tümce bitirmez, 2026-12-16). Alıntının
# kapanışı aynı paragrafta bulunmazsa sınırlar kalır. Köşe yazılarında denetlendi: TR işaretle biten
# alıntı 266 yerin 265'i, işaretsiz biten (``"…" dedi``) 100 örneğin 99'u, iki noktalı 100 örneğin 99'u;
# EN 155 yerin hepsi doğru. Yanlışlar kaynaktaki tırnak hatası ya da eke yapışan tırnaktı (ikincisi
# ``_cift_kapanis``ta düzeltildi). Uzun blok alıntılar tek tümce olur. Yalnız ``complex``
# kuralında.
_ALINTI_TEK_TUMCE = {"complex": True, "basic": False, "kincaid": False, "cetinkaya": False,
                     "anderson": False}
# Tümce boşlukta biter (2026-12-16, Efe): iki sözcüğün arasına boşluksuz düşen işaret tümce
# bitirmez (``geldi.Sonra``), boşluksuz birim tek sözcüktür. Boşluğu unutulmuş tümce sonunu
# ayırmak yazım yanlışını düzeltmek olur; araç yazım yanlışı düzeltmez. Genel kuralların ikisinde
# de açık; formül kuralları kaynaklarının işaret tanımında kalır.
_BOSLUKTA_BITER = {"complex": True, "basic": True, "kincaid": False, "cetinkaya": False,
                   "anderson": False}
# Yeni derlemlerden eklenen kısaltmalar (2026-12-23, Efe): ``abbreviations``'daki ``EK_`` kümeleri
# ve ``ör.``, ``no. lu``, ``d.``/``ö.`` bağlam kuralları (``_tr_ek_suruyor``,
# ``_ingilizce_kisaltma_suruyor``). Yalnız genel kurallarda; formül kuralları kısaltmaları eskisi
# gibi sayar.
_KISALTMA_EKI = {"complex": True, "basic": True, "kincaid": False, "cetinkaya": False,
                 "anderson": False}
# Kullanıcının seçebildiği genel tümce kuralları (``FeatureParams.sentence_rule``; 2026-12-15, Efe): adı
# yukarıdaki sözlüklerin anahtarıyla aynı. İkisi temel noktalama ve yazım kurallarını paylaşır: ``. ? ! …``,
# kısaltma ve sayı korumaları; boş satır tümceyi bitirir (``_PARAGRAF_BITIRIR``), ayraçta yalnız
# işaret varsa tümce bitmez (``_AYRAC_ISARETI``). ``basic``te iki nokta koşullu biter; ``complex``te
# hiç bitirmez (``_CUMLE_KOSULLU``). ``complex`` bunların üstüne derlemde çoğunlukla doğru, bilinen
# küçük bedeli olan üç bağlamsal kural ekler: küçük harf tümceyi sürdürür (``_KUCUK_HARF_SURER``),
# ayraçtaki tümce ayrı tümce değildir (``_AYRAC_TUMCESI``), çok tümceli alıntı tek tümcedir
# (``_ALINTI_TEK_TUMCE``).
# TOMA'nın 57 metninde uzman tümce sayısıyla ``complex`` 33, ``basic`` 38 metinde birebir; UD
# Turkish-IMST'nin 169 belgesinde ``complex`` 138, ``basic`` 117 (2026-12-16, Efe). Boş satır ve
# ayraç kuralları (2026-12-17) TOMA'yı değiştirmedi; IMST'de iki kuralda da birebir belge sayısını
# birer azalttı (denetim sisteminin sözcük ayırıcısıyla ölçüldü).
# Formüllerin kendi kuralları (``kincaid``, ``cetinkaya``, ``anderson``) seçimden etkilenmez.
SENTENCE_RULES = {"complex": "complex", "basic": "basic"}
# İç işlevlerin varsayılan kuralı: ``FeatureParams``'ın varsayılanı (``basic``). Varsayılan tek yerde,
# ``params.py``'de durur (2026-12-15, Efe).
VARSAYILAN_KURAL = SENTENCE_RULES[DEFAULT_PARAMS.sentence_rule]
_KAPANAN_TIRNAK = "\"”’'»"
# Bütün tırnaklar, açılış ve kapanış (ayraçtan sonra atlananlar).
_TIRNAKLAR = "\"'“”‘’«»‹›"
# Yönü yazımından anlaşılmayan tırnaklar. Yönleri metindeki boşluktan çıkarılır
# (``duz_tirnak_acilislari``); metin verilmezse kapanış sayılırlar.
_DUZ_TIRNAK = frozenset({'"', "'", "''"})

# Koşullu işaretten sonra yeni cümleyi gösteren açılış karakterleri (büyük harf ayrıca denetlenir).
_YENI_CUMLE_ACILIS = "\"'“”‘’«»‹›—–-(["
# Yalnız açılış olduğu kesin olanlar: cümle sınırından sonra sonraki cümleye geçerler.
_ACILIS_ONLY = "“‘«‹([—–-"
# Reference abbreviations point at what follows ("bkz. Ek 2"), so their dot never ends a
# sentence, even before a capital (2026-11-26, Efe). "bk." and "bknz." spell the same word.
_REFERENCE_ABBREVIATIONS = frozenset({"bkz", "bk", "bknz"})
# After an opening quote or bracket spaCy splits a Turkish ordinal into number and dot
# (``(III. Selim``, ``"1. Şube``); unsplit (``III.``) it is one token. The split dot gets the
# same decision as the unsplit token, so ``(10. madde)`` is not a sentence end (2026-12-05).
_BEFORE_SPLIT_ORDINAL = "\"“«‘'(["


def _kucuk_harfli_kisaltma(token: str) -> bool:
    """A token spaCy kept together with its dot (``vb.``, ``dk.``) that starts lower case.

    Turkish writes titles, addresses and company types with a capital (``Dr.``, ``Cad.``,
    ``Ltd.``): they lead into the name after them and never end a sentence. A lower-case
    abbreviation can close a sentence, so it ends one when a capital follows (2026-11-26, Efe).
    """
    return (len(token) > 1 and token.endswith(".") and token[0].islower()
            and any(c.isalpha() for c in token)
            and _kucuk_harf(token.rstrip("."), "tr") not in _REFERENCE_ABBREVIATIONS)


def _isaret_mi(token: str) -> bool:
    return bool(token) and not any(c.isalnum() for c in token)


def _baslik_harfli(token: str) -> bool:
    return token[:1].isupper()


def _geri(sozcukler: list[str], n: int) -> str:
    """Sondan ``n``. sözcük; yoksa boş dizgi."""
    return sozcukler[-n] if len(sozcukler) >= n else ""


def _sonraki_sozcuk(surface_tokens: list[str], i: int) -> str | None:
    """``i``'den sonraki ilk işaret olmayan token; yoksa None. Listeyi kopyalamadan bakar."""
    for j in range(i + 1, len(surface_tokens)):
        if not _isaret_mi(surface_tokens[j]):
            return surface_tokens[j]
    return None


def _yeni_cumle_basliyor(ilk: str | None) -> bool:
    """İşaretten sonra gelen token (``ilk``) yeni bir cümle gibi mi başlıyor?

    İlk token büyük harfle başlıyorsa ya da bir tırnak, tire, açılış parantezi ise evet; küçük harf
    ya da rakamla başlıyorsa hayır; metin bitiyorsa evet (son cümle zaten ayrı sayılır).

    İşaret sözcüğe bitişikse de ilk karaktere bakılır (2026-10-26, Efe): spaCy ``: -Bence``'yi
    ``-Bence`` diye tek token tutar; belgedeki kurala göre tire cümle bitirir.
    """
    if ilk is None:
        return True
    if ilk[0] in _YENI_CUMLE_ACILIS:
        return True
    if _isaret_mi(ilk):
        return False
    return ilk[0].isupper()


def _liste_numarasi(surface_tokens: list[str], i: int, isaretler: str) -> bool:
    """The dot at ``i`` follows a list number: ``scars. 2. Obama``, ``including: 1. Go``.

    spaCy splits English ``2.`` into the number and ``.``; without this the number would be a
    sentence of its own or join the sentence before. A number right after a sentence end or
    ``:`` opens the next sentence, as Turkish ``2.`` (one token) does. In 1,485 English columns
    17 of the 18 numbers in this place were list numbers (2026-11-29, Efe).

    Letters and Roman numerals are not list markers (2026-11-30, Efe): in the Turkish and
    English columns none of them was a list in this place (the five Turkish cases were the
    glossary abbreviation ``i.``), and a one-letter word would lose its sentence end
    (``Cevap tek: o. Başka yok.``).
    """
    if i == 0 or not surface_tokens[i - 1].isdecimal():
        return False
    if i == 1:
        return True
    once = surface_tokens[i - 2]
    return _isaret_mi(once) and any(c in isaretler or c == ":" for c in once)


def _dogrudan_konusma_suruyor(surface_tokens: list[str], i: int) -> bool:
    """``. ? ! …`` inside a closing quote, then a lowercase word: the direct speech goes on and
    the sentence does not end (``"Where?" he asked.``, Anderson 1983 p.495). A capital after the
    quote still ends it: a name (``"Where?" Tom asked.``) cannot be told from a new sentence."""
    token = surface_tokens[i]
    if not any(c in ".?!…" for c in token):
        return False
    tirnak = any(c in _KAPANAN_TIRNAK for c in token)
    j = i + 1
    while j < len(surface_tokens) and surface_tokens[j] and all(
            c in _KAPANAN_TIRNAK for c in surface_tokens[j]):
        tirnak = True
        j += 1
    if not tirnak or j >= len(surface_tokens):
        return False
    ilk = surface_tokens[j][:1]
    return ilk.isalpha() and ilk.islower()


def duz_tirnak_acilislari(metin: str, surface_tokens: list[str]) -> frozenset[int]:
    """Açılış tırnağı olan düz tırnak tokenlarının indeksleri (2026-12-09, Efe).

    Düz ``"`` ve ``'`` hem açar hem kapar. Önünde boşluk (ya da metnin başı) olup arkasında
    boşluk olmayan düz tırnak açılıştır: ``dedi. "Gel`` (köşe yazılarındaki tırnakların çoğu düz;
    taşınan 75 örneğin 75'inde yön doğruydu). Metindeki tırnaklar değiştirilmez, yalnız hangi
    tümceye ait oldukları belirlenir. Tokenlar metinde sırayla bulunamazsa boş küme: tırnaklar
    bugünkü gibi kapanış sayılır.
    """
    return _metin_bilgisi(metin, surface_tokens)[0]


def _token_baslari(metin: str, surface_tokens: list[str]) -> list[int] | None:
    """Her tokenın ``metin`` içindeki başlangıcı; tokenlar sırayla aranır. Bulunamayan token
    varsa None. ``_metin_bilgisi`` ve ad aralıkları (``_ad_tokenlari``) aynı konumları kullanır."""
    baslar: list[int] = []
    konum = 0
    for token in surface_tokens:
        bas = metin.find(token, konum)
        if bas < 0:
            return None
        baslar.append(bas)
        konum = bas + len(token)
    return baslar


def _metin_bilgisi(metin: str, surface_tokens: list[str]
                   ) -> tuple[frozenset[int], frozenset[int], frozenset[int], frozenset[int]]:
    """Tokenların metindeki yerinden dört bilgi: açılış tırnağı olan düz tırnakların indeksleri,
    ardından boş satır (paragraf sınırı) gelen tokenların indeksleri, ardından satır sonu
    (boş satır da) gelen tokenların indeksleri ve sonraki tokena boşluksuz bitişik tokenların
    indeksleri. Tokenlar metinde sırayla bulunamazsa dördü de boş küme."""
    acilis: list[int] = []
    paragraf: list[int] = []
    satir: list[int] = []
    bitisik: list[int] = []
    baslar = _token_baslari(metin, surface_tokens)
    if baslar is None:
        return frozenset(), frozenset(), frozenset(), frozenset()
    onceki_son = None
    for i, (token, bas) in enumerate(zip(surface_tokens, baslar, strict=True)):
        son = bas + len(token)
        if onceki_son is not None and _BOS_SATIR.search(metin, onceki_son, bas):
            paragraf.append(i - 1)
        if onceki_son is not None and "\n" in metin[onceki_son:bas]:
            satir.append(i - 1)
        if onceki_son is not None and not any(c.isspace() for c in metin[onceki_son:bas]):
            bitisik.append(i - 1)
        onceki_son = son
        if token in _DUZ_TIRNAK:
            once = bas == 0 or metin[bas - 1].isspace()
            sonra = son == len(metin) or metin[son].isspace()
            if once and not sonra:
                acilis.append(i)
    return frozenset(acilis), frozenset(paragraf), frozenset(satir), frozenset(bitisik)


def _bosluksuz_sinirlar(surface_tokens: list[str], sinirlar: list[int],
                        bitisik: frozenset[int]) -> set[int]:
    """Bir boşluk biriminin içine düşen sınırlar (``_BOSLUKTA_BITER``; 2026-12-16, Efe).

    Sınırdan önceki son sözcük tokenıyla sonraki ilk sözcük tokenı arasında boşluk yoksa
    (``bitisik``, ``_metin_bilgisi``) ikisi aynı birimdedir ve sınır kalkar: ``geldi.Sonra``,
    ``geldi."Sonra``. Sınırın bir yanında sözcük yoksa sınır kalır."""
    sozcukler = [i for i, t in enumerate(surface_tokens) if any(c.isalnum() for c in t)]
    kalkan: set[int] = set()
    for b in sinirlar:
        k = bisect_right(sozcukler, b)
        if 0 < k < len(sozcukler) and all(
                x in bitisik for x in range(sozcukler[k - 1], sozcukler[k])):
            kalkan.add(b)
    return kalkan


# Ayraç en çok bu kadar sözcük içinde kapanmalı (2026-12-17, Efe). Satır sonu olmayan metinde (UD
# belgeleri, tek satırlık romanlar) kapanmayan bir ayraç çok ileride başka bir kapanışla eşleşip
# yüzlerce tümceyi birleştiriyordu.
_AYRAC_EN_COK_SOZCUK = 80


def _ayrac_haritasi(surface_tokens: list[str], satirlar: frozenset[int],
                    paragraflar: frozenset[int]) -> dict[int, tuple[int, int, bool]]:
    """Aynı satırda kapanan ayraçların içindeki tokenlar: indeks → (açılış, kapanış, ayraçta
    sözcük var mı). İç içe ayraçta en içteki geçerlidir (``_AYRAC_ISARETI``, ``_AYRAC_TUMCESI``;
    2026-12-17, Efe).

    Ayraç ``(`` ile açılır, ``)`` ile kapanır. Eşi olmayan kapanış ayraç sayılmaz (``1)`` gibi
    liste işaretleri). Kapanmayan, başka satırda ya da ``_AYRAC_EN_COK_SOZCUK``tan çok sözcük
    sonra kapanan ayraç hiçbir şeyi etkilemez: metin ayraç yokmuş gibi işlenir. Açık ayraçlar
    paragraf sonunda unutulur."""
    yigin: list[int] = []
    harita: dict[int, tuple[int, int, bool]] = {}
    for i, token in enumerate(surface_tokens):
        if token == "(":
            yigin.append(i)
        elif token == ")" and yigin:
            k = yigin.pop()
            sozcuk = sum(1 for t in surface_tokens[k + 1:i] if any(c.isalnum() for c in t))
            if sozcuk <= _AYRAC_EN_COK_SOZCUK and not any(x in satirlar for x in range(k, i)):
                for x in range(k + 1, i):
                    harita.setdefault(x, (k, i, sozcuk > 0))
        if i in paragraflar:
            yigin = []
    return harita


def _isaret_ayraci(surface_tokens: list[str], k: int, j: int) -> bool:
    """``k``–``j`` ayracının içinde tümce bitiren işaret var mı (``(!)``, ``(...)``, ``(.)``)."""
    return any(c in ".?!…" for c in "".join(surface_tokens[k + 1:j]))


def _acilis_tirnagi(surface_tokens: list[str], i: int, acilislar: frozenset[int]) -> bool:
    """``i``'deki token açılış tırnağı mı: eğri açılış tırnağı ya da yönü açılış olan düz tırnak."""
    t = surface_tokens[i]
    return bool(t) and (all(c in "“‘«‹" for c in t) or i in acilislar)


def _ayrac_sonu_sozcugu(surface_tokens: list[str], k: int, j: int, satirlar: frozenset[int],
                        bitisik: frozenset[int], acilislar: frozenset[int]) -> int | None:
    """Ayraçta tek işaretten sonra tümceyi bitirecek büyük harfli sözcüğün indeksi; yoksa None
    (2026-12-23, Efe). Ad koşuluna bakılmaz (``_ad_tokenlari``).

    Sözcük ayraçla aynı satırdadır, ayraçla arasında boşluk vardır (``bitti(!)Sonra`` değil) ve
    büyük harfle başlar; önünde açılış tırnağı olabilir. Ayraç alıntının ya da satırın başındaysa
    ya da hemen önünde virgül, noktalı virgül, iki nokta, çizgi ya da nokta varsa None."""
    if k == 0 or k - 1 in satirlar or _acilis_tirnagi(surface_tokens, k - 1, acilislar):
        return None
    if surface_tokens[k - 1][-1:] in ",;:.-–—" or j in bitisik:
        return None
    m = j + 1
    while m < len(surface_tokens) and _acilis_tirnagi(surface_tokens, m, acilislar):
        m += 1
    if m >= len(surface_tokens) or any(x in satirlar for x in range(j, m)):
        return None
    sozcuk = surface_tokens[m]
    return m if sozcuk[:1].isalpha() and sozcuk[:1].isupper() else None


def _ad_tokenlari(metin: str | None, surface_tokens: list[str], lang: str, ayrac_isareti: bool,
                  acilislar: frozenset[int], paragraflar: frozenset[int], satirlar: frozenset[int],
                  bitisik: frozenset[int]) -> frozenset[int] | None:
    """Ayraçta tek işaretten sonra gelen büyük harfli sözcüklerden ad olanların indeksleri
    (2026-12-23, Efe). None: büyük harf kuralı kapalı (Türkçe değil, ``ayrac_isareti`` kapalı ya da
    ``metin`` yok); ayraç eski kuralla tümceyi sürdürür.

    Ad tanıyıcı (``ozel_ad_araliklari``) yalnız metinde böyle bir sözcük varsa çalışır, bütün
    metne bir kez; konumlar ``_metin_bilgisi``nin baktığı ``metin`` içindedir (``_token_baslari``).
    Sözcüğün başı bir ad aralığının içindeyse sözcük addır."""
    if metin is None or lang != "tr" or not ayrac_isareti:
        return None
    if "(" not in metin:
        return frozenset()
    harita = _ayrac_haritasi(surface_tokens, satirlar, paragraflar)
    adaylar = set()
    for k, j, sozlu in set(harita.values()):
        if not sozlu and _isaret_ayraci(surface_tokens, k, j):
            m = _ayrac_sonu_sozcugu(surface_tokens, k, j, satirlar, bitisik, acilislar)
            if m is not None:
                adaylar.add(m)
    baslar = _token_baslari(metin, surface_tokens) if adaylar else None
    if baslar is None:
        return frozenset()
    araliklar = ozel_ad_araliklari(metin)
    return frozenset(m for m in adaylar if any(a <= baslar[m] < b for a, b in araliklar))


def _ayracta_surer(surface_tokens: list[str], i: int, harita: dict[int, tuple[int, int, bool]],
                   ayrac_isareti: bool, ayrac_tumcesi: bool,
                   satirlar: frozenset[int] = frozenset(),
                   adlar: frozenset[int] | None = None, bitisik: frozenset[int] = frozenset(),
                   acilislar: frozenset[int] = frozenset()) -> bool:
    """``i``'deki token ayraç içinde olduğu için tümceyi bitirmiyor mu (2026-12-17, Efe)?

    ``ayrac_isareti``: ayraçta yalnız işaret varsa (``(!)``, ``(?)``, ``(!?)``, ``(...)``, ``(.)``)
    içindeki işaret tümce bitirmez. Ayraçtan sonra (araya giren tırnaklar atlanarak) satır sonu
    gelirse tümce biter. ``adlar`` None değilse (Türkçe, ``_ad_tokenlari``) ardından aynı satırda
    büyük harfle başlayan, ad olmayan bir sözcük gelince de biter (``_ayrac_sonu_sozcugu``;
    2026-12-23, Efe).
    ``ayrac_tumcesi``: ayraçta sözcük varsa içindeki hiçbir işaret tümce bitirmez. Ayraç tümce
    bitiren işaretle kapanıp ardından büyük harfle başlayan bir sözcük geliyorsa tümce ayraçtan
    sonra biter. Dayanak TDK Yazım Kuralları, Noktalama İşaretleri (Açıklamalar) sayfasındaki iki örnek:
    ``köylerini (Köy sözünü de çekinerek yazıyorum.) gezsek bile`` sürer, ``İhtiyar – (Yavaş
    yavaş Kaymakam'a yaklaşır.) Ne oluyor beyefendi?`` yeni tümcedir."""
    if i not in harita:
        return False
    k, j, sozlu = harita[i]
    if not sozlu:
        icerik = "".join(surface_tokens[k + 1:j])
        if not (ayrac_isareti and any(c in ".?!…" for c in icerik)):
            return False
        m = j + 1
        while m < len(surface_tokens) and surface_tokens[m] and all(
                c in _TIRNAKLAR for c in surface_tokens[m]):
            m += 1
        if m < len(surface_tokens) and m - 1 in satirlar:
            return False
        if adlar is not None:
            sozcuk = _ayrac_sonu_sozcugu(surface_tokens, k, j, satirlar, bitisik, acilislar)
            if sozcuk is not None and sozcuk not in adlar:
                return False
        return True
    if not ayrac_tumcesi:
        return False
    kapanista = all(not any(c.isalnum() for c in t) for t in surface_tokens[i + 1:j])
    sonraki = surface_tokens[j + 1] if j + 1 < len(surface_tokens) else ""
    return not (kapanista and sonraki[:1].isalpha() and sonraki[:1].isupper())


def _kucuk_harfle_suruyor(surface_tokens: list[str], i: int, acilislar: frozenset[int],
                          paragraflar: frozenset[int] = frozenset(),
                          satirlar: frozenset[int] = frozenset()) -> bool:
    """``i``'deki işaretten sonra tümce küçük harfle sürüyor mu (``_KUCUK_HARF_SURER``)?

    ``? ! …`` (ya da iki ve daha çok nokta) ardından, araya giren kapanış tırnakları, kapanan
    ayraçlar (``önemli(!) adamları``, ``Ben (ne yapalım?) devam ettim``; 2026-12-09, Efe) ve
    işaretler atlanarak, küçük harfli sözcük geliyorsa evet. Tire atlanmaz: yeni bir konuşma
    sırası da açabilir (``— Nasılsınız? — iyiyim.``). Art arda gelen nokta tokenları birlikte sayılır:
    boşluklu ``. . .`` de üç noktadır (2026-12-09, Efe). Tek ``.`` için yalnız araya kapanış
    tırnağı girmişse evet. Açılış tırnağı (``acilislar``) kapanış sayılmaz. Araya boş satır girmişse
    (``paragraflar``) hayır: yeni paragraf yeni tümcedir (2026-12-09, Efe). Küçük harfli sözcüğün
    hemen önünde satır sonu varsa (``satirlar``) de hayır (2026-12-15, Efe): söyleşide
    ``Anlatır mısınız?`` ve alt satırda küçük harfle başlayan yanıt (TOMA metin 24). Satır sonu
    işaretle kapanış tırnağı arasındaysa tümce sürer: tırnağın içinde kırılmış bir satırdır.
    Türkçe ve İngilizce köşe yazılarında bu durum 7 kez geçer, hepsinde satır sonu sözcüğün hemen
    önünde: 4'ünde bölmek doğru (şiir dizesi, yeni tümce), 3'ünde yanlış (tırnaklı ya da üç noktalı
    tümcenin satır sonundan kırılması: ``"…ne demek?"`` ↵ ``şeklinde…``). Kapanış tırnağından
    hemen sonra virgül geliyorsa ardından ne gelirse gelsin evet: virgül tümcenin sürdüğünü
    gösterir (``"Gel!", dedi.``, ``"Gel!", Ali dedi.``; 2026-12-09, Efe).
    """
    token = surface_tokens[i]
    govde = token.strip(_KAPANAN_TIRNAK)
    if any(c in "?!…" for c in govde) or ".." in govde:
        tur = "soru_unlem_uc"
    elif "." in govde:
        tur = "nokta"
    else:
        return False
    tirnak = govde != token
    noktalar = govde.count(".")
    k = i - 1
    # Önceki nokta ve üç nokta tokenları birlikte sayılır: ``… .`` ve ``…….`` da üç noktadır
    # (2026-12-15, Efe; eskiden ``…`` sayılmadığı için ``Jim … . you know`` bölünüyordu).
    while (not tirnak and set(govde) == {"."} and k >= 0 and surface_tokens[k]
           and set(surface_tokens[k]) <= {".", "…"}):
        noktalar += surface_tokens[k].count(".") + 3 * surface_tokens[k].count("…")
        k -= 1
    j = i + 1
    while j < len(surface_tokens) and j not in acilislar and surface_tokens[j] and all(
            c in _KAPANAN_TIRNAK or c in ".?!…)]" for c in surface_tokens[j]):
        if not tirnak and set(surface_tokens[j]) == {"."}:
            noktalar += len(surface_tokens[j])
        tirnak = tirnak or any(c in _KAPANAN_TIRNAK for c in surface_tokens[j])
        j += 1
    if tur == "nokta" and noktalar >= 2:
        tur = "soru_unlem_uc"
    if j >= len(surface_tokens) or any(k in paragraflar for k in range(i, j)) or j - 1 in satirlar:
        return False
    if tirnak and surface_tokens[j].startswith(","):
        return True
    ilk = surface_tokens[j][:1]
    kucuk = ilk.isalpha() and ilk.islower()
    return kucuk and (tur == "soru_unlem_uc" or tirnak)


def _noktali_parca(surface_tokens: list[str], j: int) -> tuple[str, int] | None:
    """``j``'den başlayan noktalı birim ve kaç token sürdüğü: ``Gör`` + ``.`` → (``Gör.``, 2);
    ``Gör.`` → (``Gör.``, 1); ``ve`` → (``ve``, 1)."""
    if j >= len(surface_tokens):
        return None
    t = surface_tokens[j]
    if j + 1 < len(surface_tokens) and surface_tokens[j + 1] == "." and not t.endswith("."):
        return t + ".", 2
    return t, 1


def _onceki_parca(surface_tokens: list[str], e: int) -> tuple[str, int] | None:
    """``e``'de biten noktalı birim ve başladığı indeks: ``Gör`` + ``.`` → (``Gör.``, e - 1);
    ``Gör.`` → (``Gör.``, e); ``ve`` → (``ve``, e). ``_noktali_parca``nın geriye doğrusu."""
    if e < 0:
        return None
    t = surface_tokens[e]
    if t == "." and e >= 1 and not surface_tokens[e - 1].endswith("."):
        return surface_tokens[e - 1] + ".", e - 1
    return t, e


def _dizi_yerinde(surface_tokens: list[str], i: int, parcalar: tuple[str, ...], k: int) -> bool:
    """``i - 1``'deki birim ``parcalar[k]`` iken çok parçalı kısaltmanın öteki parçaları da
    sırasıyla yerinde mi? İlk parçada tireyle bitişik yazılan son kısma bakılır."""
    e = i - 2
    for m in range(k - 1, -1, -1):
        onceki = _onceki_parca(surface_tokens, e)
        if onceki is None:
            return False
        metin, bas = onceki
        if m == 0:
            metin = metin.rsplit("-", 1)[-1]
        if metin != parcalar[m]:
            return False
        e = bas - 1
    j = i + 1
    for m in range(k + 1, len(parcalar)):
        sonraki = _noktali_parca(surface_tokens, j)
        if sonraki is None or sonraki[0] != parcalar[m]:
            return False
        j += sonraki[1]
    return True


def _cok_parcali_bitirmez(surface_tokens: list[str], i: int) -> bool:
    """``i``'deki ``.`` ``BITIRMEZ``deki çok parçalı bir kısaltmanın son noktası mı
    (``Arş. Gör.``; 2026-12-15, Efe)?"""
    aday = surface_tokens[i - 1].rsplit("-", 1)[-1] + "."
    return any(parcalar[-1] == aday and " ".join(parcalar) in BITIRMEZ
               and _dizi_yerinde(surface_tokens, i, parcalar, len(parcalar) - 1)
               for parcalar in COK_PARCALI)


def _kisaltma_turu(surface_tokens: list[str], i: int) -> str | None:
    """``i``'deki ``.`` listedeki bir kısaltmanın noktası mı (``abbreviations``, harfe duyarlı)?

    ``"ic"``: çok parçalı kısaltmanın iç noktası (``Arş.`` ardından ``Gör.``). ``"son"``: çok
    parçalının son parçası. Çok parçalı kısaltma yalnız bütün parçaları sırasıyla yerindeyse
    tanınır (``_dizi_yerinde``). ``"tek"``: tek parçalı kısaltma. Değilse ``None``. Tireyle
    bitişik yazılanda son parçaya bakılır (``Moskova-St.``).
    """
    if i == 0 or surface_tokens[i] != ".":
        return None
    aday = surface_tokens[i - 1].rsplit("-", 1)[-1] + "."
    son = False
    for parcalar in COK_PARCALI:
        for k, parca in enumerate(parcalar):
            if aday != parca or not _dizi_yerinde(surface_tokens, i, parcalar, k):
                continue
            if k + 1 < len(parcalar):
                return "ic"
            son = True
    if son:
        return "son"
    return "tek" if aday in TEK_PARCALI else None


def _ingilizce_kisaltma_suruyor(surface_tokens: list[str], i: int, ek: bool = False) -> bool:
    """``i``'deki ``.`` İngilizce listedeki bir kısaltmanın noktası ve tümce sürüyor mu (2026-12-15,
    Efe)? ``EN_BITIRMEZ``: her zaman; ``EN_RAKAM``: ardından rakam gelirse; ``EN_KUCUK_HARF``:
    ardından rakam ya da küçük harf gelirse. Araya giren ayraç ve işaret atlanır
    (``Smith et al. (2020) found``). Harfe duyarlı.

    ``ek`` (genel kurallar, ``_KISALTMA_EKI``; 2026-12-23, Efe): ``EK_EN_BITIRMEZ`` her zaman,
    ``EK_EN_RAKAM`` ardından rakam, ``EK_EN_ROMA`` ardından tek ``I`` dışında bir Roma rakamı,
    ``EK_EN_BUYUK_HARF`` ardından büyük harf gelirse tümceyi sürdürür."""
    if i == 0 or surface_tokens[i] != ".":
        return False
    aday = surface_tokens[i - 1] + "."
    if aday == "al." and i >= 2 and surface_tokens[i - 2] == "et":
        aday = "et al."
    if aday in EN_BITIRMEZ or (ek and aday in EK_EN_BITIRMEZ):
        return True
    sonraki = _sonraki_sozcuk(surface_tokens, i)
    if sonraki is None:
        return False
    if ek and ((aday in EK_EN_RAKAM and sonraki[0].isdigit())
               or (aday in EK_EN_ROMA and sonraki != "I" and _ROMA_RAKAMI.fullmatch(sonraki))
               or (aday in EK_EN_BUYUK_HARF and sonraki[:1].isupper())):
        return True
    if aday in EN_RAKAM:
        return sonraki[0].isdigit()
    if aday in EN_KUCUK_HARF:
        return sonraki[0].isdigit() or (sonraki[0].isalpha() and sonraki[0].islower())
    return False


# Büyük harfli Roma rakamı (``III``, ``XIV``); tek ``I`` ayrıca dışarıda bırakılır (zamir).
_ROMA_RAKAMI = re.compile(r"[IVXLCDM]+")
# ``ör.`` ve ``d.``/``ö.`` önünde tümceyi sürdüren işaretler (2026-12-23, Efe); eğik çizgi yok.
_OR_ONCESI = frozenset({"(", "-", "–", "—", ",", ";", ":"})
_DOGUM_OLUM_ONCESI = frozenset({"(", "-", "–", "—", ",", ";"})


def _tr_ek_suruyor(surface_tokens: list[str], k: int, nokta: int, aday: str) -> bool:
    """Yeni derlemlerden eklenen Türkçe kısaltmalardan sonra tümce sürüyor mu (2026-12-23, Efe)?

    ``k`` kısaltmanın tokenı, ``nokta`` noktasını taşıyan token (spaCy noktayı ayırdıysa ``k + 1``,
    ayırmadıysa ``k``), ``aday`` noktalı kısaltma. ``EK_TR_BITIRMEZ`` (``örn.``, ``çev.``) her zaman;
    ``ör.`` önünde açılış ayracı, çizgi, virgül, noktalı virgül ya da iki nokta varsa; ``no.``
    ardından ``lu``/``lı`` gelirse; ``d.`` ve ``ö.`` önünde açılış ayracı, çizgi, virgül ya da
    noktalı virgül varsa ve ardından rakam gelirse sürdürür. Yalnız genel kurallarda
    (``_KISALTMA_EKI``)."""
    if aday in EK_TR_BITIRMEZ:
        return True
    once = surface_tokens[k - 1] if k >= 1 else ""
    if aday == EK_TR_OR:
        return once in _OR_ONCESI
    if aday == "no.":
        return nokta + 1 < len(surface_tokens) and surface_tokens[nokta + 1] in EK_TR_NO_EKI
    if aday in EK_TR_DOGUM_OLUM and once in _DOGUM_OLUM_ONCESI:
        sonraki = _sonraki_sozcuk(surface_tokens, nokta)
        return sonraki is not None and sonraki[0].isdigit()
    return False


def _paragraf_suruyor(son: str, sonraki: str) -> bool:
    """Paragraf sonunda açık kalan tümce sonraki paragrafta sürüyor mu (2026-12-09, Efe).

    ``son``: paragrafın son tokenı; ``sonraki``: sonraki paragrafın ilk tokenı. İki genel kuralda
    çağrılır. İki nokta ya da virgülle biten paragrafta tümce sürer: ``complex``te iki
    nokta virgül gibi tümce bitirmez, iki noktayla biten giriş tümlecini bekleyen eksik bir
    tümcedir; ``basic``te iki nokta ancak ardından yeni tümce başlarsa bitirir (``ileri sürüyor:``
    + ``"…"``, ``sorun var:`` + ``1- …``; 2026-12-16, Efe). Harfle
    biten paragrafın ardından küçük harfle başlayan paragraf gelirse tümce sürer: tümce büyük
    harfle başlar.
    """
    if son.endswith((",", ":")):  # ``03:44`` değil
        return True
    return son[-1].isalpha() and sonraki[0].isalpha() and sonraki[0].islower()


def _cift_acilis(surface_tokens: list[str], k: int, acilislar: frozenset[int]) -> bool:
    """``k``'deki token çift tırnak açılışı mı: ``“``, ``«`` ya da açılış olan düz ``"``."""
    token = surface_tokens[k]
    return (token == '"' and k in acilislar) or (bool(token) and all(c in "“«" for c in token))


def _cift_kapanis(surface_tokens: list[str], k: int, acilislar: frozenset[int]) -> bool:
    """``k``'deki token çift tırnak kapanışı mı: harfsiz bir token, içinde ``”``, ``»`` ya da açılış
    olmayan düz ``"`` var (``"``, ``."``). Sözcüğün içinde harften hemen sonra gelen ``"`` ya da ``”``
    da kapanıştır: spaCy eke ya da sonraki sözcüğe yapışan tırnağı ayırmaz (``"toplum"la``,
    ``verirler"diye``). Köşe yazılarında bu, yanlış eşleşen 16 sınırı geri getirdi ve 2 alıntıyı doğru
    birleştirdi (2026-12-15, Efe)."""
    token = surface_tokens[k]
    if not token or k in acilislar:
        return False
    if any(c.isalnum() for c in token):
        return any(ch in "”\"" and i > 0 and token[i - 1].isalnum() for i, ch in enumerate(token))
    return any(c in "”»\"" for c in token)


def _alinti_ici_sinirlar(surface_tokens: list[str], sinirlar: list[int],
                         acilislar: frozenset[int], paragraflar: frozenset[int],
                         satirlar: frozenset[int]) -> set[int]:
    """Çok tümceli alıntının kalkan iç sınırları (``_ALINTI_TEK_TUMCE``; 2026-12-15, Efe).

    Her çift tırnak açılışı için kapanış aynı paragrafta aranır; araya başka bir açılış girerse
    eşleşme yoktur. Alıntı iki noktadan hemen sonra açılıyorsa ya da kapanıştan sonra (kapanış
    tırnakları, ayraçlar ve işaretler atlanarak) tümce virgülle ya da küçük harfle sürüyorsa, açılışla
    kapanış arasındaki sınırlar kalkar. Ardından alıntının içinde sözcük gelmeyen sınır kalır: iki
    noktalı alıntının son noktası alıntının sonudur. Küçük harfli sözcüğün hemen önünde satır sonu ya
    da boş satır varsa tümce sürmez (``_kucuk_harfle_suruyor`` gibi). Tek tırnak (``'``) kesme
    işaretiyle karıştığı için alınmaz."""
    if not sinirlar:
        return set()
    n = len(surface_tokens)
    sozcuk = [any(c.isalnum() for c in t) for t in surface_tokens]
    kalkan: set[int] = set()
    o = 0
    while o < n:
        if not _cift_acilis(surface_tokens, o, acilislar):
            o += 1
            continue
        c = None
        for k in range(o + 1, n):
            if k - 1 in paragraflar or _cift_acilis(surface_tokens, k, acilislar):
                break
            if _cift_kapanis(surface_tokens, k, acilislar):
                c = k
                break
        if c is None:
            o += 1
            continue
        iki_nokta = o > 0 and surface_tokens[o - 1].endswith(":")
        suruyor = False
        if not iki_nokta:
            j = c + 1
            while j < n and j not in acilislar and surface_tokens[j] and all(
                    ch in _KAPANAN_TIRNAK or ch in ".?!…)]" for ch in surface_tokens[j]):
                j += 1
            if (j < n and not any(k in paragraflar for k in range(c, j))
                    and j - 1 not in satirlar):
                ilk = surface_tokens[j][:1]
                suruyor = surface_tokens[j].startswith(",") or (ilk.isalpha() and ilk.islower())
        if iki_nokta or suruyor:
            son_sozcuk = next((x for x in range(c - 1, o, -1) if sozcuk[x]), o)
            for b in sinirlar[bisect_right(sinirlar, o):bisect_left(sinirlar, son_sozcuk)]:
                kalkan.add(b)
        o = c + 1
    return kalkan


def _sinirlar(surface_tokens: list[str], isaretler: str, lang: str,
              kosullu: str = "", dogrudan_konusma: bool = False,
              kucuk_harf_surer: bool = False,
              acilislar: frozenset[int] = frozenset(),
              paragraflar: frozenset[int] = frozenset(),
              paragraf_biter: bool = False,
              satirlar: frozenset[int] = frozenset(),
              ayrac_isareti: bool = False,
              alinti_tek_tumce: bool = False,
              bitisik: frozenset[int] = frozenset(),
              boslukta_biter: bool = False,
              ayrac_tumcesi: bool = False,
              adlar: frozenset[int] | None = None,
              kisaltma_eki: bool = False) -> tuple[list[int], bool]:
    """Cümle bitiren işaret tokenlarının indeksleri ve metnin açık cümleyle bitip bitmediği.

    ``dogrudan_konusma``: tırnak içindeki doğrudan konuşma küçük harfle sürüyorsa tümce bitmez
    (``_dogrudan_konusma_suruyor``); yalnız Anderson kuralında açık (``_DOGRUDAN_KONUSMA``).
    ``kucuk_harf_surer``: işaretten sonra tümce küçük harfle sürüyorsa bitmez
    (``_kucuk_harfle_suruyor``); yalnız ``complex`` kuralında açık (``_KUCUK_HARF_SURER``).
    ``acilislar``: açılış tırnağı olan düz tırnakların indeksleri; ``paragraflar``: ardından boş
    satır gelen tokenların indeksleri (``_metin_bilgisi``). Türkçede kısaltmanın noktası,
    ardından boş satır geliyorsa her kuralda tümce bitirir. ``paragraf_biter``: açık tümce
    paragraf sonunda biter (``_PARAGRAF_BITIRIR``); istisnalar ``_paragraf_suruyor``da.
    ``satirlar``: ardından satır sonu gelen tokenların indeksleri; küçük harfli sözcüğün hemen
    önünde satır sonu varsa küçük harf tümceyi sürdürmez (2026-12-15, Efe). ``ayrac_isareti``:
    ayraçta yalnız işaret varsa tümce bitmez (``_AYRAC_ISARETI``). ``ayrac_tumcesi``: ayraçta sözcük
    varsa içindeki işaret tümce bitirmez (``_AYRAC_TUMCESI``, ``_ayracta_surer``).
    ``alinti_tek_tumce``: çok tümceli alıntı tek tümcedir (``_ALINTI_TEK_TUMCE``,
    ``_alinti_ici_sinirlar``). ``boslukta_biter``: boşluk biriminin içine düşen sınır kalkar
    (``_BOSLUKTA_BITER``, ``_bosluksuz_sinirlar``);
    ``bitisik``: sonraki tokena boşluksuz bitişik tokenların indeksleri (``_metin_bilgisi``).
    ``adlar``: ayraçta tek işaretten sonra gelen büyük harfli sözcüklerden ad olanlar
    (``_ad_tokenlari``); None ise büyük harf ayraçtan sonra tümceyi bitirmez.
    ``kisaltma_eki``: yeni derlemlerden eklenen kısaltmalar (``_KISALTMA_EKI``)."""
    sinirlar: list[int] = []
    acik = False
    onceki = ""
    # Sayı kuralı için son üç sözcük; tek başına ``%`` de sayılır (``% 62.``, ``words.word_units``
    # gibi; 2026-12-23, Efe).
    sayi_oncesi: list[str] = []
    ayraclar = (_ayrac_haritasi(surface_tokens, satirlar, paragraflar)
                if ayrac_isareti or ayrac_tumcesi else {})
    for i, token in enumerate(surface_tokens):
        if (paragraf_biter and acik and i - 1 in paragraflar
                and not _paragraf_suruyor(surface_tokens[i - 1], token)):
            sinirlar.append(i - 1)
            acik = False
        if strip_word_edges(token) == "%":
            sayi_oncesi = (sayi_oncesi + [token])[-3:]
        if not _isaret_mi(token):
            if any(c.isalnum() for c in token):
                acik = True
                onceki_sozcuk, daha_onceki = _geri(sayi_oncesi, 1), _geri(sayi_oncesi, 2)
                sayi_oncesi = (sayi_oncesi + [token])[-3:]
                onceki = token
                if ayraclar and _ayracta_surer(surface_tokens, i, ayraclar, ayrac_isareti,
                                               ayrac_tumcesi, satirlar, adlar, bitisik,
                                               acilislar):
                    continue
                virgul_ardinda = (i + 1 < len(surface_tokens)
                                  and surface_tokens[i + 1].startswith(","))
                # Noktalı sözcükten (``vb.``, ``No.``) sonra boş satır geliyorsa tümce biter: yeni
                # paragraf yeni tümcedir (2026-12-09, Efe).
                if (lang == "tr" and "." in isaretler and token.endswith(".")
                        and i in paragraflar):
                    sinirlar.append(i)
                    acik = False
                elif virgul_ardinda:
                    pass  # virgülden önceki nokta tümce bitirmez (aşağıda)
                elif lang == "tr" and "." in isaretler and _kucuk_harfli_kisaltma(token):
                    sonraki = _sonraki_sozcuk(surface_tokens, i)
                    if sonraki is not None and _baslik_harfli(sonraki) and not (
                            kisaltma_eki and _tr_ek_suruyor(surface_tokens, i, i,
                                                             token.rsplit("-", 1)[-1])):
                        sinirlar.append(i)
                        acik = False
                # spaCy keeps "1953." as one token, so its dot never reaches the check below.
                elif lang == "tr" and "." in isaretler and token.endswith("."):
                    sonraki = _sonraki_sozcuk(surface_tokens, i)
                    madde = (i == 0 or surface_tokens[i - 1][-1:] in _MADDE_ONCESI
                             or i - 1 in satirlar)
                    if sonraki is not None and _sayi_tumce_sonu(token[:-1], onceki_sozcuk, sonraki,
                                                                madde, daha_onceki):
                        sinirlar.append(i)
                        acik = False
            continue
        if not acik:
            continue
        if ayraclar and _ayracta_surer(surface_tokens, i, ayraclar, ayrac_isareti, ayrac_tumcesi,
                                       satirlar, adlar, bitisik, acilislar):
            continue
        if any(c in isaretler for c in token):
            if dogrudan_konusma and _dogrudan_konusma_suruyor(surface_tokens, i):
                continue
            if kucuk_harf_surer and _kucuk_harfle_suruyor(surface_tokens, i, acilislar,
                                                          paragraflar, satirlar):
                continue
            # Virgülden önceki nokta tümce bitirmez: kısaltmanın, sıra sayısının ya da üç noktanın
            # noktasıdır (``Ford Motor Co., Detroit``, ``İş Bankası Yay., 2008``; 2026-12-09, Efe).
            if (set(token) == {"."} and i + 1 < len(surface_tokens)
                    and surface_tokens[i + 1].startswith(",")):
                continue
            # Liste numarasının önündeki işaret tümce bitirmiş olmalı: kısaltmanın noktasından sonra
            # gelen sayı liste numarası değildir (``See Fig. 3. Next``; 2026-12-15, Efe).
            if token == "." and _liste_numarasi(surface_tokens, i, isaretler) and (
                    i < 2 or ":" in surface_tokens[i - 2]
                    or (bool(sinirlar) and sinirlar[-1] == i - 2)):
                continue
            if (lang == "tr" and token == "." and i >= 2
                    and surface_tokens[i - 2] in _BEFORE_SPLIT_ORDINAL
                    and (surface_tokens[i - 1].isdecimal()
                         or roma_sayi(surface_tokens[i - 1]) is not None)):
                sonraki = _sonraki_sozcuk(surface_tokens, i)
                if sonraki is None or not _sayi_tumce_sonu(surface_tokens[i - 1], onceki_sozcuk,
                                                           sonraki, daha_onceki=daha_onceki):
                    continue
            paragraf_sonu = i in paragraflar
            if (kisaltma_eki and lang == "tr" and token == "." and not paragraf_sonu and i >= 1
                    and _tr_ek_suruyor(surface_tokens, i - 1, i,
                                       surface_tokens[i - 1].rsplit("-", 1)[-1] + ".")):
                continue
            if (lang == "tr" and token == "." and not paragraf_sonu
                    and kisaltma_oku(onceki) is not None):
                sonraki = _sonraki_sozcuk(surface_tokens, i)
                if sonraki is not None and (_kucuk_harf(onceki, "tr") in _REFERENCE_ABBREVIATIONS
                                            or not _baslik_harfli(sonraki)):
                    continue
            # Listedeki kısaltmanın noktası (2026-12-09, Efe): ardından küçük harf ya da rakam
            # gelirse tümce bitmez (``Kapı No. 5``); çok parçalının iç noktası hiç bitirmez
            # (``Arş. Gör.``). Büyük harften önce karar değişmez; ``BITIRMEZ``deki (``St.``) orada
            # da bitirmez. Ardından boş satır geliyorsa hiçbiri geçerli değildir: yeni paragraf
            # yeni tümcedir.
            if lang == "tr" and token == "." and not paragraf_sonu:
                tur = _kisaltma_turu(surface_tokens, i)
                if tur == "ic" or (tur == "tek" and surface_tokens[i - 1].rsplit("-", 1)[-1] + "."
                                   in BITIRMEZ) or (tur == "son" and _cok_parcali_bitirmez(
                                       surface_tokens, i)):
                    continue
                if tur is not None:
                    sonraki = _sonraki_sozcuk(surface_tokens, i)
                    if sonraki is not None and (sonraki[0].isdigit() or (
                            sonraki[0].isalpha() and sonraki[0].islower())):
                        continue
            if (lang == "en" and token == "." and not paragraf_sonu
                    and _ingilizce_kisaltma_suruyor(surface_tokens, i, kisaltma_eki)):
                continue
        elif kosullu and any(c in kosullu for c in token):
            if not _yeni_cumle_basliyor(surface_tokens[i + 1] if i + 1 < len(surface_tokens) else None):
                continue
        else:
            continue
        sinirlar.append(i)
        acik = False
    if alinti_tek_tumce:
        kalkan = _alinti_ici_sinirlar(surface_tokens, sinirlar, acilislar, paragraflar, satirlar)
        sinirlar = [b for b in sinirlar if b not in kalkan]
    if boslukta_biter and bitisik:
        kalkan = _bosluksuz_sinirlar(surface_tokens, sinirlar, bitisik)
        sinirlar = [b for b in sinirlar if b not in kalkan]
    return sinirlar, acik


def cumle_sayisi(surface_tokens: list[str], isaretler: str, lang: str, kosullu: str = "",
                 dogrudan_konusma: bool = False, kucuk_harf_surer: bool = False,
                 metin: str | None = None, paragraf_biter: bool = False,
                 ayrac_isareti: bool = False, alinti_tek_tumce: bool = False,
                 boslukta_biter: bool = False, ayrac_tumcesi: bool = False,
                 kisaltma_eki: bool = False) -> int:
    """``isaretler``den biriyle biten cümle sayısı; işaretsiz biten metin +1.

    Ardışık işaret tokenları (``?!``, ``."``) tek sınırdır. spaCy'nin tek token
    tuttuğu kısaltmalar (``Dr.``, ``Jan.``) cümle bitirmez. Türkçede spaCy'nin
    böldüğü listedeki kısaltmadan (``km`` + ``.``) sonraki nokta, ardından
    büyük harfle başlayan bir kelime gelmiyorsa sınır sayılmaz; gönderme kısaltmasından
    (``bkz``) sonraki nokta hiç sınır sayılmaz. spaCy'nin noktasıyla tek token tuttuğu küçük
    harfli kısaltma (``vb.``) ardından büyük harf gelirse cümle bitirir; büyük harfli olan
    (``Dr.``) bitirmez. Virgülden önceki nokta hiç sınır sayılmaz (``Ford Motor Co., Detroit``).

    ``kosullu``: yalnız sonrası yeni bir cümle gibi başlıyorsa (büyük harf, tırnak, tire, açılış
    parantezi) cümle bitiren işaretler (``basic`` ve Kincaid kuralında ``":"``; ``complex``te
    iki nokta hiç bitirmez).
    ``10:30`` gibi rakamlar arası iki nokta tek token olduğundan hiç sınır olmaz.

    ``dogrudan_konusma``: ``"Where?" he asked.`` tek tümce (Anderson kuralı, ``_sinirlar``).

    ``kucuk_harf_surer``: işaretten sonra küçük harfle süren tümce bitmez (yalnız ``complex``,
    ``_KUCUK_HARF_SURER``). ``metin``: tokenların geldiği metin; verilirse düz tırnakların yönü
    ve boş satırlar (paragraf sınırları) ondan çıkarılır (``_metin_bilgisi``).
    ``paragraf_biter``: paragraf sonu tümce sonudur (``basic`` ve ``complex``, ``_PARAGRAF_BITIRIR``);
    ``metin`` gerekir. Paragraf iki nokta ya da virgülle bitiyorsa ya da harfle bitip sonraki
    paragraf küçük harfle başlıyorsa tümce sürer.
    ``ayrac_isareti``: ayraçta yalnız işaret varsa tümce bitmez (``basic`` ve ``complex``,
    ``_AYRAC_ISARETI``); Türkçede ``metin`` verildiyse ardından aynı satırda ad olmayan büyük harfli
    sözcük gelince biter (``_ad_tokenlari``).
    ``ayrac_tumcesi``: ayraçta sözcük varsa içindeki işaret tümce bitirmez
    (yalnız ``complex``, ``_AYRAC_TUMCESI``). İkisinde de yalnız aynı satırda kapanan ayraç sayılır.
    ``alinti_tek_tumce``: çok tümceli alıntı tek tümcedir (yalnız ``complex``,
    ``_ALINTI_TEK_TUMCE``); düz tırnaklar için ``metin`` gerekir.
    ``boslukta_biter``: boşluk biriminin içinde tümce bitmez (``basic`` ve ``complex``,
    ``_BOSLUKTA_BITER``); ``metin`` gerekir.
    ``kisaltma_eki``: yeni derlemlerden eklenen kısaltmalar (``basic`` ve ``complex``,
    ``_KISALTMA_EKI``).
    """
    acilislar, paragraflar, satirlar, bitisik = (
        _metin_bilgisi(metin, surface_tokens) if metin is not None
        else (frozenset(), frozenset(), frozenset(), frozenset()))
    adlar = _ad_tokenlari(metin, surface_tokens, lang, ayrac_isareti, acilislar, paragraflar,
                          satirlar, bitisik)
    sinirlar, acik = _sinirlar(surface_tokens, isaretler, lang, kosullu, dogrudan_konusma,
                               kucuk_harf_surer, acilislar, paragraflar, paragraf_biter, satirlar,
                               ayrac_isareti, alinti_tek_tumce, bitisik, boslukta_biter,
                               ayrac_tumcesi, adlar, kisaltma_eki)
    return len(sinirlar) + (1 if acik else 0)


@lru_cache(maxsize=2)
def _kural_sinirlari(tokenlar: tuple[str, ...], lang: str, metin: str | None, kume: str
                     ) -> tuple[tuple[int, ...], bool, frozenset[int], frozenset[int]]:
    """``kume`` kuralının sınırları: ``(sınırlar, açık tümceyle bitiyor mu, açılış tırnakları,
    paragraf sonları)``.

    Bir çözümlemede aynı metnin sınırları dört yerde gerekir (Akana, sözcükler ve tümceler, iki
    okunabilirlik işlevi). Son iki sonuç saklanır, sınırlar bir kez hesaplanır (2026-12-29, Efe).
    """
    surface_tokens = list(tokenlar)
    acilislar, paragraflar, satirlar, bitisik = (
        _metin_bilgisi(metin, surface_tokens) if metin is not None
        else (frozenset(), frozenset(), frozenset(), frozenset()))
    adlar = _ad_tokenlari(metin, surface_tokens, lang, _AYRAC_ISARETI[kume], acilislar,
                          paragraflar, satirlar, bitisik)
    sinirlar, acik = _sinirlar(surface_tokens, _CUMLE_SONU[kume], lang,
                               _CUMLE_KOSULLU[kume], _DOGRUDAN_KONUSMA[kume],
                               _KUCUK_HARF_SURER[kume], acilislar, paragraflar,
                               _PARAGRAF_BITIRIR[kume], satirlar, _AYRAC_ISARETI[kume],
                               _ALINTI_TEK_TUMCE[kume], bitisik, _BOSLUKTA_BITER[kume],
                               _AYRAC_TUMCESI[kume], adlar, _KISALTMA_EKI[kume])
    return tuple(sinirlar), acik, acilislar, paragraflar


def kural_cumle_sayisi(surface_tokens: list[str], lang: str, metin: str | None,
                       kume: str) -> int:
    """``kume`` kuralıyla tümce sayısı; ``cumle_sayisi`` ile aynı sayım, saklanan sınırlardan."""
    sinirlar, acik, _, _ = _kural_sinirlari(tuple(surface_tokens), lang, metin, kume)
    return len(sinirlar) + (1 if acik else 0)


def kural_cumleleri(surface_tokens: list[str], lang: str,
                    metin: str | None = None, kume: str = VARSAYILAN_KURAL) -> list[list[str]]:
    """Genel kuralla cümle listesi; birleştirilince ``surface_tokens``'i verir.

    ``kume``: ``"complex"`` ya da ``"basic"`` (``SENTENCE_RULES``; varsayılan ``VARSAYILAN_KURAL``). Sınırlar
    ``cumle_sayisi`` ile aynı koddan gelir. Sınırdan sonra gelen
    işaret tokenları (kapanış tırnağı ``."``) önceki cümlede kalır; yalnız açılış karakterleri
    (``“ ‘ « ( [`` ve tireler) sonraki cümleyi başlatır. Düz ``"`` ve ``'`` açılışsa (önünde boşluk
    var, arkasında yok; ``metin`` verildiyse) o da sonraki cümleye geçer, yoksa öncekinde kalır.
    ``metin`` verildiyse küçük harfli sözcüğün önünde satır sonu varsa küçük harf tümceyi
    sürdürmez. ``metin`` verildiyse tümce boşluk biriminin içinde bitmez (``geldi.Sonra`` tek
    tümce; ``_BOSLUKTA_BITER``).
    Sınır hiç yoksa tek cümledir; boş girdi için ``[]``.
    """
    sinirlar, _, acilislar, paragraflar = _kural_sinirlari(tuple(surface_tokens), lang, metin, kume)
    n = len(surface_tokens)
    cumleler: list[list[str]] = []
    bas = 0
    for b in sinirlar:
        son = b + 1
        while (son < n and _isaret_mi(surface_tokens[son])
               and surface_tokens[son][0] not in _ACILIS_ONLY and son not in acilislar
               and son - 1 not in paragraflar):
            son += 1
        cumleler.append(list(surface_tokens[bas:son]))
        bas = son
    if bas < n:
        if cumleler and not any(any(c.isalnum() for c in t) for t in surface_tokens[bas:]):
            cumleler[-1].extend(surface_tokens[bas:])
        else:
            cumleler.append(list(surface_tokens[bas:]))
    return cumleler
