"""Sözcükleri tahmin etmenin zorluğu: ``berturk_unpredictability`` ve ``gpt2_surprisal`` (2026-12-29, Efe).

Yalnız Türkçe. İkisi de bir dil modelinin sözcüğe verdiği olasılığın eksi doğal logaritmasıdır, sözcük
başına ortalama (nats). Yüksek değer, sözcüklerin daha beklenmedik olduğunu gösterir. Bağlam sözcüğün
kendi tümcesidir. Farkları modelin gördüğü sözcüklerdir:

- ``gpt2_surprisal`` — yalnız önceki sözcükler. Keleş & Dinçtopal Deniz (2025) s.221, denk. (1)–(2):
  parçalara ayrılan sözcüğün değeri parçaların toplamıdır.
- ``berturk_unpredictability`` — sözcüğün iki yanı; bu yüzden surprisal değildir. Hesap Salazar vd.
  (2020) *pseudo-log-likelihood* ölçüsüdür. Sözcük birden çok parçaya ayrılıyorsa Kauf & Ivanova
  (2023) *PLL-word-l2r* yolu izlenir: bir parça hesaplanırken sözcüğün sonraki parçaları da gizlenir.
  Gizlenmezse model sözcüğün başını sonundan çıkarır ve uzun sözcükler olduğundan kolay görünür.

GPT-2 modeli (``GPT2_MODEL``) kaynaktaki küçük modeldir. 30 metinde büyük modelle karşılaştırıldı:
metin ortalamalarının ilişkisi 0,985, süre dörtte bir.

İkisi de yavaş olduğu için varsayılanda kapalıdır (``FeatureParams``).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from ..params import FeatureParams
from .cohesion import (
    _ACILIS,
    _EN_COK_PARCA,
    _berturk,
    cihaza_tasi,
    ilerleme,
    kart_bellegi,
    model_yukle,
)

__all__ = ["GPT2_MODEL", "GPT2_REVISION", "modelleri_denetle", "predictability_features"]

ANAHTAR = "berturk_unpredictability"
GPT2_ANAHTAR = "gpt2_surprisal"

GPT2_MODEL = "ytu-ce-cosmos/turkish-gpt2"
GPT2_REVISION = "683453f58f3615e597c2608c710b82ed96b74f90"
GPT2_INDIRME = ("hf download " + GPT2_MODEL + " config.json model.safetensors tokenizer.json "
                "tokenizer_config.json special_tokens_map.json --revision " + GPT2_REVISION)
_GPT2_EN_COK_PARCA = 1024
_GPT2_YIGIN_PARCA = 1024     # olasılıklar 50.257 sütunlu; bir yığın yaklaşık 200 MB
_YIGIN = 64              # bir yığındaki en çok satır
_YIGIN_PARCA = 8192      # bir yığındaki en çok parça (satır × uzunluk); belleği sınırlar

Aralik = tuple[int, int]


def tumce_araliklari(raw_text: str, birimler: Sequence[tuple[str, bool, int, int]],
                     sentences: Sequence[Sequence[str]]) -> list[tuple[str, list[Aralik]]]:
    """Tümce başına (yazılı tümce, sözcüklerin tümce içindeki yerleri).

    Tümce metindeki gibi alınır: büyük harfleri, ekleri ve noktalamasıyla. İki tümcenin arasındaki
    açılış tırnağı ya da ayracı (``_ACILIS``) sonraki tümceye, öbür işaretler önceki tümceye gider.
    Sözcüksüz tümce sayılmaz.
    """
    boylar = [len(t) for t in sentences if t]
    if sum(boylar) != len(birimler):
        raise ValueError("sentences and word units are not aligned")
    yerler = []
    for birim, _, bas, son in birimler:
        i = raw_text[bas:son].find(birim)
        yerler.append((bas + i, bas + i + len(birim)) if i >= 0 else (bas, son))
    sonuc, ilk, sinir = [], 0, 0
    for boy in boylar:
        sozler = yerler[ilk:ilk + boy]
        ilk += boy
        son = sozler[-1][1]
        bitis = yerler[ilk][0] if ilk < len(yerler) else len(raw_text)
        bitis = next((k for k in range(son, bitis) if raw_text[k] in _ACILIS), bitis)
        sonuc.append((raw_text[sinir:bitis], [(a - sinir, b - sinir) for a, b in sozler]))
        sinir = bitis
    return sonuc


def _satir(parcalar: list[int], hedef: int, son: int, tok: Any) -> tuple[list[int], int]:
    """Modelin bir girdisi ve hedef parçanın yeri: ``hedef``ten sözcüğün ``son`` parçasına kadar
    hepsi gizli. Modelin sınırından uzun tümcede hedefin çevresi alınır."""
    gizli = [tok.mask_token_id] * (son - hedef + 1)
    dizi = parcalar[:hedef] + gizli + parcalar[son + 1:]
    yer = _EN_COK_PARCA - 2
    bas = max(0, min(hedef - yer // 2, len(dizi) - yer))
    return [tok.cls_token_id, *dizi[bas:bas + yer], tok.sep_token_id], hedef - bas + 1


def kestirilemezlik(tumceler: Sequence[tuple[str, list[Aralik]]], gpu: bool = False,
                    goster: bool = False) -> float:
    """Sözcük başına ortalama −ln p; sözcük yoksa NaN. Noktalama bağlamda durur ama
    ortalamaya girmez. Metinde yazılı ``[MASK]`` düz yazıdır (``split_special_tokens``). Modelin
    sözlüğünde bulunmayan bir simge içeren sözcük atlanır. Boşluklar teke iner: BERTurk sayfa sonu
    gibi bazı boşlukları siler ve iki yanındaki sözcükleri bitişik okur (2026-12-29, Efe)."""
    if not any(sozler for _, sozler in tumceler):
        return math.nan
    tok, model = _berturk(ANAHTAR, gpu)
    import torch

    isler: list[tuple[list[int], int, int]] = []            # girdi, gizli yer, doğru parça
    sozcuk = 0
    for ham, ham_sozler in tumceler:
        metin, sozler = _tek_bosluk(ham, ham_sozler)
        kodlu = tok(metin, add_special_tokens=False, split_special_tokens=True,
                    return_offsets_mapping=True, verbose=False)
        parcalar, yerler = kodlu["input_ids"], kodlu["offset_mapping"]
        for bas, son in sozler:
            hedefler = [i for i, (a, b) in enumerate(yerler) if a < son and b > bas]
            if not hedefler or any(parcalar[i] == tok.unk_token_id for i in hedefler):
                continue
            sozcuk += 1
            isler.extend((*_satir(parcalar, i, hedefler[-1], tok), parcalar[i])
                         for i in hedefler)
    if not sozcuk:
        return math.nan
    # Benzer uzunluktaki girdiler bir yığına gelir; doldurma ve boşa hesap azalır.
    isler.sort(key=lambda z: len(z[0]), reverse=True)
    toplam, a, biten = 0.0, 0, 0
    yaz = ilerleme(ANAHTAR, sum(len(z[0]) for z in isler), goster)
    with torch.inference_mode(), kart_bellegi(ANAHTAR):
        while a < len(isler):
            uzun = len(isler[a][0])
            yigin = isler[a:a + max(1, min(_YIGIN, _YIGIN_PARCA // uzun))]
            a += len(yigin)
            girdi = torch.full((len(yigin), uzun), tok.pad_token_id)
            maske = torch.zeros_like(girdi)
            for r, (dizi, _, _) in enumerate(yigin):
                girdi[r, :len(dizi)] = torch.tensor(dizi)
                maske[r, :len(dizi)] = 1
            sira = torch.arange(len(yigin))
            gizli = model.bert(input_ids=girdi.to(model.device),
                               attention_mask=maske.to(model.device)).last_hidden_state[
                sira, torch.tensor([y for _, y, _ in yigin])]
            olasilik = torch.log_softmax(model.cls(gizli), dim=-1)
            toplam -= float(olasilik[sira, torch.tensor([p for _, _, p in yigin])].sum())
            biten += sum(len(z[0]) for z in yigin)
            yaz(biten)
    return toplam / sozcuk


_GPT2: tuple[Any, Any] | None = None


def _gpt2(gpu: bool = False) -> tuple[Any, Any]:
    """GPT-2'nin (tokenizer, model) ikilisi (``model_yukle``). Süreç başına bir kez yüklenir."""
    global _GPT2
    if _GPT2 is None:
        _GPT2 = model_yukle("AutoModelForCausalLM", GPT2_MODEL, GPT2_REVISION, GPT2_ANAHTAR,
                            GPT2_INDIRME)
    cihaza_tasi(_GPT2[1], gpu, GPT2_ANAHTAR)
    return _GPT2


def _tek_bosluk(metin: str, sozler: list[Aralik]) -> tuple[str, list[Aralik]]:
    """Her tür boşluk ve satır sonu, art arda gelenler de, tek boşluk olur; GPT-2 bunları da parça
    sayar. Sözcük yerleri yeni metne göre döner."""
    yeni: list[str] = []
    yerler = []
    for harf in metin:
        if harf.isspace():
            if yeni and yeni[-1] != " ":
                yeni.append(" ")
            yerler.append(len(yeni))
        else:
            yerler.append(len(yeni))
            yeni.append(harf)
    return "".join(yeni).rstrip(), [(yerler[a], yerler[b - 1] + 1) for a, b in sozler]


def _pencereler(n: int, yer: int) -> list[tuple[int, int, int]]:
    """``n`` parçalık tümce için (başlangıç, ilk sayılan, bitiş). Modele sığmayan tümcede sonraki
    pencere yarım pencere geriden başlar, yalnız yeni parçalar sayılır."""
    sonuc = [(0, 0, min(n, yer))]
    while sonuc[-1][2] < n:
        son = sonuc[-1][2]
        bas = son - yer // 2
        sonuc.append((bas, son, min(n, bas + yer)))
    return sonuc


def surprisal(tumceler: Sequence[tuple[str, list[Aralik]]], gpu: bool = False,
              goster: bool = False) -> float:
    """Sözcük başına ortalama surprisal; sözcük yoksa NaN. Noktalama bağlamda durur ama
    ortalamaya girmez. Metinde yazılı ``<|endoftext|>`` düz yazıdır (``split_special_tokens``).

    Her tümce bir satır sonundan sonra başlar, ilk sözcük de böylece ölçülür. Modelin metin başı
    işareti kullanılmaz: model onu eğitimde görmemiştir, ondan sonraki olasılıklar anlamsızdır.
    """
    sozcuk = sum(len(sozler) for _, sozler in tumceler)
    if not sozcuk:
        return math.nan
    tok, model = _gpt2(gpu)
    import torch

    satir_sonu = tok("\n", add_special_tokens=False)["input_ids"]
    isler: list[tuple[list[int], list[int]]] = []           # girdi, sayılan parçaların yerleri
    for ham, ham_sozler in tumceler:
        metin, sozler = _tek_bosluk(ham, ham_sozler)
        kodlu = tok(metin, add_special_tokens=False, split_special_tokens=True,
                    return_offsets_mapping=True, verbose=False)
        parcalar, yerler = kodlu["input_ids"], kodlu["offset_mapping"]
        sayilan = {i for bas, son in sozler for i, (a, b) in enumerate(yerler)
                   if a < son and b > bas}
        kayma = len(satir_sonu)
        for bas, ilk, son in _pencereler(len(parcalar), _GPT2_EN_COK_PARCA - kayma):
            isler.append((satir_sonu + parcalar[bas:son],
                          [i - bas + kayma for i in range(ilk, son) if i in sayilan]))
    isler.sort(key=lambda z: len(z[0]), reverse=True)
    toplam, a, biten = 0.0, 0, 0
    yaz = ilerleme(GPT2_ANAHTAR, sum(len(z[0]) for z in isler), goster)
    with torch.inference_mode(), kart_bellegi(GPT2_ANAHTAR):
        while a < len(isler):
            uzun = len(isler[a][0])
            yigin = isler[a:a + max(1, _GPT2_YIGIN_PARCA // uzun)]
            a += len(yigin)
            biten += sum(len(z[0]) for z in yigin)
            girdi = torch.zeros((len(yigin), uzun), dtype=torch.long)
            maske = torch.zeros_like(girdi)
            for r, (dizi, _) in enumerate(yigin):
                girdi[r, :len(dizi)] = torch.tensor(dizi)
                maske[r, :len(dizi)] = 1
            satir = torch.tensor([r for r, (_, yer) in enumerate(yigin) for _ in yer],
                                 dtype=torch.long)
            sutun = torch.tensor([i for _, yer in yigin for i in yer], dtype=torch.long)
            if not len(satir):
                yaz(biten)
                continue
            # Bir parçanın olasılığı ondan önceki parçanın çıktısındadır.
            onceki = model.transformer(input_ids=girdi.to(model.device),
                                       attention_mask=maske.to(model.device)
                                       ).last_hidden_state[satir, sutun - 1]
            olasilik = torch.log_softmax(model.lm_head(onceki), dim=-1)
            hedef = girdi[satir, sutun]
            toplam -= float(olasilik[torch.arange(len(hedef)), hedef].double().sum())
            yaz(biten)
    return toplam / sozcuk


def modelleri_denetle(groups: Sequence[str] | None, params: FeatureParams) -> None:
    """Açılan özniteliklerin modellerini yükler; biri eksikse ``ModelNotFoundError``. ``gpu`` True ise
    modeli karta taşır; kart kullanılamıyorsa ``LinguisticFeaturesError``.

    ``analyze`` ve ``analyze_corpus`` metni işlemeden önce çağırır: eksik model uzun bir çözümlemenin
    ortasında çıkmasın (2026-12-29, Efe). İstenmeyen grubun modeli aranmaz.
    """
    if params.berturk and (groups is None or "cohesion" in groups):
        _berturk(gpu=params.gpu)
    if groups is None or "lexical" in groups:
        if params.berturk_unpredictability:
            _berturk(ANAHTAR, params.gpu)
        if params.gpt2_surprisal:
            _gpt2(params.gpu)


def predictability_features(raw_text: str, birimler: Sequence[tuple[str, bool, int, int]],
                            sentences: Sequence[Sequence[str]], berturk: bool,
                            gpt2: bool, gpu: bool = False,
                            show_progress: bool = False) -> dict[str, float]:
    """İki anahtar, 4 basamak. Kapalı olan (varsayılan) NaN; paketi ve modeli aranmaz, uyarı çıkmaz."""
    sonuc = {ANAHTAR: math.nan, GPT2_ANAHTAR: math.nan}
    if berturk or gpt2:
        tumceler = tumce_araliklari(raw_text, birimler, sentences)
        if berturk:
            sonuc[ANAHTAR] = round(kestirilemezlik(tumceler, gpu, show_progress), 4)
        if gpt2:
            sonuc[GPT2_ANAHTAR] = round(surprisal(tumceler, gpu, show_progress), 4)
    return sonuc
