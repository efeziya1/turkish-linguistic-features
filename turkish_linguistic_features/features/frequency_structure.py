"""Frekans yapısı: Popescu & Altmann'ın h-point ailesi — QUITA bataryası.

Bu modül ``frequency_structure`` grubunun 19 anahtarından 15'ini üretir (dört Zipf ölçüsü
``lexical.py``'de; 2026-10-26'da sıra–sıklık eğrisine baktıkları için bu gruba taşındı,
değerleri sözcük biçimi sıklığından hesaplanmaya devam eder):
``h_point`` · ``vocab_richness_r1`` · ``vocab_richness_r4`` · ``repeat_rate`` ·
``rr_mcintosh`` · ``gini_coef`` · ``curve_length`` · ``curve_length_r`` ·
``lambda_pa`` · ``adjusted_modulus`` · ``writers_view_alpha`` ·
``thematic_concentration`` · ``secondary_thematic_concentration`` · ``brevity_b`` ·
``brevity_b_window``. Kısalık yasasının iki ölçüsü lemma değil sözcük biçimi ve hece sayar
(dosyanın sonundaki bölüm).

Girdi ``rank_word_freq_table()`` (``lexical.py``) çıktısıdır: ``freqs`` azalan
sıralı, ``N`` toplam token, ``V`` tekil tip, ``items`` ``(kelime, frekans)``.
Rank 1 en sık kelimedir.

**Birim (2026-12-17, Efe).** h-point ailesinin 11 ölçüsü sözcük biçimi sıklıklarından
hesaplanır (dile göre küçük harfe çevrilmiş yüzey biçimi, ``lexical`` grubundaki gibi):
kaynakları sözcük biçimi sayar. Popescu & Altmann (2006) "we shall take into account word
forms … without the necessity of insecure lemmatisation"; Popescu vd. (2009) ve Popescu,
Mačutek & Altmann (2009) tabloları sözcük biçimiyle; Popescu, Čech & Altmann (2011) lambda'yı
bilerek sözcük biçimiyle sayar; QUITA'nın bütün örnekleri sözcük biçimiyle.

Konu yoğunlaşması (TC, STC) lemma sayar ve h-point'ini kendi lemma dağılımından alır;
``h_point`` özniteliğinden bağımsızdır. Kaynak: Čech, Popescu & Altmann (2013, s.4) "lemmatization
is a more adequately focused approach eliminating the effect of synthetic morphology"; sözcük
biçimiyle Slovakça şiirde TC = 0 çıkıyor (s.7). Čech,
Garabík & Altmann (2015, s.218) sözcük biçimlerini bu amaç için "scarcely relevant" buluyor.
QUITA'nın örnekleri sözcük biçimiyle; bu kaynaktan bilinçli bir ayrılmadır. TC/STC'ye verilen
``pos_data`` bu yüzden **lemma → POS** eşlemesi olmalıdır: ``items``'taki kelimeler lemma,
``pos_data``'nın ilk alanı da lemma (T20 hizalar). Önceki karar (2026-09-16) on üç ölçünün
hepsini lemmayla sayıyordu, çünkü TC h-point'i kullanıyor ve birim grup içinde tek olmalı
deniyordu; TC kendi h-point'ini aldığı için bu gerekçe kalktı.

Formüller birincil kaynaktan okundu (K12, Kademe A):

- Popescu, Altmann, Grzybek et al. (2009), *Word Frequency Studies*, Mouton de
  Gruyter — R1 s. 30 denk. (3.8), R4 s. 57 denk. (3.24)
- Popescu, Mačutek & Altmann (2009), *Aspects of Word Frequencies*, RAM-Verlag
  — writer's view s. 27 denk. (4.5)
- Kubát, Matlach & Čech (2014), *QUITA*, RAM-Verlag — h-point (6.2), Lambda
  (6.13-14), Gini (6.15), L (6.21), R (6.22-23), A (6.29-30), α (6.34),
  TC (6.37), STC (6.42)

Kaynak arşivi ve doğrulanmış fikstürler: ``tlf-kaynaklar/00-INDEKS.md``.

K4 (2026-09-16, Efe): ölçülemeyen değer ``math.nan`` — boş girdi ya da payda
sıfır (V = 1'de McIntosh, N ≤ 1'de A, tek noktalı eğride R, h ≤ 1'de TC,
noktaya inen üçgende α). Girdi olarak gelen NaN (``h``, ``RR``, ``L``) NaN
olarak yayılır. TC'de h-point üstünde içeriksel sözcük yoksa 0.0 gerçek sıfırdır.
"""

from __future__ import annotations

import math
from collections import Counter

import numpy as np

from ..alphabet import _kucuk_harf
from ..vocab import LEXICAL_POS


def h_point(freqs: np.ndarray) -> float:
    """Frekansın ranka eşit olduğu nokta.

    Tam eşleşme varsa o rank. Yoksa eğrinin köşegeni kestiği iki rank
    arasında ara değerleme (QUITA denk. 6.2)::

        h = (f(r₁)·r₂ − f(r₂)·r₁) / (r₂ − r₁ + f(r₁) − f(r₂))

    ``r₁`` = f(r) > r olan son rank, ``r₂ = r₁ + 1``. Eşit frekanslı kelimeler
    burada **düz** rank alır (QUITA'nın Orwell örneği bununla birebir tutuyor).

    Eğri gözlenen ranklarda köşegeni hiç kesmiyorsa (her rankta f > r, yalnız
    çok kısa ve tekrarlı metinlerde) ``h = V`` döner: h gözlenen rank
    sayısını aşamaz. Boş girdide NaN.
    """
    h = _h_point_unrounded(freqs)
    return h if math.isnan(h) else round(h, 6)


def _h_point_unrounded(freqs: np.ndarray) -> float:
    """``h_point`` without rounding; the measures built on h use this (2026-12-10, Efe)."""
    if len(freqs) == 0:
        return math.nan
    for r, f in enumerate(freqs.tolist(), start=1):
        if f == r:
            return float(r)
        if f < r:
            f1 = freqs[r - 2]
            return float((f1 * r - f * (r - 1)) / (1 + f1 - f))
    return float(len(freqs))


def repeat_rate(freqs: np.ndarray, N: int) -> dict[str, float]:
    """``RR = Σ (f/N)²`` — rastgele iki tokenin aynı tip olma olasılığı (yanlı).

    ``simpson_d`` bunun yansız karşılığıdır; ikisi yüksek korelasyonludur ve bu
    beklenen davranıştır.
    """
    if N == 0:
        return {"repeat_rate": math.nan}
    return {"repeat_rate": round(_repeat_rate_unrounded(freqs, N), 6)}


def _repeat_rate_unrounded(freqs: np.ndarray, N: int) -> float:
    """``Σ (f/N)²`` before rounding; ``rr_mcintosh`` takes this one (2026-12-03, Efe)."""
    if N == 0:
        return math.nan
    p = freqs.astype(np.float64) / N
    return float(np.sum(p * p))


def rr_mcintosh(RR: float, V: int) -> dict[str, float]:
    """McIntosh göreli tekrar oranı ``(1 − √RR) / (1 − 1/√V)``, [0, 1] aralığında.

    ``V ≤ 1`` → payda 0 → NaN; ``RR`` NaN ise NaN.
    """
    if V <= 1 or not RR > 0:
        return {"rr_mcintosh": math.nan}
    return {"rr_mcintosh": round((1 - math.sqrt(RR)) / (1 - 1 / math.sqrt(V)), 6)}


def gini_coef(freqs: np.ndarray, N: int, V: int) -> dict[str, float]:
    """``G = (V + 1 − 2·Σ(r·fᵣ)/N) / V``, rank **azalan** sırada (r=1 en sık).

    QUITA'nın düz yazısı Lorenz eğrisi için ters rank diyor, ama bu kapalı
    form azalan rank ister: ters rankla G negatif çıkar. Azalan rankla QUITA
    Metin 1 ve 2'nin yayımlanmış değerleri (0.3045, 0.3511) birebir üretiliyor.
    """
    if N == 0 or V == 0:
        return {"gini_coef": math.nan}
    return {"gini_coef": round(_gini_unrounded(freqs, N, V), 6)}


def _gini_unrounded(freqs: np.ndarray, N: int, V: int) -> float:
    """``gini_coef`` without rounding, for ``vocab_richness_r4`` (2026-12-10, Efe)."""
    r = np.arange(1, V + 1, dtype=np.float64)
    return float((V + 1 - 2 * np.sum(r * freqs) / N) / V)


def vocab_richness_r1(freqs: np.ndarray, N: int, h: float) -> dict[str, float]:
    """``R1 = 1 − (F(h) − h²/(2N))`` — metnin h-point altında kalan payı.

    ``F(h)`` **bağıl** birikimli frekans, toplam rank ``1..⌊h⌋``; kare ise tam
    kesirli ``h``'yi kullanır. Kesirli h'de ⌈h⌉'ye kadar toplamak ya da kısmi
    rank eklemek yanlıştır (Glottometrics 22, 2011, s. 68 dipnot 3).
    h-point tanımı gereği ``F(h) ≥ h²/N`` olduğu için R1 ∈ (0, 1).
    """
    if N == 0 or not h > 0:
        return {"vocab_richness_r1": math.nan}
    F = float(freqs[:int(h)].sum()) / N
    return {"vocab_richness_r1": round(1 - (F - h * h / (2 * N)), 6)}


def vocab_richness_r4(freqs: np.ndarray, N: int, V: int) -> dict[str, float]:
    """``R4 = 1 − G`` — ters çevrilmiş Gini katsayısı.

    R1 ile aynı formülün iki adı **değil**: R1 h-point sınırının altındaki
    payı, R4 kelime kullanımının eşitsizliğini ölçer. Boş metinde NaN.
    """
    if N == 0 or V == 0:
        return {"vocab_richness_r4": math.nan}
    return {"vocab_richness_r4": round(1 - _gini_unrounded(freqs, N, V), 6)}


def _segments(freqs: np.ndarray) -> np.ndarray:
    """Komşu rank noktaları arasındaki Öklid mesafeleri ``√((fᵢ − fᵢ₊₁)² + 1)``."""
    f = freqs.astype(np.float64)
    return np.sqrt(np.diff(f) ** 2 + 1)


def curve_length(freqs: np.ndarray) -> dict[str, float]:
    """Frekans-rank eğrisinin yay uzunluğu ``L = Σᵢ₌₁^{V−1} √((fᵢ − fᵢ₊₁)² + 1)``.

    Boşsa NaN; tek tipte eğri bir noktadır, uzunluk gerçekten 0.
    """
    L = _curve_length_unrounded(freqs)
    return {"curve_length": L if math.isnan(L) else round(L, 4)}


def _curve_length_unrounded(freqs: np.ndarray) -> float:
    """``curve_length`` without rounding, for ``lambda_pa`` (2026-12-10, Efe)."""
    return math.nan if len(freqs) == 0 else float(_segments(freqs).sum())


def curve_length_indicator(freqs: np.ndarray, h: float) -> dict[str, float]:
    """``R = 1 − Lh / L`` — eğri uzunluğunun h-point üstünde kalan payı.

    ``Lh = Σ_{r=1}^{⌈h⌉} √((f(r) − f(r+1))² + 1)``, en fazla ``V − 1`` segment.

    **Kesirli h'de yukarı yuvarlanır** ve bu ``vocab_richness_r1``'in
    ``⌊h⌋``'sinden bilinçli olarak farklıdır. Sebep, sayılan nesnenin
    farklı olması:

    - ``R1`` **rank'lardaki frekansları** toplar. h = 4,75 iken 5. rank
      kesişimin altındadır, sayılmaz → ``⌊h⌋``.
    - ``Lh`` **rank'lar arası parçaları** toplar. 4 → 5 parçası kesişimi
      *içerir*, yani bir bölümü h-point'in üstündedir → ``⌈h⌉``.

    QUITA s.37 ikisini de örnekliyor ve sayıları bunu doğruluyor: Text 2'de
    (h = 4,75) R1 dört frekans topluyor (20+9+8+7), ``Lh`` ise beş parça —
    ``18,03607``. ``⌊h⌋`` ile ``17,03607`` çıkar, tam 1,0 eksik. Text 1'de
    h = 5 tam sayı olduğu için iki okuma çakışır ve ayrım görünmez; ayrımı
    yalnız Text 2 ortaya koyar (2026-09-24, Efe onayıyla düzeltildi).

    ``V < 2`` (L = 0, payda sıfır) ya da geçersiz ``h`` → NaN.
    """
    if len(freqs) < 2 or not h > 0:
        return {"curve_length_r": math.nan}
    seg = _segments(freqs)
    L = float(seg.sum())
    Lh = float(seg[:min(math.ceil(h), len(seg))].sum())
    return {"curve_length_r": round(1 - Lh / L, 6)}


def lambda_pa(L: float, N: int) -> dict[str, float]:
    """``Λ = L · log₁₀(N) / N`` — metin uzunluğuna göre normalize eğri uzunluğu.

    Taban 10, kaynaktaki gibi (2026-12-24, Efe): QUITA s.22 denk. (6.13); Popescu, Čech &
    Altmann (2011) s.13. Kütüphanenin öbür logaritmaları ln.

    Boş metinde ya da ``L`` NaN ise NaN; ``N = 1``'de Λ = 0 (tanımlı).
    """
    if N == 0 or math.isnan(L):
        return {"lambda_pa": math.nan}
    return {"lambda_pa": round(L * math.log10(N) / N, 4)}


def adjusted_modulus(f1: int, V: int, h: float, N: int) -> dict[str, float]:
    """``A = √((f₁/h)² + (V/h)²) / log₁₀(N)`` — h-point'ten eğri uçlarına mesafe.

    Taban 10, kaynaktaki gibi (2026-12-24, Efe): QUITA s.40 denk. (6.29); Popescu, Čech &
    Altmann (2011) s.4 denk. (1.6). ``N ≤ 1`` (log₁₀ N = 0) ya da geçersiz ``h`` → NaN.
    """
    if not h > 0 or N <= 1:
        return {"adjusted_modulus": math.nan}
    return {"adjusted_modulus": round(math.hypot(f1, V) / h / math.log10(N), 4)}


def writers_view(f1: int, V: int, h: float) -> dict[str, float]:
    """h-point tepesindeki açı, **radyan** (kosinüs değil).

    Üçgenin köşeleri: tepe ``H = (h, h)`` · üst ``(1, f₁)`` · son ``(V, 1)``::

        cos α = −[(h−1)(f₁−h) + (h−1)(V−h)] / (√((h−1)² + (f₁−h)²) · √((h−1)² + (V−h)²))
        α = arccos(cos α)

    ``(h−1)`` varyantı yazarların 2009 düzeltmesidir (*Aspects of Word
    Frequencies* s. 27 dipnot 1); 2007 makalesi ``h`` kullanıyor ve kendi içinde
    tutarsız. Beklenen aralık ~1.57–3.15; kosinüs okuması her zaman negatif olurdu.

    Boş girdi, geçersiz ``h`` ya da noktaya inen üçgen (açı tanımsız) → NaN.
    """
    if V == 0 or not h > 0:
        return {"writers_view_alpha": math.nan}
    ax, ay = 1 - h, f1 - h
    bx, by = V - h, 1 - h
    na, nb = math.hypot(ax, ay), math.hypot(bx, by)
    if na == 0 or nb == 0:
        return {"writers_view_alpha": math.nan}
    cos_a = max(-1.0, min(1.0, (ax * bx + ay * by) / (na * nb)))
    return {"writers_view_alpha": round(math.acos(cos_a), 4)}


def _ortalama_ranklar(items: list[tuple[str, int]]) -> list[float]:
    """Eşit frekanslı kelimelere ortalama rank (QUITA TC örneği, s. 49-51).

    ``Counter.most_common`` eşitlikleri ekleme sırasıyla dizer; ortalama rank
    TC'yi o keyfi sıradan bağımsız kılar.
    """
    ranklar: list[float] = []
    i = 0
    while i < len(items):
        j = i
        while j + 1 < len(items) and items[j + 1][1] == items[i][1]:
            j += 1
        ranklar.extend([(i + 1 + j + 1) / 2] * (j - i + 1))
        i = j + 1
    return ranklar


def _pos_haritasi(pos_data: list[tuple[str, str]], lang: str) -> dict[str, str]:
    """Küçük harfli kelime → en sık aldığı POS etiketi. Küçültme dile göre."""
    sayim: dict[str, Counter] = {}
    for token, pos in pos_data:
        sayim.setdefault(_kucuk_harf(token, lang), Counter())[pos] += 1
    return {k: c.most_common(1)[0][0] for k, c in sayim.items()}


def _tematik_toplam(items: list[tuple[str, int]], pos_data: list[tuple[str, str]],
                    ust_sinir: float, lang: str) -> float:
    """``Σ (ust_sinir − r')·f(r')`` — rank'ı ``ust_sinir``'dan küçük otosemantikler."""
    pos = _pos_haritasi(pos_data, lang)
    return sum((ust_sinir - r) * f
               for (kelime, f), r in zip(items, _ortalama_ranklar(items), strict=False)
               if r < ust_sinir and pos.get(_kucuk_harf(kelime, lang)) in LEXICAL_POS)


def thematic_concentration(items: list[tuple[str, int]], pos_data: list[tuple[str, str]],
                           h: float, lang: str = "tr") -> dict[str, float]:
    """``TC = Σ 2(h − r')·f(r') / (h(h−1)·f₁)`` — h-point üstündeki içeriksel sözcükler.

    ``r'`` içeriksel sözcüğün (``LEXICAL_POS``, ``lexical_density`` ile tek tanım; QUITA
    s.50-51 seçimi araştırmacıya bırakır) ortalama rankı, yalnız ``r' < h``. ``f₁`` en sık
    kelimenin frekansı (işlev kelimesi olsa bile). Tek konulu metin konu isimlerini h-point
    üstüne taşır → TC büyür.

    Boş girdi ya da ``h ≤ 1`` (payda ``h(h−1)`` sıfır) → NaN. h-point üstünde
    içeriksel sözcük yoksa TC gerçekten 0.
    """
    if not items or not h > 1:
        return {"thematic_concentration": math.nan}
    f1 = items[0][1]
    toplam = _tematik_toplam(items, pos_data, h, lang)
    return {"thematic_concentration": round(2 * toplam / (h * (h - 1) * f1), 6)}


def secondary_thematic_concentration(items: list[tuple[str, int]],
                                     pos_data: list[tuple[str, str]],
                                     h: float, lang: str = "tr") -> dict[str, float]:
    """``STC = Σ_{r' ≤ 2h} (2h − r')·f(r') / (h(2h−1)·f₁)`` — QUITA denk. (6.42).

    TC'nin h yerine 2h ile hesaplanmış hali: rank 1'den 2h'ye kadar **bütün**
    otosemantikleri kapsar, yalnız ``h..2h`` bandını değil. TC'nin sık sık 0
    çıkması sorununu hafifletmek için var. ``V < 2h`` olan kısa metinde taşma
    olmaz — mevcut kelimeler üzerinden toplanır.

    Boş girdi ya da ``h ≤ 0.5`` (payda ``h(2h−1)`` sıfır ya da negatif) → NaN.
    """
    if not items or not h > 0.5:
        return {"secondary_thematic_concentration": math.nan}
    f1 = items[0][1]
    toplam = _tematik_toplam(items, pos_data, 2 * h, lang)
    return {"secondary_thematic_concentration": round(toplam / (h * (2 * h - 1) * f1), 6)}


# ── kısalık yasası (2026-12-02, Efe) ──────────────────────────────────
# Zipf (1935, s.38) yasayı adlandırıyor, formül vermiyor. Ölçüm Popescu et al. (2009)
# s.198–200: L = a·F^(−b); L sözcük biçiminin hece sayısı, F sıklık sınıfı; her sınıfta
# ortalama uzunluk; 5 ya da daha az sözcüklü sınıflar birleştirilir. Kaynak birleştirmeyi elle
# yapıyor (5–6 ve 8–76); buradaki kural onun gruplarıyla tutarlı: en düşük sıklıktan başlayıp
# sınıfları sırayla topla, grup 5 sözcüğü geçince kapat, sonda yetişmeyen artığı önceki gruba
# kat. Grubun F'si sözcük başına ortalama sıklık (kaynakta 8–76 için 27,28, aralığın ortası
# değil). Uydurma: L = a·F^(−b), L ölçeğinde doğrusal olmayan en küçük kareler (2026-12-10, Efe).
# Kaynak yöntemi yazmıyor; Tablo 10.1 ve 10.2'nin "Computed L" sütunları bununla çıkıyor,
# ln–ln doğrusuyla çıkmıyor (10.1'de b 0,44 yerine 0,38; 10.2'de L − 1 = 0 noktası ln'siz).
# Roman derleminde tüm metin b'si metin uzadıkça düşüyor; pencereli ortalama bunu gideriyor.

_KISALIK_EN_AZ_SOZCUK = 5     # kaynağın "5 or fewer cases are not quite reliable" sınırı
_KISALIK_EN_AZ_NOKTA = 3      # iki noktaya iki parametreli eğri her zaman tam oturur
_KISALIK_EN_COK_ADIM = 100    # Gauss–Newton; birkaç adımda yakınsıyor


def _kisalik_egimi(siniflar: dict[int, list[int]]) -> float:
    """Sıklık sınıflarından Popescu b'si; ``siniflar``: F → [sözcük sayısı, hece toplamı]."""
    gruplar: list[list[int]] = []          # [sözcük, F toplamı, hece toplamı]
    acik = [0, 0, 0]
    for F in sorted(siniflar):
        n, hece = siniflar[F]
        acik[0] += n
        acik[1] += F * n
        acik[2] += hece
        if acik[0] > _KISALIK_EN_AZ_SOZCUK:
            gruplar.append(acik)
            acik = [0, 0, 0]
    if acik[0]:
        if gruplar:
            gruplar[-1] = [a + b for a, b in zip(gruplar[-1], acik, strict=True)]
        else:
            gruplar.append(acik)
    if len(gruplar) < _KISALIK_EN_AZ_NOKTA:
        return math.nan
    x = [math.log(f / n) for n, f, _ in gruplar]           # ln F
    y = [h / n for n, _, h in gruplar]                     # L
    return _us_yasasi_egimi(x, y)


def _us_yasasi_egimi(x: list[float], y: list[float]) -> float:
    """``y = a·exp(−b·x)``'in b'si, y ölçeğinde en küçük kareler (Gauss–Newton).

    Başlangıç ln–ln doğrusu; hata kareleri toplamı düşmezse adım yarılanır.
    Uzunluklar pozitif olduğu için en iyi b sonlu bir değerdir. x ortalamasına göre kaydırılır
    (``a′·exp(−b·(x − x̄))``): b aynı kalır, birbirine yakın sınıflarda exp taşmaz.
    """
    ly = [math.log(v) for v in y]
    xo, yo = sum(x) / len(x), sum(ly) / len(ly)
    x = [u - xo for u in x]
    sxx = sum(u * u for u in x)                            # gruplar farklı F'li, sxx > 0
    b = -sum(u * (v - yo) for u, v in zip(x, ly, strict=True)) / sxx
    a = math.exp(yo)
    w = [math.exp(-b * u) for u in x]
    r = [v - a * e for v, e in zip(y, w, strict=True)]
    hata = sum(q * q for q in r)
    for _ in range(_KISALIK_EN_COK_ADIM):
        # J = [∂f/∂a, ∂f/∂b] = [w, −a·x·w]; 2×2 normal denklemler
        s11 = s12 = s22 = g1 = g2 = 0.0
        for u, e, q in zip(x, w, r, strict=True):
            f = -a * u * e
            s11 += e * e
            s12 += e * f
            s22 += f * f
            g1 += e * q
            g2 += f * q
        det = s11 * s22 - s12 * s12
        if det <= 0:
            break
        da, db = (s22 * g1 - s12 * g2) / det, (s11 * g2 - s12 * g1) / det
        adim = 1.0
        while True:
            an, bn = a + adim * da, b + adim * db
            try:
                wn = [math.exp(-bn * u) for u in x]
            except OverflowError:                          # aşırı büyük adım: daha kötü say
                yeni = math.inf
            else:
                rn = [v - an * e for v, e in zip(y, wn, strict=True)]
                yeni = sum(q * q for q in rn)
            if yeni <= hata:
                break
            adim /= 2
            if adim < 1e-10:
                return b
        a, b, w, r, hata = an, bn, wn, rn, yeni
        if abs(adim * db) < 1e-10:
            break
    return b


def _bicim_heceleri(bicimler: list[str], heceler: list[int | None]) -> tuple[list[str], dict[str, int]]:
    """Hecelenebilen sözcükler ve her biçimin hecesi (metindeki ilk geçişinden)."""
    sozcukler: list[str] = []
    hece: dict[str, int] = {}
    for b, h in zip(bicimler, heceler, strict=True):
        if h is None:
            continue
        sozcukler.append(b)
        hece.setdefault(b, h)
    return sozcukler, hece


def _sinif_ekle(siniflar: dict[int, list[int]], F: int, hece: int, isaret: int) -> None:
    if F == 0:
        return
    s = siniflar.setdefault(F, [0, 0])
    s[0] += isaret
    s[1] += isaret * hece
    if s[0] == 0:
        del siniflar[F]


def brevity_law(bicimler: list[str], heceler: list[int | None],
                window: int) -> dict[str, float]:
    """Kısalık yasası: sık sözcüğün kısalığı, Popescu et al. (2009) s.198–200.

    - ``brevity_b`` — tüm metinde ``L = a·F^(−b)``'nin b'si (L ölçeğinde en küçük kareler).
      Büyük b: sık tekrarlanan biçimler seyreklerden belirgin biçimde kısa. Uzunluğa duyarlı:
      metin uzadıkça düşer.
      ``window``'dan kısa metinde NaN, ``brevity_b_window`` ile aynı sınır (2026-12-02, Efe):
      iki ölçü de en az bir pencere ister.
    - ``brevity_b_window`` — 1'er kayan ``window``'luk pencerelerin b ortalaması (``mattr`` gibi).
      Metin uzunluğundan bağımsız; yalnız aynı pencereyle hesaplananlar karşılaştırılır.
      ``window``'dan kısa metinde NaN (2026-12-02, Efe); metin tam pencere boyundaysa
      ``brevity_b``'ye eşittir.

    ``bicimler`` küçük harfli sözcük biçimleri, ``heceler`` aynı sırayla hece sayıları;
    hecelenemeyen sözcük (``None``) iki ölçüye de girmez, pencere sınırında da sayılmaz.
    Birleştirmeden sonra 3'ten az nokta kalırsa b NaN (aynı sözcüğü tekrar eden metin gibi);
    pencerede de öyle, NaN pencereler ortalamaya girmez.

    Raises
    ------
    ValueError
        ``window < 1``.
    """
    if window < 1:
        raise ValueError(f"window must be positive: {window}")
    sozcukler, hece = _bicim_heceleri(bicimler, heceler)
    tum = ortalama = math.nan
    if len(sozcukler) >= window:
        siniflar: dict[int, list[int]] = {}
        for b, F in Counter(sozcukler).items():
            _sinif_ekle(siniflar, F, hece[b], 1)
        tum = _kisalik_egimi(siniflar)
        sayim = Counter(sozcukler[:window])
        siniflar = {}
        for b, F in sayim.items():
            _sinif_ekle(siniflar, F, hece[b], 1)
        egimler = [_kisalik_egimi(siniflar)]
        for i in range(window, len(sozcukler)):
            for b, adim in ((sozcukler[i - window], -1), (sozcukler[i], 1)):
                F = sayim[b]
                _sinif_ekle(siniflar, F, hece[b], -1)
                sayim[b] = F + adim
                _sinif_ekle(siniflar, F + adim, hece[b], 1)
            egimler.append(_kisalik_egimi(siniflar))
        gecerli = [e for e in egimler if not math.isnan(e)]
        if gecerli:
            ortalama = sum(gecerli) / len(gecerli)

    def _yuvarla(d: float) -> float:
        return d if math.isnan(d) else round(d, 4) + 0.0     # + 0.0: -0.0 → 0.0

    return {"brevity_b": _yuvarla(tum), "brevity_b_window": _yuvarla(ortalama)}
