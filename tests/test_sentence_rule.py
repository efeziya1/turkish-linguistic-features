"""Tümce kuralı seçeneği (``FeatureParams.sentence_rule``) ve unvan kısaltmaları (2026-12-15, Efe)."""

import re

import pytest

import turkish_linguistic_features as tlf
from turkish_linguistic_features import FeatureParams
from turkish_linguistic_features.units.sentences import SENTENCE_RULES, kural_cumleleri

tr_model = pytest.mark.tr_model

METIN = '"Gel!" dedi. Geliyor musun? diye sordu.'
BASIC = FeatureParams(sentence_rule="basic")
COMPLEX = FeatureParams(sentence_rule="complex")


def test_varsayilan_basic():
    assert FeatureParams().sentence_rule == "basic"
    assert set(SENTENCE_RULES) == {"basic", "complex"}


@pytest.mark.parametrize("deger, hata", [("Basic", ValueError), ("", ValueError),
                                         ("simple", ValueError), (None, TypeError), (1, TypeError)])
def test_gecersiz_kural(deger, hata):
    """Öbür alanlar gibi: yanlış tür TypeError, yanlış değer ValueError; ileti varsayılanı söyler."""
    with pytest.raises(hata, match=r"sentence_rule .*\(default 'basic'\)"):
        FeatureParams(sentence_rule=deger)


def test_basic_kucuk_harfte_tumce_bitirir():
    toks = ["Geliyor", "musun", "?", "diye", "sordu", "."]
    assert len(kural_cumleleri(toks, "tr", kume="complex")) == 1
    assert len(kural_cumleleri(toks, "tr", kume=SENTENCE_RULES["basic"])) == 2


@tr_model
def test_analyze_iki_kural():
    assert tlf.analyze(METIN, params=COMPLEX, warn=False)["sent_count"] == 2
    assert tlf.analyze(METIN, warn=False)["sent_count"] == 4         # varsayılan basic
    assert tlf.analyze(METIN, params=BASIC, warn=False)["sent_count"] == 4


@tr_model
def test_birimler_analyze_ile_ayni_tumceleri_kullanir():
    for p in (BASIC, COMPLEX):
        sayi = tlf.analyze(METIN, params=p, warn=False)["sent_count"]
        assert len(tlf.text_units(METIN, params=p)["sentences"]) == sayi


@tr_model
def test_kendi_kurali_olan_formul_etkilenmez():
    """Çetinkaya-Uzun kaynağın tümce kuralını izler; seçim onu değiştirmez."""
    a = tlf.analyze(METIN, params=COMPLEX, warn=False)
    b = tlf.analyze(METIN, params=BASIC, warn=False)
    assert a["cetinkaya_uzun"] == b["cetinkaya_uzun"]


@tr_model
def test_params_turu_denetlenir():
    with pytest.raises(TypeError):
        tlf.text_units(METIN, params={"sentence_rule": "basic"})


def test_satir_sonu_tumceyi_bitirir():
    """Araya satır sonu girerse küçük harf tümceyi sürdürmez (söyleşi, TOMA metin 24)."""
    toks = ["Anlatır", "mısınız", "?", "bin", "dokuz", "yüz", "yılında", "."]
    satir = "Anlatır mısınız ?\nbin dokuz yüz yılında ."
    assert len(kural_cumleleri(toks, "tr", metin=satir, kume="complex")) == 2
    assert len(kural_cumleleri(toks, "tr", metin=satir.replace("\n", " "), kume="complex")) == 1


def test_tirnaktan_onceki_satir_sonu_tumceyi_bitirmez():
    """Satır sonu işaretle kapanış tırnağı arasındaysa tümce sürer (tırnak içinde kırılmış satır)."""
    toks = ['"', "Bu", "ne", "demek", "?", '"', "şeklinde", "sordu", "."]
    assert len(kural_cumleleri(toks, "tr", metin='" Bu ne demek ?\n" şeklinde sordu .', kume="complex")) == 1
    assert len(kural_cumleleri(toks, "tr", metin='" Bu ne demek ? "\nşeklinde sordu .', kume="complex")) == 2


@pytest.mark.parametrize("toks, beklenen", [
    (["Bu", "önemli", "(", "!", ")", "adamları", "zapt", "eder", "."], 1),
    (["Postmodern", "(", "!", "?", ")", "bir", "yorum", "."], 1),
    # Ayraçta yalnız işaret: ardından büyük harf gelse de tümce bitmez (2026-12-17, Efe).
    (["Ses", "çıkmadı", "(", "!", ")", "Benim", "de", "dikkatimi", "çekmemişti", "."], 1),
    (["Yakınsa", "(", "!", ")", ",", "örgüt", "de", "yakındır", "."], 1),   # virgül sürdürür
    # Üç noktanın üç yazımı ve tek nokta aynı davranır (2026-12-17, Efe).
    (["Metinde", "(", "…", ")", "devam", "etti", "."], 1),
    (["Metinde", "(", "...", ")", "devam", "etti", "."], 1),
    (["Metinde", "(", ".", ".", ".", ")", "devam", "etti", "."], 1),
    (["Metinde", "(", "…", ")", ",", "devam", "etti", "."], 1),
    (["Metinde", "(", "...", ")", ",", "devam", "etti", "."], 1),
    (["Metinde", "(", ".", ")", "Devam", "etti", "."], 1),
    (["Bitti", "(", "!", ")", ".", "Sonra", "gitti", "."], 2),       # ayraçtan sonraki nokta bitirir
    (["Gel", "!", "(", "Bağırdı", ".", ")", "Sonra", "gitti", "."], 3),
])
def test_ayrac_icindeki_isaret_tumce_bitirmez(toks, beklenen):
    """Ayraçta yalnız işaret varsa tümce bitmez, iki genel kuralda (2026-12-15; 2026-12-17, Efe)."""
    assert len(kural_cumleleri(toks, "tr", kume="complex")) == beklenen
    if "Bağırdı" not in toks:          # ayraçtaki tümce basic'te ayrı tümcedir
        assert len(kural_cumleleri(toks, "tr", kume="basic")) == beklenen


@pytest.mark.parametrize("metin, beklenen", [
    # ayraçta yalnız işaret: ardından tırnak ve büyük harf gelse de tümce bitmez (2026-12-17, Efe)
    ('Ses çıkmadı (!) "Benim de."', 2),
    ("Ses çıkmadı (!) “Benim de.”", 2),
    ('Sözde (!) "barış" planı.', 1),
    # kapanış tırnağı atlanır, tümce sürer; ardından gelen işaret kendi kararını verir
    ('"Önemli (!)" dedi.', 1),
    ('"Çözüm adamı (!)" Mehmet Ali geldi.', 1),
    ('"Önemli (!)", Ali dedi.', 1),
    ('"Önemli (!)". Sonra.', 2),
    ('Gidemeyiz. (...)" "Mehmet Çandır: Türkiye.', 2),
    ("Caniyi yakaladılar (!). Suçu yıkacak biri.", 2),
    ("Yakınsa (!), örgüt de yakındır.", 1),
    # ayraçtan (ve tırnaklardan) sonra satır sonu tümceyi bitirir (2026-12-17, Efe)
    ("Ses çıkmadı (!)\nyeni satır geldi.", 2),
    ('"Önemli (!)"\ndedi.', 2),
    ('"Önemli (!)\n" dedi.', 1),        # satır sonu ayraçla kapanış tırnağı arasında
    ("Yakınsa (!),\nyeni satır.", 1),    # virgül aynı satırda
])
def test_ayrac_sonrasi_tirnak_ve_satir_sonu(metin, beklenen):
    """Ayraçta yalnız işaret varsa tümce bitmez; ardından gelen işaret kendi kararını verir
    (2026-12-15; 2026-12-17, Efe)."""
    toks = re.findall(r"\.\.\.|\w+|[^\w\s]", metin)
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume="complex")) == beklenen
    if ":" not in metin:                # basic'te iki nokta koşullu biter
        assert len(kural_cumleleri(toks, "tr", metin=metin, kume="basic")) == beklenen


def _say(metin: str, kume: str) -> int:
    toks = re.findall(r"\.\.\.|\w+|[^\w\s]", metin)
    return len(kural_cumleleri(toks, "tr", metin=metin, kume=kume))


@pytest.mark.parametrize("metin, complex_, basic", [
    # TDK Yazım Kuralları, Noktalama İşaretleri (Açıklamalar),
    # https://tdk.gov.tr/icerik/yazim-kurallari/nokta/ : ayraçtaki tümceden sonra küçük harf sürer,
    # büyük harf yeni tümcedir (2026-12-17, Efe)
    ("Anadolu kentlerini, köylerini (Köy sözünü de çekinerek yazıyorum.) gezsek bile…", 1, 2),
    ("İhtiyar – (Yavaş yavaş Kaymakam'a yaklaşır.) Ne oluyor beyefendi?", 2, 2),
    # ayracın içindeki öbür işaretler complex'te bitirmez; basic ayraçtaki tümceleri ayrı sayar
    ("Ali geldi. (Bu konuya sonra döneceğiz. Şimdi değil.) sonra gitti.", 2, 4),
    ("Ali geldi. (Bu konuya döneceğiz.) Sonra gitti.", 3, 3),
    ("Ali geldi (bkz. aşağıda). Sonra gitti.", 2, 2),
])
def test_ayractaki_tumce(metin, complex_, basic):
    """``complex``te ayraçta sözcük varsa içindeki işaret tümce bitirmez; ayraç tümce bitiren
    işaretle kapanıp büyük harf gelirse tümce ayraçtan sonra biter (2026-12-17, Efe)."""
    assert _say(metin, "complex") == complex_
    assert _say(metin, "basic") == basic


@pytest.mark.parametrize("kume", ["basic", "complex"])
@pytest.mark.parametrize("metin, beklenen", [
    ("Açık (ayraç kapanmadı. Yine de. Son.", 3),          # kapanmayan ayraç etkisiz
    ("Bir (satır\nöbür satır.) Son. Bitti.", 3),          # başka satırda kapanan ayraç etkisiz
    ("Bir (satır\nöbür (!) satır. Son.", 2),              # aynı satırdaki iç ayraç geçerli
    ("Liste: 1) elma. 2) armut. Sonra geldi.", 3),        # eşi olmayan kapanış ayraç değil
    ("Metinde (.) devam etti.", 1),                       # tek nokta da yalnız işarettir
])
def test_ayrac_yalniz_ayni_satirda(metin, beklenen, kume):
    """Ayraç kuralları yalnız aynı satırda kapanan ayraçta uygulanır (2026-12-17, Efe)."""
    assert _say(metin, kume) == beklenen


@pytest.mark.parametrize("sozcuk, beklenen", [(79, 1), (80, 1), (81, 2)])
def test_ayrac_en_cok_80_sozcuk(sozcuk, beklenen):
    """80'den çok sözcük sonra kapanan ayraç ayraç sayılmaz, metin ayraç yokmuş gibi işlenir
    (2026-12-17, Efe)."""
    metin = "Ali geldi (" + "kelime " * (sozcuk - 1) + "bitti.) sonra gitti."
    assert _say(metin, "complex") == beklenen


@pytest.mark.parametrize("toks, metin, complex_, basic", [
    (["Bu", "önemli", "(", "!", ")", "adamları", "zapt", "eder", "."],
     "Bu önemli (!) adamları zapt eder.", 1, 1),
    (["Metinde", "(", "...", ")", "devam", "etti", "."], "Metinde (...) devam etti.", 1, 1),
    (["Ara", "başlık", "Metin", "başlıyor", "."], "Ara başlık\n\nMetin başlıyor.", 2, 2),
    (["Geliyor", "musun", "?", "diye", "sordu", "."], "Geliyor musun? diye sordu.", 1, 2),
])
def test_basic_baglamsal_kurallari_kullanmaz(toks, metin, complex_, basic):
    """``basic`` küçük harf kuralını kullanmaz; boş satır ve ayraçtaki işaret kuralları iki
    kuralda ortaktır (2026-12-17, Efe)."""
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume="complex")) == complex_
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume=SENTENCE_RULES["basic"])) == basic


@tr_model
@pytest.mark.parametrize("metin", ["Arş. Gör. Ali geldi.", "Öğr. Gör. Ayşe Yılmaz konuştu.",
                                   "Yrd. Doç. Ali geldi.", "Prof. Ayşe geldi.", "Doç. Ali geldi."])
def test_unvan_tumce_bitirmez(metin):
    assert len(tlf.text_units(metin)["sentences"]) == 1


@tr_model
@pytest.mark.parametrize("kural", [COMPLEX, BASIC])
@pytest.mark.parametrize("metin, beklenen", [
    ("Milgrom ve ark. çalışmalarında bunu buldu.", 1),
    ("Yılmaz ve ark. (2020) bunu gösterdi.", 1),
    ("Milgrom ve ark. Yeni çalışma bunu doğruladı.", 2),
    ("Tarladaki ark. dolmuştu.", 2),   # tek başına "ark." kısaltma değil (sözcük)
])
def test_ve_ark_kisaltmasi(kural, metin, beklenen):
    assert len(tlf.text_units(metin, params=kural)["sentences"]) == beklenen


EN = '"Go!" he said. Are you coming? he asked. I am not sure! she said. Fine.'


@pytest.mark.en_model
@pytest.mark.cmudict
def test_genel_kural_formulleri_degisir_kendi_kurali_olanlar_degismez():
    """ARI genel kuralla sayar, seçimle değişir; Flesch ve RIX kaynağın kuralıyla sayar."""
    a = tlf.analyze(EN, lang="en", params=COMPLEX, warn=False)
    b = tlf.analyze(EN, lang="en", params=BASIC, warn=False)
    assert a["sent_count"] < b["sent_count"]
    assert a["ari"] != b["ari"]
    for anahtar in ("flesch_reading_ease", "flesch_kincaid_grade", "rix"):
        assert a[anahtar] == b[anahtar], anahtar


@tr_model
def test_ngram_matches_analyze_ile_ayni_tumceler():
    """Diziler tümce sınırını aşmaz; ``basic`` tümceyi ``?`` sonrasında böler."""
    metin = "Geliyor musun? diye sordu."
    assert tlf.ngram_matches(metin, ["musun", "diye"], params=COMPLEX) == {"musun diye": 1}
    assert tlf.ngram_matches(metin, ["musun", "diye"]) == {}


@tr_model
def test_analyze_corpus_params_alir(tmp_path):
    metin = "Geliyor musun? diye sordu. Sonra gitti."
    (tmp_path / "A_metin.txt").write_text(metin, encoding="utf-8")
    c = tlf.analyze_corpus(tmp_path, params=COMPLEX, warn=False)[0]["sent_count"]
    b = tlf.analyze_corpus(tmp_path, warn=False)[0]["sent_count"]
    assert (c, b) == (2, 3)


@pytest.mark.parametrize("sonraki, madde, beklenen", [
    ("Sonra", False, True), ("Şimdi", False, True), ("Ancak", False, True),
    ("Dünya", False, False),           # sıra sayısı: 2. Dünya Savaşı
    ("Sonra", True, False),            # madde başı: bekledim. 9. Sonra
    ("SONRA", False, False),           # büyük harfli başlık: 18. BELKİ
    ("Bugün", False, False), ("Ben", False, False),   # ad olabilir, listede yok
])
def test_sira_sayisi_ardinda_olamayan_sozcuk(sonraki, madde, beklenen):
    """Sayı + nokta + sıra sayısının ardından gelemeyen sözcük tümce sonudur (2026-12-15, Efe)."""
    from turkish_linguistic_features.units.words import _sayi_tumce_sonu
    assert _sayi_tumce_sonu("3", "Kalan", sonraki, madde) is beklenen


@pytest.mark.parametrize("sayi, onceki, daha_onceki, beklenen", [
    ("33", "33", "230", True), ("23", "92", "337", True), ("33", "230", "(212)", True),
    ("33", "33", "", False),           # tek öbek telefon değil
    ("2", "2010", "", False),          # 2010 2. Lig
    ("1", "2000", "1999", False),      # 1999 2000 1. Lig
    ("62", "%", "Oranı", True),        # % 62. Toplumun
])
def test_telefon_numarasi_ve_yuzde_isareti(sayi, onceki, daha_onceki, beklenen):
    """Telefon numarasının ve ayrı yazılan ``%``ten sonraki sayının noktası tümce bitirir
    (2026-12-23, Efe)."""
    from turkish_linguistic_features.units.words import _sayi_tumce_sonu
    assert _sayi_tumce_sonu(sayi, onceki, "Bugün", False, daha_onceki) is beklenen


@tr_model
@pytest.mark.parametrize("metin, tumce, birim", [
    ("Telefon numarası (0212) 230 33 33. Efendim, bugün gelin.", 2, "33"),
    ("Telefon 0212 230 33 33. Bugün gelin.", 2, "33"),
    ("Telefonumuz 0212 337 92 23. Mail adresi aşağıda.", 2, "23"),
    ("2010 2. Lig sezonu başladı.", 1, "2."),
    ("1999 2000 1. Lig maçı.", 1, "1."),
    ("Oranı % 62. Toplumun düzeyi düşük.", 2, "62"),
    ("Oranı yüzde 62. Toplumun düzeyi düşük.", 2, "62"),
    ("Oranı %62. Toplumun düzeyi düşük.", 2, "%62"),
    ("Ligde 3. Beşiktaş oldu.", 1, "3."),
    ("İstanbul 13. Ağır Ceza Mahkemesi karar verdi.", 1, "13."),
    ("Öğrenci sayısı 25. Bunların çoğu kız.", 2, "25"),
    ("Yıl 1953. Bunun nedeni belli.", 2, "1953"),
])
def test_telefon_ve_yuzde_tumce_ve_sozcuk(metin, tumce, birim):
    """İki kuralda da tümce sayısı ve sayının birimi; iki tümcede sayı ilk tümcenin sonudur."""
    for p in (BASIC, COMPLEX):
        tumceler = tlf.text_units(metin, params=p)["sentences"]
        assert len(tumceler) == tumce
        assert tumceler[0][-1] == birim if tumce == 2 else birim in tumceler[0]


@tr_model
@pytest.mark.parametrize("metin, tumce, birim", [
    ("Bu oran binde 4. Bulgaristan daha iyi.", 2, "4"),
    ("Bulunan sayı 183. Açık oylama yapıldı.", 2, "183"),
    ("Dünyada toplam 348. Eğer böyleyse kötü.", 2, "348"),
    ("Ortalama yaşı 44. Dünyanın gerisinde.", 2, "44"),
    ("Benim yaşım 46. Yirmi yıl çalıştım.", 2, "46"),
    ("Kuşadası'nda 90. Yani turizm zorda.", 2, "90"),
    ("Hastane sayımız hâlâ 11. Bu mu ilerleme?", 2, "11"),
    ("Şimdi 818. Bunlardan 465 tanesi yeni.", 2, "818"),
    ("Bugün 15. İşte sonuç ortada.", 2, "15"),
    ("Daha sonra 84. Neredeyse üç katı.", 2, "84"),
    ("Kulübün 3 puanı var ve 2. Lig takımı kazandı.", 1, "2."),   # "puanı" listede yok
    ("Danıştay ise 8. Dairesi kararını bozdu.", 1, "8."),          # "ise" listede yok
    ("2. Dünya Savaşı bitti.", 1, "2."),
])
def test_miktar_ve_sira_ardinda_olmaz_yeni_sozcukler(metin, tumce, birim):
    """2026-12-23 eklenen on sözcük (Efe): iki kuralda da tümce sayısı ve sayının birimi."""
    for p in (BASIC, COMPLEX):
        tumceler = tlf.text_units(metin, params=p)["sentences"]
        assert len(tumceler) == tumce
        assert tumceler[0][-1] == birim if tumce == 2 else birim in tumceler[0]


@tr_model
@pytest.mark.parametrize("metin, tumce, birim", [
    ("Stepneyi ekle, 20.\n\nÖbürleri gelmedi.", 2, "20"),
    ("Sayımız 85.\n\nneymiş efendim.", 2, "85"),
    ("Evimiz 3.\nkatta.", 1, "3."),                 # tek satır sonu: sıra sayısı
    ("Evimiz 3. katta.", 1, "3."),
    ("2. Dünya Savaşı bitti.", 1, "2."),
])
def test_sayidan_sonra_bos_satir(metin, tumce, birim):
    """Sayı + noktadan sonra boş satır: sözcük kuralı da tümce kuralı gibi tümce sonu okur
    (2026-12-23, Efe)."""
    for p in (BASIC, COMPLEX):
        tumceler = tlf.text_units(metin, params=p)["sentences"]
        assert len(tumceler) == tumce
        assert tumceler[0][-1] == birim if tumce == 2 else birim in tumceler[0]


@tr_model
@pytest.mark.parametrize("metin, tumce, sayi", [
    ("Kalan 3. Sonra geldi.", 2, "3"),
    ("Saat 9. Şimdi Haberler.", 2, "9"),
    ("2. Dünya Savaşı bitti.", 1, "2."),
    ("Biraz bekledim. 9. Zaten geç kalmıştı.", 2, "9."),
    ("17. ARTIK BİTTİ 18. BELKİ YARIN", 1, "18."),
    ("Üç şart sıraladı: 1. Özür; 2. Bunu yapmazsa gider.", 1, "2."),
])
def test_sira_sayisi_tumce_ve_sozcuk_ayni_karari_verir(metin, tumce, sayi):
    """Tümce kuralı ve sözcük kuralı aynı kararı verir: tümce sonundaki sayı sıra sayısı okunmaz."""
    for p in (BASIC, COMPLEX):
        birimler = tlf.text_units(metin, params=p)
        assert len(birimler["sentences"]) == tumce
        assert sayi in birimler["words"]


@pytest.mark.parametrize("kume", ["complex", "basic"])
@pytest.mark.parametrize("metin, beklenen", [
    ("Smith et al . found that it works .", 1),
    ("Smith et al . ( 2020 ) found that it works .", 1),
    ("Tools , gloves , etc . while performing .", 1),
    ("Fruit , nuts , etc . It can help .", 2),        # büyük harf: tümce sonu
    ("Use 10 lb . weights daily .", 1),
    ("They lost 6 lb . Weight loss helped .", 2),
    ("He wore No . 97 every game .", 1),
    ("Surprised , no . MacAskill spoke .", 2),         # no sözcüğü
    ("See Fig . 3 for details .", 1),
    ("See Fig . 3 . Next sentence .", 2),              # kısaltmadan sonraki sayı liste numarası değil
    ("Why ? 2 . So .", 2),                            # liste numarası
    ("The late Col . Robert McCormick spoke .", 1),
    ("It was in the FT . So here goes .", 2),          # Ft. listede yok
    ("I ate a fig . Then left .", 2),                  # harfe duyarlı
    # pySBD'den eklenenler (2026-12-22, Efe)
    ("He lives on Main Ave . near the park .", 1),
    ("See the Dept . of Labor report .", 1),
    ("The sun , viz . the star , rose .", 1),
    ("Turn left at Oak Ave . Then stop .", 2),         # büyük harf: tümce sonu
    ("It was Mme . Curie who came .", 1),              # unvan: hiç bitirmez
    ("Call Ext . 25 now .", 1),
    ("She has a D.Phil . from Oxford .", 1),
    ("He is . Then he left .", 2),                     # is alınmadı: sıradan sözcük
    ("Ask me . and go .", 2),                          # me alınmadı
])
def test_ingilizce_kisaltmalar(kume, metin, beklenen):
    """İngilizce kısaltma listeleri iki genel kuralda da (2026-12-15, Efe)."""
    assert len(kural_cumleleri(metin.split(" "), "en", kume=kume)) == beklenen


def test_uc_nokta_ve_nokta_kucuk_harfle_surer():
    """``… .`` üç noktadır: ardından küçük harf gelirse complex'te tümce sürer (2026-12-15, Efe)."""
    toks = ["Jim", "…", ".", "you", "know", "."]
    assert len(kural_cumleleri(toks, "en", kume="complex")) == 1
    toks = ["topunun", "birden", "…", "…", "…", ".", "yeni", "yıllar", "."]
    assert len(kural_cumleleri(toks, "tr", kume="complex")) == 1


def test_opr_tumce_bitirmez():
    assert len(kural_cumleleri(["Opr", ".", "Dr.", "Ali", "geldi", "."], "tr", kume="complex")) == 1


def _alinti_toklari(metin):
    """Eke ya da sözcüğe yapışan tırnak spaCy'de olduğu gibi tek token kalır (``toplum"la``)."""
    return re.findall(r'\.\.\.|\w+["”]\w+|\w+|[^\w\s]', metin)


@pytest.mark.parametrize("metin, complex_, basic", [
    # kapanıştan sonra küçük harf ya da virgül: alıntı tümcenin parçası
    ('"Geldim. Gördüm. Yendim." dedi.', 1, 4),
    ('Ali "Geldim. Gördüm." dedi.', 1, 3),
    ("“Yarın gelirim. Bekle beni.” diye yazmış.", 1, 3),
    ('"Geldim. Gördüm" dedi.', 1, 2),
    ('"Gel! Otur!", dedi.', 1, 3),
    # iki noktadan sonra: giriş ve alıntı bir tümce (complex'te iki nokta bitirmez, 2026-12-16)
    ('Ali şöyle dedi: "Geldim. Gördüm." Sonra gitti.', 2, 4),
    ('Ali şöyle dedi:\n\n"Geldim. Gördüm."', 1, 3),
    ('Ali şöyle dedi: "Geldim. Gördüm." diye ekledi.', 1, 4),
    # alıntı bütün sayılmaz: büyük harf, satır sonu, kapanış yok, boş satır
    ('Geldi. "Ne? Bilmem." Ali gitti.', 4, 4),
    ('"Geldim. Gördüm."\nsonra sustu.', 3, 3),
    ('Ali "Gel. Otur.', 2, 2),
    ('"Gel.\n\nOtur." dedi.', 2, 3),
    # eke ya da sözcüğe yapışan tırnak kapanıştır
    ('Bu "toplum"la paylaşılır. Ceza ("siyasi") verilir.', 2, 2),
    ('Arınç "Söz değildir. Karar verirler"diye konuştu.', 1, 2),
])
def test_cok_tumceli_alinti_tek_tumce(metin, complex_, basic):
    """Çok tümceli alıntı complex'te tek tümcedir (``_ALINTI_TEK_TUMCE``, 2026-12-15, Efe)."""
    toks = _alinti_toklari(metin)
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume="complex")) == complex_
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume=SENTENCE_RULES["basic"])) == basic


@pytest.mark.parametrize("metin, complex_, basic", [
    ('"I came. I saw," he said.', 1, 2),
    ('He said: "I came. I saw." Then he left.', 2, 4),
])
def test_cok_tumceli_alinti_ingilizce(metin, complex_, basic):
    toks = _alinti_toklari(metin)
    assert len(kural_cumleleri(toks, "en", metin=metin, kume="complex")) == complex_
    assert len(kural_cumleleri(toks, "en", metin=metin, kume=SENTENCE_RULES["basic"])) == basic


def test_alinti_kurali_sayim_ve_tumcelerde_ayni():
    """Okunabilirlik sayımı (``_sayim``) ``kural_cumleleri`` ile aynı sınırları kullanır."""
    from turkish_linguistic_features.features.readability import _sayim
    metin = 'Ali şöyle dedi: "Geldim. Gördüm." Sonra "Gel. Otur." dedi.'
    toks = _alinti_toklari(metin)
    for kume in SENTENCE_RULES.values():
        assert _sayim(toks, kume, "tr", metin) == len(kural_cumleleri(toks, "tr", metin=metin, kume=kume))


@pytest.mark.parametrize("metin, basic", [
    ("Bir şey fark ettim: Hava çok soğuk.", 2),           # büyük harf
    ('Ali dedi ki: "Geliyorum" ve çıktı.', 2),            # tırnak
    ("Ayşe şöyle dedi: - Bence gitmeliyiz.", 2),          # çizgi
    ("Ayşe şöyle dedi: -Bence gitmeliyiz.", 2),           # bitişik çizgi
    ("Üç neden var: (1) zaman, (2) para.", 2),            # açılış ayracı
    ("Şunları aldım: elma, armut.", 1),                   # küçük harf: iki kuralda da sürer
])
def test_complex_iki_noktada_bolmez(metin, basic):
    """complex'te iki nokta virgül gibi tümce bitirmez; basic'in koşullu iki noktası değişmez
    (2026-12-16, Efe)."""
    toks = _alinti_toklari(metin)
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume="complex")) == 1
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume=SENTENCE_RULES["basic"])) == basic


@pytest.mark.parametrize("metin", [
    "Gerekçeler şunlardır:\n\nBirinci gerekçe budur.",
    'Sözü ona bırakıyoruz:\n\n"İlk başladığımda zordu."',
    "Şöyle ileri sürüyor:\n\n- O mimar çok iyidir.",
])
def test_complex_iki_noktayla_biten_paragrafta_tumce_surer(metin):
    """İki noktayla biten giriş tümlecini bekleyen eksik bir tümcedir; boş satır onu bitirmez
    (2026-12-16, Efe)."""
    toks = _alinti_toklari(metin)
    assert len(kural_cumleleri(toks, "tr", metin=metin, kume="complex")) == 1


# ── Ayraçta tek işaretten sonra büyük harf (2026-12-23, Efe) ──────────────────────────────

@tr_model
@pytest.mark.parametrize("metin, beklenen", [
    ("Bu önemli(!) adamlar geldi.", 1),
    ("Ne güzel (!) Aferin size.", 2),
    ("Ünlü silah tüccarı (!) Adnan Kaşıkçı geldi.", 1),        # ad tanıyıcı adı buluyor
    ('Ali dedi ki "(…) Biz çözümden yanayız."', 1),            # alıntının başındaki ayraç
    ("Ne güzel (?) “Aferin” dediler.", 2),                      # sözcükten önce açılış tırnağı
    ("Ne güzel (...) Aferin size.", 2),
    ("Ne güzel (?!) Aferin size.", 2),
    # değişmeyenler: küçük harf, rakam, satır sonu, bitişik yazım, istisnalar
    ("Ne güzel (!) aferin size.", 1),
    ("Ne güzel (!) 3 kişi geldi.", 1),
    ("Ne güzel (!)\nAferin size.", 2),
    ("Ne güzel (!)Aferin size.", 1),
    ("Ne güzel, (!) Aferin size.", 1),
    ("Ne güzel; (!) Aferin size.", 1),
    ("Ne güzel - (!) Aferin size.", 1),
    ("(!) Aferin size.", 1),
    ("Önce\n(!) Aferin size.", 1),
])
def test_ayracta_tek_isaretten_sonra_buyuk_harf(metin, beklenen):
    """Türkçede ayraçta tek işaretten sonra aynı satırda, arada boşlukla gelen, ad olmayan büyük
    harfli sözcük tümceyi bitirir; iki kuralda da (2026-12-23, Efe)."""
    for p in (BASIC, COMPLEX):
        assert len(tlf.text_units(metin, params=p)["sentences"]) == beklenen


@pytest.mark.en_model
@pytest.mark.parametrize("metin", ["What a deal (!) Mary laughed.", "It works (!) Really it does."])
def test_ayrac_buyuk_harf_kurali_ingilizcede_yok(metin):
    """İngilizcede davranış değişmez: ayraçta tek işaretten sonra büyük harf tümceyi bitirmez."""
    for p in (BASIC, COMPLEX):
        assert len(tlf.text_units(metin, lang="en", params=p)["sentences"]) == 1


@tr_model
@pytest.mark.parametrize("kume", ["basic", "complex"])
def test_ayrac_kurali_uc_yolda_ayni(monkeypatch, kume):
    """extractor, readability ve spacy_pipeline aynı tümce sayısını verir; ad tanıyıcıya üçü de
    tümce kuralının baktığı temizlenmiş metni verir (yumuşak tire silinince konum kaymaz)."""
    from turkish_linguistic_features._analyze import _get_preprocessor
    from turkish_linguistic_features.features.extractor import _sentences_and_words
    from turkish_linguistic_features.features.readability import _sayim
    from turkish_linguistic_features.pipeline.akana_backend import AkanaBackend
    from turkish_linguistic_features.units import sentences as S

    metin = "Ünlü\u00ad silah tüccarı (!) Adnan Kaşıkçı geldi. Ne güzel (!) Aferin size."
    giden: list[str] = []
    asil_ad = S.ozel_ad_araliklari
    monkeypatch.setattr(S, "ozel_ad_araliklari", lambda m: (giden.append(m), asil_ad(m))[1])
    cagri: list[list[str]] = []
    asil_analiz = AkanaBackend.analyze_sentence
    monkeypatch.setattr(AkanaBackend, "analyze_sentence",
                        lambda self, t: (cagri.append(t), asil_analiz(self, t))[1])

    p = _get_preprocessor("tr", None).process(metin, kume=kume)
    st = list(p.surface_tokens)
    extractor = _sentences_and_words(p.raw_text, st, list(p.lemma_tokens), list(p.pos_data), "tr",
                                     list(p.morph_tags), list(p.morpheme_lists), kume)[0]
    assert len(cagri) == len(extractor) == _sayim(st, kume, "tr", p.raw_text) == 3
    assert "\u00ad" not in p.raw_text
    assert giden and all(m == p.raw_text for m in giden)


# ── Yeni derlemlerden eklenen kısaltmalar (2026-12-23, Efe) ─────────────────────────────

@tr_model
@pytest.mark.en_model
@pytest.mark.parametrize("lang, metin, beklenen", [
    # 1. İngilizce, hiçbir zaman bitirmez
    ("en", "I thank my hon. Friend for that.", 1),
    ("en", "Robert Smith a.k.a. The Bull won.", 1),
    ("en", "See the data (cf. Table 2) for details.", 1),
    # 2. ardından rakam
    ("en", "They lived at no. 10 Downing Street.", 1),
    ("en", "See vol. 3 of the series.", 1),
    ("en", "It was built ca. 1500 by monks.", 1),
    ("en", "The club, est. 1890, is old.", 1),
    ("en", "The poet (fl. 1200) wrote this.", 1),
    ("en", "The answer was no. They left.", 2),          # olumsuz: büyük harften önce no sözcük
    # 3. ardından Roma rakamı; tek I zamirdir
    ("en", "See Vol. III for details.", 1),
    ("en", "See vol. III for details.", 1),
    ("en", "See the second vol. I liked it.", 2),       # olumsuz
    # 4. ardından büyük harf
    ("en", "We met Fr. Enraght there.", 1),
    ("en", "The church of Ste. Anne stood.", 1),
    ("en", "The feast of Sto. Niño began.", 1),
    ("en", "We met fr. Enraght there.", 2),             # olumsuz: harfe duyarlı
    ("en", "We paid 5 Fr. 3 more came.", 2),            # olumsuz: yalnız büyük harften önce
    # 5. Türkçe, hiçbir zaman bitirmez
    ("tr", "Bazı markalar (örn. Audi) pahalı.", 1),
    ("tr", "Kitap (çev. Ahmet Cemal) basıldı.", 1),
    ("tr", "Örn. Ali geldi.", 1),
    ("tr", "Elma, armut vb. Sonra eve döndük.", 2),     # olumsuz: öbür kısaltmalar değişmez
    # 6. ör. yalnız ayraç, çizgi, virgül, noktalı virgül ya da iki noktadan sonra
    ("tr", "Bazı aygıtlar (ör. Windows bilgisayarlar) yavaş.", 1),
    ("tr", "Bazı aygıtlar, ör. Windows bilgisayarlar, yavaş.", 1),
    ("tr", "Saçını ör. Sonra çıkalım.", 2),             # olumsuz: eylem
    # 7. no. lu
    ("tr", "Karar 799 sıra no. lu yazıdır.", 1),
    ("tr", "Bu sıra no. Lütfen bekleyin.", 2),          # olumsuz
    # 8. d. ve ö.: önde ayraç, çizgi, virgül ya da noktalı virgül, ardından rakam
    ("tr", "Şair (d. 26 Kasım 1949 – ö. 2010) yazdı.", 1),
    ("tr", "Madde 50/d. 50/d, yüksek lisans.", 2),      # olumsuz: eğik çizgi koşula girmez
    ("tr", "Ali d. 1950'de doğdu.", 2),                 # olumsuz: önde işaret yok
    ("tr", "Ve ö. 2010 yılında öldü.", 2),              # olumsuz: önde işaret yok
])
def test_yeni_kisaltmalar_iki_kuralda(lang, metin, beklenen):
    """ParlaMint 5.0 ve Vikipedi'den eklenen kısaltmalar; basic ve complex aynı (2026-12-23, Efe)."""
    for p in (BASIC, COMPLEX):
        assert len(tlf.text_units(metin, lang=lang, params=p)["sentences"]) == beklenen, p


@tr_model
def test_dogum_olum_rakam_gelmezse_degismez():
    """``d.`` ardından rakam gelmezse eski davranış: basic 2, complex ayraçtaki tümceyi ayırmaz."""
    metin = "Şair (d. Ankara'da) yazdı."
    assert len(tlf.text_units(metin, params=BASIC)["sentences"]) == 2
    assert len(tlf.text_units(metin, params=COMPLEX)["sentences"]) == 1


@pytest.mark.en_model
@pytest.mark.parametrize("metin", ["I thank my hon. Friend for that.", "Robert Smith a.k.a. The Bull won."])
def test_yeni_kisaltmalar_formul_kurallarini_degistirmez(metin):
    """Kincaid ve Anderson kuralları kısaltmaları eskisi gibi sayar: ikisi de 2 tümce."""
    import spacy

    from turkish_linguistic_features.features.readability import _sayim
    tokenlar = [t.text for t in spacy.load("en_core_web_sm").tokenizer(metin)]
    assert _sayim(tokenlar, "kincaid", "en", metin) == 2
    assert _sayim(tokenlar, "anderson", "en", metin) == 2
