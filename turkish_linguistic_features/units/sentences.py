"""Tümce kuralı: aracın tümce tanımı ve okunabilirlik formüllerinin tümce sayımı.

Tümce = formüle özel işaretlerden biriyle biten dizi (``_CUMLE_SONU``). İşaretler spaCy
türcelerinden okunur, böylece ``Dr.`` tümce bitirmez. Varsayılan kural (``kural_cumleleri``)
bütün aracın tümcesidir; Akana'nın belirsizlik gidericisine giden tümceler de bunlardır.
Yalnız ``syntactic`` spaCy'nin ayrıştırıcı tümcesini kullanır.

Saf hesap; paket içinden yalnız L0'ı ve ``units``i görür.
"""

from __future__ import annotations

import re

from ..alphabet import _kucuk_harf
from .abbreviations import BITIRMEZ, COK_PARCALI, TEK_PARCALI
from .spoken_forms import kisaltma_oku, roma_sayi
from .words import _sayi_tumce_sonu

__all__ = ["cumle_sayisi", "kural_cumleleri"]

# Formüle göre cümle bitiren işaretler.
#
# Üç nokta (2026-10-06, Efe): "..." ve tek karakterli "…" aynı işarettir (noktalama modülü de öyle
# sayıyor) ve ikisi de cümle bitirir. Eskiden "..." tokenı "." içerdiği için bitiriyordu, "…"
# bitirmiyordu; aynı metin yazım biçimine göre farklı sayılıyordu. Bu yüzden "…" her kümede var.
#
# Varsayılan cümle tanımı (2026-10-06, Efe): . ? ! … her zaman, ":" KOŞULLU. Koşullu işaret yalnız
# sonrası yeni bir cümle gibi başlıyorsa (büyük harf, tırnak, tire ya da açılış parantezi) cümle
# bitirir; küçük harf ya da rakamla sürüyorsa (liste, açıklama, 10:30) bitirmez. Gerekçe ve veri:
# tez klasörü acik-konular.md §1.
_CUMLE_SONU = {
    "varsayilan": ".?!…",       # McLaughlin 1969; Kincaid ARI; Coleman & Liau; kaynağı kural vermeyenler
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
# Koşullu cümle bitiren işaretler (kümenin kendi işaretlerine ek).
_CUMLE_KOSULLU = {"varsayilan": ":", "kincaid": ":", "cetinkaya": "", "anderson": ""}
# Doğrudan konuşma istisnasını uygulayan kurallar: Anderson (1983) s.495 ``"Where?" he asked.``
# ve ``"Go!" he ordered.`` dizilerini tek tümce sayar (2026-12-05, Efe).
_DOGRUDAN_KONUSMA = {"varsayilan": False, "kincaid": False, "cetinkaya": False, "anderson": True}
# Küçük harf tümceyi sürdürür (2026-12-09, Efe): tümce büyük harfle başlar, bu yüzden ``? ! …``tan
# sonra küçük harfli sözcük gelirse tümce bitmez, tırnak olsun olmasın (``Geliyor musun? diye
# sordu.``); ``.``tan sonra yalnız araya kapanış tırnağı girmişse bitmez (``"Yarın gelirim."
# dedi.``). Tırnaksız ``.`` + küçük harf tümce içi bir yapı değil, bu yüzden orada tümce biter.
# Yalnız varsayılan kuralda: formül kuralları kaynaklarının tanımında kalır (Anderson'ın kendi
# doğrudan konuşma kuralı var). Köşe yazılarında ve UD ağaç bankalarında ölçüldü (denetim
# sistemi, depo dışında).
_KUCUK_HARF_SURER = {"varsayilan": True, "kincaid": False, "cetinkaya": False, "anderson": False}
# Paragraf sonu tümce sonudur (2026-12-09, Efe): boş satırdan önceki paragraf işaretsiz bitse de
# (ara başlık, imza) tümce orada biter. İstisnaları ``_paragraf_suruyor``da (iki nokta, virgül,
# harf + küçük harf). Yalnız varsayılan kuralda; formül kuralları kaynaklarının tanımında kalır.
_PARAGRAF_BITIRIR = {"varsayilan": True, "kincaid": False, "cetinkaya": False, "anderson": False}
_KAPANAN_TIRNAK = "\"”’'»"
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


# Boş satır = paragraf sınırı, paragraf öznitelikleriyle aynı (``syntactic._PARA_SPLIT_HAM``).
_BOS_SATIR = re.compile(r"\r?\n[ \t]*\r?\n")


def _metin_bilgisi(metin: str, surface_tokens: list[str]) -> tuple[frozenset[int], frozenset[int]]:
    """Tokenların metindeki yerinden iki bilgi: açılış tırnağı olan düz tırnakların indeksleri ve
    ardından boş satır (paragraf sınırı) gelen tokenların indeksleri. Tokenlar metinde sırayla
    bulunamazsa ikisi de boş küme."""
    acilis: list[int] = []
    paragraf: list[int] = []
    konum = 0
    onceki_son = None
    for i, token in enumerate(surface_tokens):
        bas = metin.find(token, konum)
        if bas < 0:
            return frozenset(), frozenset()
        son = bas + len(token)
        konum = son
        if onceki_son is not None and _BOS_SATIR.search(metin, onceki_son, bas):
            paragraf.append(i - 1)
        onceki_son = son
        if token in _DUZ_TIRNAK:
            once = bas == 0 or metin[bas - 1].isspace()
            sonra = son == len(metin) or metin[son].isspace()
            if once and not sonra:
                acilis.append(i)
    return frozenset(acilis), frozenset(paragraf)


def _kucuk_harfle_suruyor(surface_tokens: list[str], i: int, acilislar: frozenset[int],
                          paragraflar: frozenset[int] = frozenset()) -> bool:
    """``i``'deki işaretten sonra tümce küçük harfle sürüyor mu (``_KUCUK_HARF_SURER``)?

    ``? ! …`` (ya da iki ve daha çok nokta) ardından, araya giren kapanış tırnakları, kapanan
    ayraçlar (``önemli(!) adamları``, ``Ben (ne yapalım?) devam ettim``; 2026-12-09, Efe) ve
    işaretler atlanarak, küçük harfli sözcük geliyorsa evet. Tire atlanmaz: yeni bir konuşma
    sırası da açabilir (``— Nasılsınız? — iyiyim.``). Art arda gelen nokta tokenları birlikte sayılır:
    boşluklu ``. . .`` de üç noktadır (2026-12-09, Efe). Tek ``.`` için yalnız araya kapanış
    tırnağı girmişse evet. Açılış tırnağı (``acilislar``) kapanış sayılmaz. Araya boş satır girmişse
    (``paragraflar``) hayır: yeni paragraf yeni tümcedir (2026-12-09, Efe). Kapanış tırnağından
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
    while not tirnak and set(govde) == {"."} and k >= 0 and set(surface_tokens[k]) == {"."}:
        noktalar += len(surface_tokens[k])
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
    if j >= len(surface_tokens) or any(k in paragraflar for k in range(i, j)):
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


def _paragraf_suruyor(son: str, sonraki: str, kosullu: str) -> bool:
    """Paragraf sonunda açık kalan tümce sonraki paragrafta sürüyor mu (2026-12-09, Efe).

    ``son``: paragrafın son tokenı; ``sonraki``: sonraki paragrafın ilk tokenı. İki noktayla
    biten paragrafta iki nokta kuralı karar verir (``kosullu``; ``şunlardır:`` + ``1) ...``).
    Virgülle biten paragrafta tümce sürer. Harfle biten paragrafın ardından küçük harfle başlayan
    paragraf gelirse tümce sürer: tümce büyük harfle başlar.
    """
    if kosullu and son[-1] in kosullu:  # ``03:44`` değil
        return True
    if son.endswith(","):
        return True
    return son[-1].isalpha() and sonraki[0].isalpha() and sonraki[0].islower()


def _sinirlar(surface_tokens: list[str], isaretler: str, lang: str,
              kosullu: str = "", dogrudan_konusma: bool = False,
              kucuk_harf_surer: bool = False,
              acilislar: frozenset[int] = frozenset(),
              paragraflar: frozenset[int] = frozenset(),
              paragraf_biter: bool = False) -> tuple[list[int], bool]:
    """Cümle bitiren işaret tokenlarının indeksleri ve metnin açık cümleyle bitip bitmediği.

    ``dogrudan_konusma``: tırnak içindeki doğrudan konuşma küçük harfle sürüyorsa tümce bitmez
    (``_dogrudan_konusma_suruyor``); yalnız Anderson kuralında açık (``_DOGRUDAN_KONUSMA``).
    ``kucuk_harf_surer``: işaretten sonra tümce küçük harfle sürüyorsa bitmez
    (``_kucuk_harfle_suruyor``); yalnız varsayılan kuralda açık (``_KUCUK_HARF_SURER``).
    ``acilislar``: açılış tırnağı olan düz tırnakların indeksleri; ``paragraflar``: ardından boş
    satır gelen tokenların indeksleri (``_metin_bilgisi``). Türkçede kısaltmanın noktası,
    ardından boş satır geliyorsa her kuralda tümce bitirir. ``paragraf_biter``: açık tümce
    paragraf sonunda biter (``_PARAGRAF_BITIRIR``); istisnalar ``_paragraf_suruyor``da."""
    sinirlar: list[int] = []
    acik = False
    onceki = ""
    for i, token in enumerate(surface_tokens):
        if (paragraf_biter and acik and i - 1 in paragraflar
                and not _paragraf_suruyor(surface_tokens[i - 1], token, kosullu)):
            sinirlar.append(i - 1)
            acik = False
        if not _isaret_mi(token):
            if any(c.isalnum() for c in token):
                acik = True
                onceki_sozcuk, onceki = onceki, token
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
                    if sonraki is not None and _baslik_harfli(sonraki):
                        sinirlar.append(i)
                        acik = False
                # spaCy keeps "1953." as one token, so its dot never reaches the check below.
                elif lang == "tr" and "." in isaretler and token.endswith("."):
                    sonraki = _sonraki_sozcuk(surface_tokens, i)
                    if sonraki is not None and _sayi_tumce_sonu(token[:-1], onceki_sozcuk, sonraki):
                        sinirlar.append(i)
                        acik = False
            continue
        if not acik:
            continue
        if any(c in isaretler for c in token):
            if dogrudan_konusma and _dogrudan_konusma_suruyor(surface_tokens, i):
                continue
            if kucuk_harf_surer and _kucuk_harfle_suruyor(surface_tokens, i, acilislar,
                                                          paragraflar):
                continue
            # Virgülden önceki nokta tümce bitirmez: kısaltmanın, sıra sayısının ya da üç noktanın
            # noktasıdır (``Ford Motor Co., Detroit``, ``İş Bankası Yay., 2008``; 2026-12-09, Efe).
            if (set(token) == {"."} and i + 1 < len(surface_tokens)
                    and surface_tokens[i + 1].startswith(",")):
                continue
            if token == "." and _liste_numarasi(surface_tokens, i, isaretler):
                continue
            if (lang == "tr" and token == "." and i >= 2
                    and surface_tokens[i - 2] in _BEFORE_SPLIT_ORDINAL
                    and (surface_tokens[i - 1].isdecimal()
                         or roma_sayi(surface_tokens[i - 1]) is not None)):
                sonraki = _sonraki_sozcuk(surface_tokens, i)
                if sonraki is None or not _sayi_tumce_sonu(surface_tokens[i - 1], onceki_sozcuk,
                                                           sonraki):
                    continue
            paragraf_sonu = i in paragraflar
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
                                   in BITIRMEZ):
                    continue
                if tur is not None:
                    sonraki = _sonraki_sozcuk(surface_tokens, i)
                    if sonraki is not None and (sonraki[0].isdigit() or (
                            sonraki[0].isalpha() and sonraki[0].islower())):
                        continue
        elif kosullu and any(c in kosullu for c in token):
            if not _yeni_cumle_basliyor(surface_tokens[i + 1] if i + 1 < len(surface_tokens) else None):
                continue
        else:
            continue
        sinirlar.append(i)
        acik = False
    return sinirlar, acik


def cumle_sayisi(surface_tokens: list[str], isaretler: str, lang: str, kosullu: str = "",
                 dogrudan_konusma: bool = False, kucuk_harf_surer: bool = False,
                 metin: str | None = None, paragraf_biter: bool = False) -> int:
    """``isaretler``den biriyle biten cümle sayısı; işaretsiz biten metin +1.

    Ardışık işaret tokenları (``?!``, ``."``) tek sınırdır. spaCy'nin tek token
    tuttuğu kısaltmalar (``Dr.``, ``Jan.``) cümle bitirmez. Türkçede spaCy'nin
    böldüğü listedeki kısaltmadan (``km`` + ``.``) sonraki nokta, ardından
    büyük harfle başlayan bir kelime gelmiyorsa sınır sayılmaz; gönderme kısaltmasından
    (``bkz``) sonraki nokta hiç sınır sayılmaz. spaCy'nin noktasıyla tek token tuttuğu küçük
    harfli kısaltma (``vb.``) ardından büyük harf gelirse cümle bitirir; büyük harfli olan
    (``Dr.``) bitirmez. Virgülden önceki nokta hiç sınır sayılmaz (``Ford Motor Co., Detroit``).

    ``kosullu``: yalnız sonrası yeni bir cümle gibi başlıyorsa (büyük harf, tırnak, tire, açılış
    parantezi) cümle bitiren işaretler (varsayılan kuralda ``":"``). ``10:30`` gibi rakamlar arası
    iki nokta tek token olduğundan hiç sınır olmaz.

    ``dogrudan_konusma``: ``"Where?" he asked.`` tek tümce (Anderson kuralı, ``_sinirlar``).

    ``kucuk_harf_surer``: işaretten sonra küçük harfle süren tümce bitmez (varsayılan kural,
    ``_KUCUK_HARF_SURER``). ``metin``: tokenların geldiği metin; verilirse düz tırnakların yönü
    ve boş satırlar (paragraf sınırları) ondan çıkarılır (``_metin_bilgisi``).
    ``paragraf_biter``: paragraf sonu tümce sonudur (varsayılan kural, ``_PARAGRAF_BITIRIR``);
    ``metin`` gerekir. Paragraf iki noktayla bitiyorsa iki nokta kuralı karar verir; virgülle
    bitiyorsa ya da harfle bitip sonraki paragraf küçük harfle başlıyorsa tümce sürer.
    """
    acilislar, paragraflar = (_metin_bilgisi(metin, surface_tokens) if metin is not None
                              else (frozenset(), frozenset()))
    sinirlar, acik = _sinirlar(surface_tokens, isaretler, lang, kosullu, dogrudan_konusma,
                               kucuk_harf_surer, acilislar, paragraflar, paragraf_biter)
    return len(sinirlar) + (1 if acik else 0)


def kural_cumleleri(surface_tokens: list[str], lang: str,
                    metin: str | None = None) -> list[list[str]]:
    """Varsayılan kuralla cümle listesi; birleştirilince ``surface_tokens``'i verir.

    Sınırlar ``cumle_sayisi(..., "varsayilan")`` ile aynı koddan gelir. Sınırdan sonra gelen
    işaret tokenları (kapanış tırnağı ``."``) önceki cümlede kalır; yalnız açılış karakterleri
    (``“ ‘ « ( [`` ve tireler) sonraki cümleyi başlatır. Düz ``"`` ve ``'`` açılışsa (önünde boşluk
    var, arkasında yok; ``metin`` verildiyse) o da sonraki cümleye geçer, yoksa öncekinde kalır.
    ``metin`` verildiyse araya boş satır giren yerde küçük harf tümceyi sürdürmez.
    Sınır hiç yoksa tek cümledir; boş girdi için ``[]``.
    """
    acilislar, paragraflar = (_metin_bilgisi(metin, surface_tokens) if metin is not None
                              else (frozenset(), frozenset()))
    sinirlar, _ = _sinirlar(surface_tokens, _CUMLE_SONU["varsayilan"], lang,
                            _CUMLE_KOSULLU["varsayilan"], _DOGRUDAN_KONUSMA["varsayilan"],
                            _KUCUK_HARF_SURER["varsayilan"], acilislar, paragraflar,
                            _PARAGRAF_BITIRIR["varsayilan"])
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
