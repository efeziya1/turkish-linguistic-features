# Example scripts

[Türkçe](README.tr.md) · English

Ten working scripts. Each one answers a separate question. The comments and output in the
scripts are in Turkish.

| Script | Question | Full explanation |
|---|---|---|
| `01_hizli_baslangic.py` | How do I get the numbers for a single text? | [Tutorial](../docs/en/getting-started.md) |
| `02_korpus_analizi.py` | How do I turn a folder into a CSV file? | [Export a corpus to CSV](../docs/en/how-to/corpus.md) |
| `03_duzenleme_oncesi_sonrasi.py` | What did editing change? | [Compare two versions](../docs/en/how-to/comparison.md) |
| `04_matrisi_sakla.py` | How do I run the expensive step only once? | [Split a text into segments](../docs/en/how-to/segmenting.md) |
| `05_cumle_ritmi.py` | Do the labels differ in how their sentence lengths are distributed? | [Export a corpus to CSV](../docs/en/how-to/corpus.md) |
| `06_esik_kalibrasyonu.py` | How do I derive the short/long sentence threshold from my own corpus? | [Threshold calibration](../docs/threshold-calibration.md) |
| `07_nan_haritasi.py` | How short can my text be? | [What NaN means](../docs/en/explanation/nan.md) |
| `08_tekrarlanabilirlik.py` | Will the same text give the same numbers tomorrow? | [Change the thresholds](../docs/en/how-to/parameters.md) |
| `09_uzunluk_duyarliligi.py` | Which richness measure does not depend on text length? | [Limitations](../docs/en/explanation/limitations.md) |
| `10_kelime_oruntuleri.py` | How do I count a pattern of my own and see what it matched? | [Analyze a single text](../docs/en/how-to/single-text.md) |

## Running

```bash
pip install -e .
python examples/01_hizli_baslangic.py
```

Without installing, from the repository root:

```bash
# Windows PowerShell
$env:PYTHONPATH="."; python examples/01_hizli_baslangic.py
# Linux / macOS
PYTHONPATH=. python examples/01_hizli_baslangic.py
```

Turkish needs `tr_core_news_md`. The install command is in the [README](../README.md) at the
repository root. If the model is missing, `analyze()` raises a `ModelNotFoundError` that
contains the install command. `01` also analyzes an English text, so it needs the
English model and cmudict as well.

All of them run with the base install.

`05`–`10` take a corpus or a text as an argument
(`python examples/05_cumle_ritmi.py corpus/`, `python examples/07_nan_haritasi.py text.txt`).
Without an argument they use the small demo texts in `_demo.py`. These show how the script
works. Their numbers are not meant to be interpreted.

Output is written to `examples/output/` and is not part of the repository.

---

**All documentation → [docs/](../docs/index.md)** (Turkish and English)
