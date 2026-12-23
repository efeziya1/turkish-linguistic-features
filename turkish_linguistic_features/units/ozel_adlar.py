"""Özel ad aralıkları: Akana'nın ad tanıyıcısıyla kişi, yer ve kurum adları (0.4.0, Efe).

Tek tanım burada: ``pipeline.akana_backend.AkanaBackend.proper_noun_spans`` (sözcük türü
düzeltmesi) ve tümce kuralı (ayraçta tek işaretten sonra gelen ad, ``sentences._ayracta_surer``;
2026-12-23, Efe) ikisi de bunu çağırır. ``akana`` işlevin içinde içe aktarılır: tümce kuralının
çoğu çağrısı ad tanıyıcıya hiç gerek duymaz, ``units``i içe aktarmak ucuz kalır.
"""

from __future__ import annotations

from functools import lru_cache

__all__ = ["ozel_ad_araliklari"]

# Özel ad sayılan ad türleri (Akana NER): kişi, yer, kurum. Tarih, para ve yüzde sayılmaz.
_OZEL_AD_TURLERI = frozenset({"PER", "LOC", "ORG"})


@lru_cache(maxsize=8)
def ozel_ad_araliklari(metin: str) -> tuple[tuple[int, int], ...]:
    """Kişi, yer ve kurum adlarının ``metin`` içindeki karakter aralıkları ``[başlangıç, bitiş)``.

    Akana'nın ad tanıyıcısından (``akana.extract_entities``). UD Türkçe ağaç bankalarının
    sınama bölümlerinde (10 banka, 85.629 sözcük) spaCy'nin ``PROPN`` etiketine eklenince özel ad
    F1 75,6 → 84,5; büyük harf kuralı 79,3, spaCy'nin kendi NER'i 79,4 kaldı (2026-11-25; ölçüm
    ``akana/sonuclar/ozel-ad``). Aynı metin için sonuç önbellekten gelir: bir metnin tümceleri
    birkaç yerde aynı kuralla sayılır (2026-12-23, Efe).
    """
    if not metin:
        return ()
    import akana

    return tuple((e.start, e.end) for e in akana.extract_entities(metin)
                 if e.label in _OZEL_AD_TURLERI)
