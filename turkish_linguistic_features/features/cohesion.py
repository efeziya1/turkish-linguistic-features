"""Komşu tümcelerin benzerliği ve Kalyoncu vd. (2026) bağlaşıklık/bağdaşıklık formülü (2026-12-23, Efe).

Terimler: *cohesion* bağlaşıklık, *coherence* bağdaşıklık; TOMA bunlara bağdaşıklık ve tutarlılık
der.

Yalnız Türkçe. Üç anahtar:

- ``tfidf_similarity`` — art arda gelen iki tümcenin ne kadar ortak sözcük (sözlükbirim)
  kullandığı, metin boyunca ortalama. Her tümce bir belge; ağırlık TF-IDF, benzerlik kosinüs.
- ``berturk_similarity`` — art arda gelen iki tümcenin BERTurk dil modeline göre ne kadar
  benzediği, metin boyunca ortalama. Tümcenin vektörü modelin son katmanındaki [CLS].
- ``kalyoncu_coherence`` — Kalyoncu, Akdoğan, Memiş & Kamışlı Öztürk (2026) Tablo 8'deki ikinci
  regresyon: 12,318 + 25,386 · TF-IDF − 9,651 · BERTurk. TOMA da bunu kullanır (Kalyoncu,
  Memiş, Kurudayıoğlu & Doğan 2026, Tablo 3).

Tarif kaynağın Tablo 6 notuna uyar (TF-IDF⁴: köklü ve noktalaması silinmiş metin; BERTurk³:
köklü metin); yöntem bölümü (s.9) sürümleri farklı numaralar, TOMA'nın 57 metninde uzman
değerlerine Tablo 6'nın tarifi uyuyor. Tümceler ve sözlükbirimler tlf'nin kendi kurallarıdır
(``analyze``'ın tümceleri, ``FeatureParams.sentence_rule``); özgün hesap Zemberek kullanır.

``torch`` ve ``transformers`` isteğe bağlıdır ve yalnız gerektiğinde içe aktarılır; model
(``BERTURK_MODEL``, sabit ``BERTURK_REVISION``) kendiliğinden inmez, yalnız yerel önbellekten
yüklenir (``local_files_only``) ve süreç başına bir kez yüklenir.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from json import JSONDecodeError
from typing import Any

from .._warnings import kurulum_ipucu
from ..alphabet import _kucuk_harf
from ..exceptions import LinguisticFeaturesError, ModelNotFoundError

__all__ = ["BERTURK_MODEL", "BERTURK_REVISION", "COHESION_KEYS", "cohesion_features"]

COHESION_KEYS = ("tfidf_similarity", "berturk_similarity", "kalyoncu_coherence")

# Kalyoncu, Akdoğan, Memiş & Kamışlı Öztürk (2026) s.17, Tablo 8 (ikinci regresyon).
_SABIT, _TFIDF_KATSAYI, _BERT_KATSAYI = 12.318, 25.386, -9.651

BERTURK_MODEL = "dbmdz/bert-base-turkish-cased"
BERTURK_REVISION = "b6e1de16c983e0f2c70664591ea3f22810072608"
# Modelin beş dosyası; depodaki TF, Flax ve ``.bin`` ağırlıkları gerekmez (2026-12-23, Efe).
BERTURK_DOSYALARI = ("config.json", "dbmdz_bert-base-turkish-cased.json", "model.safetensors",
                     "tokenizer_config.json", "vocab.txt")
BERTURK_INDIRME = ("hf download " + BERTURK_MODEL + " " + " ".join(BERTURK_DOSYALARI)
                   + " --revision " + BERTURK_REVISION)
_EN_COK_PARCA = 512
_YIGIN = 16

# Tümce sonundan sonra gelen bu işaretler sonraki tümcenin başına yazılır; düz tırnağın yönü
# yazımından belli olmadığı için önceki tümcede kalır.
_ACILIS = "“‘«(["
_ISARET = re.compile(r"[^\w\s]")


def tfidf_benzerligi(tumceler: Sequence[Sequence[str]]) -> float:
    """Art arda gelen tümcelerin TF-IDF kosinüs benzerliğinin ortalaması.

    ``tumceler``: tümce başına terimler (sözlükbirimler). Her tümce bir belge; terim sıklığı
    ham sayı, idf = ln((1 + n) / (1 + df)) + 1, vektör L2 normuyla bölünür (scikit-learn'ün
    ``TfidfVectorizer`` varsayılanı). Terimi olmayan tümce sıfır vektördür, komşusuyla
    benzerliği 0. İkiden az tümce NaN.
    """
    n = len(tumceler)
    if n < 2:
        return math.nan
    df = Counter(t for tumce in tumceler for t in set(tumce))
    vektorler = []
    for tumce in tumceler:
        agirlik = {t: k * (math.log((1 + n) / (1 + df[t])) + 1) for t, k in Counter(tumce).items()}
        norm = math.sqrt(sum(a * a for a in agirlik.values()))
        vektorler.append({t: a / norm for t, a in agirlik.items()} if norm else {})
    benzerlik = [sum(a * q.get(t, 0.0) for t, a in p.items())
                 for p, q in zip(vektorler, vektorler[1:], strict=False)]
    return sum(benzerlik) / len(benzerlik)


def kalyoncu_puani(tfidf: float, berturk: float) -> float:
    """Kalyoncu vd. (2026) ikinci formülü; girdiler yuvarlanmamış benzerliklerdir."""
    return _SABIT + _TFIDF_KATSAYI * tfidf + _BERT_KATSAYI * berturk


def _tfidf_terimleri(tumce_lemmalari: list[list[str]]) -> list[list[str]]:
    """Sözlükbirimler Türkçe küçük harfle; en az iki karakterli olanlar. Durak sözcük atılmaz."""
    return [[k for k in (_kucuk_harf(lem, "tr") for lem in lemmalar) if len(k) >= 2]
            for lemmalar in tumce_lemmalari]


def berturk_girdileri(raw_text: str, birimler: Sequence[tuple[str, bool, int, int]],
                      tumce_no: Sequence[int], lemmalar: Sequence[str],
                      tumce_sayisi: int) -> list[str]:
    """Her tümce için BERTurk girdisi: sözlükbirimler, aralarındaki noktalama metindeki yerinde.

    ``birimler`` ``word_units`` çıktısının sözcükleridir (``lemmalar`` ve ``tumce_no`` ile
    hizalı). İki sözcüğün arasındaki her noktalama işareti ayrı bir parça olarak önceki
    sözcüğün tümcesine yazılır; tümce sonundan sonra gelen açılış tırnağı ya da ayracı
    (``_ACILIS``) sonraki tümceye. Parçalar boşlukla birleştirilir. İlk sözcükten önceki
    işaretler alınmaz.
    """
    yerler = []
    for birim, _, bas, son in birimler:
        ham = raw_text[bas:son]
        i = ham.find(birim)
        yerler.append((bas + i, bas + i + len(birim)) if i >= 0 else (bas, son))
    parcalar: list[list[str]] = [[] for _ in range(tumce_sayisi)]
    for a, ((_, son), no, lemma) in enumerate(zip(yerler, tumce_no, lemmalar, strict=True)):
        parcalar[no].append(lemma)
        sonraki = a + 1 < len(yerler)
        ara = raw_text[son:yerler[a + 1][0]] if sonraki else raw_text[son:]
        yeni_tumce = sonraki and tumce_no[a + 1] != no
        for isaret in _ISARET.findall(ara):
            parcalar[tumce_no[a + 1] if yeni_tumce and isaret in _ACILIS else no].append(isaret)
    return [" ".join(p) for p in parcalar]


def model_yukle(sinif: str, ad: str, surum: str, acilan: str, indirme: str) -> tuple[Any, Any]:
    """(tokenizer, model). Paket ya da model yoksa, modelin bir dosyası eksik ya da bozuksa
    ``ModelNotFoundError``; ileti ``acilan`` özniteliğin adını ve komutları gösterir (2026-12-29, Efe).

    ``sinif`` transformers'ın model sınıfı (``AutoModelForMaskedLM``). Ağa çıkılmaz
    (``local_files_only``); model kendiliğinden inmez. Model eksikse komuta
    ``--force-download`` eklenir: onsuz, önbellekte duran bozuk dosya yenilenmez.
    Kurulu paket açılamıyorsa (eksik bir bileşeni, ad çakışması) hata asıl nedeni yazar.
    """
    try:
        import torch  # noqa: F401
        import transformers
        from safetensors import SafetensorError
    except (ImportError, OSError) as hata:
        if not (isinstance(hata, ModuleNotFoundError)
                and hata.name in ("torch", "transformers", "safetensors")):
            raise LinguisticFeaturesError(
                f"{acilan}: turned on, but torch or transformers could not be loaded.\n"
                f"Cause: {type(hata).__name__}: {hata}") from hata
        paket = "torch" if hata.name == "torch" else "transformers"
        raise ModelNotFoundError(
            f"{acilan}: turned on, but '{paket}' is not installed.\n"
            f"To install it:\n  {kurulum_ipucu(paket)}\n"
            f"Then download the model once:\n  {indirme}") from None
    # Yükleme sessiz: kullanılmayan ağırlıkların uyarısı ve "Loading weights" çubuğu
    # basılmaz; kullanıcının transformers ayarları sonra geri konur.
    gunluk = transformers.utils.logging
    seviye, cubuk = gunluk.get_verbosity(), gunluk.is_progress_bar_enabled()
    gunluk.set_verbosity_error()
    gunluk.disable_progress_bar()
    tok: Any = None
    model: Any = None
    try:
        tok = transformers.AutoTokenizer.from_pretrained(
            ad, revision=surum, local_files_only=True)
        model = getattr(transformers, sinif).from_pretrained(
            ad, revision=surum, local_files_only=True).eval()
    except (OSError, JSONDecodeError, SafetensorError):
        pass
    finally:
        gunluk.set_verbosity(seviye)
        if cubuk:
            gunluk.enable_progress_bar()
    # Sözlük dosyası eksik ya da yarımsa transformers hata vermez, küçük bir sözlükle yükler.
    if model is None or len(tok) < model.config.vocab_size:
        raise ModelNotFoundError(
            f"{acilan}: turned on, but the model '{ad}' is missing or incomplete in the local "
            f"Hugging Face cache.\nTo download it once:\n  {indirme} --force-download")
    return tok, model


def _kart_hatasi(acilan: str, neden: str) -> LinguisticFeaturesError:
    return LinguisticFeaturesError(
        f"{acilan}: gpu=True, but the graphics card cannot be used: {neden}\n"
        "Set gpu=False to run on the processor.")


@contextmanager
def kart_bellegi(acilan: str) -> Iterator[None]:
    """Kartın belleği yetmezse ``LinguisticFeaturesError`` (2026-12-29, Efe)."""
    import torch

    try:
        yield
    except torch.cuda.OutOfMemoryError:
        torch.cuda.empty_cache()
        raise _kart_hatasi(acilan, "it does not have enough free memory. Closing other programs "
                                   "that use the card may help.") from None


def cihaza_tasi(model: Any, gpu: bool, acilan: str) -> None:
    """Modeli karta (``gpu``) ya da işlemciye taşır; aynı oturumda ikisi arasında geçilebilir.

    Kart yoksa, ``torch`` onu desteklemiyorsa ya da belleği yetmezse sessizce işlemciye geçilmez,
    ``LinguisticFeaturesError`` nedeni yazar (2026-12-29, Efe).
    """
    if model.device.type == ("cuda" if gpu else "cpu"):
        return
    import torch

    if not gpu:
        model.to("cpu")
        torch.cuda.empty_cache()
        return
    if not torch.cuda.is_available():
        raise _kart_hatasi(acilan, (
            f"the installed torch ({torch.__version__}) has no NVIDIA support. "
            "Install the NVIDIA build: https://pytorch.org/get-started/locally/")
            if torch.version.cuda is None else "torch found no NVIDIA card or driver.")
    try:
        with kart_bellegi(acilan):
            torch.ones(2, device="cuda").sum().item()       # torch eski kartı görür ama çalıştıramaz
            model.to("cuda")
    except RuntimeError as hata:
        model.to("cpu")
        raise _kart_hatasi(acilan, str(hata)) from hata
    except LinguisticFeaturesError:
        model.to("cpu")
        raise


def ilerleme(ad: str, toplam: int, goster: bool) -> Callable[[int], None]:
    """Biten iş verildikçe yüzdeyi yazan işlev; en az yüzde 5'lik adımlarla. ``goster`` False ise
    hiçbir şey yazmaz."""
    yazilan = 0

    def yaz(biten: int) -> None:
        nonlocal yazilan
        yuzde = 100 * biten // toplam
        if goster and (yuzde >= yazilan + 5 or biten == toplam):
            print(f"  {ad}: {yuzde}%", flush=True)
            yazilan = yuzde

    if goster:
        print(f"  {ad}: 0%", flush=True)
    return yaz


_MODEL: tuple[Any, Any] | None = None


def _berturk(acilan: str = "berturk_similarity and kalyoncu_coherence",
             gpu: bool = False) -> tuple[Any, Any]:
    """BERTurk'ün (tokenizer, model) ikilisi (``model_yukle``). Süreç başına bir kez yüklenir.

    Bulunamayan paket ya da model önbelleğe alınmaz: kullanıcı kurup indirdikten sonra aynı
    süreçte de çalışır. Maskeli dil modelidir: benzerlik gövdesini (``model.bert``),
    ``berturk_unpredictability`` sözcük olasılıklarını veren başını da kullanır.
    """
    global _MODEL
    if _MODEL is None:
        _MODEL = model_yukle("AutoModelForMaskedLM", BERTURK_MODEL, BERTURK_REVISION, acilan,
                             BERTURK_INDIRME)
    cihaza_tasi(_MODEL[1], gpu, acilan)
    return _MODEL


def berturk_benzerligi(girdiler: Sequence[str], gpu: bool = False, goster: bool = False) -> float:
    """Art arda gelen tümcelerin BERTurk [CLS] kosinüs benzerliğinin ortalaması. En çok 512
    parça, fazlası kesilir. Metinde yazılı ``[MASK]``, ``[SEP]`` düz yazıdır
    (``split_special_tokens``); modelin kendi eklediği [CLS] ve [SEP] değişmez.

    Tümceler modele uzunluk sırasıyla verilir: bir yığındaki kısa tümceler en uzununun boyuna
    kadar doldurulduğu için boşa hesap azalır. Vektörler benzerlikten önce metin sırasına döner
    (2026-12-29, Efe).
    """
    if len(girdiler) < 2:
        return math.nan
    tok, model = _berturk(gpu=gpu)
    import torch

    sira = sorted(range(len(girdiler)), key=lambda i: len(girdiler[i]))
    vektorler: list[Any] = [None] * len(girdiler)
    yaz = ilerleme("berturk_similarity", len(sira), goster)
    with torch.inference_mode(), kart_bellegi("berturk_similarity"):
        for a in range(0, len(sira), _YIGIN):
            yigin = sira[a:a + _YIGIN]
            kodlu = tok([girdiler[i] for i in yigin], padding=True, truncation=True,
                        max_length=_EN_COK_PARCA, split_special_tokens=True, return_tensors="pt"
                        ).to(model.device)
            for i, vektor in zip(yigin, model.bert(**kodlu).last_hidden_state[:, 0], strict=True):
                vektorler[i] = vektor
            yaz(min(a + _YIGIN, len(sira)))
    v = torch.nn.functional.normalize(torch.stack(vektorler), dim=1)
    return float((v[:-1] * v[1:]).sum(dim=1).mean())


def cohesion_features(raw_text: str, birimler: Sequence[tuple[str, bool, int, int]],
                      sentences: list[list[str]], lemmas: list[str],
                      berturk: bool = False, gpu: bool = False,
                      show_progress: bool = False) -> dict[str, float]:
    """Üç anahtar; değerler 4 basamağa yuvarlanır, puan yuvarlanmamış benzerliklerden.

    ``sentences`` tümce başına sözcükler (``WordView.sentences``), ``lemmas`` sözcük başına
    sözlükbirim (``WordView.lemmas``), ``birimler`` ``word_units``'in sözcükleri; üçü aynı
    sözcük sırasındadır. Sözcüksüz tümce (yalnız ``?`` ya da ``...``) sayılmaz, ``sent_count``
    gibi. İkiden az tümce varsa üçü de NaN. ``berturk`` False ise (varsayılan)
    BERTurk ve puan NaN, paket ve model hiç aranmaz, uyarı da çıkmaz.
    """
    sozcuklu = [len(t) for t in sentences if t]
    tumce_no = [no for no, boy in enumerate(sozcuklu) for _ in range(boy)]
    if len(tumce_no) != len(lemmas) or len(lemmas) != len(birimler):
        raise ValueError("sentences, lemmas and word units are not aligned")
    tumce_lemmalari: list[list[str]] = [[] for _ in sozcuklu]
    for no, lemma in zip(tumce_no, lemmas, strict=True):
        tumce_lemmalari[no].append(lemma)
    if len(sozcuklu) < 2:
        return dict.fromkeys(COHESION_KEYS, math.nan)
    tfidf = tfidf_benzerligi(_tfidf_terimleri(tumce_lemmalari))
    bert = (berturk_benzerligi(berturk_girdileri(raw_text, birimler, tumce_no, lemmas,
                                                 len(sozcuklu)), gpu, show_progress)
            if berturk else math.nan)
    puan = kalyoncu_puani(tfidf, bert) if not math.isnan(bert) else math.nan
    return {"tfidf_similarity": round(tfidf, 4), "berturk_similarity": round(bert, 4),
            "kalyoncu_coherence": round(puan, 4)}
