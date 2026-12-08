r"""T27 — korpus yükleyici: klasör/CSV → analiz edilebilir kayıtlar.

``segment_text`` kütüphanenin varsayılan kelimesini sayar (2026-10-08, Efe):
``analyze`` aynı kelimeyi saydığı için parça ``analyze``'da tam ``segment_size`` kelime
eder. Önceden spaCy tokenı sayılıyordu (2026-09-19); noktalamayı da saydığı
için 100 token ~83 kelime ediyordu.
"""

import pytest

import turkish_linguistic_features as tlf

# ``_load_corpus`` 2026-09-23'te public yüzeyden çıktı (``analyze_corpus``
# zinciri kapatıyor) ama kodu duruyor: üç dosya düzeni algılaması ve CSV
# başlık eşlemesi hâlâ çalışıyor, dolayısıyla testleri de duruyor.
from turkish_linguistic_features.file_loader import (
    _load_corpus,
    save_csv,
    segment_text,
)
from turkish_linguistic_features.units.words import kelime_birimleri


def _metin(n: int) -> str:
    return " ".join(f"k{i}" for i in range(n))


# ── segment_text ──────────────────────────────────────────────────────


@pytest.mark.tr_model
def test_parca_boyu_TAM_istenen_kelime_sayisi():
    """Parça ``analyze``'ın saydığı kelimeyle tam ``segment_size``: noktalama kelime değil."""
    metin = "Ali eve gitti, kitabı okudu. " * 400
    parcalar = segment_text(metin, segment_size=100, lang="tr")
    assert parcalar
    assert all(len(kelime_birimleri(p, "tr")[0]) == 100 for p in parcalar)


@pytest.mark.tr_model
def test_unit_split_at_sentence_end_as_in_analyze():
    """``geldi.Sonra`` is two words where the sentence rule ends a sentence, as ``analyze``
    counts it: two full segments of two words, not ``Eve geldi.Sonra`` plus a short rest."""
    parcalar = segment_text("Eve geldi.Sonra uyudu.", segment_size=2, lang="tr")
    assert [len(tlf.text_units(p)["words"]) for p in parcalar] == [2, 2]


@pytest.mark.tr_model
def test_unit_split_with_invisible_char_as_in_analyze():
    """An invisible character at the glued sentence end (``geldi​.Sonra``) is removed
    before reading, as ``analyze`` does: the unit is still cut where it is without the
    character, and the segments keep the original text."""
    metin = "Eve geldi​.Sonra uyudu."
    parcalar = segment_text(metin, segment_size=2, lang="tr")
    assert parcalar == ["Eve geldi​", ".Sonra uyudu."]
    assert [len(tlf.text_units(p)["words"]) for p in parcalar] == [2, 2]


@pytest.mark.tr_model
def test_satir_sonu_ve_tireli_kelime():
    """Satır sonu kelime ayırır ama kelime sayılmaz; ``e-posta`` tek kelime."""
    metin = "\n".join(["Ben e-posta yazdım ve sonra yemek yedim bugün"] * 50)
    parcalar = segment_text(metin, segment_size=100, lang="tr")
    assert len(parcalar) == 4
    assert all(len(kelime_birimleri(p, "tr")[0]) == 100 for p in parcalar)


@pytest.mark.tr_model
def test_min_fill_varsayilani_yarim_parcayi_atar():
    assert len(segment_text(_metin(250), segment_size=100, lang="tr")) == 2


@pytest.mark.tr_model
def test_min_fill_dusurulunce_son_parca_kaliyor():
    assert len(segment_text(_metin(250), segment_size=100, min_fill=0.5, lang="tr")) == 3


@pytest.mark.tr_model
def test_min_fill_esigin_altinda_kalan_atilir():
    assert len(segment_text(_metin(230), segment_size=100, min_fill=0.5, lang="tr")) == 2


def test_karakter_birimi():
    parcalar = segment_text("a" * 250, segment_size=100, unit="char")
    assert len(parcalar) == 2
    assert all(len(p) == 100 for p in parcalar)


@pytest.mark.tr_model
def test_parca_ham_metin_dilimi():
    """İçerik yeniden birleştirilmiş token listesi değil, ham metin olmalı."""
    metin = "Ali   eve\tgitti. " * 50
    assert segment_text(metin, segment_size=10, lang="tr")[0] in metin


def test_bos_metin():
    assert segment_text("", segment_size=100, lang="tr") == []


@pytest.mark.tr_model
def test_kisa_metin_min_fill_1():
    assert segment_text(_metin(10), segment_size=100, lang="tr") == []


def test_gecersiz_dil():
    with pytest.raises(ValueError):
        segment_text("deneme", segment_size=10, lang="de")


def test_gecersiz_birim():
    with pytest.raises(ValueError):
        segment_text("deneme", segment_size=10, unit="hece")


# ── _load_corpus: üç düzen ─────────────────────────────────────────────


@pytest.mark.tr_model
def test_duz_dosya_duzeni(tmp_path):
    (tmp_path / "Roman_Sinekli Bakkal.txt").write_text(_metin(250), encoding="utf-8")
    kayitlar = _load_corpus(tmp_path, segment_size=100)
    assert len(kayitlar) == 2
    assert kayitlar[0]["label"] == "Roman"
    assert kayitlar[0]["source"] == "Sinekli Bakkal"
    assert kayitlar[0]["segment_id"] == 0
    assert kayitlar[1]["segment_id"] == 1


@pytest.mark.tr_model
def test_alt_klasor_duzeni(tmp_path):
    (tmp_path / "Roman").mkdir()
    (tmp_path / "Roman" / "kitap.txt").write_text(_metin(250), encoding="utf-8")
    kayitlar = _load_corpus(tmp_path, segment_size=100)
    assert {k["label"] for k in kayitlar} == {"Roman"}
    assert kayitlar[0]["source"] == "kitap"


def test_gizli_klasor_ve_dosya_atlanir(tmp_path):
    (tmp_path / "Roman").mkdir()
    (tmp_path / "Roman" / "kitap.txt").write_text("merhaba", encoding="utf-8")
    (tmp_path / "Roman" / "._kitap.txt").write_bytes(b"\x00\x05\x16\x07\xff")  # macOS eşi
    (tmp_path / ".ipynb_checkpoints").mkdir()
    (tmp_path / ".ipynb_checkpoints" / "kitap-checkpoint.txt").write_text("merhaba", encoding="utf-8")
    (tmp_path / "._Roman_kitap.txt").write_bytes(b"\x00\x05\x16\x07\xff")
    kayitlar = _load_corpus(tmp_path)
    assert [(k["label"], k["source"]) for k in kayitlar] == [("Roman", "kitap")]


@pytest.mark.parametrize("metin", ["Tek satır.", "Birinci satır.\nİkinci satır.\n"])
def test_tek_txt_dosyasi_hata(tmp_path, metin):
    """Tek .txt dosyası CSV sanılıp sessizce boş liste vermez (2026-11-29, Efe)."""
    yol = tmp_path / "A_metin.txt"
    yol.write_text(metin, encoding="utf-8")
    with pytest.raises(ValueError, match="analyze"):
        _load_corpus(yol)


@pytest.mark.tr_model
def test_csv_duzeni(tmp_path):
    yol = tmp_path / "korpus.csv"
    yol.write_text("label,text\nRoman," + _metin(250) + "\n", encoding="utf-8")
    kayitlar = _load_corpus(yol, segment_size=100)
    assert len(kayitlar) == 2
    assert kayitlar[0]["label"] == "Roman"


@pytest.mark.tr_model
def test_csv_turkce_basliklar(tmp_path):
    yol = tmp_path / "k.csv"
    yol.write_text("etiket,metin\nŞiir," + _metin(150) + "\n", encoding="utf-8")
    assert _load_corpus(yol, segment_size=100)[0]["label"] == "Şiir"


@pytest.mark.tr_model
def test_csv_basliginda_harf_buyuklugu_ve_bosluk_fark_etmez(tmp_path):
    """``TEXT``, `` Label ``, ``BAŞLIK`` da tanınır (2026-12-08, Efe)."""
    yol = tmp_path / "b.csv"
    yol.write_text(" Label ,BAŞLIK,TEXT\nŞiir,Kitap," + _metin(150) + "\n", encoding="utf-8")
    kayit = _load_corpus(yol, segment_size=100)[0]
    assert (kayit["label"], kayit["source"]) == ("Şiir", "Kitap")


@pytest.mark.tr_model
def test_csv_eski_yazar_basligi(tmp_path):
    """Geriye dönük: ``yazar`` da ``label``a haritalanır."""
    yol = tmp_path / "eski.csv"
    yol.write_text("yazar,metin\nAhmet," + _metin(150) + "\n", encoding="utf-8")
    assert _load_corpus(yol, segment_size=100)[0]["label"] == "Ahmet"


# ── kodlama ve kenar durumlar ─────────────────────────────────────────


@pytest.mark.tr_model
def test_turkce_karakterli_dosya_adi(tmp_path):
    (tmp_path / "Şiir_Füreya.txt").write_text(_metin(150), encoding="utf-8")
    assert _load_corpus(tmp_path, segment_size=100)[0]["label"] == "Şiir"


@pytest.mark.tr_model
def test_utf8_okuma(tmp_path):
    """cp1254 varsayılanı Türkçe karakterleri bozardı."""
    (tmp_path / "Etiket_Kitap.txt").write_text("ğüşiöç " * 200, encoding="utf-8")
    assert "ğ" in _load_corpus(tmp_path, segment_size=100)[0]["text"]


def test_bozuk_kodlama_butun_dosyalari_adiyla_soyler(tmp_path):
    """UTF-8 olmayan dosya: hata DOSYA ADINI verir ve bozukların HEPSİNİ
    tek seferde listeler — kullanıcı birini düzeltip ötekine takılmasın."""
    from turkish_linguistic_features import LinguisticFeaturesError

    (tmp_path / "A_iyi.txt").write_text("güzel " * 50, encoding="utf-8")
    (tmp_path / "B_bozuk.txt").write_bytes("şeker ".encode("cp1254") * 50)
    (tmp_path / "C_bozuk.txt").write_bytes("ağaç ".encode("cp1254") * 50)
    with pytest.raises(LinguisticFeaturesError) as hata:
        _load_corpus(tmp_path)
    mesaj = str(hata.value)
    assert "2 file(s)" in mesaj
    assert "B_bozuk.txt" in mesaj and "C_bozuk.txt" in mesaj
    assert "A_iyi.txt" not in mesaj


def test_bozuk_kodlamali_csv_dosya_adini_soyler(tmp_path):
    from turkish_linguistic_features import LinguisticFeaturesError

    yol = tmp_path / "korpus.csv"
    yol.write_bytes("label,text\nA,şeker ağaç\n".encode("cp1254"))
    with pytest.raises(LinguisticFeaturesError, match="korpus.csv"):
        _load_corpus(yol)


def test_bom_metne_karismaz(tmp_path):
    """Not Defteri'nin eklediği BOM ilk kelimenin parçası olmamalı."""
    (tmp_path / "Etiket_Kitap.txt").write_text("merhaba dünya", encoding="utf-8-sig")
    assert _load_corpus(tmp_path)[0]["text"] == "merhaba dünya"


def test_bomlu_csv_basligi_okunur(tmp_path):
    """Excel CSV'ye BOM ekler; yoksa ilk başlık '\\ufefflabel' olur."""
    yol = tmp_path / "korpus.csv"
    yol.write_text("label,text\nA,merhaba dünya\n", encoding="utf-8-sig")
    kayit = _load_corpus(yol)[0]
    assert kayit["label"] == "A" and kayit["text"] == "merhaba dünya"


def test_csv_uzun_metin_okunur(tmp_path):
    """Standart csv modülü 131.072 karakterden uzun hücrede duruyordu (2026-11-27)."""
    uzun = "kelime " * 30_000                       # ~210.000 karakter
    yol = tmp_path / "korpus.csv"
    yol.write_text(f'label,text\nRoman,"{uzun}"\n', encoding="utf-8")
    kayit = _load_corpus(yol)[0]
    assert kayit["label"] == "Roman" and kayit["text"] == uzun


def test_csv_hucreler_metin_kalir(tmp_path):
    """pandas'ın tür ve eksik değer tahmini kapalı: 001 → 1 olmaz, NA ve boş hücre boşalmaz.

    Boş ``source`` hücresi dosya adı ve satır numarasını alır (2026-12-03, Efe)."""
    yol = tmp_path / "korpus.csv"
    yol.write_text("label,source,text\n001,NA,null\n,,\n", encoding="utf-8")
    kayitlar = _load_corpus(yol)
    assert [(k["label"], k["source"], k["text"]) for k in kayitlar] == [
        ("001", "NA", "null"), ("", "korpus-2", "")]


def test_csv_tirnak_ici_virgul_ve_satir_sonu(tmp_path):
    yol = tmp_path / "korpus.csv"
    # Bayt olarak: write_text Windows'ta \n'yi \r\n yapardı, hücredeki satır sonu da değişirdi.
    yol.write_bytes('label,text\nA,"Bir, iki.\nÜç."\n'.encode())
    assert _load_corpus(yol)[0]["text"] == "Bir, iki.\nÜç."


def test_bos_csv(tmp_path):
    (tmp_path / "bos.csv").write_text("", encoding="utf-8")
    (tmp_path / "baslik.csv").write_text("label,text\n", encoding="utf-8")
    assert _load_corpus(tmp_path / "bos.csv") == []
    assert _load_corpus(tmp_path / "baslik.csv") == []


def test_kapanmamis_tirnak_hata_verir(tmp_path):
    yol = tmp_path / "bozuk.csv"
    yol.write_text('label,text\nA,"açık kalan tırnak\nB,metin\n', encoding="utf-8")
    with pytest.raises(ValueError, match="bozuk.csv"):
        _load_corpus(yol)


def test_bos_klasor(tmp_path):
    assert _load_corpus(tmp_path) == []


def test_olmayan_yol():
    with pytest.raises((FileNotFoundError, ValueError)):
        _load_corpus("/boyle/bir/yol/yok")


def test_csv_disa_aktarma(tmp_path):
    kayitlar = [{"label": "A", "source": "K", "segment_id": 0, "text": "metin"}]
    cikti = tmp_path / "out.csv"
    save_csv(kayitlar, cikti)
    icerik = cikti.read_text(encoding="utf-8")
    assert "label" in icerik and "metin" in icerik


@pytest.mark.en_model
def test_lang__load_corpus_uzerinden_geciyor(tmp_path):
    """``lang`` kelime kuralını seçiyor; desteklenmeyen dil hata verir."""
    (tmp_path / "A_b.txt").write_text(_metin(250), encoding="utf-8")
    assert _load_corpus(tmp_path, segment_size=100, lang="en")


# ── segment_size=None: varsayılan, bölme yok ──────────────────────────


def test_varsayilan_bolmez_dosya_basina_tek_kayit(tmp_path):
    """2026-09-23: varsayılan 1000'den None'a çekildi.

    Eski varsayılan ``min_fill=1.0`` ile birleşince sessizce veri atıyordu:
    1500 kelimelik dosyanın son 500'ü gidiyor, 1000'den kısa dosya hiç kayıt
    üretmiyordu. Ölçüldü: 1500+1500+400 kelimelik korpustan 2000 kelime
    analiz ediliyordu, yani %41'i düşüyordu.
    """
    (tmp_path / "A_uzun.txt").write_text(_metin(1500), encoding="utf-8")
    (tmp_path / "B_kisa.txt").write_text(_metin(400), encoding="utf-8")

    kayitlar = _load_corpus(tmp_path)

    assert len(kayitlar) == 2, "dosya başına tam bir kayıt"
    assert all(k["segment_id"] == 0 for k in kayitlar)
    # Metnin tamamı duruyor: hiçbir kelime atılmadı.
    toplam = sum(len(str(k["text"]).split()) for k in kayitlar)
    assert toplam == 1900


@pytest.mark.tr_model
def test_none_ile_kisa_dosya_dusmez(tmp_path):
    """Eski varsayılanın en sinsi yanı: kısa dosya sessizce yok oluyordu."""
    (tmp_path / "A_kisa.txt").write_text(_metin(10), encoding="utf-8")
    assert len(_load_corpus(tmp_path)) == 1
    assert _load_corpus(tmp_path, segment_size=1000) == []


@pytest.mark.tr_model
def test_parcalama_kaynak_basina_dosyalar_karismaz(tmp_path):
    """Her dosya kendi segment_id sayacıyla sıfırdan başlar; artıklar birleşmez."""
    (tmp_path / "A_bir.txt").write_text(_metin(150), encoding="utf-8")
    (tmp_path / "B_iki.txt").write_text(_metin(150), encoding="utf-8")

    kayitlar = _load_corpus(tmp_path, segment_size=100, min_fill=0.0)

    kaynaklar = {}
    for k in kayitlar:
        kaynaklar.setdefault(k["source"], []).append(k["segment_id"])
    assert len(kaynaklar) == 2
    assert all(ids == [0, 1] for ids in kaynaklar.values()), (
        "her kaynak 0'dan başlamalı: 150 kelime → 100 + 50"
    )


@pytest.mark.tr_model
def test_csv_without_source_column_numbers_the_rows(tmp_path):
    """No source column: file name and row number, header not counted (2026-12-03, Efe)."""
    yol = tmp_path / "derlem.csv"
    yol.write_text("text\nEski ev.\nKedi uyudu.\n", encoding="utf-8")
    assert [k["source"] for k in _load_corpus(yol)] == ["derlem-1", "derlem-2"]
    parcali = _load_corpus(yol, segment_size=1, min_fill=1.0)
    assert [(k["source"], k["segment_id"]) for k in parcali] == [
        ("derlem-1", 0), ("derlem-1", 1), ("derlem-2", 0), ("derlem-2", 1)]


def test_csv_empty_source_cell_gets_the_row_number(tmp_path):
    yol = tmp_path / "kaynakli.csv"
    yol.write_text("text,source\nEski ev.,Sabah\nKedi uyudu.,\n", encoding="utf-8")
    assert [k["source"] for k in _load_corpus(yol)] == ["Sabah", "kaynakli-2"]
