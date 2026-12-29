"""docs/dogrulama-raporu.md dosyasını üretir (T31).

Her öznitelik için, dayandığı kaynağın yayımladığı sayıyla karşılaştırmasını
tablolar. Kapsam listesi registry'den üretilir — elle tutulmaz, yani hiçbir
öznitelik rapordan kaçamaz.

Kullanım::

    python scripts/generate_verification_report.py

Bu dosya elle DÜZENLENMEZ. Karşılaştırma eklemek için aşağıdaki
``KARSILASTIRMALAR`` tablosuna satır yazın; testler
(``tests/test_kaynak_esligi.py``) aynı tabloyu okuyor, yani rapor ile
testler ayrışamaz.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

import turkish_linguistic_features as tlf
from turkish_linguistic_features.features.lexical import brunet_w

# Kapsam ölçülürken kullanılan örnek metinler. İçerikleri önemsiz —
# yalnız taban şemanın bütün anahtarlarını üretmeye yarıyorlar.
ORNEK_METIN = {
    "tr": "Bu bir deneme metnidir. İkinci cümle burada duruyor, üçüncüsü de geldi.",
    "en": "This is a test sentence. A second one is here, and a third follows.",
}

# ── Kalyoncu & Memiş (2024) Ek-1'deki üç okunabilirlik örneği ─────────
#
# Telif: bunlar makalede yayımlanmış 100 kelimelik örneklerdir ve doğrulama
# amacıyla, hem makale hem özgün ders kitabı gösterilerek alıntılanmıştır.
# Kaynak metinlerin tamamı depoya girmez.

# Metin 1 — Başkaya (2019) s.26, aktaran Kalyoncu & Memiş (2024) Ek-1
METIN_1 = (
    'Yakın zamana kadar köylerde yaşamış veya hâlen yaşamakta olan kişilerin '
    'anılarında dün gibi yaşayan köy odaları geleneği, Türk konukseverliğinin '
    'en iyi örnekleri arasındadır. Köylerdeki köy odalarının konukları, bir '
    'yerden bir yere gitmekte olan yolcular olduğu kadar, köye ticaret amacı '
    'ile gelen veya zanaat sahibi insanlar da olabilmekteydi. Çerçiler, testi '
    'bardak satanlar, ürettiği malı değiş yoluyla veya para ile ticaret '
    'yapanlar, halatçılar, gezici kalaycılar, orakçılar vb. olmak üzere köye '
    'bir nedenle gelenler istediği kadar bu köy odalarında konuk olarak '
    "kalabiliyorlardı. Anadolu'nun birçok köyünde neredeyse her sülalenin köy "
    'odası vardı. Bu köy odaları ya o sülalelerin ya da önde gelen büyüğünün '
    'adıyla anılıyordu.'
)

# Metin 2 — İnan (2023) s.143, aktaran Kalyoncu & Memiş (2024) Ek-1
METIN_2 = (
    'Atatürk, okul programlarıyla bizzat meşgul olur, okutulan kitapları '
    'gözden geçirir ve özellikle tarih derslerinin, ulusun bilincini '
    'yükselteceğine inanır ve Türklük dünyasının tarihini bir bütün olarak, '
    'uygarlık unsurlarına daha çok önem verilerek incelenmesini ve '
    'okutulmasını isterdi. O, Türk büyüklerinden Alparslanlar, Fatihler, '
    'Yavuz ve Kanunilerin hayranı olmakla beraber, bizzat uygarlık eserleri '
    'vücuda getirmiş olan Mimar Sinanlar ve Piri Reislere de ayrı bir değer '
    'verirdi. Çünkü devlet başında ordular yönetmiş kişiler, tarihte Türk '
    'şanını ne kadar yükseltmişlerse diğerleri de Türk dünyasına ölmez '
    'eserler vermişlerdir. Atatürk, her devirde Türk’ün uygarlık yapısına '
    'hizmet eden her bireyin değerini takdir etmenin zorunlu olduğunu prensip '
    'olarak kabul etmişti.'
)

# Metin 3 — Baykent (2017) s.506-507, aktaran Kalyoncu & Memiş (2024) Ek-1
METIN_3 = (
    'Anlam, türetilmiş niyetliliğin bir biçimidir. Konuşan kişinin asli ya da '
    'içsel niyetliliği sözcüklere, cümlelere, işaretlere, sembollere vs. '
    'aktarılmıştır. Anlamlı bir biçimde dile getirilirlerse, bu sözcükler, '
    'cümleler, işaretler ve semboller artık konuşan kişinin düşüncelerinden '
    'türetilmiş niyetliliğe sahiptirler. Sadece uzlaşıma dayalı dilbilimsel '
    'anlam taşımakla kalmazlar, konuşanın kastettiği anlamı da taşırlar. Bir '
    'dilin sözcüklerinin ve cümlelerinin uzlaşımsal niyetliliği, konuşan kişi '
    'tarafından bir söz edimi icra etmek için kullanılabilir. Konuşan kişi '
    'bir söz edimi yerine getirirse, bu semboller üzerine kendi niyetliliğini '
    'yükler. Fakat konuşan kişi bunu tam olarak nasıl yapmaktadır? Daha önce '
    'niyetliliği ele alıp tartışırken yerine getirilme şartlarının açıklamaya '
    'çalıştığım anlamda, niyetliliği anlamak için anahtar mahiyetinde '
    'olduğunu görmüştük.'
)

# ── durum sözlüğü ─────────────────────────────────────────────────────
BIREBIR = "birebir"
SAPMA = "belgelenmis_sapma"
ACIK = "acik"                       # doğrulanabilir ama kaynakta örnek yok
KAYNAK_YOK = "kaynak_yok"           # yalın tanım — aday değil
SEMA = "etiket_semasi"              # etiket oranı: dış şemanın kategorisi — aday değil
ARACA_OZGU = "araca_ozgu"           # formül kaynaktan, uygulama bizden — aday değil
KALIBRE = "kalibre"                 # eşik kendi kalibrasyonumuzdan — aday değil
UYUSMAZLIK = "uyusmazlik"

_SIMGE = {BIREBIR: "✅", SAPMA: "🟡", ACIK: "🔍", KAYNAK_YOK: "⚪",
          SEMA: "⚫", ARACA_OZGU: "🔧", KALIBRE: "📐", UYUSMAZLIK: "❌"}

# Doğrulama ADAYI olan durumlar — gerçek payda bu. Aday olmayanlar (yalın
# tanım, etiket oranı, araca özgü, kalibre edilmiş) ayrı sayılır; hepsini tek kovada
# toplamak raporu olduğundan kötü gösteriyordu (2026-09-24, Efe). "Türev" ikiye
# ayrıldı (2026-10-26, Efe).
ADAY_DURUMLAR = (BIREBIR, SAPMA, ACIK, UYUSMAZLIK)
ADAY_OLMAYAN = (KAYNAK_YOK, SEMA, ARACA_OZGU, KALIBRE)

# Formülü bir kaynaktan gelen ama **uygulaması araca ait** ölçüler.
# Karşılaştırılacak yayımlanmış bir sayı yok ve olamaz: ölçüyü biz tanımladık,
# kimse onu yayımlamadı. ``long_sent_ratio``'yu kendi kalibrasyonumuza karşı
# sınamak kendi cevabımıza bakıp sınav olmak demekti (2026-09-24, Efe).
#
# Listeler elle tutulur, künye metninden regex'le çıkarılmaz — künye düz yazıdır
# ve bir sözcük değişince sınıflandırma sessizce kayar.
# ``test_araca_ozgu_ve_kalibre_kunyeleri_isaretli`` her birinin künyesinin bunu hâlâ
# açıkça söylediğini sınıyor.
ARACA_OZGU_ANAHTARLARI = frozenset({
    "punct_entropy",            # Shannon'ın formülü, noktalamaya uygulama bizim
    "sent_len_entropy",         # Shannon'ın formülü, cümle uzunluğuna bizim
    "polysyllabic_word_ratio",  # SMOG'un girdisinin oran biçimi, McLaughlin'in değil
    # Kavram dilbilgisinden (ön/art ünlü, uyum), ölçü bizim (2026-12-04, Efe).
    "harmony_rounding_ratio",
    # Açık hece kavramı ve hece sınırı kaynaktan, metindeki oranı bizim (2026-12-29, Efe).
    "open_syllable_ratio",
    "closed_syllable_ratio",
    # Shannon'ın formülü, Akana eklerinin ikililerine uygulama bizim (2026-12-08, Efe).
    "akana_suffix_bigram_entropy",
    # Popescu'nun b'si, pencereleme ve 500'lük pencere bizim (2026-12-08, Efe).
    "brevity_b_window",
    # Lee & Lee'nin ad sayımları, kayan pencere ve 100'lük pencere bizim (2026-12-23, Efe).
    "entity_variety_window",
    # Yinelemenin tanımı alanyazından, metindeki sıklığını ölçmek bizim (2026-12-24, Efe).
    "akana_full_reduplication_ratio",
    "akana_partial_reduplication_ratio",
    "akana_m_reduplication_ratio",
    # Bağ türleri UD'den, tümce başına sayım bizim (2026-12-29, Efe).
    "subordinate_clauses_per_sent",
    "coordinate_clauses_per_sent",
})
KALIBRE_ANAHTARLARI = frozenset({
    "short_sent_ratio",         # eşik kendi kalibrasyonumuzdan
    "long_sent_ratio",          # eşik kendi kalibrasyonumuzdan
})

# Bir ÖLÇÜ değil, dış bir ETİKET ŞEMASININ kategorisini sayan öznitelikler.
# de Marneffe'in makalesi "case_loc_ratio = 0,07" diye bir sayı basmaz ve
# basamaz — şema kategorileri tanımlar, ölçüm yayımlamaz. Bu satırlar
# doğrulama adayı değildir.
#
# Ölçüt künyenin BAŞLANGICI: künye şemayla başlıyorsa satır şema
# kategorisidir. Şemayı sonradan anan künyeler (``akana_suffix_bigram_entropy``:
# "Shannon (1948) — the entropy formula; Akana …") şema kategorisi değildir; o anahtar
# araca özgü listesindedir (2026-12-08, Efe).
SEMA_ONEKLERI = ("de Marneffe et al. (2021)", "Akana (a Rust port")

# Birebir sayılmak için gereken yakınlık: yayımlanan değerin %1'i. Kaynaklar
# ara değerleri yuvarlayarak bastığı için mutlak eşitlik beklenmiyor. Göreli
# olmasının nedeni ölçekten bağımsızlık: sabit mutlak fark 0-1 arası oranlarda
# (ttr) çok gevşek, yüzlerle ölçülen değerlerde (curve_length ≈ 134) çok
# sıkıydı. ``abs_tol`` bir tolerans değil, kayan nokta güvenliği: beklenen
# değer 0 iken (Ateşman'ın "en zor metin" ucu) göreli tolerans da 0'a düşer ve
# en küçük kayan nokta artığı satırı düşürürdü.
TOLERANS_GORELI = 0.01
_MUTLAK_TABAN = 1e-9


def _basamakta_esit(bizim: float, beklenen: float, basamak: int) -> bool:
    """Aracın değeri, kaynağın bastığı ondalığa yuvarlanınca yayımlanan değere eşit mi
    (2026-12-10, Efe). Yarım değer yukarı yuvarlanır (0,145 → 0,15), kaynakların yaptığı gibi."""
    from decimal import ROUND_HALF_UP, Decimal
    birim = Decimal(1).scaleb(-basamak)
    return (Decimal(repr(bizim)).quantize(birim, rounding=ROUND_HALF_UP)
            == Decimal(repr(beklenen)).quantize(birim, rounding=ROUND_HALF_UP))


# Kanıtın türü. Aradaki fark önemli: uçtan uca karşılaştırma kaynağın
# **metnini** çözümleme hattından geçirir, yani tokenizasyonu, hecelemeyi ve cümle
# bölmeyi de sınar. Formül karşılaştırması fonksiyona girdileri doğrudan
# verir — formülü doğrular, çözümleme hattını değil.
UCTAN_UCA = "end-to-end"
FORMUL = "formula"


def _iki(tr: str, en: str) -> dict[str, str]:
    """Bizim yazdığımız metin, iki dilde. Künyeler ve kaynağın kendi
    etiketleri (``Text 1``, ``Table 9``) çevrilmez; düz ``str`` kalır."""
    return {"tr": tr, "en": en}


def _dilde(metin: str | dict[str, str], lang: str) -> str:
    return metin[lang] if isinstance(metin, dict) else metin


class Karsilastirma:
    """Bir anahtarın kaynaktaki yayımlanmış değeriyle karşılaştırması."""

    def __init__(self, kaynak: str, ornek: str | dict[str, str], beklenen: float,
                 hesapla, gerekce: str | dict[str, str] = "",
                 tur: str = UCTAN_UCA, aritmetik: float | None = None,
                 basamak: int | None = None) -> None:
        self.kaynak = kaynak
        self.ornek = ornek
        self.beklenen = beklenen
        self.hesapla = hesapla          # () -> float
        self.gerekce = gerekce          # sapma varsa NEDEN
        self.tur = tur                  # UCTAN_UCA | FORMUL
        # Kaynağın kendi verdiği girdilerin aritmetik olarak verdiği değer; yalnız kaynağın
        # bastığı sayı bununla çelişiyorsa yazılır (aritmetik istisnası, 2026-10-19, Efe;
        # 2026-12-10'da QUITA ttr Text 2'ye özel olmaktan çıkıp genel kural oldu).
        self.aritmetik = aritmetik
        # Kaynağın bastığı ondalık sayısı (0,14 → 2). Verilirse, aracın değeri o ondalığa
        # yuvarlanınca yayımlanan değere eşitse de örtüşür (2026-12-10, Efe).
        self.basamak = basamak


def _msp_ornegi() -> float:
    """Xanthos & Gillis (2010) p.12, example (2): MSP of five English verb tokens."""
    from turkish_linguistic_features.features.morphological import surface_per_lemma
    bicimler = ["have", "are", "have", "am", "are"]
    return surface_per_lemma(bicimler, [(b, "VERB") for b in bicimler],
                             ["have", "be", "have", "be", "be"], "en")["surface_per_lemma"]


def _kalyoncu_metin(no: int) -> dict[str, float]:
    """Ek-1'deki metinlerden birinin özniteliklerini verir."""
    return tlf.analyze((METIN_1, METIN_2, METIN_3)[no - 1], lang="tr")


_KM_ONBELLEK: dict[int, dict[str, float]] = {}


def _km(no: int, anahtar: str) -> float:
    if no not in _KM_ONBELLEK:
        _KM_ONBELLEK[no] = _kalyoncu_metin(no)
    return _KM_ONBELLEK[no][anahtar]


_KM = "Kalyoncu & Memiş (2024) Table 9"


def _bezirci_e7(h3: float, h4: float, h5: float, h6: float) -> float:
    """Bezirci & Yılmaz denk. (7): hece sayımlarından ara değer."""
    return h3 * 0.84 + h4 * 1.5 + h5 * 3.5 + h6 * 26.25


def _bezirci_e9(oks: float, e7: float) -> float:
    """Bezirci & Yılmaz denk. (9): karekök adımı.

    Tablo 5 tam olarak bunu tablolıyor — ``E7`` makalenin bastığı ara değer,
    yeniden hesaplanmıyor. Katsayı adımını Tablo 3 satırları sınıyor.
    """
    return math.sqrt(oks * e7)


def _atesman(hece_basina: float, sozcuk_basina: float) -> float:
    """Ateşman denk. (2), doğrudan."""
    return 198.825 - 40.175 * hece_basina - 2.610 * sozcuk_basina


def _jing_liu(alan: str) -> float:
    """Jing & Liu (2015) s.164 Figure 3: 'Mr. Nixon was to leave China today'."""
    from turkish_linguistic_features.features.dependency import dependency_features
    cumle = [(0, "PROPN", "flat", 1), (1, "PROPN", "nsubj", 2),
             (2, "VERB", "root", 2), (3, "PART", "mark", 2),
             (4, "VERB", "xcomp", 3), (5, "PROPN", "obj", 4),
             (6, "NOUN", "obl", 4)]
    return dependency_features([cumle])[alan]


# ── QUITA örnek metinlerinin TAM sıklık dağılımı ──────────────────────
#
# Kaynak: QUITA kılavuzu §15.3 "Word list of Text 1 and Text 2" (s.99-104).
# Text 1 = Nineteen Eighty-Four'ın ikinci paragrafı, Text 2 = Animal Farm'ın
# ilk paragrafları (§15.1, §15.2). Kılavuzun kendi ölçümleri bu iki metne ait.
#
# **Burada yalnız SAYILAR duruyor** — kelime yok, metin yok. Frekans dağılımı
# türetilmiş sayısal bir veridir; ondan metin geri kurulamaz. Telifli eser
# depoya girmiyor (2026-09-24, Efe kararı).
#
# Tokenizasyon bir kez doğrulandı: kılavuzun metinleri
# ``re.findall(r"[a-z]+", metin.lower())`` ile tokenlandığında N=179/202 ve
# V=119/121 çıkıyor — kılavuzun bastığı değerlerin aynısı. Kural tire ve
# kesme işaretini böler (``forty-five`` → ``forty`` + ``five``); kılavuzun
# kelime listesinde hiç tireli ya da kesmeli madde yok.
# Aynı veri ``tests/test_frequency_structure.py``'de de duruyor
# (``ORWELL_1984`` / ``ANIMAL_FARM``); ``test_quita_spektrumlari_ayni``
# ikisinin ayrışmadığını sınıyor.
def _rle(ciftler: list[tuple[int, int]]) -> list[int]:
    """(frekans, kaç tip) çiftlerini düz listeye açar."""
    return [f for f, n in ciftler for _ in range(n)]


_T1 = _rle([(16, 1), (7, 3), (5, 2), (3, 4), (2, 11), (1, 98)])   # N=179, V=119
_T2 = _rle([(20, 1), (9, 1), (8, 1), (7, 1), (4, 5), (3, 6),
            (2, 14), (1, 92)])                                    # N=202, V=121


def _quita_spektrum(bas: list[int], n: int = 0):
    """Sıklık dizisini numpy dizisine çevirir (azalan sırada)."""
    import numpy as np
    return np.array(sorted(bas, reverse=True), dtype=float)


def _h_point(bas: list[int], n: int) -> float:
    from turkish_linguistic_features.features.frequency_structure import h_point
    return h_point(_quita_spektrum(bas, n))


def _r1(bas: list[int], n: int) -> float:
    from turkish_linguistic_features.features.frequency_structure import (
        h_point,
        vocab_richness_r1,
    )
    f = _quita_spektrum(bas, n)
    return vocab_richness_r1(f, n, h_point(f))["vocab_richness_r1"]


def _liu_mdd() -> float:
    """Liu (2008) denk. (1) örneği: 'I actually live in Beijing' → 5/4."""
    from turkish_linguistic_features.features.dependency import dependency_features
    cumle = [(0, "PRON", "nsubj", 2), (1, "ADV", "advmod", 2),
             (2, "VERB", "root", 2), (3, "ADP", "case", 2),
             (4, "PROPN", "obl", 3)]
    return dependency_features([cumle])["arc_len_mean"]


def _mtld_kismi_faktor() -> float:
    """McCarthy & Jarvis (2010) s.385 — kısmi faktörün yayımlanmış örneği.

    Makale şunu yazıyor: ".887 forms **40.4%** of the range between 1.00 and
    the full factor of .720". 47 ayrı tip + aynı tipten 6 tekrar = 53 token
    dizisinde TTR hiç 0,72'ye inmiyor, yani tam faktör kapanmıyor; geriye
    yalnız kısmi faktör kalıyor. MTLD = token / faktör olduğundan faktör
    token/MTLD ile geri okunuyor. Üretim kodu (`_mtld_tek_yon`) çalışıyor,
    formül burada yeniden yazılmıyor.
    """
    from turkish_linguistic_features.features.lexical import _mtld_tek_yon
    tokenlar = [f"w{i}" for i in range(47)] + ["w0"] * 6
    return len(tokenlar) / _mtld_tek_yon(tokenlar, 0.72)


def _cl_sinif(cloze_yuzde: float) -> float:
    """Coleman & Liau (1975) s.284: cloze % → sınıf düzeyi."""
    return -27.4004 * (cloze_yuzde / 100) + 23.06395


_CL_METIN = ("Alpha beta gamma delta epsilon zeta. "
             "Eta theta iota kappa lambda mu nu.")


def _cl_iki_denklem() -> float:
    """Makalenin İKİ denklemi ardışık uygulanınca çıkan sınıf düzeyi.

    Coleman & Liau önce cloze % kestiriyor (``141.8401 - .214590 L +
    1.079812 S``), sonra Tablo 1'in altındaki denklemle sınıfa çeviriyor.
    Bizim ``coleman_liau`` bu ikisinin birleşimi — makalede o hâliyle
    basılmıyor. L ve S üretim kodunun kendi sayımından alınıyor ki iki yol
    aynı girdiyi görsün.
    """
    from turkish_linguistic_features.features.readability import _harf_sayisi
    from turkish_linguistic_features.units.sentences import _CUMLE_SONU, cumle_sayisi
    from turkish_linguistic_features.units.words import kelime_birimleri
    kelimeler, _ = kelime_birimleri(_CL_METIN, "en")
    cumle = cumle_sayisi(_CL_METIN.split(), _CUMLE_SONU["complex"], "en")
    from turkish_linguistic_features.features.lexical import _harf_sayilabilir
    harfler = [_harf_sayisi(k) for k in kelimeler if _harf_sayilabilir(k)]
    L = 100 * sum(harfler) / len(harfler)
    S = 100 * cumle / len(kelimeler)
    return _cl_sinif(141.8401 - 0.214590 * L + 1.079812 * S)


def _quita(anahtar: str, bas: list[int]) -> float:
    """QUITA örnek metninin sıklık dağılımından bir göstergeyi hesaplar.

    Bütün göstergeler yalnız sıklık dağılımına bakar, metne değil — bu
    yüzden kılavuzun yayımladığı dağılım girdi olarak yeterlidir.
    """
    import numpy as np

    import turkish_linguistic_features.features.frequency_structure as F
    from turkish_linguistic_features.features.lexical import shannon_entropy

    fr = _quita_spektrum(bas)
    N, V = int(fr.sum()), len(fr)
    h = F.h_point(fr)
    if anahtar == "h_point":
        return h
    if anahtar == "ttr":
        return V / N
    if anahtar == "lambda_pa":
        return F.lambda_pa(F.curve_length(fr)["curve_length"], N)["lambda_pa"]
    if anahtar == "writers_view_alpha":
        return F.writers_view(int(fr[0]), V, h)["writers_view_alpha"]
    if anahtar == "vocab_richness_r1":
        return F.vocab_richness_r1(fr, N, h)["vocab_richness_r1"]
    if anahtar == "vocab_richness_r4":
        return F.vocab_richness_r4(fr, N, V)["vocab_richness_r4"]
    if anahtar == "repeat_rate":
        return F.repeat_rate(fr, N)["repeat_rate"]
    if anahtar == "rr_mcintosh":
        return F.rr_mcintosh(F._repeat_rate_unrounded(fr, N), V)["rr_mcintosh"]
    if anahtar == "hapax_token_ratio":
        return float(np.sum(fr == 1)) / N
    if anahtar == "gini_coef":
        return F.gini_coef(fr, N, V)["gini_coef"]
    if anahtar == "curve_length":
        return F.curve_length(fr)["curve_length"]
    if anahtar == "curve_length_r":
        return F.curve_length_indicator(fr, h)["curve_length_r"]
    if anahtar == "adjusted_modulus":
        return F.adjusted_modulus(int(fr[0]), V, h, N)["adjusted_modulus"]
    if anahtar == "entropy":
        return shannon_entropy(fr)
    raise KeyError(anahtar)


def _quita_activity(fiil: int, sifat: int) -> float:
    """QUITA §6.2.2 ``Q = V / (V + A)`` — fiil ve sıfat **tip** sayılarından.

    Kılavuz sayıları veriyor (Text 1: 26 fiil / 14 sıfat → 0,65; Text 2:
    35 / 8 → 0,814) ama hangi kelimelerin fiil/sıfat sayıldığını listelemiyor
    ve kendi POS etiketleyicisini (NLTK) kullanıyor. Bu satır **formülü**
    sınıyor, etiketlemeyi değil.
    """
    from turkish_linguistic_features.features.syntactic import activity_ratio
    pos = [("v", "VERB")] * fiil + [("a", "ADJ")] * sifat
    return activity_ratio(pos)["activity_ratio"]


def _cl_bizim() -> float:
    """Aynı metin çözümleme hattından geçince çıkan ``coleman_liau``."""
    from turkish_linguistic_features.features.readability import general_readability_formulas
    return general_readability_formulas(
        _CL_METIN, _CL_METIN.split(), "en")["coleman_liau"]


# ── Kincaid ve ark. (1975) Ek A — 18 test pasajı ──────────────────────
#
# Ek A (basılı s.23-30) pasajların METNİNİ, Tablo 1 (s.8-9) ve Tablo 2
# (s.12) o pasajlar için kaynağın hesapladığı DEĞERLERİ basıyor. İkisi ayrı
# yerlerde; doğrulamak isteyen tabloya bakmalı, Ek A'ya değil.
#
# Telif: ABD Donanması teknik raporu = ABD hükümet eseri, kamu malı.
# Pasajlar tests/veri/kincaid/ altında; gerekçe o dizinin README'sinde.

_KINCAID_VERI = Path(__file__).resolve().parents[1] / "tests" / "veri" / "kincaid"

# Tablo 1, basılı s.8-9 — ESKİ formüller. (ARI, Flesch sınıf düzeyi)
_KINCAID_T1_ARI = {
    1: 10.6, 2: 20.3, 3: 13.3, 4: 8.8, 5: 9.5, 6: 12.4, 7: 12.7, 8: 16.4,
    9: 9.7, 10: 13.1, 11: 7.8, 12: 16.7, 13: 13.4, 14: 12.0, 15: 9.7,
    16: 13.5, 17: 10.4, 18: 10.9,
}
_KINCAID_T1_BANT = {
    1: "8-9", 2: "16+", 3: "13-16", 4: "8-9", 5: "8-9", 6: "13-16",
    7: "13-16", 8: "13-16", 9: "7", 10: "13-16", 11: "8-9", 12: "10-12",
    13: "10-12", 14: "13-16", 15: "8-9", 16: "16+", 17: "10-12", 18: None,
}
# Tablo 2, basılı s.12 — YENİ formüller, "Flesch" sütunu = FKGL.
_KINCAID_T2_FKGL = {
    1: 9.7, 2: 16.7, 3: 12.7, 4: 8.2, 5: 7.1, 6: 12.3, 7: 11.7, 8: 14.7,
    9: 8.0, 10: 11.7, 11: 8.1, 12: 11.8, 13: 10.0, 14: 12.5, 15: 8.4,
    16: 13.8, 17: 9.3, 18: 6.6,
}
# Kaynağın kendi bastığı ortalamalar (Tablo 1 ve Tablo 2'nin alt satırı).
_KINCAID_ORT_ARI = 12.3
_KINCAID_ORT_FKGL = 10.7

# Flesch (1948) kendi sınıf tablosu: bant → FRE aralığı.
_FRE_BANDI = {"5": (90, 100), "6": (80, 90), "7": (70, 80), "8-9": (60, 70),
              "10-12": (50, 60), "13-16": (30, 50), "16+": (0, 30)}

_KINCAID_ONBELLEK: dict[int, dict[str, float]] = {}


def _kincaid_oznitelikler() -> dict[int, dict[str, float]]:
    """18 pasajın öznitelikleri; 18 ``analyze()`` çağrısı bir kez yapılır.

    Başlık satırı (``passage_NN.title.txt``) sayıma **dahil edilmiyor**.
    Kaynak bunu söylemiyor; ölçüldü: başlığı boş satırla ayrı paragraf olarak ekleyen varyant
    18 pasajın hepsinde daha kötü (ARI ortalama mutlak fark 1,23 vs 0,49; 2026-12-09).
    """
    if not _KINCAID_ONBELLEK:
        for n in range(1, 19):
            metin = (_KINCAID_VERI / f"passage_{n:02d}.txt").read_text(
                encoding="utf-8").strip()
            oz = tlf.analyze(metin, lang="en")
            _KINCAID_ONBELLEK[n] = {
                "ari": oz["ari"], "fkgl": oz["flesch_kincaid_grade"],
                "fre": oz["flesch_reading_ease"],
                "vurus": float(sum(len(p) for p in metin.split())),
                "kelime": float(len(metin.split())),
            }
    return _KINCAID_ONBELLEK


def _kincaid_ort(alan: str) -> float:
    """18 pasajın ortalaması — kaynağın bastığı ortalamayla kıyaslanır."""
    d = _kincaid_oznitelikler()
    return sum(d[n][alan] for n in d) / len(d)


def _kincaid_en_buyuk_fark(alan: str, yayimlanan: dict[int, float]) -> tuple[int, float]:
    """En büyük mutlak farkı veren pasaj ve farkın büyüklüğü."""
    d = _kincaid_oznitelikler()
    n, f = max(((n, d[n][alan] - yayimlanan[n]) for n in d),
               key=lambda x: abs(x[1]))
    return n, f


_KINCAID_GEREKCE_ARI = _iki(
    "Kaynaktaki sayımlar 1975'te mekanik bir sayaçla elle yapılmıştır (Ek B). 18 pasajın 17'sinde "
    "kaynağın sonucunu verecek vuruş sayısı aracınkinden en çok %4,1 farklıdır. Pasaj 2'de fark "
    "büyüktür (3,74), çünkü kaynağın iki tablosu orada çelişir: Tablo 1'deki ARI (20,3) ile Tablo "
    "2'deki FKGL (16,7) aynı sayımdan çıkamaz.",
    "The counts in the source were made by hand in 1975 with a mechanical counter (Appendix B). "
    "In 17 of the 18 passages, the stroke count that would give the source's result differs from "
    "the tool's by 4.1% at most. In passage 2 the difference is large (3.74), because the two "
    "tables of the source contradict each other there: the ARI in Table 1 (20.3) and the FKGL in "
    "Table 2 (16.7) cannot come from the same counts.")
_KINCAID_GEREKCE_FKGL = _iki(
    "Kaynaktaki sayımlar 1975'te elle yapılmıştır. Ayrıca araç her noktalı virgülü tümce sonu "
    "sayar. Kaynağa göre noktalı virgül genellikle bağımsız bir tümceciği ayırır (s.38). En büyük "
    "iki fark, noktalı virgülün sıralamada kullanıldığı pasajlardadır: 12 (-4,28) ve 5 (-1,05). "
    "18 pasajın 15'inde fark 0,6'nın altındadır.",
    "The counts in the source were made by hand in 1975. Also, the tool counts every semicolon as "
    "a sentence end. According to the source, a semicolon usually separates an independent clause "
    "(p.38). The two largest differences are in passages that use semicolons in lists: 12 (-4.28) "
    "and 5 (-1.05). In 15 of the 18 passages the difference is below 0.6.")


# Anahtar → karşılaştırma listesi. Bir anahtarın birden çok kaynak örneği
# olabilir; hepsi rapora ayrı satır olarak girer.
KARSILASTIRMALAR: dict[str, list[Karsilastirma]] = {
    # Xanthos & Gillis (2010) p.12, example (2)-(3): five verb tokens, 3 forms / 2 lemmas = 1.5
    # (2026-12-04, Efe). The source's own tokens and lemmas go in, so this checks the formula.
    "surface_per_lemma": [
        Karsilastirma("Xanthos & Gillis (2010) p.12",
                      "have, are, have, am, are (HAVE, BE)", 1.5,
                      lambda: _msp_ornegi(), tur=FORMUL),
    ],
    "atesman": [
        # Metin 1 ve 3 (2026-10-27, Efe): testler dokuz değeri zaten sınıyordu, rapor yalnız
        # Metin 2'yi gösteriyordu.
        Karsilastirma("Ateşman (1997)", _KM + " · Text 1", 35.946,
                      lambda: _km(1, "atesman")),
        Karsilastirma("Ateşman (1997)", _KM + " · Text 2", 23.094,
                      lambda: _km(2, "atesman")),
        Karsilastirma("Ateşman (1997)", _KM + " · Text 3", 41.393,
                      lambda: _km(3, "atesman")),
        Karsilastirma("Ateşman (1997) p.74",
                      _iki("Ateşman'ın formülü hesapladığı en kolay metin",
                           "easiest text used by Ateşman to derive the formula"), 100.0,
                      lambda: _atesman(2.2, 4), tur=FORMUL),
        Karsilastirma("Ateşman (1997) p.74",
                      _iki("Ateşman'ın formülü hesapladığı en zor metin",
                           "hardest text used by Ateşman to derive the formula"), 0.0,
                      lambda: _atesman(3.0, 30), tur=FORMUL),
    ],
    "cetinkaya_uzun": [
        Karsilastirma("Çetinkaya (2010)", _KM + " · Text 1", 27.953,
                      lambda: _km(1, "cetinkaya_uzun")),
        Karsilastirma("Çetinkaya (2010)", _KM + " · Text 2", 23.084,
                      lambda: _km(2, "cetinkaya_uzun")),
        Karsilastirma("Çetinkaya (2010)", _KM + " · Text 3", 26.403,
                      lambda: _km(3, "cetinkaya_uzun")),
    ],
    "bezirci_yilmaz": [
        Karsilastirma("Bezirci & Yılmaz (2010)", _KM + " · Text 1",
                      math.sqrt(606.202), lambda: _km(1, "bezirci_yilmaz")),
        Karsilastirma("Bezirci & Yılmaz (2010)", _KM + " · Text 2",
                      math.sqrt(925.5625), lambda: _km(2, "bezirci_yilmaz"),
                      _iki("Makale ara değer H6'yı yuvarlamıştır. Fark 0,031'dir ve iki değer de aynı "
                           "okunabilirlik sınıfındadır (akademik, 16+).",
                           "The paper rounded the intermediate value H6. The difference is 0.031, and "
                           "both values are in the same readability class (academic, 16+).")),
        Karsilastirma("Bezirci & Yılmaz (2010)", _KM + " · Text 3",
                      math.sqrt(338.1), lambda: _km(3, "bezirci_yilmaz")),
        # denk. (9) — karekök adımı. E7 makalenin bastığı ara değer.
        Karsilastirma("Bezirci & Yılmaz (2010) Table 5", "E7 3.03 · OKS 7",
                      4.61, lambda: _bezirci_e9(7, 3.03), tur=FORMUL),
        Karsilastirma("Bezirci & Yılmaz (2010) Table 5", "E7 8.3 · OKS 10",
                      9.11, lambda: _bezirci_e9(10, 8.3), tur=FORMUL),
        Karsilastirma("Bezirci & Yılmaz (2010) Table 5", "E7 18.82 · OKS 14",
                      16.23, lambda: _bezirci_e9(14, 18.82), tur=FORMUL),
        # denk. (7) — hece katsayıları. Ortalama satırı bilinen sapma.
        Karsilastirma("Bezirci & Yılmaz (2010) Table 3", _iki("en kolay metnin H değerleri", "H values of the easiest text"),
                      3.03, lambda: _bezirci_e7(1.36, 0.52, 0.24, 0.01), tur=FORMUL),
        Karsilastirma("Bezirci & Yılmaz (2010) Table 3", _iki("en zor metnin H değerleri", "H values of the hardest text"),
                      18.82, lambda: _bezirci_e7(4.75, 3.21, 1.36, 0.20), tur=FORMUL),
        Karsilastirma("Bezirci & Yılmaz (2010) Table 3", _iki("ortalama H değerleri", "mean H values"),
                      8.30, lambda: _bezirci_e7(2.57, 1.52, 0.59, 0.07), tur=FORMUL,
                      gerekce=_iki(
                          "Makale H6 ortalamasını 0,07'ye yuvarlamıştır. Makaledeki 8,30 sonucu "
                          "yaklaşık 0,0684'ten çıkar. 26,25 katsayısı bu küçük farkı 0,041'e çıkarır.",
                          "The paper rounds the H6 mean to 0.07. Its result of 8.30 comes from about "
                          "0.0684. The coefficient 26.25 raises this small difference to 0.041.")),
    ],
    "arc_len_mean": [
        Karsilastirma("Jing & Liu (2015) p.164", "Figure 3 · 'Mr. Nixon was to…'",
                      7 / 6, lambda: _jing_liu("arc_len_mean"), tur=FORMUL),
        Karsilastirma("Liu (2008) eq. (1)", "'I actually live in Beijing' · 5/4",
                      1.25, _liu_mdd, tur=FORMUL),
    ],
    "parse_depth_mean": [
        Karsilastirma("Jing & Liu (2015) p.164", "Figure 3 · MHD = 12/6",
                      2.0, lambda: _jing_liu("parse_depth_mean"), tur=FORMUL),
    ],
    "mtld": [
        Karsilastirma("McCarthy & Jarvis (2010) p.385",
                      _iki("kısmi faktör · TTR .887 → 40.4%", "partial factor · TTR .887 → 40.4%"), 0.404,
                      _mtld_kismi_faktor, tur=FORMUL),
    ],
    "ari": [
        # Tablo 1'in kendi bastığı ortalama (X = 12,3). Pasaj bazında
        # ayrıntı raporun sonundaki ek tabloda.
        Karsilastirma("Kincaid et al. (1975) p.8, Table 1",
                      _iki("Appendix A · 18 pasaj, ortalama", "Appendix A · 18 passages, mean"), _KINCAID_ORT_ARI,
                      lambda: _kincaid_ort("ari"), _KINCAID_GEREKCE_ARI),
    ],
    "flesch_kincaid_grade": [
        Karsilastirma("Kincaid et al. (1975) p.12, Table 2",
                      _iki("Appendix A · 18 pasaj, ortalama", "Appendix A · 18 passages, mean"), _KINCAID_ORT_FKGL,
                      lambda: _kincaid_ort("fkgl"), _KINCAID_GEREKCE_FKGL),
    ],
    "activity_ratio": [
        Karsilastirma("QUITA §6.2.2", _iki("Text 1 · 26 eylem / 14 sıfat", "Text 1 · 26 verbs / 14 adjectives"),
                      0.65, lambda: _quita_activity(26, 14), tur=FORMUL),
        Karsilastirma("QUITA §6.2.2", _iki("Text 2 · 35 eylem / 8 sıfat", "Text 2 · 35 verbs / 8 adjectives"),
                      0.814, lambda: _quita_activity(35, 8), tur=FORMUL),
    ],
    "coleman_liau": [
        # Makalenin iki denklemi vs bizim birleşik formülümüz, aynı metin.
        Karsilastirma("Coleman & Liau (1975) p.284",
                      _iki("iki denklemin bileşimi · 13 sözcük, 2 tümce",
                           "composition of the two equations · 13 words, 2 sentences"),
                      _cl_iki_denklem(), _cl_bizim, tur=FORMUL),
        # Tablo 1'in kendi bastığı çift: sınıf 12 ↔ cloze %40,4.
        Karsilastirma("Coleman & Liau (1975) p.284, Table 1",
                      _iki("cloze 40.4% → 12. sınıf", "cloze 40.4% → grade 12"), 12.0,
                      lambda: _cl_sinif(40.4), tur=FORMUL),
    ],
    # s.65 tablosunun b'li sütunu, varsayılan a ve b ile (2026-11-04, Efe). V ≤ 20 olan beş
    # satır kaynakta "sans objet": karşılaştırma değil.
    "brunet_w": [
        Karsilastirma("Brunet (1978) p.65", f"{duzey} · N={N}, V={V}", beklenen,
                      (lambda N=N, V=V: brunet_w(N, V)["brunet_w"]), tur=FORMUL)
        for duzey, N, V, beklenen in (
            ("phrase longue", 30, 28, 10.79),
            ("phrase longue", 42, 35, 10.44),
            ("phrase longue", 84, 60, 10.48),
            ("phrase longue", 132, 90, 10.50),
            ("phrase longue", 161, 108, 10.51),
            ("chapitre", 1096, 500, 11.25),
            ("chapitre", 2734, 1000, 11.25),
            ("chapitre", 7564, 2000, 11.25),
            ("texte", 58325, 5000, 12.65),
            ("corpus", 311215, 10000, 13.40),
        )
    ],
}


# ── Bağcı Dağdeviren (2024) s.55–56, Tablo 3.7 ────────────────────────
#
# Dört metnin dört sınıf düzeyindeki biçimi; her satırda X1–X4 ve puan (2026-12-22, Efe). Tabloda
# X3 sütununun başlığı X4 basılmış. Kaynağın X'leri formül işlevine veriliyor: satırlar formülü
# sınar. Yöntem: kaynak sözcük, tümce, hece ve farklı sözcük tanımı vermiyor; tablo değerleri büyük
# ve küçük harfi ayrı saydığını gösteriyor, tlf bilerek ayrı saymıyor. Uçtan uca satır yok:
# metinler tezin ekinde, ama bu harf kararı yüzünden 16 metnin yalnız 3'ü %1 içinde kalıyor.
# Yuvarlama: puan bir ondalık basılmış. Kaynak yuvarlıyor, kesmiyor: basılı X'lerden çıkan 16
# puanın 16'sı yuvarlamaya, 10'u kesmeye uyuyor (12,759 → 12,8).
_DK_TABLO_3_7: list[tuple[str, int, tuple[float, float, float, float], float]] = [
    ("Köstebek Köri", 1, (1.409, 0.221, 0.640996, 0.92073), 41.8),
    ("Köstebek Köri", 2, (1.289, 0.373, 0.715189, 0.93339), 34.5),
    ("Köstebek Köri", 3, (1.174, 0.646, 0.827872, 0.89484), 26.1),
    ("Köstebek Köri", 4, (1.057, 0.907, 0.961121, 0.90916), 12.8),
    ("Bıcır'ın Kırmızı Hırkası", 1, (1.350, 0.282, 0.654587, 0.93111), 39.6),
    ("Bıcır'ın Kırmızı Hırkası", 2, (1.206, 0.516, 0.785770, 0.90125), 30.5),
    ("Bıcır'ın Kırmızı Hırkası", 3, (1.202, 0.736, 0.886273, 0.92669), 17.7),
    ("Bıcır'ın Kırmızı Hırkası", 4, (1.169, 0.900, 0.919027, 0.92851), 12.2),
    ("Kınalı ve Fırtına", 1, (1.287, 0.282, 0.654587, 0.97944), 37.3),
    ("Kınalı ve Fırtına", 2, (1.146, 0.540, 0.814296, 0.89861), 29.3),
    ("Kınalı ve Fırtına", 3, (1.120, 0.755, 0.877419, 0.93332), 18.1),
    ("Kınalı ve Fırtına", 4, (1.068, 0.959, 0.959309, 0.88943), 13.5),
    ("Yavru Karga", 1, (1.209, 0.410, 0.819286, 0.83425), 36.1),
    ("Yavru Karga", 2, (1.244, 0.545, 0.819782, 0.87248), 29.8),
    ("Yavru Karga", 3, (1.180, 0.795, 0.912336, 0.89049), 18.4),
    ("Yavru Karga", 4, (1.079, 0.980, 0.979944, 0.92287), 8.4),
]


def _dk_puan(x: tuple[float, float, float, float]) -> float:
    from turkish_linguistic_features.features.readability import _dagdeviren_kucuktepe_puani
    return _dagdeviren_kucuktepe_puani(*x)


KARSILASTIRMALAR["dagdeviren_kucuktepe"] = [
    Karsilastirma("Bağcı Dağdeviren (2024) Table 3.7",
                  _iki(f"{_ad} · {_sinif}. sınıf · X1–X4", f"{_ad} · grade {_sinif} · X1–X4"),
                  _puan, (lambda x=_x: _dk_puan(x)), tur=FORMUL, basamak=1)
    for _ad, _sinif, _x, _puan in _DK_TABLO_3_7
]


# ── Torruella & Capsada (2013) s.449, Tablo 1 ─────────────────────────
#
# 418.301 sözcüklük eser 17 eşit bloğa bölünmüş; her blok ve toplam için N, V ve yedi
# ölçü basılmış (2026-12-10, Efe). Metin yayımlanmıyor; kaynağın sayımları (N, V) formül
# fonksiyonuna veriliyor. Kaynak değerleri 2–3 ondalıkla basıyor: karşılaştırma o ondalıkta.
# MSTTR, MTLD ve HD-D metni ister, burada yok.
# Yöntem: kaynak tür ve tokeni tanımlamıyor ("terms (types) and the total number of words in a
# text (tokens)", s.448); sözcük biçimi mi sözlükbirim mi, noktalama nasıl sayıldı yazmıyor. Bu
# satırlar yalnız formülü sınar. Kaynak yuvarlıyor, kesmiyor: 72 değerin 34'ü yalnız yuvarlamaya
# uyuyor, kesmeye uyan yok (0,1353 → 0,14).
_TC_N = [24606] * 3 + [24605] + [24606] * 13 + [418301]
_TC_V = [3480, 3402, 3317, 3232, 3408, 3591, 3455, 3509, 3518, 3329, 3430, 3471, 3504, 3716,
         3572, 3215, 3536, 16960]
_TC_DEGER: dict[str, tuple[int, list[float]]] = {
    "ttr": (2, [.14, .14, .13, .13, .14, .15, .14, .14, .14, .14, .14, .14, .14, .15, .15, .13,
                .14, .04]),
    "guiraud_r": (2, [22.18, 21.69, 21.15, 20.60, 21.73, 22.89, 22.03, 22.37, 22.43, 21.22, 21.87,
                      22.13, 22.34, 23.69, 22.77, 20.50, 22.54, 26.22]),
    "cttr": (2, [15.69, 15.34, 14.95, 14.57, 15.36, 16.19, 15.57, 15.82, 15.86, 15.01, 15.46,
                 15.65, 15.80, 16.75, 16.10, 14.49, 15.94, 18.54]),
    "maas_a2": (3, [.019, .019, .020, .020, .019, .019, .019, .019, .019, .020, .019, .019, .019,
                    .018, .019, .020, .019, .019]),
}


def _tc_hesapla(anahtar: str, N: int, V: int) -> float:
    """Kaynağın N ve V'si formül fonksiyonuna: V farklı sözcük, kalanı ilk sözcüğün tekrarı.
    Bu dört ölçü yalnız N ile V'ye bakar."""
    from turkish_linguistic_features.features import lexical as L
    if anahtar == "ttr":
        return L.type_token_ratio(N, V)["ttr"]
    jetonlar = [f"w{i}" for i in range(V)] + ["w0"] * (N - V)
    return getattr(L, anahtar)(jetonlar)[anahtar]


def _tc_ornek(i: int) -> dict[str, str]:
    N, V = _TC_N[i], _TC_V[i]
    if i == len(_TC_N) - 1:
        return _iki(f"Table 1 · toplam · N={N}, V={V}", f"Table 1 · total · N={N}, V={V}")
    return _iki(f"Table 1 · blok {i + 1} · N={N}, V={V}", f"Table 1 · block {i + 1} · N={N}, V={V}")


for _anahtar, (_basamak, _degerler) in _TC_DEGER.items():
    KARSILASTIRMALAR.setdefault(_anahtar, []).extend(
        Karsilastirma("Torruella & Capsada (2013) p.449", _tc_ornek(i), _degerler[i],
                      (lambda a=_anahtar, i=i: _tc_hesapla(a, _TC_N[i], _TC_V[i])),
                      tur=FORMUL, basamak=_basamak)
        for i in range(len(_TC_N)))


# ── Yule (1944) s.17, Tablo 2.4; s.57 ─────────────────────────────────
#
# Macaulay'nin Essay on Bacon denemesindeki adların sıklık dağılımı (2026-12-10, Efe). Yule
# toplamları da basmış (S0 = 2048, S1 = 8045, S2 = 183.963); aşağıdaki dağılım üçünü de birebir
# verir, yani tablo doğru aktarıldı. K s.57'deki tabloda (27·2), bir kez geçenlerin payı s.17'de
# (48·3 %). Yöntem: Yule yalnız adları sayıyor ("the number of nouns … in a sample of 8045
# occurrences of a noun", s.17), tlf bütün sözcüklerin yüzey biçimlerini; satırlar yalnız
# formülü Yule'ün kendi sayımıyla sınar. Yule yuvarlıyor: 27,18 → 27,2 (kesme 27,1 verirdi).
# Malvern vd. (2004) Tablo 3.2 aynı denemeyi Sichel'den aktarıyor ama örneklem 8 054 ve K 19,8;
# veri Yule'ünkiyle aynı değil, o yüzden sichel_s için kullanılmadı.
_YULE_T24 = {1: 990, 2: 367, 3: 173, 4: 112, 5: 72, 6: 47, 7: 41, 8: 31, 9: 34, 10: 17, 11: 24,
             12: 19, 13: 10, 14: 10, 15: 13, 16: 3, 17: 10, 18: 7, 19: 6, 20: 5, 21: 1, 22: 4,
             23: 7, 24: 2, 25: 1, 26: 5, 27: 3, 28: 4, 29: 1, 30: 3, 31: 2, 32: 1, 33: 1, 34: 1,
             35: 1, 36: 1, 37: 1, 38: 2, 39: 4, 40: 1, 41: 1, 45: 2, 48: 1, 57: 1, 58: 1, 65: 1,
             76: 1, 81: 1, 89: 1, 255: 1}
_YULE_GEREKCE = _iki(
    "Yule yalnız adları sayar (s.17). Karşılaştırma onun yayımladığı sıklık dağılımıyla "
    "yapılmıştır.",
    "Yule counts nouns only (p.17). The comparison uses the frequency distribution he published.")


def _yule_siklik() -> list[int]:
    return sorted((x for x, f in _YULE_T24.items() for _ in range(f)), reverse=True)


def _yule_k_t24() -> float:
    import numpy as np

    from turkish_linguistic_features.features.lexical import yules_k
    return yules_k(np.array(_yule_siklik()))


def _yule_hapax_t24() -> float:
    from turkish_linguistic_features.features.lexical import hapax_ratio
    return hapax_ratio([(f"n{i}", f) for i, f in enumerate(_yule_siklik())])["hapax_ratio"]


KARSILASTIRMALAR.setdefault("yule_k", []).append(
    Karsilastirma("Yule (1944) p.57", _iki("Table 2.4 · Macaulay, adlar · S1=8045, S2=183963",
                                         "Table 2.4 · Macaulay, nouns · S1=8045, S2=183963"),
                  27.2, _yule_k_t24, _YULE_GEREKCE, tur=FORMUL, basamak=1))
KARSILASTIRMALAR.setdefault("hapax_ratio", []).append(
    Karsilastirma("Yule (1944) p.17", _iki("Table 2.4 · Macaulay, adlar · V1=990, V=2048",
                                         "Table 2.4 · Macaulay, nouns · V1=990, V=2048"),
                  0.483, _yule_hapax_t24, _YULE_GEREKCE, tur=FORMUL, basamak=3))


# ── Mendenhall (1887) s.241 ve s.243 ──────────────────────────────────
#
# Dickens'tan iki bin sözcüklük grup: her uzunlukta kaç sözcük olduğu basılmış (s.241); toplamlar
# kaynağın kendi toplamlarını verir (1000 sözcük; 4507 ve 4508 harf). Kutsal Kitap için yalnız
# toplamlar var (s.243); Mendenhall sayıların basından alındığını, doğruluğuna kefil olmadığını
# yazıyor. Ortalama yalnız toplamlara bağlı; liste 4 ve 5 harfli sözcüklerle toplamları tutturur
# (2026-12-10, Efe). Yöntem: Mendenhall "the number of letters in every word" sayıyor (s.239);
# tire, kesme ve rakamlı sözcükleri anmıyor, tlf'nin kuralı künyede yazılı. Yuvarlama ayırt
# edilemiyor: dört değerin hepsi iki yöntemle de aynı.
_MEND_GRUP = {
    1: [25, 169, 232, 187, 109, 78, 79, 48, 28, 20, 10, 10, 2, 3],
    2: [33, 146, 248, 164, 135, 76, 73, 52, 35, 23, 6, 5, 2, 2],
}


def _mend_grup(no: int) -> float:
    from turkish_linguistic_features.features.lexical import word_letter_stats
    return word_letter_stats([_harf * uzunluk for uzunluk, n in enumerate(_MEND_GRUP[no], start=1)
                              for _harf in ["a"] * n])


def _mend_toplam(sozcuk: int, harf: int) -> float:
    from turkish_linguistic_features.features.lexical import word_letter_stats
    bes = harf - 4 * sozcuk
    return word_letter_stats(["aaaaa"] * bes + ["aaaa"] * (sozcuk - bes))


KARSILASTIRMALAR.setdefault("word_letter_mean", []).extend([
    Karsilastirma("Mendenhall (1887) p.241", _iki("Dickens · 1. grup · 1000 sözcük, 4507 harf",
                                                "Dickens · group 1 · 1000 words, 4507 letters"),
                  4.507, lambda: _mend_grup(1), tur=FORMUL, basamak=3),
    Karsilastirma("Mendenhall (1887) p.241", _iki("Dickens · 2. grup · 1000 sözcük, 4508 harf",
                                                "Dickens · group 2 · 1000 words, 4508 letters"),
                  4.508, lambda: _mend_grup(2), tur=FORMUL, basamak=3),
    Karsilastirma("Mendenhall (1887) p.243",
                  _iki("Eski Ahit · 592493 sözcük, 2728100 harf",
                       "Old Testament · 592493 words, 2728100 letters"),
                  4.604, lambda: _mend_toplam(592493, 2728100), tur=FORMUL, basamak=3),
    Karsilastirma("Mendenhall (1887) p.243",
                  _iki("Yeni Ahit · 181253 sözcük, 838380 harf",
                       "New Testament · 181253 words, 838380 letters"),
                  4.625, lambda: _mend_toplam(181253, 838380), tur=FORMUL, basamak=3),
])


# ── Yule (1939) s.385 Tablo A; s.371 ──────────────────────────────────
#
# Bacon'ın Essays'i, 936 tümce, 5 sözcüklük sınıflar (s.385, toplam sütunu; 2026-12-10, Efe).
# Yule ortalamayı "all observations falling into any one interval have the mid-value of that
# interval" varsayımıyla hesaplıyor (s.369); standart sapma da aynı orta değerlerle, gruplama
# düzeltmesi yok, n'ye bölünüyor: bu dağılım s.371'deki M = 48,45, σ² = 1048,22, σ = 32,38'i verir
# (Sheppard düzeltmesi 32,34 verirdi). tlf'nin sentence_stats'ı da n'ye böler. Yöntem: Yule tümceyi
# dilbilgisel bütünlükle belirliyor ("grammatically complete expression", s.363–364), tlf yazımla;
# satırlar yalnız formülü Yule'ün sınıflarıyla sınar. Yule'ün medyanı ve çeyrekleri sınıf içinde
# ara değerle (s.369); tlf ham uzunlukla, o yüzden onlar karşılaştırma değil. Yuvarlıyor:
# 32,376 → 32,38 (kesme 32,37).
_YULE39_A = {3: 3, 8: 16, 13: 49, 18: 45, 23: 99, 28: 85, 33: 112, 38: 75, 43: 62, 48: 56, 53: 51,
             58: 46, 63: 36, 68: 25, 73: 27, 78: 18, 83: 23, 88: 13, 93: 15, 98: 13, 103: 10,
             108: 12, 113: 5, 118: 6, 123: 7, 128: 5, 133: 3, 138: 3, 143: 5, 148: 1, 153: 3, 168: 1,
             188: 1, 198: 1, 213: 1, 228: 1, 233: 1, 313: 1}
_YULE39_GEREKCE = _iki(
    "Yule tümcenin sınırını dilbilgisi bakımından tamamlanmasına göre belirler (s.363–364). "
    "Karşılaştırma onun 5 sözcüklük sınıflarının orta değerleriyle yapılmıştır.",
    "Yule decides where a sentence ends by grammatical completeness (pp.363–364). The comparison "
    "uses the mid-values of his 5-word classes.")


def _yule39(anahtar: str) -> float:
    from turkish_linguistic_features.features.syntactic import sentence_stats
    cumleler = [["w"] * uzunluk for uzunluk, n in _YULE39_A.items() for _ in range(n)]
    return sentence_stats(cumleler)[anahtar]


KARSILASTIRMALAR.setdefault("sent_len_mean", []).append(
    Karsilastirma("Yule (1939) p.371", _iki("Bacon · Table A · 936 tümce", "Bacon · Table A · 936 sentences"),
                  48.45, lambda: _yule39("sent_len_mean"), _YULE39_GEREKCE, tur=FORMUL, basamak=2))
KARSILASTIRMALAR.setdefault("sent_len_std", []).append(
    Karsilastirma("Yule (1939) p.371", _iki("Bacon · Table A · 936 tümce", "Bacon · Table A · 936 sentences"),
                  32.38, lambda: _yule39("sent_len_std"), _YULE39_GEREKCE, tur=FORMUL, basamak=2))


# ── Liu (2010) s.1570, Tablo 2 ────────────────────────────────────────
#
# Japonca ağaç bankasında 97.040 baş-son ve 11.937 baş-ilk bağ; kaynak %89 ve %11 basıyor
# (2026-12-10, Efe). Bağlar tek havuzda sayılır (s.1570), tlf de öyle. Her bağ iki sözcüklü bir
# tümce olarak verilir; yön yalnız sözcük sıralarına bağlı. Yöntem: Liu noktalamayı anmıyor, tlf
# noktalamayı saymıyor (künyede yazılı); bu satır yalnız oranın hesabını sınar. Yüzde tam sayıya
# basıldığı için karşılaştırma iki ondalıkta (0,89).
def _liu_japonca() -> float:
    from turkish_linguistic_features.features.dependency import dependency_features
    bas_son = ((0, "NOUN", "dep", 1), (1, "VERB", "root", 1))
    bas_ilk = ((0, "VERB", "root", 0), (1, "NOUN", "dep", 0))
    return dependency_features([bas_son] * 97040 + [bas_ilk] * 11937)["head_final_ratio"]


KARSILASTIRMALAR.setdefault("head_final_ratio", []).append(
    Karsilastirma("Liu (2010) p.1570", _iki("Table 2 · Japonca · 97040 baş-son, 11937 baş-ilk",
                                          "Table 2 · Japanese · 97040 head-final, 11937 head-initial"),
                  0.89, _liu_japonca, tur=FORMUL, basamak=2))


# ── Liu (2010) s.1572, Tablo 4 ────────────────────────────────────────
#
# Türkçe ağaç bankasında 6.175 OV ve 255 VO; kaynak %96 ve %4 basıyor (2026-12-29, Efe). Yukarıdaki
# gibi yalnız oranın hesabını sınar.
def _liu_turkce_ov() -> float:
    from turkish_linguistic_features.features.dependency import dependency_features
    ov = ((0, "NOUN", "obj", 1), (1, "VERB", "root", 1))
    vo = ((0, "VERB", "root", 0), (1, "NOUN", "obj", 0))
    return dependency_features([ov] * 6175 + [vo] * 255)["ov_ratio"]


KARSILASTIRMALAR.setdefault("ov_ratio", []).append(
    Karsilastirma("Liu (2010) p.1572", _iki("Table 4 · Türkçe · 6175 OV, 255 VO",
                                          "Table 4 · Turkish · 6175 OV, 255 VO"),
                  0.96, _liu_turkce_ov, tur=FORMUL, basamak=2))


# ── QUITA §6.2.5–6.2.6, Tablo 6.7–6.10 (s.49–54) ───────────────────────
#
# İki şiirin sıra-sıklık listesi (Text 3 h=5,5; Text 4 h=6) ve elle yapılmış hesap (2026-12-10,
# Efe). QUITA tematik sözcükleri araştırmacıya bırakıyor ("everybody must decide which words would
# be considered to be thematic words", s.50); tlf içeriksel sözcük türüne bakıyor. Sözcüklere
# gerçek türleri verilince tlf QUITA'nın seçtiği sözcükleri seçer (Text 3: said, love; Text 4:
# wise, thrush, foolish, young). Eşit sıklıkta ortalama sıra, iki tarafta da. Text 3'ün TC'sinde
# kaynak ikinci terimde 2 çarpanını unutmuş (s.51: 48/198 = 0,242424; kendi girdileri 54/198 =
# 0,272727 verir); satır aritmetik istisnasıyla girer (istisna genelleştirildi, 2026-12-10, Efe).
_QUITA_T3 = [("to", 8, "PART"), ("said", 7, "VERB"), ("i", 7, "PRON"), ("the", 6, "DET"),
             ("love", 6, "NOUN"), ("we", 5, "PRON"), ("thee", 5, "PRON"), ("of", 4, "ADP"),
             ("not", 4, "PART"), ("thou", 4, "PRON"), ("now", 3, "ADV"), ("in", 3, "ADP")]
_QUITA_T4 = [("her", 16, "PRON"), ("the", 16, "DET"), ("wise", 8, "ADJ"), ("thrush", 8, "NOUN"),
             ("she", 7, "PRON"), ("in", 6, "ADP"), ("foolish", 4, "ADJ"), ("young", 4, "ADJ"),
             ("on", 4, "ADP"), ("were", 4, "AUX"), ("but", 4, "CCONJ"), ("and", 4, "CCONJ"),
             ("a", 3, "DET"), ("all", 3, "DET"), ("pretty", 3, "ADJ"), ("to", 3, "PART")]
_QUITA_TC_GEREKCE = _iki(
    "QUITA konu sözcüklerini elle seçer (s.50). Karşılaştırmada sözcüklere gerçek türleri "
    "verilmiş, araç da aynı sözcükleri seçmiştir.",
    "QUITA picks the thematic words by hand (p.50). In the comparison the words were given their "
    "real parts of speech, and the tool picked the same words.")


def _quita_tematik(liste: list[tuple[str, int, str]], h: float, ikincil: bool) -> float:
    from turkish_linguistic_features.features import frequency_structure as F
    items = [(k, f) for k, f, _ in liste]
    pos = [(k, p) for k, _, p in liste]
    if ikincil:
        return F.secondary_thematic_concentration(items, pos, h, "en")[
            "secondary_thematic_concentration"]
    return F.thematic_concentration(items, pos, h, "en")["thematic_concentration"]


_QUITA_TC3_GEREKCE = _iki(
    "Kaynak, hesabın ikinci teriminde 2 çarpanını atlamış ve 48/198 = 0,242 basmıştır (s.51). "
    "Kendi sayıları 54/198 = 0,273 verir. Aracın değeri budur.",
    "The source left out the factor 2 in the second term of the calculation and printed 48/198 = "
    "0.242 (p.51). Its own numbers give 54/198 = 0.273, which is the tool's value.")

KARSILASTIRMALAR.setdefault("thematic_concentration", []).extend([
    Karsilastirma("QUITA §6.2.5 p.51", _iki("Text 3 · Table 6.7 · h=5.5", "Text 3 · Table 6.7 · h=5.5"),
                  0.242424, lambda: _quita_tematik(_QUITA_T3, 5.5, False), _QUITA_TC3_GEREKCE,
                  tur=FORMUL, aritmetik=54 / 198),
    Karsilastirma("QUITA §6.2.5 p.51", _iki("Text 4 · Table 6.8 · h=6", "Text 4 · Table 6.8 · h=6"),
                  0.166667, lambda: _quita_tematik(_QUITA_T4, 6.0, False), _QUITA_TC_GEREKCE,
                  tur=FORMUL, basamak=6),
])
KARSILASTIRMALAR.setdefault("secondary_thematic_concentration", []).extend([
    Karsilastirma("QUITA §6.2.6 p.54", _iki("Text 3 · Table 6.9 · h=5.5", "Text 3 · Table 6.9 · h=5.5"),
                  0.223864, lambda: _quita_tematik(_QUITA_T3, 5.5, True), _QUITA_TC_GEREKCE,
                  tur=FORMUL, basamak=6),
    Karsilastirma("QUITA §6.2.6 p.54", _iki("Text 4 · Table 6.10 · h=6", "Text 4 · Table 6.10 · h=6"),
                  0.147727, lambda: _quita_tematik(_QUITA_T4, 6.0, True), _QUITA_TC_GEREKCE,
                  tur=FORMUL, basamak=6),
])


# ── Flesch (1948) s.227, Tablo 4 ──────────────────────────────────────
#
# New Yorker (26 Ekim 1946) ve Reader's Digest (Kasım 1946): ortalama tümce uzunluğu, 100 sözcükte
# hece ve "reading ease" puanı, hepsi tam sayıyla (2026-12-10, Efe). Girdiler formüle tlf'nin kendi
# İngilizce formül fonksiyonundan verilir: W sözcük, S tümce, hece toplamı. Yöntem: Flesch heceyi
# sözlükle ve okunuşla (s.228), tümceyi düşünce birimiyle sayıyor (s.229); satırlar yalnız
# formülü sınar. Tablo 7 (s.232): New Yorker satırı eklendi; Life satırı eklenmedi (2026-12-10,
# Efe). Life'ın basılan girdileri (22; 165) 44,9 verir, kaynak 46 basmış. Girdilerin yuvarlama
# payı da açıklamıyor: 46 için tümce uzunluğu en çok 21,84 olmalı (hece 164,5 alınsa bile); 290
# sözcüklük pasajda 21,5–21,84 aralığına düşen tam sayı tümce yok (13 tümce 22,31; 14 tümce 20,71).
def _flesch_tablo4(tumce_uzunlugu: int, hece_yuzde: int) -> float:
    from turkish_linguistic_features.features.readability import _english_formulas
    tumce = 100
    sozcuk = tumce_uzunlugu * tumce
    hece = hece_yuzde * sozcuk // 100
    iki = hece - sozcuk                      # iki heceli sözcük sayısı, kalanı tek heceli
    heceler: list[int | None] = [2] * iki + [1] * (sozcuk - iki)
    jetonlar = (["w"] * tumce_uzunlugu + ["."]) * tumce
    return _english_formulas(["w"] * sozcuk, [], heceler, jetonlar)["flesch_reading_ease"]


KARSILASTIRMALAR.setdefault("flesch_reading_ease", []).extend([
    Karsilastirma("Flesch (1948) p.227", _iki("Table 4 · New Yorker · 20 sözcük/tümce, 148 seslem/100",
                                            "Table 4 · New Yorker · 20 words/sentence, 148 syllables/100"),
                  61, lambda: _flesch_tablo4(20, 148), tur=FORMUL, basamak=0),
    Karsilastirma("Flesch (1948) p.227",
                  _iki("Table 4 · Reader's Digest · 16 sözcük/tümce, 145 seslem/100",
                       "Table 4 · Reader's Digest · 16 words/sentence, 145 syllables/100"),
                  68, lambda: _flesch_tablo4(16, 145), tur=FORMUL, basamak=0),
    Karsilastirma("Flesch (1948) p.232", _iki("Table 7 · New Yorker · 18 sözcük/tümce, 145 seslem/100",
                                            "Table 7 · New Yorker · 18 words/sentence, 145 syllables/100"),
                  66, lambda: _flesch_tablo4(18, 145), tur=FORMUL, basamak=0),
])


# ── Bestgen (2023) Ek S2, Tablo S2.2 ──────────────────────────────────
#
# On yapay dizi (bir A, dokuz B), pencere 4: hapaksın yerine göre MATTR .286–.393 (2026-12-10,
# Efe). Diziler yapay, metin değil. Ön baskıda basılı sayfa numarası yok; tablo adıyla anılıyor.
# Yöntem: tokenler hazır harfler, sayım farkı yok. Kaynak üç ondalık basıyor.
_BESTGEN_S22 = [(1, .286), (2, .321), (3, .357), (4, .393), (5, .393), (6, .393), (7, .393),
                (8, .357), (9, .321), (10, .286)]


def _bestgen_mattr(konum: int) -> float:
    from turkish_linguistic_features.features.lexical import advanced_lexical_richness
    dizi = ["B"] * 10
    dizi[konum - 1] = "A"
    return advanced_lexical_richness(dizi, window=4)["mattr"]


KARSILASTIRMALAR.setdefault("mattr", []).extend(
    Karsilastirma("Bestgen (2023) Table S2.2",
                  _iki(f"satır {k} · {'B' * (k - 1)}A{'B' * (10 - k)} · pencere 4",
                       f"line {k} · {'B' * (k - 1)}A{'B' * (10 - k)} · window 4"),
                  deger, (lambda k=k: _bestgen_mattr(k)), tur=FORMUL, basamak=3)
    for k, deger in _BESTGEN_S22)


# ── Shannon (1948) s.408 ──────────────────────────────────────────────
#
# İki olasılıklı örnek: −[.99 log .99 + .01 log .01] = .081 bit (2026-12-10, Efe). Kütüphanenin
# logaritması ln; beklenen değer yayımlanan sayının ln karşılığı (× ln 2), formül aynı. Girdi
# 99'a 1 sıklık; yöntem farkı yok.
KARSILASTIRMALAR.setdefault("entropy", []).append(
    Karsilastirma("Shannon (1948) p.408",
                  _iki("p = .99, .01; kaynak bit ile .081 → × ln 2",
                       "p = .99, .01; source .081 in bits → × ln 2"),
                  0.081 * math.log(2),
                  lambda: __import__("turkish_linguistic_features.features.lexical",
                                     fromlist=["shannon_entropy"]).shannon_entropy(
                      __import__("numpy").array([99, 1])),
                  tur=FORMUL))


# ── Popescu vd. (2009) s.199–200, Tablo 10.1 ──────────────────────────
#
# Macarca H-04: birleştirilmiş sıklık sınıflarının F'si ve ortalama hece uzunluğu L; kaynak
# L = 3,3596·F^−0,4425 basıyor (2026-12-10, Efe). Noktalar tlf'nin uydurma fonksiyonuna verilir;
# satır sınıflama adımını değil uydurmayı sınar. Kaynağın L'leri iki ondalığa yuvarlı, bu girdilerle
# b = 0,4427. Yöntem: kaynak uydurmayı yazmıyor; "Computed L" sütunu L ölçeğinde en küçük
# karelerle çıkıyor, tlf de öyle uyduruyor.
_POPESCU_T101 = [(1, 3.35), (2, 2.44), (3, 2.56), (4, 1.43), (5.5, 1.33), (27.28, 1.00)]


def _popescu_b() -> float:
    from turkish_linguistic_features.features.frequency_structure import _us_yasasi_egimi
    return _us_yasasi_egimi([math.log(f) for f, _ in _POPESCU_T101], [L for _, L in _POPESCU_T101])


KARSILASTIRMALAR.setdefault("brevity_b", []).append(
    Karsilastirma("Popescu et al. (2009) p.199, Table 10.1",
                  _iki("H-04 · 6 sıklık sınıfı · F 1–27.28", "H-04 · 6 frequency classes · F 1–27.28"),
                  0.4425, _popescu_b, tur=FORMUL))


# ── Kalyoncu vd. (2026) s.304, Görsel 2 (TOMA) ────────────────────────
#
# TOMA programının bir örnek metin için bastığı beş bileşen ve K1–K4 (2026-12-10, Efe). Bileşenler
# formüllere tlf'nin kendi K fonksiyonundan verilir; satırlar yalnız katsayıları sınar. TOMA K'leri
# yuvarlanmamış bileşenlerle hesaplayıp iki ondalık basıyor; buradaki girdiler basılan, yuvarlı
# bileşenler, o yüzden son ondalıkta küçük fark olabilir (ondalık koşulu konmadı). Aynı sayfadaki
# araştırmacı değerleri (K1=76,6 …) elle sayılmış bileşenlerden; kullanılmadı.
_TOMA_BILESEN = {"kl": 8.04, "ttr": 41.32, "kco": 84.21, "yco": 18.9474, "ocu": 12.74}
_TOMA_K = {"kalyoncu_k1": 76.79, "kalyoncu_k2": 64.35, "kalyoncu_k3": 64.48, "kalyoncu_k4": 59.42}


def _toma(anahtar: str) -> float:
    from turkish_linguistic_features.features.kalyoncu import _kalyoncu_formulas
    return _kalyoncu_formulas(**_TOMA_BILESEN)[anahtar]


for _anahtar, _deger in _TOMA_K.items():
    KARSILASTIRMALAR.setdefault(_anahtar, []).append(
        Karsilastirma("Kalyoncu et al. (2026b) p.304, Figure 2",
                      _iki("TOMA çıktısı · KL 8.04 · TTR 41.32 · KCO 84.21 · YCO 18.9474 · OCU 12.74",
                           "TOMA output · KL 8.04 · TTR 41.32 · KCO 84.21 · YCO 18.9474 · OCU 12.74"),
                      _deger, (lambda a=_anahtar: _toma(a)), tur=FORMUL))


# ── Kalyoncu vd. (2026a, 2026b): bağlaşıklık/bağdaşıklık formülü (2026-12-23, Efe) ──
#
# Regresyon doğrusu girdilerin ortalamasından geçer: formül, iki benzerliğin ortalamasında
# bağımlı değişkenin ortalamasını verir. İki kaynak bu ortalamaları basıyor. Glottometrics
# (2026a): TF-IDF⁴ 0,07 ve BERTurk³ 0,83 (s.16, Tablo 6), uzmanların coherence ortalaması 6,09
# (s.13, Tablo 4); TOMA (2026b): 0,077, 0,800 ve 6,54 (s.299, Tablo 4). Fark girdilerin
# yuvarlanmasından gelir (iki ve üç ondalık). Satırlar yalnız katsayıları sınar; tlf'nin
# benzerlik hesabı 57 TOMA metniyle ayrıca sınandı, metinler depoya girmez.


def _kalyoncu_puani(tfidf: float, berturk: float) -> float:
    from turkish_linguistic_features.features.cohesion import kalyoncu_puani
    return kalyoncu_puani(tfidf, berturk)


KARSILASTIRMALAR.setdefault("kalyoncu_coherence", []).extend([
    Karsilastirma("Kalyoncu et al. (2026a) p.13, Table 4; p.16, Table 6",
                  _iki("ortalamalar · TF-IDF⁴ 0.07 · BERTurk³ 0.83 · fark girdilerin yuvarlanmasından",
                       "means · TF-IDF⁴ 0.07 · BERTurk³ 0.83 · the difference comes from rounded inputs"),
                  6.09, lambda: _kalyoncu_puani(0.07, 0.83), tur=FORMUL),
    Karsilastirma("Kalyoncu et al. (2026b) p.299, Table 4",
                  _iki("ortalamalar · TF-IDF 0.077 · BERTurk 0.800 · fark girdilerin yuvarlanmasından",
                       "means · TF-IDF 0.077 · BERTurk 0.800 · the difference comes from rounded inputs"),
                  6.54, lambda: _kalyoncu_puani(0.077, 0.800), tur=FORMUL),
])


# ── Bakılıp eklenmeyen örnekler (2026-12-10, Efe) ─────────────────────
#
# - Smith & Senter (1967), ari: formül satırları eklenmedi. Satırlar ✅ olunca özette ari ✅
#   görünür ve Kincaid'in uçtan uca sapması (🟡) gözden kaçar; formül Kincaid Ek A'dan sınanıyor.
# - Çetinkaya (2010) s.94, Metin 10: kaynakta aynı metin için üç OTU var (13,08; 11,32; Ek 10
#   sayımlarından 276/20 = 13,8). Basılan 37,15 hiçbiriyle tutarlı değil; satır eklenmedi.
# - Lillas (2020, Vasa, pro gradu), LIX: öğrenci tezinin kendi hesabı; doğrulama kaynağı sayılmadı.
# - Malvern vd. (2004), sichel_s: başka veri (yukarıda, Yule bloğunda).


# ── QUITA kılavuzunun işlenmiş örnekleri ──────────────────────────────
#
# Kılavuz on göstergeyi iki örnek metin üzerinde baştan sona hesaplayıp
# sonucu basıyor. Metinlerin sıklık dağılımı da §15.3'te yayımlı, yani
# karşılaştırma kaynağın kendi verisiyle yapılıyor.
#
# anahtar → (bölüm, Text 1 değeri, Text 2 değeri, örnek açıklaması)
_QUITA_ORNEKLER: dict[str, tuple[str, float, float, str | dict[str, str],
                                 str | dict[str, str]]] = {
    # Text 2'de kaynak (s.11) 0,59 basmış ama kendi verdiği sayılar 121/202 = 0,5990
    # veriyor: kaynak sonucu yuvarlamak yerine kesmiş (yuvarlanmışı 0,60). Fark
    # yayımlanan değerin %1,5'i, %1 toleransın dışında; bizimki aritmetik olarak doğru
    # olduğu için aritmetik istisnasıyla ✅ (2026-10-19, Efe; önce 🟡'ydi).
    "ttr": ("§6.1.1", 0.665, 0.59,
            "Text 1 · V/N = 119/179",
            _iki("Text 2 · V/N = 121/202", "Text 2 · V/N = 121/202")),
    "lambda_pa": ("§6.1.7", 1.628, 1.5325,
                  "Text 1 · L·log₁₀ N/N, L=129.3559482",
                  "Text 2 · L·log₁₀ N/N, L=134.2787065"),
    # Kılavuz kosinüsü basıyor (−0,374487816 / −0,269972586) ve "convert the
    # results of cos a to radians" diyor; beklenen o dönüşümün sonucu.
    "writers_view_alpha": ("§6.2.3", math.acos(-0.374487816),
                           math.acos(-0.269972586),
                           "Text 1 · arccos(−0.374487816)",
                           "Text 2 · arccos(−0.269972586)"),
    "h_point": ("§6.1.2", 5.0, 4.75,
                _iki("Text 1 · sıra 5 = sıklık 5", "Text 1 · rank 5 = frequency 5"),
                _iki("Text 2 · ara değerleme, eq. (6.2)", "Text 2 · interpolation, eq. (6.2)")),
    "vocab_richness_r1": ("§6.1.3", 0.8352, 0.838,
                          "Text 1 · N=179, h=5",
                          "Text 2 · N=202, h=4.75 → ⌊h⌋=4"),
    "repeat_rate": ("§6.1.4", 0.0197, 0.02147,
                    "Text 1 · N=179", "Text 2 · N=202"),
    "rr_mcintosh": ("§6.1.5", 0.946, 0.939,
                    "Text 1 · V=119", "Text 2 · V=121"),
    "hapax_token_ratio": ("§6.1.6", 0.547, 0.455,
                         "Text 1 · 98/179", "Text 2 · 92/202"),
    "gini_coef": ("§6.1.8", 0.3045, 0.3511,
                  "Text 1 · m₁=41.88268156", "Text 2 · m₁=39.75742574"),
    "vocab_richness_r4": ("§6.1.9", 0.6955, 0.6489,
                          "Text 1 · 1−G", "Text 2 · 1−G"),
    "curve_length": ("§6.1.10", 129.3559, 134.2787,
                     "Text 1 · eq. (6.21)", "Text 2 · eq. (6.21)"),
    "curve_length_r": ("§6.1.11", 0.8895, 0.8657,
                       "Text 1 · Lh=14.29145", "Text 2 · Lh=18.03607"),
    # Entropi doğal logaritmayla (nat) hesaplanıyor (2026-10-06, Efe), QUITA log₂ (bit) ile
    # basıyor. Beklenen değer yayımlanan sayının ln karşılığı: entropi × ln 2. Formül aynı,
    # yalnız birim çevriliyor.
    "entropy": ("§6.1.12", 6.438043 * math.log(2), 6.395099 * math.log(2),
                _iki("Text 1 · eq. (6.26); kaynak bit ile 6.438043 → × ln 2",
                     "Text 1 · eq. (6.26); source 6.438043 in bits → × ln 2"),
                _iki("Text 2 · eq. (6.26); kaynak bit ile 6.395099 → × ln 2",
                     "Text 2 · eq. (6.26); source 6.395099 in bits → × ln 2")),
    "adjusted_modulus": ("§6.1.13", 10.6594, 11.19973,
                         "Text 1 · M=24.01416249", "Text 2 · M=25.81931678"),
}

# Text 2 karşılaştırmasında tolerans dışı farkın ölçülmüş nedeni.
_QUITA_T2_GEREKCE: dict[str, dict[str, str]] = {
    "ttr": _iki(
        "Kaynağın kendi sayıları 121/202 = 0,599 verir. Kaynak bunu yuvarlamamış, 0,59 olarak "
        "kesmiştir. Aracın değeri doğru hesapla aynıdır, bu yüzden örtüşen sayılır.",
        "The source's own numbers give 121/202 = 0.599. The source did not round it but cut it to "
        "0.59. The tool's value is the same as the correct calculation, so it counts as a match."),
}
# Kaynağın kendi girdilerinin verdiği değer (aritmetik istisnası).
_QUITA_T2_ARITMETIK: dict[str, float] = {"ttr": 121 / 202}

for _anahtar, (_bolum, _b1, _b2, _o1, _o2) in _QUITA_ORNEKLER.items():
    KARSILASTIRMALAR.setdefault(_anahtar, []).extend([
        Karsilastirma(f"QUITA {_bolum}", _o1, _b1,
                      (lambda a=_anahtar: _quita(a, _T1)), tur=FORMUL),
        Karsilastirma(
            f"QUITA {_bolum}", _o2, _b2,
            (lambda a=_anahtar: _quita(a, _T2)),
            gerekce=_QUITA_T2_GEREKCE.get(_anahtar, ""), tur=FORMUL,
            aritmetik=_QUITA_T2_ARITMETIK.get(_anahtar)),
    ])


# ── QUITA örnek metinleri uçtan uca (2026-12-17, Efe) ──────────────────
#
# Formül satırları kılavuzun sıklık dağılımını fonksiyona verir; bu satırlar metnin kendisini
# tlf'den geçirir (lang="en", varsayılan sözcük ve tümce kuralı, hiçbir şey değiştirilmeden).
# Metinler kılavuzda yayımlı: Text 1 ve 2 (Orwell) §15.1–15.2 s.98, Text 3 (Hardy) §15.4 s.105,
# Text 4 (Sigerson) §15.5 s.105–106. Orwell metinleri telifli olduğu için hiçbir metin depoya
# girmez (Efe, 2026-09-24; 2026-12-17). Betik metinleri depo dışından okur
# (``TLF_QUITA_METINLERI``, yoksa deponun yanındaki ``tlf-kaynaklar/quita-metinleri``). tlf'nin
# bu metinlerde ürettiği değerler yalnız sayı olarak ``tests/veri/quita_uctan_uca.json``'da durur:
# metin yoksa rapor oradan üretilir, metin varsa değerler yeniden hesaplanıp dosya güncellenir;
# ``test_quita_uctan_uca_guncel`` ikisinin ayrışmadığını sınar (metin yoksa atlanır).
QUITA_METIN_DIZINI = Path(os.environ.get(
    "TLF_QUITA_METINLERI",
    Path(__file__).resolve().parents[2] / "tlf-kaynaklar" / "quita-metinleri"))
QUITA_UU_DOSYASI = Path(__file__).resolve().parents[1] / "tests" / "veri" / "quita_uctan_uca.json"
_QUITA_UU_ANAHTARLAR = {1: list(_QUITA_ORNEKLER) + ["activity_ratio"],
                        2: list(_QUITA_ORNEKLER) + ["activity_ratio"],
                        3: ["thematic_concentration", "secondary_thematic_concentration"],
                        4: ["thematic_concentration", "secondary_thematic_concentration"]}
_QUITA_UU_ONBELLEK: dict[str, dict[str, float]] = {}


def quita_metinleri_var() -> bool:
    return all((QUITA_METIN_DIZINI / f"text{no}.txt").is_file() for no in _QUITA_UU_ANAHTARLAR)


def quita_uctan_uca_hesapla() -> dict[str, dict[str, float]]:
    """Dört metni tlf'den geçirir; ``{"text1": {anahtar: değer}, …}``."""
    sonuc = {}
    for no, anahtarlar in _QUITA_UU_ANAHTARLAR.items():
        metin = (QUITA_METIN_DIZINI / f"text{no}.txt").read_text(encoding="utf-8")
        oz = tlf.analyze(metin, lang="en", warn=False)
        sonuc[f"text{no}"] = {a: oz[a] for a in anahtarlar}
    return sonuc


def _quita_uu(no: int, anahtar: str) -> float:
    if not _QUITA_UU_ONBELLEK:
        if quita_metinleri_var():
            _QUITA_UU_ONBELLEK.update(quita_uctan_uca_hesapla())
        else:
            _QUITA_UU_ONBELLEK.update(json.loads(QUITA_UU_DOSYASI.read_text(encoding="utf-8")))
    return _QUITA_UU_ONBELLEK[f"text{no}"][anahtar]


def _tire_gerekcesi(no: int) -> dict[str, str]:
    n_tlf, n_q = {1: (176, 179), 2: (199, 202)}[no]
    return _iki(f"QUITA tireli sözcükleri ve 's ekini ayırır, araç ayırmaz. Sözcük sayısı araçta {n_tlf}, "
                f"kılavuzda {n_q} çıkar.",
                f"QUITA splits hyphenated words and 's, the tool does not. The tool counts {n_tlf} words, "
                f"the manual {n_q}.")


_QUITA_UU_GEREKCE: dict[tuple[str, int], dict[str, str]] = {
    **{(a, no): _tire_gerekcesi(no) for a, no in (
        ("lambda_pa", 2), ("gini_coef", 2), ("hapax_token_ratio", 2), ("repeat_rate", 1),
        ("repeat_rate", 2), ("curve_length", 1), ("curve_length", 2), ("adjusted_modulus", 1),
        ("adjusted_modulus", 2))},
    **dict.fromkeys((("activity_ratio", 1), ("activity_ratio", 2)), _iki(
        "Araç yalnız eylemleri (`VERB`) sayar. QUITA'nın etiketleyicisi yardımcı eylemleri (be, have) de "
        "sayar.",
        "The tool counts verbs only (`VERB`). QUITA's tagger also counts the auxiliaries (be, have).")),
    **dict.fromkeys((("thematic_concentration", 3), ("secondary_thematic_concentration", 3)), _iki(
        "QUITA konu sözcüklerini elle seçer. Araç bunları sözcük türü etiketine göre seçer ve "
        "sözlükbirimleri sayar.",
        "QUITA picks the thematic words by hand. The tool picks them by part-of-speech tag and counts "
        "lemmas.")),
    **dict.fromkeys((("thematic_concentration", 4), ("secondary_thematic_concentration", 4)), _iki(
        "Araç sözlükbirimleri sayar, kılavuz sözcük biçimlerini. Sözcük biçimleri sayılınca değer aynı "
        "çıkar.",
        "The tool counts lemmas, the manual word forms. When word forms are counted, the value is the "
        "same.")),
}
_QUITA_UU_BEKLENEN: dict[tuple[str, int], tuple[str, float]] = {
    **{(a, 1): (b[0], b[1]) for a, b in _QUITA_ORNEKLER.items()},
    **{(a, 2): (b[0], b[2]) for a, b in _QUITA_ORNEKLER.items()},
    ("activity_ratio", 1): ("§6.2.2", _quita_activity(26, 14)),
    ("activity_ratio", 2): ("§6.2.2", _quita_activity(35, 8)),
    ("thematic_concentration", 3): ("§6.2.5 p.51", 0.242424),
    ("thematic_concentration", 4): ("§6.2.5 p.51", 0.166667),
    ("secondary_thematic_concentration", 3): ("§6.2.6 p.54", 0.223864),
    ("secondary_thematic_concentration", 4): ("§6.2.6 p.54", 0.147727),
}

for _no, _anahtarlar in _QUITA_UU_ANAHTARLAR.items():
    for _anahtar in _anahtarlar:
        _bolum, _beklenen = _QUITA_UU_BEKLENEN[(_anahtar, _no)]
        KARSILASTIRMALAR.setdefault(_anahtar, []).append(Karsilastirma(
            f"QUITA {_bolum}",
            f"Text {_no}",
            _beklenen, (lambda a=_anahtar, n=_no: _quita_uu(n, a)),
            gerekce=_QUITA_UU_GEREKCE.get((_anahtar, _no), ""), tur=UCTAN_UCA))


# ── dizge karşılaştırmaları ───────────────────────────────────────────
#
# Sayı değil bölütleme sınanıyor. Seslem sayısı ünlü sayımından gelir; bu
# karşılaştırma ``_syllabify_tr``'nin bölütlemesini TDK örnekleriyle sınar.
# Yanlış yerden bölünmüş bir kelime doğru sayıda hece verebilir.
#
# Kaynak: TDK, "Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi"
# (tdk.gov.tr, 2019) — örnekler kuralın kendi yayımlanmış örnekleri.
TDK_HECELEME: dict[str, str] = {
    "aldı": "al-dı",
    "altlık": "alt-lık",
    "türkçe": "türk-çe",
    "program": "prog-ram",          # Batı kökenli: kural sezgiye aykırı
    "kontrol": "kont-rol",
    "santral": "sant-ral",
    "saat": "sa-at",                # yan yana iki ünlü ayrı hece
    "karaosmanoğlu": "ka-ra-os-ma-noğ-lu",
    "tren": "tren",                 # kelime başı ünsüz kümesi bölünmez
    "strateji": "stra-te-ji",
}


def heceleme_satirlari() -> list[dict[str, object]]:
    """TDK'nın yayımlanmış hecelemeleriyle karşılaştırma."""
    from turkish_linguistic_features.features.phonetic import _syllabify_tr
    return [{"kelime": k, "beklenen": bek, "bizim": "-".join(_syllabify_tr(k)),
             "durum": BIREBIR if "-".join(_syllabify_tr(k)) == bek else UYUSMAZLIK}
            for k, bek in TDK_HECELEME.items()]


def rapor_satirlari(lang: str = "tr") -> list[dict[str, object]]:
    """Taban şemadaki her anahtar için bir satır.

    Kapsam ``analyze()`` çıktısından okunur; registry'ye yeni bir anahtar
    girdiğinde rapor kendiliğinden büyür.
    """
    satirlar: list[dict[str, object]] = []
    for anahtar in tlf.analyze(ORNEK_METIN[lang], lang=lang):
        kunye = tlf.describe_feature(anahtar)["citation"]
        for kars in KARSILASTIRMALAR.get(anahtar, []):
            bizim = kars.hesapla()
            # ornek/gerekce ham kalır (str ya da {tr, en}); dil seçimi
            # uret()'te, RAPORUN diline göre. `lang` burada analiz dili.
            gerekce = kars.gerekce
            fark = bizim - kars.beklenen
            # Tolerans içi → ✅ (gerekçe varsa yine not olarak basılır):
            # tolerans, kaynağın ara değerleri yuvarlaması için var.
            # Aritmetik istisnası (2026-10-19, Efe): kaynağın sayısı kendi verdiği
            # girdilerle aritmetik olarak çelişiyor ve bizim değer doğru aritmetiği
            # veriyorsa ✅; neden not olarak basılır.
            # Tolerans dışı bir fark NEDENİ YAZILIYSA 🟡, yazılı değilse ❌
            # — ❌ yayın kapısını kapatır.
            if (math.isclose(bizim, kars.beklenen, rel_tol=TOLERANS_GORELI,
                             abs_tol=_MUTLAK_TABAN)
                    or (kars.basamak is not None
                        and _basamakta_esit(bizim, kars.beklenen, kars.basamak))):
                durum = BIREBIR
            elif (kars.aritmetik is not None and gerekce
                  and math.isclose(bizim, kars.aritmetik, rel_tol=TOLERANS_GORELI,
                                   abs_tol=_MUTLAK_TABAN)):
                durum = BIREBIR
            elif gerekce:
                durum = SAPMA
            else:
                durum = UYUSMAZLIK
            satirlar.append({"anahtar": anahtar, "kaynak": kars.kaynak,
                             "ornek": kars.ornek, "beklenen": kars.beklenen,
                             "bizim": bizim, "fark": fark, "durum": durum,
                             "gerekce": gerekce, "tur": kars.tur})
        if anahtar not in KARSILASTIRMALAR:
            if not kunye:
                durum = KAYNAK_YOK
            elif anahtar in ARACA_OZGU_ANAHTARLARI:
                durum = ARACA_OZGU
            elif anahtar in KALIBRE_ANAHTARLARI:
                durum = KALIBRE
            elif kunye.startswith(SEMA_ONEKLERI):
                durum = SEMA
            else:
                durum = ACIK
            satirlar.append({
                "anahtar": anahtar, "kaynak": kunye or "—", "ornek": "—",
                "beklenen": None, "bizim": None, "fark": None,
                "durum": durum, "gerekce": "", "tur": "—",
            })
    return satirlar


_BASLIK = """<!-- ÜRETİLMİŞ DOSYA — elle düzenlemeyin.
     Kaynak: scripts/generate_verification_report.py
     Yeniden üretmek için:
       python scripts/generate_verification_report.py -->

# Doğrulama raporu

Bu sayfa, aracın verdiği sonuçları kaynaklarda yayımlanmış sonuçlarla yan yana koyar. Karşılaştırmanın
nasıl yapıldığı [Doğrulama sistemi](tr/aciklama/dogrulama.md) sayfasındadır.
"""

_BASLIK_EN = """<!-- GENERATED FILE — do not edit by hand.
     Source: scripts/generate_verification_report.py
     To regenerate:
       python scripts/generate_verification_report.py -->

# Verification report

This page puts the tool's results next to the results published in the sources. How the comparison is
done is on the page [The verification system](en/explanation/verification.md).
"""

_BASLIK_DIL = {"tr": _BASLIK, "en": _BASLIK_EN}

# Her durumun adı ve özet tablosundaki açıklaması.
_DURUM_ADI = {
    "tr": {BIREBIR: ("örtüşen", "Aracın sonucu kaynağınkiyle aynıdır (en çok %1 fark)"),
           SAPMA: ("belgelenmiş sapma", "Fark %1'i aşar, nedeni bilinir"),
           UYUSMAZLIK: ("uyuşmazlık", "Farkın nedeni bilinmez"),
           ACIK: ("açık", "Kaynakta karşılaştırılacak bir sonuç bulunamamıştır"),
           KAYNAK_YOK: ("yalın tanım", "Alanyazında adı olan bir ölçüye dayanmaz"),
           SEMA: ("etiket oranı", "Bir etiketin metindeki payıdır"),
           ARACA_OZGU: ("araca özgü", "Ölçünün bu biçimi aracın kararıdır"),
           KALIBRE: ("kalibre edilmiş", "Eşiği bu araç için ölçülerek bulunmuştur")},
    "en": {BIREBIR: ("match", "The tool's result is the same as the source's (1% difference at most)"),
           SAPMA: ("documented deviation", "The difference is over 1% and its cause is known"),
           UYUSMAZLIK: ("mismatch", "The cause of the difference is not known"),
           ACIK: ("open", "No result to compare with was found in the source"),
           KAYNAK_YOK: ("plain definition", "Not based on a named measure in the literature"),
           SEMA: ("tag ratio", "The share of a tag in the text"),
           ARACA_OZGU: ("tool-specific", "The measure in this form is this tool's decision"),
           KALIBRE: ("calibrated", "The threshold was measured for this tool")},
}

# Kanıt türü de bizim kendi sözcüğümüz (künye değil), dile göre çevrilir.
_KANIT_ADI = {
    "tr": {UCTAN_UCA: "uçtan uca", FORMUL: "formül"},
    "en": {UCTAN_UCA: UCTAN_UCA, FORMUL: FORMUL},
}

# Başlıklar ve düz yazı. ``{}`` alanlarını ``uret()`` doldurur.
_METIN = {
    "tr": {
        "ozet": "\n## Özet\n\n"
                "| Sonuç | Anlamı | Türkçe | İngilizce |\n|---|---|---:|---:|\n",
        "aday": ("Doğrulama adayı", "Kaynağında yayımlanmış bir sonuç aranabilir"),
        "disi": ("Aday olmayan", "Kaynaklarda aranacak bir sonuç yoktur"),
        "toplam": ("Bütün öznitelikler", ""),
        "ozet_alti": "\nBir öznitelik birden çok örnekle karşılaştırılabilir. En az birinde örtüşen "
                     "öznitelik ✅ sayılır. Türkçe öznitelikler için {tr}, İngilizce öznitelikler için "
                     "{en} karşılaştırma yapılmıştır.\n",
        "okuma": "\n## Tablolar nasıl okunur\n\n"
                 "| Sözcük | Anlamı |\n|---|---|\n"
                 "| **Formül** | Kaynağın verdiği sayılar formüle konur. Formülün doğru yazıldığını "
                 "gösterir. |\n"
                 "| **Uçtan uca** | Kaynağın metni araçla çözümlenir. Sözcük, seslem ve tümce sayımını "
                 "da sınar. |\n"
                 "| **Fark** | ✅ için en çok %1 fark kabul edilir. Kaynak sonucu az ondalıkla vermişse aracın "
                 "sonucu da o ondalığa yuvarlanır. |\n"
                 "| **TR · EN** | Öznitelik iki dilde de vardır ve karşılaştırması aynıdır. |\n"
                 "| **QUITA** | Örnekler QUITA kılavuzundandır. Text 1–4 kılavuzdaki İngilizce metinlerdir "
                 "(§15.1–15.2, s.98; §15.4–15.5, s.105–106). Telif nedeniyle depoda yoktur. |\n",
        "olculen": "\n## Kaynakla karşılaştırılan öznitelikler\n\n"
                   "Sayılar kaç karşılaştırma yapıldığını gösterir.\n\n"
                   "| Öznitelik | Dil | Formül | Uçtan uca | Kaynak |\n|---|---|---|---|---|\n",
        "sapma": "\n### %1'i aşan farklar 🟡\n\n"
                 "| Öznitelik | Örnek | En büyük fark | Nedeni |\n|---|---|---:|---|\n",
        "ayrinti": "\n### Bütün karşılaştırmalar\n\n"
                   "Her satır bir karşılaştırmadır. Tablolar başlığa tıklanınca açılır.\n",
        "ayrinti_adi": {"TR · EN": "İki dilde aynı olanlar", "TR": "Yalnız Türkçe",
                        "EN": "Yalnız İngilizce"},
        "ayrinti_kutu": '\n??? note "{ad} ({n} karşılaştırma)"\n\n',
        "ayrinti_sutun": "| Öznitelik | Kaynak | Örnek | Tür | Kaynaktaki sonuç | Aracın sonucu "
                         "| Fark | Sonuç |\n|---|---|---|---|---:|---:|---:|---|\n",
        "not": '\n??? note "Örtüşen karşılaştırmalarla ilgili notlar"\n\n',
        "not_sutun": "| Öznitelik | Örnek | Not |\n|---|---|---|\n",
        "acik": "\n## Karşılaştırılacak sonucu olmayan öznitelikler 🔍\n\n"
                "Bu özniteliklerin kaynağında tanım ya da formül vardır, ama bir metne uygulanmış örneği "
                "bulunamamıştır.\n\n"
                '??? note "Listeyi aç (Türkçe {tr}, İngilizce {en})"\n\n',
        "liste_sutun": "| Öznitelik | Dil | Kaynak |\n|---|---|---|\n",
        "disi_bolum": "\n## Doğrulama adayı olmayan öznitelikler\n\n"
                      "Bu dört türde kaynaklarda aranacak bir sonuç yoktur. Türler "
                      "[Kavramlar](tr/aciklama/kavramlar.md#oznitelik) sayfasında örneklerle anlatılır.\n",
        "disi_kutu": '\n??? note "{simge} {ad} (Türkçe {tr}, İngilizce {en})"\n\n',
        "hece": "\n## Seslemlere ayırma\n\n"
                "Aracın sözcükleri seslemlerine doğru yerden ayırıp ayırmadığı TDK'nın kendi örnekleriyle "
                "sınanmıştır. Aynı çıkan örnek sayısı: {tam}/{top}. Kaynak: TDK, \"Hece Yapısı ve Satır Sonunda "
                "Kelimelerin Bölünmesi\" (tdk.gov.tr, 2019).\n\n"
                "| Sözcük | TDK | Araç | Sonuç |\n|---|---|---|---|\n",
        "kincaid": "\n## `ari` ve `flesch_kincaid_grade` pasajları\n\n"
                   "İngilizcedeki iki 🟡 öznitelik, Kincaid vd. (1975) Ek A'daki 18 pasajla "
                   "karşılaştırılmıştır.\n\n"
                   "| | `ari` | `flesch_kincaid_grade` |\n|---|---:|---:|\n"
                   "| Ortalama fark (mutlak) | {ari_ort} | {fkgl_ort} |\n"
                   "| En büyük fark | {ari_max} (pasaj {ari_n}) | {fkgl_max} (pasaj {fkgl_n}) |\n\n"
                   "Kaynak Flesch puanını sınıf düzeyi olarak verir (`8-9`, 60–70 puan demektir). Aracın "
                   "puanı bu düzeyin aralığında olan pasaj sayısı: {bant_ici}/{bant_top}. Pasaj 18'in düzeyi "
                   "kaynakta yoktur.\n\n"
                   '??? note "18 pasajın sonuçları"\n\n',
        "kincaid_sutun": "| Pasaj | Vuruş | Sözcük | ARI kaynak | ARI araç | Fark | FKGL kaynak "
                         "| FKGL araç | Fark | Flesch düzeyi |\n"
                         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|\n",
        "kincaid_alti": "\nPasaj metinleri `tests/veri/kincaid/` klasöründe, ölçüm betiği "
                        "`scripts/kincaid_olcum.py` dosyasındadır.\n",
        "bant_ici": "içinde", "bant_disi": "dışında",
    },
    "en": {
        "ozet": "\n## Summary\n\n"
                "| Result | Meaning | Turkish | English |\n|---|---|---:|---:|\n",
        "aday": ("Verification candidates", "A published result can be looked for in the source"),
        "disi": ("Not candidates", "There is no result to look for in the sources"),
        "toplam": ("All features", ""),
        "ozet_alti": "\nA feature can be compared with more than one example. A feature that matches in at "
                     "least one counts as ✅. There are {tr} comparisons for the Turkish features and {en} "
                     "for the English features.\n",
        "okuma": "\n## How to read the tables\n\n"
                 "| Term | Meaning |\n|---|---|\n"
                 "| **Formula** | The numbers given by the source go into the formula. This shows that the "
                 "formula is written correctly. |\n"
                 "| **End-to-end** | The source's text is analyzed with the tool. This also tests the "
                 "counting of words, syllables and sentences. |\n"
                 "| **Difference** | A difference of 1% at most is accepted for ✅. If the source prints few "
                 "decimals, the tool's result is rounded to the same decimals. |\n"
                 "| **TR · EN** | The feature exists in both languages and its comparison is the same. |\n"
                 "| **QUITA** | The examples are from the QUITA manual. Text 1–4 are the English texts in "
                 "the manual (§15.1–15.2, p.98; §15.4–15.5, pp.105–106). They are not in the repository "
                 "for copyright reasons. |\n",
        "olculen": "\n## Features compared with a source\n\n"
                   "The numbers show how many comparisons were made.\n\n"
                   "| Feature | Language | Formula | End-to-end | Source |\n|---|---|---|---|---|\n",
        "sapma": "\n### Differences over 1% 🟡\n\n"
                 "| Feature | Example | Largest difference | Cause |\n|---|---|---:|---|\n",
        "ayrinti": "\n### All comparisons\n\n"
                   "Each row is one comparison. Click a title to open its table.\n",
        "ayrinti_adi": {"TR · EN": "The same in both languages", "TR": "Turkish only",
                        "EN": "English only"},
        "ayrinti_kutu": '\n??? note "{ad} ({n} comparisons)"\n\n',
        "ayrinti_sutun": "| Feature | Source | Example | Kind | Result in the source | Tool's result "
                         "| Difference | Result |\n|---|---|---|---|---:|---:|---:|---|\n",
        "not": '\n??? note "Notes on the matching comparisons"\n\n',
        "not_sutun": "| Feature | Example | Note |\n|---|---|---|\n",
        "acik": "\n## Features with no result to compare 🔍\n\n"
                "The source of these features gives a definition or a formula, but no example of it applied "
                "to a text was found.\n\n"
                '??? note "Open the list (Turkish {tr}, English {en})"\n\n',
        "liste_sutun": "| Feature | Language | Source |\n|---|---|---|\n",
        "disi_bolum": "\n## Features that are not verification candidates\n\n"
                      "For these four types there is no result to look for in the sources. The types are "
                      "explained with examples in [Concepts](en/explanation/concepts.md#feature).\n",
        "disi_kutu": '\n??? note "{simge} {ad} (Turkish {tr}, English {en})"\n\n',
        "hece": "\n## Splitting words into syllables\n\n"
                "Whether the tool splits Turkish words into syllables at the right place was tested with "
                "the examples of the Turkish Language Association (TDK). Examples with the "
                "same result: {tam}/{top}. Source: TDK, \"Hece Yapısı ve Satır Sonunda Kelimelerin Bölünmesi\" "
                "(tdk.gov.tr, 2019).\n\n"
                "| Word | TDK | Tool | Result |\n|---|---|---|---|\n",
        "kincaid": "\n## The `ari` and `flesch_kincaid_grade` passages\n\n"
                   "The two 🟡 features in English were compared on the 18 passages in Appendix A of "
                   "Kincaid et al. (1975).\n\n"
                   "| | `ari` | `flesch_kincaid_grade` |\n|---|---:|---:|\n"
                   "| Mean difference (absolute) | {ari_ort} | {fkgl_ort} |\n"
                   "| Largest difference | {ari_max} (passage {ari_n}) | {fkgl_max} (passage {fkgl_n}) |\n\n"
                   "The source gives the Flesch score as a grade level (`8-9` means a score of 60–70). The "
                   "tool's score is inside the range of that level in {bant_ici} of {bant_top} passages. "
                   "The source gives no level for passage 18.\n\n"
                   '??? note "Results of the 18 passages"\n\n',
        "kincaid_sutun": "| Passage | Strokes | Words | ARI source | ARI tool | Difference | FKGL source "
                         "| FKGL tool | Difference | Flesch level |\n"
                         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|\n",
        "kincaid_alti": "\nThe passage texts are in `tests/veri/kincaid/`, the measurement script is "
                        "`scripts/kincaid_olcum.py`.\n",
        "bant_ici": "inside", "bant_disi": "outside",
    },
}

# Bir özniteliğin birden çok karşılaştırması varsa aldığı tek durumun sırası (2026-11-27, Efe).
_ONCELIK = (UYUSMAZLIK, BIREBIR, SAPMA, ACIK)


def kincaid_satirlari() -> list[dict[str, Any]]:
    """Ek tablo için pasaj bazında satırlar."""
    d = _kincaid_oznitelikler()
    satirlar = []
    for n in range(1, 19):
        bant = _KINCAID_T1_BANT[n]
        if bant is None:
            ici = None
        else:
            lo, hi = _FRE_BANDI[bant]
            ici = lo <= d[n]["fre"] <= hi
        satirlar.append({
            "no": n, "vurus": int(d[n]["vurus"]), "kelime": int(d[n]["kelime"]),
            "ari_k": _KINCAID_T1_ARI[n], "ari_b": d[n]["ari"],
            "fkgl_k": _KINCAID_T2_FKGL[n], "fkgl_b": d[n]["fkgl"],
            "bant": bant, "ici": ici,
        })
    return satirlar


def _durum_sayimi(satirlar: list[dict[str, Any]]) -> dict[str, int]:
    """Durum başına öznitelik sayısı: birden çok karşılaştırması olan öznitelik bir kez sayılır."""
    durumlar: dict[str, set[str]] = {}
    for s in satirlar:
        durumlar.setdefault(s["anahtar"], set()).add(s["durum"])
    sayim = dict.fromkeys(_DURUM_ADI["tr"], 0)
    for ds in durumlar.values():
        sayim[next((d for d in _ONCELIK if d in ds), next(iter(ds)))] += 1
    return sayim


def _ozet(sayimlar: dict[str, dict[str, int]], dil: str) -> str:
    """Tek özet tablosu: iki dil yan yana, adaylar ve aday olmayanlar kendi toplamlarıyla."""
    m = _METIN[dil]
    satir = []
    for durumlar, (ad, anlam) in ((ADAY_DURUMLAR, m["aday"]), (ADAY_OLMAYAN, m["disi"])):
        for d in durumlar:
            durum_adi, aciklama = _DURUM_ADI[dil][d]
            satir.append(f"| {_SIMGE[d]} {durum_adi} | {aciklama} | {sayimlar['tr'][d]} "
                         f"| {sayimlar['en'][d]} |\n")
        tr, en = (sum(sayimlar[lang][d] for d in durumlar) for lang in ("tr", "en"))
        satir.append(f"| **{ad}** | {anlam} | **{tr}** | **{en}** |\n")
    tr, en = (sum(sayimlar[lang].values()) for lang in ("tr", "en"))
    satir.append(f"| **{m['toplam'][0]}** | {m['toplam'][1]} | **{tr}** | **{en}** |\n")
    return m["ozet"] + "".join(satir)


def _icerlek(metin: str) -> str:
    """Açılır kutunun (``???``) içeriği dört boşluk içeriden yazılır."""
    return "".join(f"    {s}" if s.strip() else s for s in metin.splitlines(keepends=True))


def _dillere_gore(satirlar: dict[str, list[dict[str, Any]]],
                  dil: str) -> list[tuple[str, str, list[dict[str, Any]]]]:
    """Öznitelik başına ``(dil etiketi, anahtar, satırlar)``. İki dilde aynı olan bir kez geçer."""
    def imza(s: dict[str, Any]) -> tuple[object, ...]:
        return (s["kaynak"], _dilde(s["ornek"], dil), s["beklenen"],
                None if s["bizim"] is None else round(s["bizim"], 6), s["durum"],
                _dilde(s["gerekce"], dil))

    gruplar: dict[str, dict[str, list[dict[str, Any]]]] = {"tr": {}, "en": {}}
    for lang, liste in satirlar.items():
        for s in liste:
            gruplar[lang].setdefault(s["anahtar"], []).append(s)
    sonuc: dict[str, list[tuple[str, str, list[dict[str, Any]]]]] = {"TR · EN": [], "TR": [], "EN": []}
    for anahtar, liste in gruplar["tr"].items():
        obur = gruplar["en"].get(anahtar)
        if obur is not None and [imza(s) for s in liste] == [imza(s) for s in obur]:
            sonuc["TR · EN"].append(("TR · EN", anahtar, liste))
            del gruplar["en"][anahtar]
        else:
            sonuc["TR"].append(("TR", anahtar, liste))
    sonuc["EN"] = [("EN", anahtar, liste) for anahtar, liste in gruplar["en"].items()]
    return [oge for etiket in sonuc for oge in sonuc[etiket]]


def _kisa_kaynak(kaynak: str) -> str:
    """``QUITA §6.1.4`` → ``QUITA``, ``Yule (1944) p.17`` → ``Yule (1944)``: yer bilgisi ayrıntı tablosunda."""
    if kaynak.startswith("QUITA"):
        return "QUITA"
    return kaynak[:kaynak.index(")") + 1]


def _kaynaga_gore(ogeler: list[tuple[str, str, list[dict[str, Any]]]]) -> str:
    """Kaynağı ve dili aynı olan öznitelikler tek satırda."""
    gruplar: dict[tuple[str, str], list[str]] = {}
    for etiket, anahtar, liste in ogeler:
        gruplar.setdefault((etiket, liste[0]["kaynak"]), []).append(f"`{anahtar}`")
    return "".join(f"| {', '.join(anahtarlar)} | {etiket} | {kaynak} |\n"
                   for (etiket, kaynak), anahtarlar in gruplar.items())


def _gerekceye_gore(satirlar: list[dict[str, Any]], dil: str) -> list[tuple[str, str, str, float]]:
    """Aynı gerekçe bir kez: ``(öznitelikler, örnekler, gerekçe, en büyük göreli fark)``."""
    gruplar: dict[str, list[dict[str, Any]]] = {}
    for s in satirlar:
        gruplar.setdefault(_dilde(s["gerekce"], dil), []).append(s)
    return [(", ".join(dict.fromkeys(f"`{s['anahtar']}`" for s in liste)),
             "; ".join(dict.fromkeys(_dilde(s["ornek"], dil) for s in liste)), gerekce,
             max(abs(s["fark"] / s["beklenen"]) for s in liste))
            for gerekce, liste in gruplar.items()]


def uret(dil: str = "tr") -> str:
    """Raporu ``dil`` ("tr" | "en") ile üretir.

    İki dil aynı ölçümleri gösterir; yalnız düz yazı değişir. Künyeler ve kaynak adları registry'den
    geldiği için zaten İngilizce. Önce özet ve öznitelik başına bir satır, uzun tablolar açılır kutuda.
    """
    m = _METIN[dil]
    satirlar = {lang: rapor_satirlari(lang) for lang in ("tr", "en")}
    sayimlar = {lang: _durum_sayimi(s) for lang, s in satirlar.items()}

    def yerel(metin: str) -> str:   # Türkçe düzyazıda ondalık virgül (2026-12-08, Efe)
        return metin.replace(".", ",") if dil == "tr" else metin

    def yuzde(x: float) -> str:
        return yerel(f"%{x * 100:.1f}") if dil == "tr" else f"{x * 100:.1f}%"

    parcalar = [_BASLIK_DIL[dil], _ozet(sayimlar, dil),
                m["ozet_alti"].format(**{lang: sum(1 for s in liste if s["beklenen"] is not None)
                                         for lang, liste in satirlar.items()}),
                m["okuma"]]

    ogeler = _dillere_gore(satirlar, dil)
    olculen = [o for o in ogeler if o[2][0]["beklenen"] is not None]

    # Öznitelik başına bir satır.
    def sayac(liste: list[dict[str, Any]], tur: str) -> str:
        n = [(d, sum(1 for s in liste if s["tur"] == tur and s["durum"] == d))
             for d in (BIREBIR, SAPMA, UYUSMAZLIK)]
        return " · ".join(f"{k} {_SIMGE[d]}" for d, k in n if k) or "—"

    parcalar.append(m["olculen"])
    for etiket, anahtar, liste in olculen:
        kaynaklar = "; ".join(dict.fromkeys(_kisa_kaynak(s["kaynak"]) for s in liste))
        parcalar.append(f"| `{anahtar}` | {etiket} | {sayac(liste, FORMUL)} "
                        f"| {sayac(liste, UCTAN_UCA)} | {kaynaklar} |\n")

    hepsi = [s for _, _, liste in olculen for s in liste]
    parcalar.append(m["sapma"])
    for anahtarlar, ornekler, gerekce, fark in _gerekceye_gore(
            [s for s in hepsi if s["durum"] != BIREBIR], dil):
        parcalar.append(f"| {anahtarlar} | {ornekler} | {yuzde(fark)} | {gerekce} |\n")

    # Karşılaştırmaların tamamı, açılır kutularda.
    parcalar.append(m["ayrinti"])
    for etiket, ad in m["ayrinti_adi"].items():
        liste = [s for e, _, ss in olculen if e == etiket for s in ss]
        tablo = m["ayrinti_sutun"] + "".join(
            f"| `{s['anahtar']}` | {s['kaynak']} | {_dilde(s['ornek'], dil)} "
            f"| {_KANIT_ADI[dil][s['tur']]} | {s['beklenen']:.3f} | {s['bizim']:.3f} "
            f"| {(s['fark'] if abs(s['fark']) >= 5e-4 else 0.0):+.3f} | {_SIMGE[s['durum']]} |\n"
            for s in liste)
        parcalar.append(m["ayrinti_kutu"].format(ad=ad, n=len(liste)) + _icerlek(tablo))
    notlar = _gerekceye_gore([s for s in hepsi if s["durum"] == BIREBIR and s["gerekce"]], dil)
    parcalar.append(m["not"] + _icerlek(m["not_sutun"] + "".join(
        f"| {anahtarlar} | {ornekler} | {gerekce} |\n" for anahtarlar, ornekler, gerekce, _ in notlar)))

    # Karşılaştırması olmayanlar: 🔍 açık, sonra aday olmayan dört tür.
    def durumda(d: str) -> list[tuple[str, str, list[dict[str, Any]]]]:
        return [o for o in ogeler if o[2][0]["durum"] == d]

    parcalar.append(m["acik"].format(tr=sayimlar["tr"][ACIK], en=sayimlar["en"][ACIK]))
    parcalar.append(_icerlek(m["liste_sutun"] + _kaynaga_gore(durumda(ACIK))))
    parcalar.append(m["disi_bolum"])
    for d in ADAY_OLMAYAN:
        parcalar.append(m["disi_kutu"].format(simge=_SIMGE[d], ad=_DURUM_ADI[dil][d][0],
                                              tr=sayimlar["tr"][d], en=sayimlar["en"][d]))
        parcalar.append(_icerlek(m["liste_sutun"] + _kaynaga_gore(durumda(d))))

    # Heceleme ayrı: sayı değil bölütleme sınanıyor.
    hece = heceleme_satirlari()
    tam = sum(1 for s in hece if s["durum"] == BIREBIR)
    parcalar.append(m["hece"].format(tam=tam, top=len(hece)))
    for s in hece:
        parcalar.append(f"| {s['kelime']} | `{s['beklenen']}` | `{s['bizim']}` "
                        f"| {_SIMGE[s['durum']]} |\n")

    # Kincaid Ek A — iki 🟡 satırın dayandığı 18 karşılaştırma.
    ks = kincaid_satirlari()

    def bant_hucre(s: dict[str, Any]) -> str:
        # ✅/❌ değil: ❌ raporda uyuşmazlık (yayın kapısı) demek (2026-12-13, Efe).
        if s["ici"] is None:
            return "—"
        return f"{s['bant']} {m['bant_ici' if s['ici'] else 'bant_disi']}"

    a_n, a_f = _kincaid_en_buyuk_fark("ari", _KINCAID_T1_ARI)
    f_n, f_f = _kincaid_en_buyuk_fark("fkgl", _KINCAID_T2_FKGL)
    parcalar.append(m["kincaid"].format(
        ari_ort=yerel(f"{sum(abs(s['ari_b'] - s['ari_k']) for s in ks) / len(ks):.2f}"),
        ari_max=yerel(f"{abs(a_f):.2f}"), ari_n=a_n,
        fkgl_ort=yerel(f"{sum(abs(s['fkgl_b'] - s['fkgl_k']) for s in ks) / len(ks):.2f}"),
        fkgl_max=yerel(f"{abs(f_f):.2f}"), fkgl_n=f_n,
        bant_ici=sum(1 for s in ks if s["ici"]),
        bant_top=sum(1 for s in ks if s["ici"] is not None)))
    parcalar.append(_icerlek(m["kincaid_sutun"] + "".join(
        f"| {s['no']} | {s['vurus']} | {s['kelime']} | {s['ari_k']:.1f} "
        f"| {s['ari_b']:.2f} | {s['ari_b'] - s['ari_k']:+.2f} "
        f"| {s['fkgl_k']:.1f} | {s['fkgl_b']:.2f} "
        f"| {s['fkgl_b'] - s['fkgl_k']:+.2f} | {bant_hucre(s)} |\n" for s in ks)))
    parcalar.append(m["kincaid_alti"])
    return "".join(parcalar)


DOSYA_ADI = {"tr": "dogrulama-raporu.md", "en": "verification-report.md"}

if __name__ == "__main__":
    # Metinler varsa tlf'nin QUITA değerleri yenilenir; yoksa depodaki sayılar kullanılır.
    if quita_metinleri_var():
        QUITA_UU_DOSYASI.write_text(json.dumps(quita_uctan_uca_hesapla(), indent=1) + "\n",
                                    encoding="utf-8")
        print(f"Yazildi: {QUITA_UU_DOSYASI}")
    else:
        print(f"QUITA metinleri yok ({QUITA_METIN_DIZINI}); {QUITA_UU_DOSYASI.name} kullanildi")
    belgeler = Path(__file__).resolve().parents[1] / "docs"
    belgeler.mkdir(exist_ok=True)
    for _dil, _ad in DOSYA_ADI.items():
        _hedef = belgeler / _ad
        _hedef.write_text(uret(_dil), encoding="utf-8")
        print(f"Yazildi: {_hedef}")
