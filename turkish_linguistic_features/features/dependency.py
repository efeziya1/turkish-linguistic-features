"""Bağımlılık ağacı: ortalama mesafe, ortalama derinlik ve cümle sonu türü (T17).

``syntactic`` grubunun 20 anahtarı:

- ``arc_len_mean`` — ortalama bağımlılık mesafesi (MDD2)
- ``parse_depth_mean`` — ortalama hiyerarşik mesafe (MHD2)
- ``head_final_ratio`` — bağlı sözcüğü başından önce gelen bağ / bağ (Liu 2010)
- ``ov_ratio`` — başından önce gelen nesne / nesne (Liu 2010)
- ``subordinate_clauses_per_sent``, ``coordinate_clauses_per_sent`` — tümce başına yan tümce ve
  bağlı (sıralı) tümce
- 14 × ``sentfinal_*`` — son kelimesi o türde olan cümle / cümle

Kaynak: Liu (2008) mesafeyi, Jing & Liu (2015) derinliği ve ikisinin metin
düzeyini tanımlıyor. Kararlar (2026-09-17, Efe):

- Metin değeri = cümle değerlerinin ortalaması (Jing & Liu 2015, formül 3–4).
  Liu (2008, formül 2) bütün bağları tek havuzda ortalıyor; bu yol seçilmedi.
- Noktalama ve sembol (``NON_WORD_POS``) atılır ve kelimeler yeniden
  sıralanır ("punctuation marks are rejected", Jing & Liu 2015). Kökün
  mesafesi ve derinliği sayılmaz. Kelimesi kökten ibaret cümle hesaba girmez.
- Harf ya da rakam içermeyen token (emoji) da sözcük sayılmaz (2026-12-03, Efe).
- ``head_final_ratio``: bütün metnin bağları tek havuzda sayılır, cümle ortalaması alınmaz
  (Liu 2010 s.1570). Noktalama ve kök ``arc_len_mean``'deki gibi dışarıda kalır; Liu
  noktalamayı anmıyor (2026-12-09, Efe).
- ``ov_ratio``: Liu gibi bütün nesne bağları sayılır, başın türüne bakılmaz (2026-12-29, Efe).
- Yan tümce UD'nin dört türüdür (``csubj``, ``ccomp``/``xcomp``, ``advcl``, ``acl``; de Marneffe
  ve ark. 2021 §3.3.2). Bağlı tümcede ``conj`` bağının iki ucu da eylemdir (``VERB``/``AUX``);
  UD aynı bağı sözcük ve öbekte de kullanır. Payda, bu grubun tümcesidir: ayrıştırıcının içinde
  sözcük olan tümcesi (2026-12-29, Efe).
- Cümle sonu: noktalama atlanır; 13 türe girmeyen son ``sentfinal_other_ratio``'a
  düşer, 14 oranın toplamı 1.
- ``dep_*`` oranları, ``_cv``/``_max`` özetleri, bağlaç ve sıfat ayrımı,
  devriklik ve mesafe entropisi çıkarıldı; ``dep_*`` sonra yeniden bakılacak. Baş-son oranı
  (``head_final_ratio``) 2026-12-09'da eklendi (Efe).

spaCy'nin İngilizce modeli UD değil, başka bir ağaç şeması kullanıyor;
İngilizce ve Türkçe değerler karşılaştırılamaz (T21'de yeniden bakılacak).
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence

from ..params import DEFAULT_PARAMS, FeatureParams
from ..units.words import is_word_token
from ..vocab import NON_WORD_POS, SENT_FINAL_POS

DepToken = tuple[int, str, str, int]   # (sıra, POS, ilişki, baş sırası); kök kendini gösterir

# İngilizce model ClearNLP adlarını kullanır: dobj, csubjpass, relcl, pcomp (after *reading*).
_NESNE = frozenset({"obj", "dobj"})
_YAN_TUMCE = frozenset({"csubj", "ccomp", "xcomp", "advcl", "acl", "csubjpass", "relcl", "pcomp"})
_EYLEM = frozenset({"VERB", "AUX"})

_SONLAR = tuple(p.lower() for p in SENT_FINAL_POS) + ("other",)


def _derinlik(baslar: dict[int, int], baslangic: int, max_depth: int) -> int:
    """Kelimeden köke adım sayısı; döngüde ya da ``max_depth``'te durur."""
    derinlik = 0
    su_an = baslangic
    gorulen = {baslangic}
    while derinlik < max_depth:
        bas = baslar.get(su_an, su_an)
        if bas == su_an or bas in gorulen:
            break
        gorulen.add(bas)
        su_an = bas
        derinlik += 1
    return derinlik


def _ortalama(degerler: list[float]) -> float:
    return round(sum(degerler) / len(degerler), 5) if degerler else math.nan


def dependency_features(dep_data: Sequence[Sequence[DepToken]],
                        params: FeatureParams = DEFAULT_PARAMS,
                        sentence_tokens: Sequence[Sequence[str]] | None = None,
                        ) -> dict[str, float]:
    """``syntactic`` grubunun 20 anahtarı; girdi cümle başına token dizisi.

    ``params.max_parse_depth`` 1'den küçükse ``ValueError`` (2026-11-29, Efe).

    ``sentence_tokens`` gives the text of each token, aligned with ``dep_data``. When given, a
    token with no letter or digit is not a word either (an emoji spaCy tags ``INTJ``), as in the
    library's word unit (2026-12-03, Efe). A sentence whose length differs from its
    ``dep_data`` sentence is a preprocessing error → ``ValueError``.
    """
    if params.max_parse_depth < 1:
        raise ValueError(f"max_parse_depth must be at least 1: {params.max_parse_depth}")
    if sentence_tokens is not None and (
            len(sentence_tokens) != len(dep_data)
            or any(len(m) != len(c) for m, c in zip(sentence_tokens, dep_data, strict=True))):
        raise ValueError("sentence_tokens and dep_data are not aligned — preprocessing error")
    mdd: list[float] = []
    mhd: list[float] = []
    sonlar: Counter[str] = Counter()
    bas_son = bag = nesne = ov = yan = bagli_tumce = 0
    for c, cumle in enumerate(dep_data):
        metinler = sentence_tokens[c] if sentence_tokens is not None else None
        kelimeler = [t for k, t in enumerate(cumle) if t[1] not in NON_WORD_POS
                     and (metinler is None or is_word_token(metinler[k]))]
        if not kelimeler:
            continue
        son = kelimeler[-1][1]
        sonlar[son.lower() if son in SENT_FINAL_POS else "other"] += 1
        sira = {t[0]: k for k, t in enumerate(kelimeler)}
        baslar = {t[0]: t[3] for t in cumle}
        bagli = [t for t in kelimeler if t[3] != t[0]]
        mesafeler = [abs(sira[t[0]] - sira[t[3]]) for t in bagli if t[3] in sira]
        bag += len(mesafeler)
        bas_son += sum(1 for t in bagli if t[3] in sira and sira[t[0]] < sira[t[3]])
        tur = {t[0]: t[1] for t in kelimeler}
        for t in bagli:
            iliski = t[2].split(":")[0].lower()
            if iliski in _NESNE and t[3] in sira:
                nesne += 1
                ov += sira[t[0]] < sira[t[3]]
            yan += iliski in _YAN_TUMCE
            bagli_tumce += iliski == "conj" and t[1] in _EYLEM and tur.get(t[3]) in _EYLEM
        if mesafeler:
            mdd.append(sum(mesafeler) / len(mesafeler))
        if bagli:
            derinlikler = [_derinlik(baslar, t[0], params.max_parse_depth) for t in bagli]
            mhd.append(sum(derinlikler) / len(derinlikler))
    n_cumle = sum(sonlar.values())
    sonuc = {"arc_len_mean": _ortalama(mdd), "parse_depth_mean": _ortalama(mhd),
             "head_final_ratio": round(bas_son / bag, 5) if bag else math.nan,
             "ov_ratio": round(ov / nesne, 5) if nesne else math.nan,
             "subordinate_clauses_per_sent": round(yan / n_cumle, 5) if n_cumle else math.nan,
             "coordinate_clauses_per_sent":
                 round(bagli_tumce / n_cumle, 5) if n_cumle else math.nan}
    for ad in _SONLAR:
        sonuc[f"sentfinal_{ad}_ratio"] = round(sonlar[ad] / n_cumle, 5) if n_cumle else math.nan
    return sonuc
