"""Öznitelik hesaplamalarının paylaştığı ayarlar.

Eşikler ve pencere boyutları fonksiyonların içine gömülmüyor; hepsi burada
tek bir dondurulmuş nesnede duruyor. Böylece iki fonksiyon kazara farklı
değer kullanamıyor ve kullanıcı istediğinde tek yerden değiştirebiliyor.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FeatureParams:
    """Öznitelik fonksiyonlarının eşikleri ve pencere boyutları."""

    # sözcüksel zenginlik
    mattr_window: int = 50
    mtld_threshold: float = 0.72
    mtld_min_tokens: int = 100       # McCarthy & Jarvis 2010 s. 384
    hdd_sample_size: int = 42
    msttr_segment_size: int = 100
    vocd_sample_min: int = 35        # McCarthy & Jarvis (2010) s. 383 · Kademe A
    vocd_sample_max: int = 50
    vocd_num_samples: int = 100      # her boy için çekiliş · s. 383
    vocd_num_runs: int = 3           # tüm işlem 3 tur, D ortalanır · s. 383
    vocd_min_tokens: int = 50
    vocd_random_seed: int = 42
    # Heaps β ölçüm noktası sayısı: metin boyunca eşit aralıklı (Tweedie & Baayen 1998 s.333;
    # 2026-10-27, Efe). En az uzunluk sınırı yok; bundan kısa metinde NaN.
    heaps_points: int = 20
    # brevity_b_window pencere boyu (2026-12-02, Efe): roman derleminde 500'lük pencerede b metin
    # uzunluğundan bağımsız (~0,33). Pencereden kısa metinde ikisi de (brevity_b da) NaN.
    brevity_window: int = 500
    # Brunet's W sabitleri. Kademe A — Brunet (1978): a s. 49, b s. 65.
    # Bazı ikincil kaynaklar a için 0.165 veriyor; aslı 0,172 der.
    # b = 0, b'siz biçimi verir (s. 49); V ≤ b iken değer NaN (2026-11-04, Efe).
    brunet_w_a: float = 0.172
    brunet_w_b: int = 20
    # biçimbilim — akana_verb_suffix_diversity: örneklem boyu (fiil), örneklem sayısı ve tohum.
    # Brezina & Pallotti (2019) s.107: MC10, 10 fiillik örneklem (yazarlar 10'un keyfi olduğunu,
    # kısa metin için 5'i de belirtir); s.108: 100 rastgele örneklem (2026-10-26, Efe).
    verb_suffix_window: int = 10
    verb_suffix_num_samples: int = 100
    verb_suffix_random_seed: int = 42   # vocd_random_seed ile aynı
    # okunabilirlik — kalyoncu_ttr: bundan uzun metinde kayan pencere (MATTR, adım 1);
    # Kalyoncu (2025) s.73: 500 sözcük (2026-10-27, Efe).
    kalyoncu_ttr_window: int = 500
    # Cümle uzunluğu dağılımı. `None` = "dile göre çözümle" (2026-09-24, Efe).
    # Why sentinel: eskiden bu iki alan 5 ve 30 diye sabit yazıyordu ve dile
    # özgü değerler ayrı bir `FeatureParams` nesnesinde tutuluyordu. O düzende
    # `FeatureParams(mattr_window=100)` yazan kullanıcı, dokunmadığı iki cümle
    # eşiğini de kalibre edilmemiş 5/30'a düşürüyordu — ölçüldü ve sessizdi.
    # Sentinel bunu kapatıyor: verilmeyen alan `SENT_THRESHOLDS_BY_LANG`'dan,
    # verilen alan kullanıcıdan gelir. 5/30 diye bir varsayılan artık yok.
    short_sent_threshold: int | None = None
    long_sent_threshold: int | None = None
    # bağımlılık ayrıştırma
    max_parse_depth: int = 20


DEFAULT_PARAMS = FeatureParams()

# Türkçe cümleler İngilizce'den kısa — aynı eşik iki dile uymuyor. Değerler
# gazete köşe yazılarında, varsayılan cümle kuralı ve varsayılan kelime birimiyle ölçülen cümle
# uzunluğu dağılımının 15. ve 85. yüzdeliğinden türetildi (2026-10-06, 0.4.0 ile yeniden ölçüldü
# 2026-11-30; TR: 137 yazar / 4.321 yazı / 198.395 cümle, EN: 30 yazar / 1.485 yazı / 52.743
# cümle). Yöntem ve ham yüzdelik tablosu:
# `docs/esik-kalibrasyonu.md`.
SENT_THRESHOLDS_BY_LANG: dict[str, tuple[int, int]] = {
    "tr": (4, 17),
    "en": (8, 32),
}

# Yalnız `SENT_THRESHOLDS_BY_LANG`'da olmayan bir dil için. `analyze()` dili
# {"tr", "en"} ile sınırladığı için bugün ulaşılamaz; yeni bir dil eklenirse
# devreye girecek nötr yedek. Kalibre edilmiş bir değer **değildir** ve
# kullanıcıya varsayılan olarak gösterilmez.
_KALIBRESIZ_ESIKLER = (5, 30)


def resolve_sent_thresholds(params: FeatureParams, lang: str) -> tuple[int, int]:
    """``(short_sent_threshold, long_sent_threshold)`` çiftini çözümler.

    Alan alan çözümlenir: kullanıcının verdiği sayı kazanır, vermediği alan
    ``lang`` için kalibre edilmiş değerde kalır. Yani ilgisiz bir alan
    değiştirmek (``FeatureParams(mattr_window=100)``) cümle eşiklerinin
    kalibrasyonunu bozmaz.

    Parameters
    ----------
    params
        Kullanıcının nesnesi ya da ``DEFAULT_PARAMS``.
    lang
        ``"tr"`` ya da ``"en"``. Tanınmayan dil nötr yedeğe düşer.

    Returns
    -------
    tuple[int, int]
        Kısa ve uzun cümle eşiği, ikisi de ``int``.

    Raises
    ------
    ValueError
        Kısa eşik uzun eşikten büyükse (2026-11-29, Efe): bir tümce iki tarafa birden girerdi.
    """
    kisa_kalibre, uzun_kalibre = SENT_THRESHOLDS_BY_LANG.get(lang, _KALIBRESIZ_ESIKLER)
    kisa = kisa_kalibre if params.short_sent_threshold is None else params.short_sent_threshold
    uzun = uzun_kalibre if params.long_sent_threshold is None else params.long_sent_threshold
    if kisa > uzun:
        raise ValueError(f"short_sent_threshold ({kisa}) must not exceed "
                         f"long_sent_threshold ({uzun}) for lang={lang!r}")
    return kisa, uzun
