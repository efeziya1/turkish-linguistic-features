# Örnek betikler

Türkçe · [English](README.md)

Çalışan on betik. Her biri ayrı bir soruya cevap verir.

| Betik | Soru | Ayrıntılı anlatım |
|---|---|---|
| `01_hizli_baslangic.py` | Tek metinden sayıları nasıl alırım? | [Öğretici](../docs/tr/baslangic.md) |
| `02_korpus_analizi.py` | Bir klasörü nasıl CSV'ye çeviririm? | [Derlemi CSV'ye çıkarmak](../docs/tr/nasil/korpus.md) |
| `03_duzenleme_oncesi_sonrasi.py` | Düzenleme neyi değiştirdi? | [İki sürümü karşılaştırmak](../docs/tr/nasil/karsilastirma.md) |
| `04_matrisi_sakla.py` | Pahalı adımı nasıl yalnız bir kez çalıştırırım? | [Metni parçalara bölmek](../docs/tr/nasil/segmentleme.md) |
| `05_cumle_ritmi.py` | Etiketler tümce uzunluğunun dağılımıyla ayrışıyor mu? | [Derlemi CSV'ye çıkarmak](../docs/tr/nasil/korpus.md) |
| `06_esik_kalibrasyonu.py` | Kısa/uzun tümce eşiğini kendi derlemimden nasıl türetirim? | [Eşik kalibrasyonu](../docs/esik-kalibrasyonu.md) |
| `07_nan_haritasi.py` | Metnim ne kadar kısa olabilir? | [NaN ne demek](../docs/tr/aciklama/nan.md) |
| `08_tekrarlanabilirlik.py` | Aynı metin yarın da aynı sayıları verir mi? | [Eşikleri değiştirmek](../docs/tr/nasil/parametreler.md) |
| `09_uzunluk_duyarliligi.py` | Hangi zenginlik ölçüsü metin boyundan bağımsız? | [Sınırlılıklar](../docs/tr/aciklama/sinirliliklar.md) |
| `10_kelime_oruntuleri.py` | Kendi aradığım kalıbı nasıl sayarım, neyle eşleştiğini nasıl görürüm? | [Tek metni analiz etmek](../docs/tr/nasil/tek-metin.md) |

## Çalıştırma

```bash
pip install -e .
python examples/01_hizli_baslangic.py
```

Kurmadan, depo kökünden:

```bash
# Windows PowerShell
$env:PYTHONPATH="."; python examples/01_hizli_baslangic.py
# Linux / macOS
PYTHONPATH=. python examples/01_hizli_baslangic.py
```

Türkçe için `tr_core_news_md` kurulu olmalı — kurulum komutu depo kökündeki
[README](../README.md)'de. Model yoksa `analyze()` kurulum komutunu içeren bir
`ModelNotFoundError` verir. `01` İngilizce bir metni de çözümler. Bunun için İngilizce
model ve cmudict de kurulu olmalı.

Hepsi temel kurulumla çalışır.

`05`–`10` bir derlemi ya da bir metni argüman olarak alır
(`python examples/05_cumle_ritmi.py derlem/`, `python examples/07_nan_haritasi.py metin.txt`).
Argüman verilmezse `_demo.py`'deki küçük demo metinler kullanılır; bunlar
betiğin nasıl çalıştığını gösterir, sayılarını yorumlamak için değildir.

Çıktılar `examples/output/` altına yazılır ve depoya girmez.

---

**Bütün dokümantasyon → [docs/](../docs/index.md)** (Türkçe ve İngilizce)
