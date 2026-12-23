"""'Çök' yerine 'uyar ve devam et' davranışının uyarı türleri.

İki durum var: eksik opsiyonel bağımlılık (``MissingDependencyWarning``) ve
girdinin bir özniteliği anlamsız kılması (``ParagraphStructureWarning``).
Ortak kural: bir öznitelik girdinin bir eksiği yüzünden bilgi taşımayan bir
sayı dönüyorsa **bu sessiz kalmaz**.

🔴 **Uyarı metinleri İngilizcedir** (2026-09-24, Efe). Kod içi yorum ve
docstring Türkçe kalıyor; kullanıcıya çıkan metin İngilizce. Sebep: öznitelik
anahtarları, künyeler, kayıt defteri ve `describe_feature()` çıktısı 2026-09-24
itibarıyla İngilizce. Uyarının Türkçe kalması, İngilizce dokümanı okuyan
kullanıcıya çözümlemesi gereken tek Türkçe parçayı bırakıyordu. Yeni uyarı
eklerken bu dosyadaki `warnings.warn` metinlerini İngilizce yaz.
"""

from __future__ import annotations

import warnings


class MissingDependencyWarning(UserWarning):
    """Bir öznitelik grubu atlandı ama işlem devam etti."""


class ParagraphStructureWarning(UserWarning):
    """Metinde paragraf sınırı bulunamadı; ``para_*`` metin düzeyi sayı."""


# Sadece OPSİYONEL paketler burada. numpy, spaCy, akana, textstat ve pandas
# zorunlu (K1) — onlar eksikse paket zaten kurulamamış demektir, ipucu
# vermenin anlamı yok. 2026-08-25'te zorunlu paketler bu tablodan çıktı;
# pandas 2026-11-27'de zorunlu oldu.
# Paket PyPI'da olmadığı için ekstra adı (`[lexical_freq]`) kurulmaz; komut paketin kendisini
# pyproject'teki alt sınırla kurar (2026-10-06).
_KURULUM_KOMUTU: dict[str, str] = {
    "wordfreq": 'pip install "wordfreq>=3.0"',
    # BERTurk benzerliği (2026-12-23, Efe): alt sınır 57 TOMA metninde çalıştırılan sürüm.
    "torch": 'pip install "torch>=2.15" "transformers>=5.26"',
    "transformers": 'pip install "torch>=2.15" "transformers>=5.26"',
}


def kurulum_ipucu(paket: str) -> str:
    """Paket için kurulum komutunu döndürür."""
    return _KURULUM_KOMUTU.get(paket, f"pip install {paket}")


def uyar_eksik_bagimlilik(paket: str, atlanan: str) -> None:
    """Eksik paket yüzünden bir özellik atlandığında uyarı verir.

    Parameters
    ----------
    paket : str
        Eksik olan paketin adı, örn. ``"wordfreq"``.
    atlanan : str
        Atlanan özelliğin/grubun adı, örn. ``"wordfreq_* (2 features)"``.
        Kullanıcıya çıkan metnin parçası olduğu için **İngilizce** verilir.

    Notes
    -----
    2026-08-25'ten sonra tek çağrı yeri ``wordfreq``. Kural: bir opsiyonel
    paket eksikliği yüzünden bir öznitelik ``0.0`` dönüyorsa **bu uyarı
    verilmek zorunda**. Sessizce sıfıra düşen öznitelik bırakılmaz.
    """
    warnings.warn(
        f"{atlanan} skipped: '{paket}' is not installed. "
        f"To install it: {kurulum_ipucu(paket)}",
        MissingDependencyWarning,
        stacklevel=3,
    )


def uyar_eksik_model(model: str, atlanan: str, komut: str) -> None:
    """Paket kurulu ama model yerel önbellekte yokken verilen uyarı (2026-12-23, Efe).

    Model ``analyze`` sırasında kendiliğinden indirilmez; uyarı bir kez çalıştırılacak indirme
    komutunu gösterir. Eksik paket uyarısıyla aynı tür: ``warn=False`` ikisini de kapatır.
    """
    warnings.warn(
        f"{atlanan} skipped: the model '{model}' is not in the local Hugging Face cache, and "
        f"analyze never downloads it. To download it once: {komut}",
        MissingDependencyWarning,
        stacklevel=3,
    )


def uyar_paragraf_yok(cumle_sayisi: int, kelime_sayisi: int) -> None:
    """Uzun bir metinde hiç paragraf sınırı yokken verilen uyarı.

    Parameters
    ----------
    cumle_sayisi : int
        Tek paragraf sayılan metindeki cümle sayısı.
    kelime_sayisi : int
        Aynı metnin kelime sayısı — ``para_len_mean``'in döndüğü sayının
        kendisi. İkisi birlikte "gerçekten tek paragraf mı?" sorusunu
        kullanıcının kendi verisi üzerinden cevaplatıyor.

    Notes
    -----
    Ölçüldü (2026-09-24): PDF/EPUB'dan çıkarılmış Türkçe roman derlemelerinde
    163 dosyanın **120'sinde** hiç boş satır yok; bir dosyanın tamamı tek
    satır (191.806 karakter, 7.347 cümle). O dosyalarda ``para_len_mean``
    bütün kitabın kelime sayısına eşitleniyor — makul görünen, ama bilgi
    taşımayan bir sayı.

    Değer değiştirilmiyor (2026-09-24, Efe: yalnız uyarı, sayılar kalır);
    yalnız görünür kılınıyor. Eşik ``syntactic._PARA_UYARI_KELIME``.
    """
    warnings.warn(
        f"No paragraph boundary found: the text contains no blank line, so all "
        f"{kelime_sayisi} words and {cumle_sayisi} sentences were counted as a "
        f"single paragraph. `para_count`, `para_len_mean` and `sents_per_para_mean` are "
        f"therefore text-level rather than paragraph-level "
        f"numbers. Paragraph boundaries are marked by "
        f"blank lines; text extracted from PDF or EPUB may have lost its line "
        f"breaks.",
        ParagraphStructureWarning,
        stacklevel=3,
    )
