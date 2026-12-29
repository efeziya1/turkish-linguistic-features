"""Öznitelik hesaplamalarının paylaştığı ayarlar.

Eşikler ve pencere boyutları fonksiyonların içine gömülmüyor; hepsi burada
tek bir dondurulmuş nesnede duruyor. Böylece iki fonksiyon kazara farklı
değer kullanamıyor ve kullanıcı istediğinde tek yerden değiştirebiliyor.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from numbers import Integral, Real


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
    # uzunluğuna bağlı değil. Pencereden kısa metinde ikisi de (brevity_b da) NaN.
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
    # okunabilirlik — long_word_ratio: uzun sayılan sözcüğün en az harf sayısı (2026-12-24, Efe).
    # Björnsson: "6 harften uzun" sözcük (Anderson 1983 s.491: seven or more letters). Yalnız
    # long_word_ratio'yu değiştirir; lix ve rix tanımlarındaki 7 sınırıyla hesaplanır.
    long_word_min_letters: int = 7
    # sözcük seçkinliği — wordfreq_rare_ratio: nadir sayılan sözcüğün en yüksek Zipf puanı, sınır
    # dahil (2026-12-24, Efe). van Heuven ve ark. (2014), QJEP 67(6), Tablo 1 notu: "Words with
    # Zipf values of 3 or lower are low-frequency words"; Zipf 3 = milyon sözcükte bir geçiş.
    # wordfreq_mean'i değiştirmez.
    rare_word_max_zipf: float = 3.0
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
    # Genel tümce kuralı (2026-12-15, Efe): "basic" (varsayılan; noktalama, boş satır ve ayraçta yalnız
    # işaret) ya da "complex" (bunlara ek olarak küçük harfle devam, ayraçtaki tümce ve çok tümceli
    # alıntı kuralları; 2026-12-17). Bütün
    # aracın tümcesi bu kuraldan gelir: Akana'ya giden tümceler, tümce ve sözcük sayıları, genel
    # kuralı kullanan okunabilirlik formülleri. Kaynağın kendi kuralını izleyen formüller (Flesch,
    # Çetinkaya-Uzun, Rix) etkilenmez. Ayrıntı ``units.sentences.SENTENCE_RULES``.
    sentence_rule: str = "basic"
    # Dil modeli isteyen öznitelikler (2026-12-29, Efe): ek paket ve indirilen model ister, çözümlemeyi
    # yavaşlatır, bu yüzden hepsi varsayılanda kapalıdır. Kapalıyken değer NaN, paket ve model
    # aranmaz. Açıkken paket ya da model eksikse çözümleme başlamadan hata verilir. Üçü
    # birbirinden bağımsızdır.
    berturk: bool = False                    # berturk_similarity, kalyoncu_coherence
    berturk_unpredictability: bool = False
    gpt2_surprisal: bool = False
    # Bu dört öznitelik NVIDIA kartında hesaplanır (2026-12-29, Efe). Kendiliğinden açılmaz: değer son
    # basamakta bilgisayara göre değişebilir. Kart kullanılamıyorsa hata verilir.
    gpu: bool = False
    # entity_variety_window pencere boyu (2026-12-23, Efe). Kaynaktan değil, aracın seçimi: 800 sözcükten
    # uzun 72 köşe yazısında 25–200 denendi; küçük pencere entity_density'yi yineliyor (50'de r 0,98),
    # büyük pencere metin uzunluğundan etkileniyor (200'de tam metin / ilk 400 sözcük oranı 1,10);
    # 100'de 0,96 ve 1,03. 2 × pencereden kısa metinde NaN (MATTR'deki kural).
    entity_window: int = 100

    def __post_init__(self) -> None:
        """Every field is checked here, so a wrong value fails at once and names its field
        instead of failing later inside ``analyze`` or giving a silent NaN (2026-12-03, Efe)."""
        for ad in _AT_LEAST_1:
            _whole_number(self, ad, 1)
        _whole_number(self, "heaps_points", 2)       # a line needs two points
        _whole_number(self, "brunet_w_b", 0)         # 0 gives the form without b
        for ad in ("vocd_random_seed", "verb_suffix_random_seed"):
            _whole_number(self, ad, None)
        for ad in ("short_sent_threshold", "long_sent_threshold"):
            if getattr(self, ad) is not None:
                _whole_number(self, ad, 1)
        mesaj = (f"sentence_rule must be 'basic' or 'complex' (default 'basic'), "
                 f"not {self.sentence_rule!r}")
        if not isinstance(self.sentence_rule, str):
            raise TypeError(mesaj)
        if self.sentence_rule not in ("basic", "complex"):
            raise ValueError(mesaj)
        for ad in ("berturk", "berturk_unpredictability", "gpt2_surprisal", "gpu"):
            if not isinstance(getattr(self, ad), bool):
                raise TypeError(f"{ad} must be True or False (default False), "
                                f"not {getattr(self, ad)!r}")
        _number(self, "mtld_threshold", "between 0 and 1, exclusive",
                lambda x: 0 < x < 1)
        _number(self, "brunet_w_a", "above 0, not infinite",
                lambda x: math.isfinite(x) and x > 0)
        _number(self, "rare_word_max_zipf", "of at least 0, not infinite",
                lambda x: math.isfinite(x) and x >= 0)
        if self.vocd_sample_min > self.vocd_sample_max:
            raise ValueError(f"vocd_sample_min ({self.vocd_sample_min}) must not exceed "
                             f"vocd_sample_max ({self.vocd_sample_max})")
        kisa, uzun = self.short_sent_threshold, self.long_sent_threshold
        if kisa is not None and uzun is not None and kisa > uzun:
            raise ValueError(f"short_sent_threshold ({kisa}) must not exceed "
                             f"long_sent_threshold ({uzun})")


# Fields that count words, samples or steps: a whole number of at least 1.
_AT_LEAST_1 = (
    "mattr_window", "mtld_min_tokens", "hdd_sample_size", "msttr_segment_size",
    "vocd_sample_min", "vocd_sample_max", "vocd_num_samples", "vocd_num_runs", "vocd_min_tokens",
    "brevity_window", "verb_suffix_window", "verb_suffix_num_samples", "kalyoncu_ttr_window",
    "max_parse_depth", "entity_window", "long_word_min_letters",
)


def _default(ad: str) -> object:
    deger = FeatureParams.__dataclass_fields__[ad].default
    return "set per language" if deger is None else deger


def _whole_number(params: FeatureParams, ad: str, en_az: int | None) -> None:
    """A whole number (NumPy too, not ``True``/``2.0``), at least ``en_az`` when given."""
    deger = getattr(params, ad)
    sinir = f" of at least {en_az}" if en_az is not None else ""
    mesaj = f"{ad} must be a whole number{sinir} (default {_default(ad)}), not {deger!r}"
    if isinstance(deger, bool) or not isinstance(deger, Integral):
        raise TypeError(mesaj)
    if en_az is not None and deger < en_az:
        raise ValueError(mesaj)


def _number(params: FeatureParams, ad: str, aralik: str, uygun: Callable[[float], bool]) -> None:
    """A number (NumPy too, not ``True``) inside the field's range."""
    deger = getattr(params, ad)
    mesaj = f"{ad} must be a number {aralik} (default {_default(ad)}), not {deger!r}"
    if isinstance(deger, bool) or not isinstance(deger, Real):
        raise TypeError(mesaj)
    if not uygun(float(deger)):
        raise ValueError(mesaj)


DEFAULT_PARAMS = FeatureParams()

# Türkçe tümceler İngilizceden kısa: aynı eşik iki dile uymuyor. Her dilde üç türün (köşe yazısı,
# meclis konuşması, Vikipedi maddesi) tümce uzunluklarının 15. ve 85. yüzdeliği alınır; dilin eşiği
# bu üç değerin ortalamasıdır, en yakın tam sayıya yuvarlanır (TR kısa 4, 4, 6 → 4,67 → 5; uzun
# 17, 23, 22 → 20,67 → 21; EN kısa 8, 11, 9 → 9,33 → 9; uzun 32, 37, 30 → 33). Tümceler
# varsayılan (`basic`) tümce kuralıyla ve varsayılan sözcükle sayıldı (tlf c807da6; 2026-12-23,
# Efe). Hiçbir eşik her türde aynı payı ayırmaz (Türkçede uzun tümce: köşe yazısı %8,0, meclis
# %17,6, Vikipedi %15,3); kullanıcı kendi eşiğini verebilir.
# Yöntem ve tablolar: `docs/esik-kalibrasyonu.md`; betikler: `scripts/threshold_calibration/`.
SENT_THRESHOLDS_BY_LANG: dict[str, tuple[int, int]] = {
    "tr": (5, 21),
    "en": (9, 33),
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
