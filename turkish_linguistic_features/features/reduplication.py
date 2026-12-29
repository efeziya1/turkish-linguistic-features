"""Tam, kısmi ve m'li yineleme oranları (yalnız Türkçe, ``morphological_akana``; 2026-12-24, Efe).

- **Tam yineleme** (``akana_full_reduplication_ratio``): bütün bir sözcüğün, gövdenin ya da kökün
  yinelenmesi (Rubino 2013, WALS 27). Aynı tümcede art arda gelen, aralarında yalnız boşluk olan
  iki sözcükte iki durum sayılır:

  1. Aynı biçim: küçük harfli yazılı biçimler aynı (``yavaş yavaş``). Sözcük türüne bakılmaz.
  2. Kök ya da gövde yinelemesi, ek ikincide (``el ele``, ``kendi kendine``, ``soluk soluğa``).
     Birinci sözcüğün Akana'da eksiz bir ad, sıfat, belirteç, adıl ya da ikileme (``Dup``)
     çözümlemesi var; bağlaç çözümlemesi yok, sayı çözümlemesi varsa ad çözümlemesi de var
     (``de deniz``, ``bir birim`` sayılmaz). İkincinin çözümlemelerinden birinin lemması
     birinciyle aynı, türü aynı beş türden biri. İkinci birinciyle başlar, ondan uzundur; son
     ünsüzün yumuşaması kabul edilir.

  Tek harfli ve rakam içeren sözcükler sayılmaz. Art arda üç ve daha çok aynı sözcük bir kez
  sayılır, bir sözcük iki yinelemeye girmez. Kapsam dışı: iki sözcüğü de ekli olanlar (``günden
  güne``), bitişik yazılanlar (``birbiri``), ``güzel mi güzel``, ``çatır çutur``.

- **Kısmi yineleme** (``akana_partial_reduplication_ratio``): ``bembeyaz``, ``sapasağlam``.
  Tanıma ön işlemede (``AkanaBackend.partial_reduplications``), biçim KL'nin 6. kuralıyla ortak
  ``units.pekistirme``'den.

- **M'li yineleme** (``akana_m_reduplication_ratio``; 2026-12-29, Efe): ``kitap mitap``, ``ev mev``.
  Göksel & Kerslake (2005) §9.2: ikinci sözcük birincinin aynısıdır, baştaki ünsüzün yerine ``m``
  gelir, ünlüyle başlayan sözcüğün başına ``m`` eklenir. Birinci ``m`` ile başlamaz. Sayılmayanlar:

  1. İkincisi üç harften kısa olanlar: soru eki (``bu mu``, ``su mu``), ``ve me``.
  2. İkincisinin Akana'da soru eki çözümlemesi olanlar (``duydu muydu``).
  3. İkincisi büyük harfle başlayanlar (``Çetin Metin``, ``Pall Mall``); ikisi de tümüyle büyük
     harfliyse sayılır.

  Yineleme olmayan ama kurala uyan ikililer sayılır (``etil metil``, Türkçe metindeki yabancı
  sözcükler: ``good mood``). Birleşiğin yinelenmesi (``tarih hocası marih hocası``) sayılmaz.

Üç ölçü de aracın kendisinindir. Payda varsayılan sözcük sayısıdır.
"""

from __future__ import annotations

import math
from typing import Any

from ..alphabet import _kucuk_harf
from ..units.stems import yumusamayla_baslar
from ..units.words import word_units

__all__ = ["REDUPLICATION_KEYS", "reduplication_ratios"]

REDUPLICATION_KEYS = ("akana_full_reduplication_ratio", "akana_partial_reduplication_ratio",
                      "akana_m_reduplication_ratio")

_UNLULER = frozenset("aeıioöuüâîû")

# Kök yinelemesinde birinci sözcüğün ve ikincinin lemmasının türü (Akana etiketleri).
_KOK_TURLERI = frozenset({"Noun", "Adj", "Adv", "Pron", "Dup"})


def _oran(pay: int, payda: int) -> float:
    return round(pay / payda, 5) if payda else math.nan


def _bosluk_komsulari(raw_text: str, words: list[str]) -> list[bool]:
    """``i``. öge: ``words[i]`` ile ``words[i + 1]`` arasında yalnız boşluk var mı."""
    parcalar = [(birim, bas, son) for birim, sozcuk, bas, son in word_units(raw_text, "tr")
                if sozcuk]
    if len(parcalar) != len(words):
        raise ValueError(f"word units ({len(parcalar)}) do not match words ({len(words)})")
    komsu = []
    for (b1, s1, e1), (b2, s2, e2) in zip(parcalar, parcalar[1:], strict=False):
        komsu.append(raw_text[s1:e1].endswith(b1) and raw_text[s2:e2].startswith(b2)
                     and not raw_text[e1:s2].strip())
    return komsu


def _sayilabilir(sozcuk: str) -> bool:
    return len(sozcuk) > 1 and not any(c.isdigit() for c in sozcuk)


def _kok_yinelemesi(birinci: str, ikinci: str, lemmalar1: Any, lemmalar2: Any) -> bool:
    turler1 = {tur for _, tur, _ in lemmalar1}
    if "Conj" in turler1 or ("Num" in turler1 and "Noun" not in turler1):
        return False
    if not any(lem == birinci and tur in _KOK_TURLERI and eksiz for lem, tur, eksiz in lemmalar1):
        return False
    return (len(ikinci) > len(birinci) and yumusamayla_baslar(ikinci, birinci)
            and any(lem == birinci and tur in _KOK_TURLERI for lem, tur, _ in lemmalar2))


def _m_yinelemesi(birinci: str, ikinci: str, lemmalar2: Any) -> bool:
    """``ikinci``, ``birinci``nin m'li yinelemesi mi; sözcükler metindeki yazımıyla gelir."""
    a, b = _kucuk_harf(birinci, "tr"), _kucuk_harf(ikinci, "tr")
    if len(b) < 3 or a.startswith("m") or b != "m" + (a if a[0] in _UNLULER else a[1:]):
        return False
    if ikinci[0].isupper() and not (birinci.isupper() and ikinci.isupper()):
        return False
    return not any(tur == "Ques" for _, tur, _ in lemmalar2)


def reduplication_ratios(raw_text: str, words: list[str], sentences: list[list[str]],
                         token_indices: list[int | None],
                         analysis_lemmas: Any = None,
                         partial_reduplications: Any = None) -> dict[str, float]:
    """Tam yineleme, kısmi yinelemeli sözcük ve m'li yineleme / sözcük.

    ``words`` varsayılan sözcükler, ``sentences`` onları tümce tümce verir. ``token_indices``
    her sözcüğün etiketli türcesi; ``analysis_lemmas`` ve ``partial_reduplications`` türce başına
    ön işlemenin Akana çıktısı (verilmezse kök yinelemesi ve kısmi yineleme sayılmaz, m'li
    yinelemede ``muydu`` gibi soru ekleri ayıklanmaz).
    """
    n = len(words)
    tumce = [k for k, cumle in enumerate(sentences) for _ in cumle]
    if len(tumce) != n:
        raise ValueError(f"sentences cover {len(tumce)} words, expected {n}")
    kucuk = [_kucuk_harf(w, "tr") for w in words]

    def ogesi(alan: Any, i: int, bos: Any) -> Any:
        t = token_indices[i]
        return alan[t] if alan and t is not None else bos

    komsu = _bosluk_komsulari(raw_text, words) if n > 1 else []
    tam = mli = 0
    i = 0
    while i < n - 1:
        a, b = kucuk[i], kucuk[i + 1]
        if komsu[i] and tumce[i] == tumce[i + 1] and _sayilabilir(a) and _sayilabilir(b):
            if a == b:
                tam += 1
                j = i + 2
                while j < n and komsu[j - 1] and tumce[j] == tumce[i] and kucuk[j] == a:
                    j += 1
                i = j
                continue
            if _kok_yinelemesi(a, b, ogesi(analysis_lemmas, i, ()),
                               ogesi(analysis_lemmas, i + 1, ())):
                tam += 1
                i += 2
                continue
            if _m_yinelemesi(words[i], words[i + 1], ogesi(analysis_lemmas, i + 1, ())):
                mli += 1
                i += 2
                continue
        i += 1
    kismi = sum(1 for i in range(n) if ogesi(partial_reduplications, i, False))
    return {"akana_full_reduplication_ratio": _oran(tam, n),
            "akana_partial_reduplication_ratio": _oran(kismi, n),
            "akana_m_reduplication_ratio": _oran(mli, n)}
