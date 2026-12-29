"""docs/reference/features.md dosyasını üretir.

Kapsam listesi registry'den gelir — elle tutulmaz, yani hiçbir öznitelik
başvurudan kaçamaz. Rapor üreticisiyle (``generate_verification_report.py``) aynı
kaynağı okur.

Kullanım::

    python scripts/generate_feature_reference.py

Bu dosya elle DÜZENLENMEZ.
"""
from __future__ import annotations

import unicodedata
from pathlib import Path

from turkish_linguistic_features.features._registry_texts import BIBLIOGRAPHY
from turkish_linguistic_features.features.registry import (
    _CHAR_HARFLERI,
    DYNAMIC_PREFIXES,
    GROUP_LABELS,
    STATIC_GROUP_KEYS,
    describe_feature,
)

BASLIK = """---
hide:
  - navigation
---

<!-- GENERATED FILE — do not edit by hand.
     Source: scripts/generate_feature_reference.py
     To regenerate:
       python scripts/generate_feature_reference.py -->

# Feature reference

Every feature the library can produce, grouped as it is grouped in the code.
The information is always the same as what `describe_feature()` returns.

**Reading the columns**

| Column | Meaning |
|---|---|
| Key | The `dict` key `analyze()` returns |
| Description | One-sentence definition. The lighter text below it says what a value tells about the text, where the source gives this |
| Formula | The computation, written with the symbols below. "Requires" is the minimum data needed; below it the feature returns `nan`. Longer rules open under "Counting rules" and "Also requires". A "word" is the library's default word ([Concepts](../en/units/words.md)) |
| Source | Short citation. `—` means it is not a named measure from the literature |

**Symbols in formulas**

| Symbol | Meaning |
|---|---|
| `N` | Number of words (tokens) in the text |
| `V` | Number of types (distinct words) |
| `V1`, `V2` | Number of types that occur exactly once, exactly twice |
| `f` | Frequency of a type: how many times it occurs. `sum(...)` runs over the types |
| `r` | Rank of a type by frequency; 1 is the most frequent |
| `f(r)` | Frequency of the type at rank r; `f(1)` is the frequency of the most frequent type |
| `r'` | Rank of a content word (NOUN, PROPN, VERB, ADJ, ADV); words of equal frequency share the mean of their ranks |
| `p` | A share: a count divided by the total of its set; for word types `p = f / N` |
| `h` | The h-point (`h_point`): the rank where `f(r) = r` |
| `F(h)` | `sum(f(r)) / N, r = 1 … floor(h)` |
| `L` | Length of the rank-frequency curve (`curve_length`): `sum(sqrt((f(r) - f(r + 1))^2 + 1)), r = 1 … V - 1` |
| `L(h)` | The same sum for `r = 1 … ceil(h)` |
| `X` | The tag the key names (`Past` in `tense_past_ratio`) |
| `D_KL(P ‖ Q)` | Kullback–Leibler divergence of P from Q: `sum(p * ln(p / q))` |
| `Q1`, `Q3` | First and third quartile |
| `R^2` | Coefficient of determination of a fit |

A symbol used in one formula only is defined at the end of that formula. Another
feature's value is written with its key (`gini_coef`). Every logarithm is natural (`ln`),
except where `log10` is written.
What counts as a word and as a type for a feature is given by
`describe_feature(key)["definitions"]`. Some features count `book` and `books` as one word
([which ones and why](../en/units/words.md#counting-unit-of-the-diversity-measures)).

Whether a feature's number has been checked against the number its source
published is a separate question — see the
[verification report](../verification-report.md).

"""

# Önekle eşleşen grupların temsilci anahtarı (grup düzeyinde metin taşırlar).
DINAMIK_ORNEK = {"chars": "char_a_ratio", "custom_ngrams": None}

# `chars` önekle eşleşir ama sayısı sabit: iki dilde aynı harfler (2026-11-27'den beri).
# Yalnız `custom_ngrams` gerçekten dinamik (2026-12-08, Efe).
SABIT_ONEKLI = {"chars": len(_CHAR_HARFLERI)}


def _baslik(g: str, etiket: str) -> str:
    """Grup başlığı; sağdaki içindekiler menüsünde yalnız ad görünür (2026-12-08, Efe)."""
    return f'\n## `{g}` — {etiket} {{data-toc-label="{etiket}"}}\n\n'


def _sade(metin: str) -> str:
    """Büyük/küçük harf ve aksan gözetmeyen karşılaştırma biçimi (Č → c, Ç → c, ı → i)."""
    return "".join(c for c in unicodedata.normalize("NFKD", metin)
                   if not unicodedata.combining(c)).casefold().replace("ı", "i")


def _siralama(ad: str) -> tuple[str, str]:
    """Kaynakça sırası (2026-12-08, Efe): önce görünen adın ilk sözcüğü (Čech C'de, de Vel
    D'de), eşitlikte tam künye. Tam künyede yazarlar sırayla yazılı olduğu için APA'nın
    kuralı kendiliğinden çıkar: tek yazarlı eser önce, çok yazarlılar ikinci yazara göre."""
    return _sade(ad.split(" ")[0].rstrip(",")), _sade(BIBLIOGRAPHY[ad])


def _alt_satir(metin: str) -> str:
    """Hücrenin altına, daha açık renkle yazılan bilgi (``extra.css``, ``.cell-note``)."""
    return f'<br><span class="cell-note">{metin}</span>'


# Bu uzunluğu (karakter) aşan metnin yalnız ilk parçası hücrede kalır, gerisi kutuya girer.
UZUN_FORMUL, UZUN_SART = 200, 100


def _bol(metin: str, sinir: int) -> tuple[str, list[str]]:
    """Uzun metni ``"; "`` ayracından böler: (hücrede kalan ilk parça, kutunun maddeleri)."""
    if len(metin) <= sinir:
        return metin, []
    ilk, *kalan = metin.split("; ")
    return ilk, kalan


def _kutu(baslik: str, maddeler: list[str]) -> str:
    """Tıklayınca açılan madde listesi (``extra.css``, ``.cell-more``); madde yoksa boş."""
    if not maddeler:
        return ""
    liste = "".join(f"<li>{m}</li>" for m in maddeler)
    return f'<details class="cell-more"><summary>{baslik}</summary><ul>{liste}</ul></details>'


def _yorum(metin: str | None) -> str:
    """Açıklamanın altındaki yorum; sınıf düzeylerinin listesi (LIX, RIX) kutuya girer."""
    if not metin:
        return ""
    if metin.count(" grade ") > 5:
        return _kutu("Grade levels", metin.split(", "))
    return _alt_satir(metin)


def _satir(anahtar: str) -> str:
    """Dört sütun: yorum açıklamanın, gereken en az veri formülün altında."""
    d = describe_feature(anahtar)
    kunye = d["citation"] or "—"
    yorum = _yorum(d["interpretation"])
    formul, kurallar = _bol(d["formula"], UZUN_FORMUL)
    sart, ek_sartlar = _bol(d["requires"], UZUN_SART)
    kural_kutusu = _kutu("Counting rules", kurallar)
    sart_satiri = f'<span class="cell-note">Requires: {sart}</span>'
    kapali = " (off by default)" if any("off by default" in e for e in ek_sartlar) else ""
    return (f"| `{d['key']}` | {d['description']}{yorum} "
            f"| `{formul}`{kural_kutusu or '<br>'}{sart_satiri}"
            f"{_kutu('Also requires' + kapali, ek_sartlar)} | {kunye} |\n")


def _dil_notu() -> str:
    """Bir dilde olmayan anahtarı bulunan iki grubun dile göre sayıları (analyze'dan)."""
    import turkish_linguistic_features as tlf
    metin = {"tr": "Kısa bir tümce. " * 5, "en": "A short sentence. " * 5}
    k = {(g, d): set(tlf.analyze(metin[d], lang=d, groups=[g]))
         for g in ("phonological", "readability") for d in ("tr", "en")}
    tr_r, en_r = k["readability", "tr"], k["readability", "en"]
    return (f"`phonological` has {len(k['phonological', 'tr'])} keys in Turkish and "
            f"{len(k['phonological', 'en'])} in English (no vowel harmony or open and closed syllables); `readability` has "
            f"{len(tr_r)} keys in Turkish and {len(en_r)} in English ({len(tr_r - en_r)} "
            f"Turkish-only, {len(en_r - tr_r)} English-only, {len(tr_r & en_r)} shared).")


def uret() -> str:
    p = [BASLIK]

    p.append("## Groups\n\n| Group | Keys | Name |\n|---|---|---|\n")
    for g, etiket in GROUP_LABELS.items():
        n = len(STATIC_GROUP_KEYS.get(g, ()))
        if g in SABIT_ONEKLI:
            sayi = str(SABIT_ONEKLI[g])
        elif g in DYNAMIC_PREFIXES:
            sayi = "dynamic"
        else:
            sayi = str(n)
        p.append(f"| `{g}` | {sayi} | {etiket} |\n")
    p.append("\n`morphological_akana` and `cohesion` are produced for Turkish only, and so are `berturk_unpredictability` and `gpt2_surprisal` in `lexical`. " + _dil_notu() + "\n\n")

    for g, etiket in GROUP_LABELS.items():
        anahtarlar = STATIC_GROUP_KEYS.get(g, ())
        if g in DYNAMIC_PREFIXES:
            ornek = DINAMIK_ORNEK.get(g)
            onek = DYNAMIC_PREFIXES[g]
            p.append(_baslik(g, etiket))
            if g in SABIT_ONEKLI:
                p.append(f"One key for each of the same {SABIT_ONEKLI[g]} letters in "
                         f"both languages. The description, formula and requirement "
                         f"below are stated at the group level, not per key.\n\n")
            else:
                p.append(f"Dynamic group: keys are generated with the prefix "
                         f"`{onek}`. The description, formula and requirement "
                         f"below are stated at the group level, not per key.\n\n")
            if ornek:
                p.append("| Key | Description | Formula | Source |\n")
                p.append("|---|---|---|---|\n")
                p.append(_satir(ornek).replace(f"`{ornek}`",
                                               f"`{onek}…`"))
                p.append("\n")
            else:
                p.append("Created only when you pass `custom_ngrams` to "
                         "`analyze()`.\n\n")
            continue
        if not anahtarlar:
            continue
        p.append(_baslik(g, etiket))
        p.append(f"{len(anahtarlar)} keys.\n\n")
        p.append("| Key | Description | Formula | Source |\n")
        p.append("|---|---|---|---|\n")
        for k in anahtarlar:
            p.append(_satir(k))

    p.append("\n## Bibliography\n\n")
    p.append(f"{len(BIBLIOGRAPHY)} works. Every citation above names at "
             "least one of these verbatim, and every entry here is named by "
             "at least one citation or a page of these docs — both directions are "
             "tested.\n\n")
    for ad in sorted(BIBLIOGRAPHY, key=_siralama):
        p.append(f"**{ad}**\n:   {BIBLIOGRAPHY[ad]}\n\n")

    # Tek satır sonuyla biter: pre-commit end-of-file-fixer sondaki boş satırı siliyor,
    # dosya üretilenden ayrılınca test_basvuru_guncel kırılıyordu.
    return "".join(p).rstrip("\n") + "\n"


if __name__ == "__main__":
    hedef = Path(__file__).resolve().parents[1] / "docs" / "reference"
    hedef.mkdir(parents=True, exist_ok=True)
    yol = hedef / "features.md"
    yol.write_text(uret(), encoding="utf-8")
    print(f"Yazildi: {yol}")
