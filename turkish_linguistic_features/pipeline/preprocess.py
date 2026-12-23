"""Boru hattı çıktısının ortak veri yapısı."""

from __future__ import annotations

from dataclasses import dataclass

Morpheme = tuple[str, str, bool]      # (etiket, yüzey_ek, türetimsel_mi)
DepToken = tuple[int, str, str, int]  # (index, pos, deprel, head_index)
Entity = tuple[int, int, str]         # (başlangıç, bitiş, "PER" | "LOC" | "ORG"), ham metinde

# Why bu sıra: etiket POZISYON 0'da. Tüm etiket eşleşmeli öznitelik
# fonksiyonları `m[0]`dan okuyor (`if m[0] == "A3pl"`). Ters yazılırsa
# hiçbir etiket tutmaz ve ~14 öznitelik sessizce 0.0 döner; hata T20'ye
# kadar görünmez. Ölçüldü (2026-08-21): çalışan eski kod
# `(morph.id_, surf, morph.derivational)` üretiyor.
#
# Why üçüncü alan: `akana_derivational_suffix_ratio()` (T16) türetimsel ekleri
# elle tutulan bir yüzey-biçim listesinden değil, Akana'nın kendi
# morfotaktik modelinden okuyor. Bu bayrak olmadan o öznitelik
# hesaplanamaz — ölçüldü: eski kodda ikili tuple `IndexError` veriyor.


@dataclass(frozen=True)
class ProcessedText:
    """Ön işlemeden çıkan yapılandırılmış metin.

    Tüm alanlar ``_extract_features()``'ın beklediği formatta. Doğrudan
    açmak için ``to_dict()`` kullan.
    """

    raw_text:            str
    surface_tokens:      tuple[str, ...]
    lemma_tokens:        tuple[str, ...]
    pos_data:            tuple[tuple[str, str], ...]
    sentences_as_tokens: tuple[tuple[str, ...], ...]
    morpheme_lists:      tuple[tuple[Morpheme, ...], ...] = ()
    morph_tags:          tuple[tuple[str, str], ...] = ()
    lang:                str = "tr"
    dep_data:            tuple[tuple[DepToken, ...], ...] | None = None
    # Türkçe: kalıplaşmış tek parça çözümlenen türcenin çekimli okumalarının kökleri
    # (``içinde`` → ``("iç",)``), ``surface_tokens`` ile hizalı; öteki türcelerde boş demet.
    inflected_roots:     tuple[tuple[str, ...], ...] = ()
    # Türkçe: türcenin Akana'daki bütün çözümlemelerinin gövdeleri ve fiil olup olmadıkları
    # (``gazetecilik`` → gazete, gazeteci, gazetecilik), ``surface_tokens`` ile hizalı. Yalnız KL'nin
    # liste denetimi için (2026-12-23, Efe). ``to_dict``'te yok: ``analyze`` ayrıca verir.
    analysis_stems:      tuple[tuple[tuple[str, bool], ...], ...] = ()
    # Türkçe: pekiştirilmiş türcenin listede aranacak asıl sözcükleri (``büsbüyük`` → büyük),
    # ``surface_tokens`` ile hizalı; öteki türcelerde boş demet. Yalnız KL'nin liste denetimi
    # için (2026-12-24, Efe). ``to_dict``'te yok: ``analyze`` ayrıca verir.
    reduplication_bases: tuple[tuple[str, ...], ...] = ()
    # Türkçe: türcenin Akana'daki bütün çözümlemelerinin ``(lemma, tür, eksiz_mi)`` üçlüleri ve
    # türcenin kısmi yineleme olup olmadığı (``bembeyaz``), ``surface_tokens`` ile hizalı. Yalnız
    # iki yineleme oranı için (2026-12-24, Efe). ``to_dict``'te yok: ``analyze`` ayrıca verir.
    analysis_lemmas:     tuple[tuple[tuple[str, str, bool], ...], ...] = ()
    partial_reduplications: tuple[bool, ...] = ()
    # Kişi, yer ve kurum adları; konumlar ``raw_text``'te (görünmezler silinmiş metin). Türkçe
    # Akana'dan, İngilizce spaCy'nin ``ner``'inden, yalnız istenince; istenmediyse None
    # (2026-12-23, Efe). ``to_dict``'te yok: ``analyze`` ``entities=`` diye ayrıca verir.
    entities:            tuple[Entity, ...] | None = None

    def to_dict(self) -> dict:
        """``_extract_features(**processed.to_dict())`` için kwargs döndürür.

        İç mekanizma — kullanıcıya öğretilen bir kalıp değil (normal yol
        ``analyze()``).
        """
        return {
            "raw_text":            self.raw_text,
            "surface_tokens":      list(self.surface_tokens),
            "lemma_tokens":        list(self.lemma_tokens),
            "pos_data":            [tuple(p) for p in self.pos_data],
            "sentences_as_tokens": [list(s) for s in self.sentences_as_tokens],
            "morpheme_lists":      [list(m) for m in self.morpheme_lists],
            "morph_tags":          [tuple(m) for m in self.morph_tags],
            "lang":                self.lang,
            "dep_data":            self.dep_data,
            "inflected_roots":     [tuple(k) for k in self.inflected_roots],
        }
