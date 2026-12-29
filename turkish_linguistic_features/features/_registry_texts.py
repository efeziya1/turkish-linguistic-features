"""Registry metin tabloları — 241 statik anahtarın açıklaması, formülü,
ölçüm şartı ve künyesi.

Bu dosya **veridir**, mantık içermez. ``registry.py``'den ayrı durmasının
sebebi 800 satır kuralı değil, iki parçanın farklı sebeplerle değişmesi:
yapı bir kez yazılıp incelenir, künye metinleri arşive yeni kaynak girdikçe
tekrar tekrar düzeltilir (2026-09-18, Efe). Ayrı dosyada künye düzeltmesinin
diff'i mantığa hiç dokunmuyor.

İçerik onaylanmış bir taslaktan bir kez taşındı. **Bundan sonrası elle
bakılır** — taslak tarihsel bir kayıttır, bu dosyayı ondan yeniden üretmek buraya yapılmış düzeltmeleri siler.
Tek public giriş noktası ``registry.describe_feature``; buradaki sözlükler
doğrudan okunabilir ama taahhüt değildir.

**Yazım kuralları.**

- ``description`` ve ``formula`` İngilizce (2026-09-17, Efe).
- Formüller **tek simge düzeninde**: ``N`` sözcük, ``V`` tür, ``V1``/``V2``
  bir/iki kez geçen tür, ``f`` sıklık, ``r`` sıra, ``h`` h noktası. Kaynak başka simge
  kullansa da bu düzen kullanılır; simge tablosu öznitelik başvurusunun başında
  (``scripts/generate_feature_reference.py``; 2026-12-08, Efe).
- Uzun formülde önce kısa formül, sonra her sayım kuralı ``"; "`` ile ayrılmış olarak yazılır;
  başvuru sayfası kuralları bu ayraçtan bölüp açılır kutuya koyar. Uzun ``requires`` da
  böyle bölünür (2026-12-29, Efe).
- ``requires`` olumlu şart: önce sayı, sonra parantezde ``FeatureParams``
  alan adı — ``"at least 100 words (mtld_min_tokens)"``. Noktalamanın
  sayıldığı yerde "tokens", sayılmadığı yerde "words".
- ``citation`` yalnız ``tlf-kaynaklar`` arşivindeki bir dosyaya dayanır.
  Özgün yayın arşivde yoksa aktaran kaynak yazılır ve zincir açıkça
  işaretlenir: ``"Ateşman (1997), aktaran Kalyoncu (2025) s.49"``. Künyesi
  olmayan anahtar adlandırılmış bir literatür ölçüsü değildir;
  ``describe_feature`` orada ``citation: None`` döndürür ve bu
  **kasıtlıdır** — literatür ölçüsü gibi göstermek akademik dürüstlük
  ihlali olurdu (K10). ``None`` ölçünün **kime ait olduğunu söylemez**:
  kimi anahtar saf tanımdır, kimi bir dış etiket şemasının kategorilerini
  sayar (2026-09-19, Efe).
"""

from __future__ import annotations

__all__ = [
    "BIBLIOGRAPHY",
    "FEATURE_CITATIONS",
    "FEATURE_DESCRIPTIONS",
    "FEATURE_FORMULAS",
    "FEATURE_INTERPRETATIONS",
    "FEATURE_REQUIRES",
]



# Anahtar → NE ölçtüğü.
FEATURE_DESCRIPTIONS: dict[str, str] = {
    # ── lexical ─────────────────────────────────────────────────
    'lemma_type_count': 'number of distinct lemmas',
    'word_count': 'number of words',
    'type_count': 'number of distinct words (V)',
    'hapax_count': 'number of words occurring once (V1)',
    'dislegomena_count': 'number of words occurring exactly twice (V2)',
    'word_len_mean': 'mean word length in characters',
    'word_letter_mean': 'mean word length in letters',
    'ttr': 'type-token ratio; falls as the text grows',
    'mattr': 'moving-average TTR',
    'herdan_c': "Herdan's C (LogTTR)",
    'sichel_s': 'share of types occurring exactly twice',
    'mtld': 'measure of textual lexical diversity',
    'dugast_u': "Dugast's Uber index",
    'guiraud_r': "Guiraud's root TTR",
    'cttr': "Carroll's corrected TTR",
    'summer_s': "Somers' S, log-log type-token ratio",
    'maas_a2': "Maas' a²; higher = more repetitive",
    'herdan_vm': "Herdan's Vm; higher = more repetitive",
    'honore_r': "Honoré's R; higher = more words used once, richer vocabulary",
    'heaps_beta': 'vocabulary growth rate',
    'heaps_k': "Heaps' k: the level vocabulary growth starts from",
    'heaps_r2': 'fit quality of the Heaps line',
    'entropy': 'Shannon entropy of word frequencies',
    'yule_k': "Yule's K; higher = more repetitive",
    'simpson_d': 'chance that two words drawn without replacement are the same type',
    'brunet_w': "Brunet's W",
    'hapax_ratio': 'share of types occurring once',
    'hapax_token_ratio': 'share of tokens that occur once',
    'vocd_d': 'voc-D',
    'hdd': 'HD-D',
    'msttr': 'mean segmental TTR',
    'noun_variation': 'noun variation NV',
    'verb_variation': 'verb variation VV1',
    'adj_variation': 'adjective variation AdjV',
    'adv_variation': 'adverb variation AdvV',
    'wordfreq_mean': 'how common the lexical words are in general language',
    'wordfreq_rare_ratio': 'share of rare lexical words (Zipf score <= rare_word_max_zipf, 3 by default)',
    'gpt2_surprisal': ('mean surprisal of the words: how unexpected each word is after the words '
                       'before it in its sentence, for a Turkish GPT-2 language model'),
    'berturk_unpredictability': ('how hard it is for the BERTurk language model to guess each word '
                                 'from the rest of its sentence; not surprisal, because the model '
                                 'sees the words on both sides'),
    'lexical_density': 'share of lexical words',
    # ── frequency_structure ─────────────────────────────────────
    'h_point': 'rank where frequency equals rank',
    'vocab_richness_r1': 'share of the text below the h-point',
    'vocab_richness_r4': 'inverted Gini',
    'repeat_rate': 'chance that two words drawn with replacement are the same type',
    'rr_mcintosh': 'McIntosh relative repeat rate',
    'gini_coef': 'inequality of word use',
    'curve_length': 'arc length of the rank-frequency curve',
    'curve_length_r': 'share of the curve length below the h-point',
    'lambda_pa': 'length-normalized curve length',
    'adjusted_modulus': ('vocabulary size and top word frequency relative to the h-point, '
                         'combined and divided by log10(N)'),
    'writers_view_alpha': 'angle at the h-point, in radians',
    'thematic_concentration': 'weight of lexical words above the h-point',
    'secondary_thematic_concentration': 'weight of lexical words up to rank 2h',
    'zipf_exponent': 'Zipf slope',
    'zipf_r2': 'fit quality of the Zipf line',
    'zipf_mandelbrot_q': 'Zipf-Mandelbrot shift',
    'zipf_mandelbrot_s': 'Zipf-Mandelbrot slope',
    'brevity_b': 'how much shorter frequent words are (law of abbreviation)',
    'brevity_b_window': 'brevity_b averaged over sliding windows',
    # ── sentence ────────────────────────────────────────────────
    'sent_len_mean': 'mean sentence length in words',
    'sent_count': 'number of sentences',
    'sent_len_char_mean': 'mean sentence length in characters',
    'short_sent_ratio': 'share of short sentences',
    'long_sent_ratio': 'share of long sentences',
    'sent_len_median': 'median sentence length',
    'sent_len_std': 'spread of sentence lengths (standard deviation)',
    'sent_len_iqr': 'range covered by the middle half of sentence lengths (Q3 - Q1)',
    'sent_len_entropy': 'variety of sentence lengths',
    'question_sent_ratio': 'share of sentences ending in "?"',
    # ── paragraph ───────────────────────────────────────────────
    'para_count': 'number of paragraphs',
    'para_len_mean': 'mean paragraph length',
    'sents_per_para_mean': 'mean sentences per paragraph',
    # ── pos ─────────────────────────────────────────────────────
    'pos_noun_ratio': 'share of NOUN words',
    'pos_propn_ratio': 'share of PROPN words',
    'pos_verb_ratio': 'share of VERB words',
    'pos_adj_ratio': 'share of ADJ words',
    'pos_adv_ratio': 'share of ADV words',
    'pos_det_ratio': 'share of DET words',
    'pos_adp_ratio': 'share of ADP words',
    'pos_aux_ratio': 'share of AUX words',
    'pos_cconj_ratio': 'share of CCONJ words',
    'pos_sconj_ratio': 'share of SCONJ words',
    'pos_num_ratio': 'share of NUM words',
    'pos_intj_ratio': 'share of INTJ words',
    'pronoun_ratio': 'share of pronoun words',
    'verb_dist_mean': 'mean word gap between consecutive verbs',
    'activity_ratio': 'activity Q',
    'posddev': 'how uneven the POS distribution is',
    'posdiv': 'how much sentences differ from the document in POS make-up',
    # ── syntactic ───────────────────────────────────────────
    'arc_len_mean': 'mean dependency distance (MDD2)',
    'parse_depth_mean': 'mean hierarchical distance (MHD2)',
    'head_final_ratio': 'share of head-final dependencies (dependent before its head)',
    'ov_ratio': 'share of objects that come before their verb',
    'subordinate_clauses_per_sent': 'subordinate clauses per sentence',
    'coordinate_clauses_per_sent': 'coordinate clauses per sentence',
    'sentfinal_noun_ratio': 'share of sentences ending in a NOUN',
    'sentfinal_propn_ratio': 'share of sentences ending in a PROPN',
    'sentfinal_verb_ratio': 'share of sentences ending in a VERB',
    'sentfinal_adj_ratio': 'share of sentences ending in an ADJ',
    'sentfinal_adv_ratio': 'share of sentences ending in an ADV',
    'sentfinal_det_ratio': 'share of sentences ending in a DET',
    'sentfinal_adp_ratio': 'share of sentences ending in an ADP',
    'sentfinal_intj_ratio': 'share of sentences ending in an INTJ',
    'sentfinal_cconj_ratio': 'share of sentences ending in a CCONJ',
    'sentfinal_sconj_ratio': 'share of sentences ending in a SCONJ',
    'sentfinal_num_ratio': 'share of sentences ending in a NUM',
    'sentfinal_aux_ratio': 'share of sentences ending in an AUX',
    'sentfinal_pron_ratio': 'share of sentences ending in a PRON',
    'sentfinal_other_ratio': 'share of sentences ending in any other tag',
    # ── morphological ───────────────────────────────────────────
    'surface_per_lemma': 'distinct forms per lemma',
    'tense_past_ratio': 'share of words tagged Tense=Past',
    'tense_pres_ratio': 'share of words tagged Tense=Pres',
    'tense_fut_ratio': 'share of words tagged Tense=Fut',
    'aspect_perf_ratio': 'share of words tagged Aspect=Perf',
    'aspect_imp_ratio': 'share of words tagged Aspect=Imp',
    'aspect_prog_ratio': 'share of words tagged Aspect=Prog',
    'case_nom_ratio': 'share of words tagged Case=Nom',
    'case_acc_ratio': 'share of words tagged Case=Acc',
    'case_dat_ratio': 'share of words tagged Case=Dat',
    'case_loc_ratio': 'share of words tagged Case=Loc',
    'case_abl_ratio': 'share of words tagged Case=Abl',
    'case_gen_ratio': 'share of words tagged Case=Gen',
    'person_1_ratio': 'share of words tagged Person=1',
    'person_2_ratio': 'share of words tagged Person=2',
    'person_3_ratio': 'share of words tagged Person=3',
    'number_sing_ratio': 'share of words tagged Number=Sing',
    'number_plur_ratio': 'share of words tagged Number=Plur',
    'voice_pass_ratio': 'share of passive verbs',
    # ── morphological_akana ────────────────────────────────────
    'akana_agglutination_depth': 'visible suffixes per word',
    'akana_suffix_char_length_ratio': 'share of word letters in suffixes',
    'akana_suffix_bigram_entropy': 'variety of suffix sequences',
    'akana_derivational_suffix_ratio': 'share of derivational suffixes',
    'akana_no_derivation_ratio': 'share of words without a derivational suffix',
    'akana_no_inflection_ratio': 'share of words without an inflectional suffix',
    'akana_suffix_0_ratio': 'share of words without a suffix',
    'akana_suffix_1_ratio': 'share of words with 1 suffix',
    'akana_suffix_2_ratio': 'share of words with 2 suffixes',
    'akana_suffix_3plus_ratio': 'share of words with 3 or more suffixes',
    'akana_verb_suffix_diversity': 'suffix variety on verbs',
    'akana_tense_past_def_ratio': 'share of verbs in the definite past (-DI)',
    'akana_tense_past_nar_ratio': 'share of verbs in the reported past (-mIş)',
    'akana_tense_present_ratio': 'share of verbs in the present',
    'akana_tense_aorist_ratio': 'share of verbs in the aorist (-Ir/-Ar)',
    'akana_tense_prog_ratio': 'share of verbs in the progressive (-Iyor, -mAktA)',
    'akana_tense_future_ratio': 'share of verbs in the future (-AcAk)',
    'akana_negation_ratio': 'share of negative verbs',
    'akana_passive_ratio': 'share of passive verbs',
    'akana_plural_ratio': 'share of plural nominals',
    'akana_case_acc_ratio': 'share of words in the accusative case',
    'akana_case_dat_ratio': 'share of words in the dative case',
    'akana_case_loc_ratio': 'share of words in the locative case',
    'akana_case_abl_ratio': 'share of words in the ablative case',
    'akana_case_gen_ratio': 'share of words in the genitive case',
    'akana_case_ins_ratio': 'share of words in the instrumental case',
    'akana_conditional_suffix_ratio': 'share of conditional verbs',
    'akana_causative_suffix_ratio': 'share of causative verbs',
    'akana_modal_possibility_ratio': 'share of ability verbs',
    'akana_modal_necessity_ratio': 'share of necessity verbs',
    'akana_question_particle_ratio': 'share of question particles',
    'akana_full_reduplication_ratio': 'share of full reduplications (yavaş yavaş, el ele)',
    'akana_partial_reduplication_ratio': 'share of partially reduplicated words (bembeyaz)',
    'akana_m_reduplication_ratio': 'share of m-reduplications (kitap mitap)',
    'akana_possessive_ratio': 'share of words with a possessive suffix',
    'akana_mood_imp_ratio': 'share of imperative verbs',
    'akana_mood_opt_ratio': 'share of optative verbs',
    # ── phonological ────────────────────────────────────────────────
    'vowel_ratio': 'share of vowels',
    'front_vowel_ratio': 'share of front vowels among vowels',
    'back_vowel_ratio': 'share of back vowels among vowels',
    'vowel_count': 'number of vowel letters',
    'consonant_count': 'number of consonant letters',
    'consonant_ratio': 'share of consonants',
    'harmony_fronting_ratio': 'share of words obeying front/back vowel harmony (TR only)',
    'harmony_rounding_ratio': 'share of words obeying rounding vowel harmony (TR only)',
    'syllable_count': 'number of syllables',
    'syllable_mean': 'mean syllables per word',
    'syllable_1_ratio': 'share of words with 1 syllable',
    'syllable_2_ratio': 'share of words with 2 syllables',
    'syllable_3_ratio': 'share of words with 3 syllables',
    'syllable_4_ratio': 'share of words with 4 syllables',
    'syllable_5_ratio': 'share of words with 5 syllables',
    'syllable_6plus_ratio': 'share of words with 6 or more syllables',
    'sent_syllable_mean': 'syllables per sentence',
    'open_syllable_ratio': 'share of syllables ending in a vowel (TR only)',
    'closed_syllable_ratio': 'share of syllables ending in a consonant (TR only)',
    # ── readability ─────────────────────────────────────────────
    'bezirci_yilmaz': 'Bezirci-Yılmaz; higher = harder',
    'bezirci_h3': 'words of 3 syllables per sentence (Bezirci-Yılmaz H3)',
    'bezirci_h4': 'words of 4 syllables per sentence (Bezirci-Yılmaz H4)',
    'bezirci_h5': 'words of 5 syllables per sentence (Bezirci-Yılmaz H5)',
    'bezirci_h6': 'words of 6 or more syllables per sentence (Bezirci-Yılmaz H6)',
    'atesman': 'Ateşman; higher = easier',
    'cetinkaya_uzun': 'Çetinkaya-Uzun; higher = easier',
    'dagdeviren_kucuktepe': 'Dağdeviren-Küçüktepe, primary school texts; higher = easier',
    'flesch_reading_ease': 'Flesch Reading Ease (EN)',
    'flesch_kincaid_grade': 'Flesch-Kincaid grade (EN)',
    'smog': 'SMOG grade (EN)',
    'ari': 'Automated Readability Index (EN)',
    'coleman_liau': 'Coleman-Liau index (EN)',
    'lix': "Björnsson's LIX (EN)",
    'rix': "Anderson's RIX (EN)",
    'polysyllabic_word_ratio': 'share of 3+ syllable words (EN)',
    'long_word_ratio': 'share of words with long_word_min_letters+ letters (7 by default)',
    'kalyoncu_kl': "share of words not in Kalyoncu's familiarity word list (%)",
    'kalyoncu_ttr': 'Kalyoncu TTR: share of stems occurring once (%)',
    'kalyoncu_kco': 'share of complex sentences (%)',
    'kalyoncu_yco': 'verbals per sentence, times 10',
    'kalyoncu_ocu': 'words per sentence, numbers counted as read aloud',
    'kalyoncu_k1': 'Kalyoncu text difficulty, formula 1; higher = harder',
    'kalyoncu_k2': 'Kalyoncu text difficulty, formula 2; higher = harder',
    'kalyoncu_k3': 'Kalyoncu text difficulty, formula 3; higher = harder',
    'kalyoncu_k4': 'Kalyoncu text difficulty, formula 4; higher = harder',
    # ── cohesion ────────────────────────────────────────────────
    'tfidf_similarity': ('how many of their words (lemmas) neighboring sentences share: the mean '
                         'similarity of each sentence to the next; first input of '
                         'kalyoncu_coherence'),
    'berturk_similarity': ('how alike neighboring sentences are for the BERTurk language model: '
                           'the mean similarity of each sentence to the next; second input of '
                           'kalyoncu_coherence, which falls as this value rises'),
    'kalyoncu_coherence': ('Kalyoncu et al. coherence/cohesion score from the two similarities; '
                           'higher = more coherent; a different source from kalyoncu_k1-k4'),
    # ── entities ────────────────────────────────────────────────
    'entity_density': 'person, place and organization names per word',
    'entity_person_density': 'person names per word',
    'entity_place_density': 'place names per word',
    'entity_org_density': 'organization names per word',
    'entity_variety_window': 'how many different names a stretch of text mentions, per word',
    # ── punctuation ─────────────────────────────────────────────
    'digit_ratio': 'share of digit characters',
    'punct_comma_ratio': 'share of comma marks among all marks',
    'punct_period_ratio': 'share of period marks among all marks',
    'punct_semicolon_ratio': 'share of semicolon marks among all marks',
    'punct_exclamation_ratio': 'share of exclamation marks among all marks',
    'punct_colon_ratio': 'share of colon marks among all marks',
    'punct_dash_ratio': 'share of hyphen or dash marks among all marks',
    'punct_ellipsis_ratio': 'share of ellipsis marks among all marks',
    'punct_paren_ratio': 'share of parenthesis marks among all marks',
    'punct_quote_ratio': 'share of quotation marks among all marks',
    'punct_question_ratio': 'share of question marks among all marks',
    'punct_char_ratio': 'share of punctuation marks among characters',
    'punct_entropy': 'variety of punctuation types',
    'consecutive_punct_ratio': 'share of marks directly next to another mark',
    'char_count': 'number of characters',
    'punct_count': 'number of punctuation marks',
    'whitespace_ratio': 'share of whitespace characters',
    'punct_variety': 'number of punctuation types used (0–10)',
    'uppercase_ratio': 'share of capitalized words',
    'all_caps_word_ratio': 'share of all-caps words',
    'emoji_count': 'number of emoji',
    'emoji_ratio': 'emoji per word (0.05 = 5 emoji in 100 words)',
    'emoji_variety': 'number of distinct emoji',
    # ── chars (dinamik grup) ───────────────────────────────────────
    'chars': 'share of that letter among the 32 letters',
    # ── custom_ngrams (dinamik grup) ───────────────────────────────
    'custom_ngrams': 'count of a user-supplied sequence of words, lemmas or POS tags within sentences',
}

# Anahtar → NASIL hesaplandığı. Anahtarın kendi satırı yoksa describe_feature
# grup adındaki satıra düşer; bu yalnız anahtarları önekle tanımlanan iki grupta var
# (chars: 32 sabit harf, custom_ngrams: dinamik). 241 statik anahtarın hepsinin kendi
# satırı var.
FEATURE_FORMULAS: dict[str, str] = {
    # ── lexical ─────────────────────────────────────────────────
    'lemma_type_count': 'V over lemmas',
    'word_count': 'words',
    'type_count': 'V',
    'hapax_count': 'V1',
    'dislegomena_count': 'V2',
    'word_len_mean': 'sum(c) / N, c = characters in each word',
    'word_letter_mean': 'sum(c) / n, c = letters in each word, n = words with a letter and no digit',
    'ttr': 'V / N',
    'mattr': 'mean(ttr(w)), w = each run of mattr_window consecutive words',
    'herdan_c': 'ln(V) / ln(N)',
    'sichel_s': 'V2 / V',
    'mtld':
        ('mean of N / k over a forward and a backward pass; k = factors: a factor ends '
         'where the running ttr falls to mtld_threshold, the remainder adds (1 - its ttr) '
         '/ (1 - mtld_threshold)'),
    'dugast_u': '(ln N)^2 / (ln N - ln V)',
    'guiraud_r': 'V / sqrt(N)',
    'cttr': 'V / sqrt(2 * N)',
    'summer_s': 'ln(ln V) / ln(ln N)',
    'maas_a2': '(ln N - ln V) / (ln N)^2',
    'herdan_vm': 'sqrt(sum(f^2) / N^2 - 1 / V)',
    'honore_r': '100 * ln N / (1 - V1 / V)',
    'heaps_beta':
        ('slope of ln V against ln N, fitted by least squares at heaps_points equal steps '
         'through the text'),
    'heaps_k': 'exp(intercept) of the heaps_beta fit, so that V ≈ heaps_k * N^heaps_beta',
    'heaps_r2': 'R^2 of the heaps_beta fit',
    'entropy': '-sum(p * ln p)',
    'yule_k': '10000 * (sum(f^2) - N) / N^2',
    'simpson_d': 'sum(f * (f - 1)) / (N * (N - 1))',
    'brunet_w': 'N^((V - b)^(-a)), a = brunet_w_a, b = brunet_w_b',
    'hapax_ratio': 'V1 / V',
    'hapax_token_ratio': 'V1 / N',
    'vocd_d':
        ('D fitted by least squares to ttr = (D / n) * (sqrt(1 + 2 * n / D) - 1), on the '
         'mean ttr of random samples of n = vocd_sample_min … vocd_sample_max words; mean '
         'of vocd_num_runs runs'),
    'hdd': 'sum(1 - C(N - f, n) / C(N, n)) / n, n = hdd_sample_size, C = binomial coefficient',
    'msttr': 'mean(ttr(s)), s = each full, non-overlapping run of msttr_segment_size words',
    'noun_variation': 'distinct noun lemmas / lexical words',
    'verb_variation': 'distinct verb lemmas / verbs',
    'adj_variation': 'distinct adjective lemmas / lexical words',
    'adv_variation': 'distinct adverb lemmas / lexical words',
    'gpt2_surprisal':
        ('mean over words of -ln p(word | the words before it in the sentence), p from a Turkish '
         'GPT-2; model: ytu-ce-cosmos/turkish-gpt2 (revision 683453f); a word of several '
         'pieces = the sum over its pieces; each sentence starts after a line break; punctuation is '
         'seen by the model but not averaged'),
    'berturk_unpredictability':
        ('mean over words of -ln p(word | the rest of its sentence), p from BERTurk; model: '
         'dbmdz/bert-base-turkish-cased (revision b6e1de1); a word of several pieces = the sum over '
         'its pieces, each predicted with itself and the later pieces of the word hidden; '
         'punctuation is seen by the model but not averaged'),
    'wordfreq_mean':
        'mean wordfreq Zipf score of lexical-word lemmas (unlisted = 0); Turkish verbs are looked '
        'up as infinitives (gel → gelmek)',
    'wordfreq_rare_ratio':
        'lexical-word lemmas with Zipf score <= rare_word_max_zipf (3 by default) / lexical words; '
        'Turkish verbs are looked up as infinitives (gel → gelmek)',
    'lexical_density': '(NOUN + PROPN + VERB + ADJ + ADV) / all words, PUNCT and SYM excluded',
    # ── frequency_structure ─────────────────────────────────────
    'h_point':
        'r where f(r) = r; otherwise (f(r1) * r2 - f(r2) * r1) / (r2 - r1 + f(r1) - f(r2)), r1 = last '
        'r with f(r) > r, r2 = r1 + 1; V if f(r) > r at every rank',
    'vocab_richness_r1': '1 - (F(h) - h^2 / (2 * N))',
    'vocab_richness_r4': '1 - gini_coef',
    'repeat_rate': 'sum(p^2)',
    'rr_mcintosh': '(1 - sqrt(repeat_rate)) / (1 - 1 / sqrt(V))',
    'gini_coef': '(V + 1 - 2 * sum(r * f(r)) / N) / V',
    'curve_length': 'sum(sqrt((f(r) - f(r + 1))^2 + 1)), r = 1 … V - 1',
    'curve_length_r': '1 - L(h) / L, L(h) = sum over r = 1 … ceil(h) of sqrt((f(r) - f(r + 1))^2 + 1)',
    'lambda_pa': 'L * log10(N) / N',
    'adjusted_modulus': 'sqrt((f(1) / h)^2 + (V / h)^2) / log10(N)',
    'writers_view_alpha':
        'arccos(-((h - 1) * (f(1) - h) + (h - 1) * (V - h)) / (sqrt((h - 1)^2 + (f(1) - h)^2) * '
        'sqrt((h - 1)^2 + (V - h)^2))), in radians',
    'thematic_concentration': "sum(2 * (h - r') * f(r')) / (h * (h - 1) * f(1)), r' < h; h = h-point of the "
                              'lemma distribution',
    'secondary_thematic_concentration': "sum((2 * h - r') * f(r')) / (h * (2 * h - 1) * f(1)), r' <= 2 * h; "
                                        'h as in thematic_concentration',
    'zipf_exponent': 'abs(slope) of the least-squares fit ln f(r) ~ ln r',
    'zipf_r2': 'R^2 of the zipf_exponent fit',
    'zipf_mandelbrot_q':
        'q minimizing the residual of the least-squares fit ln f(r) ~ ln(r + q), q = 0, 0.1 … 10',
    'zipf_mandelbrot_s': 'abs(slope) of the fit ln f(r) ~ ln(r + zipf_mandelbrot_q)',
    'brevity_b':
        ('b in s(f) = a·f^(-b), fitted by least squares; s(f) = mean syllables of the word '
         'forms with frequency f; classes of 5 or fewer forms merged upwards'),
    'brevity_b_window':
        'mean(brevity_b(w)) over the windows where it is defined, w = each run of brevity_window '
        'consecutive syllabifiable words',
    # ── sentence ────────────────────────────────────────────────
    'sent_len_mean': 'mean words per sentence',
    'sent_count': 'sentences',
    'sent_len_char_mean': 'mean characters per sentence as written (whitespace runs = 1)',
    'short_sent_ratio': 'sentences with fewer than short_sent_threshold words / sentences',
    'long_sent_ratio': 'sentences with more than long_sent_threshold words / sentences',
    'sent_len_median': 'median words per sentence',
    'sent_len_std': 'sqrt(sum((x - mean(x))^2) / n), x = words in each sentence, n = sentences',
    'sent_len_iqr': 'Q3(x) - Q1(x), x = words in each sentence; quartiles by linear interpolation',
    'sent_len_entropy': 'Shannon entropy (nats) of the distribution of words per sentence',
    'question_sent_ratio': 'sentences whose final mark contains "?" / sentences',
    # ── paragraph ───────────────────────────────────────────────
    'para_count': 'paragraphs with at least 1 word (blank line = boundary)',
    'para_len_mean': 'mean words per paragraph (blank line = boundary)',
    'sents_per_para_mean': 'sentences / paragraphs (sent_count / para_count)',
    # ── pos ─────────────────────────────────────────────────────
    'pos_noun_ratio': 'tag count / words',
    'pos_propn_ratio': 'tag count / words',
    'pos_verb_ratio': 'tag count / words',
    'pos_adj_ratio': 'tag count / words',
    'pos_adv_ratio': 'tag count / words',
    'pos_det_ratio': 'tag count / words',
    'pos_adp_ratio': 'tag count / words',
    'pos_aux_ratio': 'tag count / words',
    'pos_cconj_ratio': 'tag count / words',
    'pos_sconj_ratio': 'tag count / words',
    'pos_num_ratio': 'tag count / words',
    'pos_intj_ratio': 'tag count / words',
    'pronoun_ratio': 'PRON / words',
    'verb_dist_mean': 'mean difference of VERB positions',
    'activity_ratio': 'VERB / (VERB + ADJ)',
    'posddev': 'sqrt(sum((x - mean(x))^2) / 12), x = each of the 12 pos_*_ratio values',
    'posdiv': 'mean(D_KL(P_s ‖ P_d)), P_s = POS shares of a sentence, P_d = POS shares of the text',
    # ── syntactic ───────────────────────────────────────────
    'arc_len_mean':
        'mean over sentences of mean abs(word position - head position), non-word tokens removed, '
        'root excluded',
    'parse_depth_mean':
        'mean over sentences of mean steps to the root, capped at max_parse_depth, non-word tokens '
        'removed, root excluded',
    'head_final_ratio':
        ('dependencies whose dependent comes before its head / all dependencies; root and '
         'non-word tokens left out'),
    'ov_ratio': 'objects before the word they depend on / objects',
    'subordinate_clauses_per_sent':
        ('dependencies marked csubj, ccomp, xcomp, advcl or acl (in English also csubjpass, relcl '
         'and pcomp) / sentences'),
    'coordinate_clauses_per_sent':
        'dependencies marked conj between two verbs (VERB or AUX) / sentences',
    'sentfinal_noun_ratio': 'sentences ending in X / sentences',
    'sentfinal_propn_ratio': 'sentences ending in X / sentences',
    'sentfinal_verb_ratio': 'sentences ending in X / sentences',
    'sentfinal_adj_ratio': 'sentences ending in X / sentences',
    'sentfinal_adv_ratio': 'sentences ending in X / sentences',
    'sentfinal_det_ratio': 'sentences ending in X / sentences',
    'sentfinal_adp_ratio': 'sentences ending in X / sentences',
    'sentfinal_intj_ratio': 'sentences ending in X / sentences',
    'sentfinal_cconj_ratio': 'sentences ending in X / sentences',
    'sentfinal_sconj_ratio': 'sentences ending in X / sentences',
    'sentfinal_num_ratio': 'sentences ending in X / sentences',
    'sentfinal_aux_ratio': 'sentences ending in X / sentences',
    'sentfinal_pron_ratio': 'sentences ending in X / sentences',
    'sentfinal_other_ratio': 'sentences ending in a tag outside the 13 / sentences',
    # ── morphological ───────────────────────────────────────────
    'surface_per_lemma': 'distinct (lemma, form) pairs / distinct lemmas, lowercased',
    'tense_past_ratio': 'words with Tense=X / words with any Tense',
    'tense_pres_ratio': 'words with Tense=X / words with any Tense',
    'tense_fut_ratio': 'words with Tense=X / words with any Tense',
    'aspect_perf_ratio': 'words with Aspect=X / words with any Aspect',
    'aspect_imp_ratio': 'words with Aspect=X / words with any Aspect',
    'aspect_prog_ratio': 'words with Aspect=X / words with any Aspect',
    'case_nom_ratio': 'words with Case=X / words with any Case',
    'case_acc_ratio': 'words with Case=X / words with any Case',
    'case_dat_ratio': 'words with Case=X / words with any Case',
    'case_loc_ratio': 'words with Case=X / words with any Case',
    'case_abl_ratio': 'words with Case=X / words with any Case',
    'case_gen_ratio': 'words with Case=X / words with any Case',
    'person_1_ratio': 'words with Person=X / words with any Person',
    'person_2_ratio': 'words with Person=X / words with any Person',
    'person_3_ratio': 'words with Person=X / words with any Person',
    'number_sing_ratio': 'words with Number=X / words with any Number',
    'number_plur_ratio': 'words with Number=X / words with any Number',
    'voice_pass_ratio': 'VERB with Voice=Pass / VERB',
    # ── morphological_akana ────────────────────────────────────
    'akana_agglutination_depth': 'visible suffixes / analyzed words',
    'akana_suffix_char_length_ratio': 'suffix letters / word letters',
    'akana_suffix_bigram_entropy': 'Shannon entropy (nats) of within-word visible suffix pairs',
    'akana_derivational_suffix_ratio': 'derivational / visible suffixes',
    'akana_no_derivation_ratio': 'words with no visible derivational suffix / analyzed words',
    'akana_no_inflection_ratio': 'words with no visible inflectional suffix / analyzed words',
    'akana_suffix_0_ratio': 'words with no visible suffix / analyzed words',
    'akana_suffix_1_ratio': 'words with 1 visible suffix / analyzed words',
    'akana_suffix_2_ratio': 'words with 2 visible suffixes / analyzed words',
    'akana_suffix_3plus_ratio': 'words with 3 or more visible suffixes / analyzed words',
    'akana_verb_suffix_diversity':
        'mean distinct visible suffix tags over verb_suffix_num_samples random samples of '
        'verb_suffix_window verbs (no repeats within a sample)',
    'akana_tense_past_def_ratio': 'verbs whose last tense tag is X / verbs',
    'akana_tense_past_nar_ratio': 'verbs whose last tense tag is X / verbs',
    'akana_tense_present_ratio': 'verbs whose last tense tag is X / verbs',
    'akana_tense_aorist_ratio': 'verbs whose last tense tag is Aor / verbs',
    'akana_tense_prog_ratio': 'verbs whose last tense tag is Prog1 or Prog2 / verbs',
    'akana_tense_future_ratio': 'verbs whose last tense tag is X / verbs',
    'akana_negation_ratio': 'verbs with Neg or Unable / verbs',
    'akana_passive_ratio': 'verbs with Pass / verbs',
    'akana_plural_ratio': 'words with A3pl on a non-verb part / analyzed words',
    'akana_case_acc_ratio': 'words with X / analyzed words',
    'akana_case_dat_ratio': 'words with X / analyzed words',
    'akana_case_loc_ratio': 'words with X / analyzed words',
    'akana_case_abl_ratio': 'words with X / analyzed words',
    'akana_case_gen_ratio': 'words with X / analyzed words',
    'akana_case_ins_ratio': 'words with X / analyzed words',
    'akana_conditional_suffix_ratio': 'verbs with Cond / verbs',
    'akana_causative_suffix_ratio': 'verbs with Caus / verbs',
    'akana_modal_possibility_ratio': 'verbs with Able or Unable / verbs',
    'akana_modal_necessity_ratio': 'verbs with Neces / verbs',
    'akana_question_particle_ratio': 'words with root Ques / analyzed words',
    'akana_full_reduplication_ratio':
        ('full reduplications / words; '
         'the two words are neighbors in a sentence with only a space between them; '
         'counted: both words have the same lowercased form (yavaş yavaş); '
         'counted: the second word adds suffixes to the first (el ele) and Akana gives both the '
         'first as a noun, adjective, adverb, pronoun or Dup lemma. The last consonant of the '
         'first may soften in the second (soluk soluğa). Such a pair is left out when Akana gives '
         'the first word a conjunction analysis, or a number analysis but no noun analysis '
         '(de deniz, bir birim); '
         'a run of the same word counts once; '
         'not counted: pairs with a word of length 1 or a number; '
         'not counted: both words suffixed (günden güne), written as one word (birbiri), '
         'güzel mi güzel, çatır çutur'),
    'akana_m_reduplication_ratio':
        ('m-reduplications / words; '
         'the two words are neighbors in a sentence with only a space between them; '
         'counted: the second word is the first with m in place of its first consonant '
         '(kitap mitap) or with m added before its first vowel (ev mev); '
         'not counted: the first word begins with m; '
         'not counted: the second word is of length 1 or 2 (bu mu); '
         'not counted: Akana analyzes the second word as the question particle (duydu muydu); '
         'not counted: the second word begins with a capital (Çetin Metin), unless both words are '
         'all capitals'),
    'akana_partial_reduplication_ratio':
        ('partially reduplicated words / words; '
         'form of the word: first consonant (if any) + first vowel + p, m, s or r + base '
         '(bembeyaz, upuzun); '
         'before the base, p may be followed by a/e (sapasağlam) and r by ıl/il/ul/ül or am/em '
         '(çırılçıplak); '
         'Akana analyzes the base as an underived adjective or adverb'),
    'akana_possessive_ratio': 'words with P1sg, P2sg, P3sg, P1pl, P2pl or P3pl / analyzed words',
    'akana_mood_imp_ratio': 'verbs with Imp / verbs',
    'akana_mood_opt_ratio': 'verbs with Opt / verbs',
    # ── phonological ────────────────────────────────────────────────
    'vowel_ratio': 'vowels / alphabet letters',
    'front_vowel_ratio': 'front vowels / vowels (front + back = 1)',
    'back_vowel_ratio': 'back vowels / vowels (front + back = 1)',
    'vowel_count': 'vowels among the alphabet letters',
    'consonant_count': 'alphabet letters that are not vowels',
    'consonant_ratio': 'consonants / alphabet letters (vowel_ratio + consonant_ratio = 1)',
    'harmony_fronting_ratio':
        'words whose vowels are all front or all back / words with 2+ vowels',
    'harmony_rounding_ratio':
        ('words that follow rounding harmony / words with 2+ vowels; after an unrounded '
         'vowel comes an unrounded one, after a rounded vowel a close rounded or an open '
         'unrounded one'),
    'syllable_count': 'sum of syllables over syllabifiable words',
    'syllable_mean': 'mean syllables per syllabifiable word',
    'syllable_1_ratio': 'words with 1 syllable / syllabifiable words',
    'syllable_2_ratio': 'words with 2 syllables / syllabifiable words',
    'syllable_3_ratio': 'words with 3 syllables / syllabifiable words',
    'syllable_4_ratio': 'words with 4 syllables / syllabifiable words',
    'syllable_5_ratio': 'words with 5 syllables / syllabifiable words',
    'syllable_6plus_ratio': 'words with 6 or more syllables / syllabifiable words',
    'sent_syllable_mean': 'mean syllables per sentence',
    'open_syllable_ratio': 'syllables ending in a vowel / syllables',
    'closed_syllable_ratio': 'syllables ending in a consonant / syllables',
    # ── readability ─────────────────────────────────────────────
    'bezirci_yilmaz':
        'sqrt(words / sentences * (0.84 * H3 + 1.5 * H4 + 3.5 * H5 + 26.25 * H6)), Hk = words of k '
        'syllables per sentence, H6 = 6 or more',
    'bezirci_h3': 'words of 3 syllables / sentences',
    'bezirci_h4': 'words of 4 syllables / sentences',
    'bezirci_h5': 'words of 5 syllables / sentences',
    'bezirci_h6': 'words of 6 or more syllables / sentences',
    'atesman': '198.825 - 40.175 * syllables/word - 2.610 * words/sentence',
    'cetinkaya_uzun':
        '118.823 - 25.987 * syllables/word - 0.971 * words/sentence; ": ( )" end sentences',
    'dagdeviren_kucuktepe':
        '100 - 100 * X4 * (5 * X3 + 2 * X2 + X1) / 8; X1 = 1.57 * types / words, '
        'X2 = sin(1.57 * words / 275), X3 = sin(1.57 * (words / sentence) / 11), '
        'X4 = sin(1.57 * (syllables / word)^2 / 9)',
    'flesch_reading_ease': '206.835 - 1.015 * words/sentence - 84.6 * syllables/word',
    'flesch_kincaid_grade': '0.39 * words/sentence + 11.8 * syllables/word - 15.59',
    'smog': '3.1291 + 1.0430 * sqrt(polysyllables * 30 / sentences)',
    'ari': '4.71 * strokes/word + 0.5 * words/sentence - 21.43',
    'coleman_liau': '0.0588 * 100 * letters / n - 0.296 * 100 * sentences / N - 15.8, '
                    'n = words with a letter and no digit',
    'lix': 'words/sentence + 100 * long words/words, long = 7+ letters',
    'rix': 'long words / sentences, long = 7+ characters without hyphens, punctuation and '
           'brackets; 2 decimals',
    'polysyllabic_word_ratio': '3+ syllable words / syllabifiable words',
    'long_word_ratio': 'long words / words, long = long_word_min_letters+ letters (7 by default)',
    'kalyoncu_kl':
        ("100 * words not in Kalyoncu's list / words; "
         'a word is in the list if its form, stem or infinitive is; '
         'also in the list: a word that begins with a listed stem of any of its Akana analyses '
         '(simitçi → simit); '
         'also in the list: the reduplicated form of a listed adjective or adverb '
         '(büsbüyük → büyük); '
         'proper nouns and numbers count as in the list; circumflexes ignored'),
    'kalyoncu_ttr':
        '100 * stems occurring once / words; texts longer than kalyoncu_ttr_window: mean over '
        'moving windows (step 1)',
    'kalyoncu_kco': '100 * sentences with a verbal or with 2+ verbs / sentences',
    'kalyoncu_yco': '10 * verbals / sentences',
    'kalyoncu_ocu': 'words / sentences; a number counts as the words it is read as',
    'kalyoncu_k1':
        '-29.829 + 0.508 * kalyoncu_kl + 1.191 * kalyoncu_ttr + 0.733 * kalyoncu_kco - 0.66 * '
        'kalyoncu_ocu',
    'kalyoncu_k2': '25.457 + 0.877 * kalyoncu_kl + 0.668 * kalyoncu_ttr + 0.333 * kalyoncu_ocu',
    'kalyoncu_k3': '25.153 + 0.834 * kalyoncu_kl + 0.686 * kalyoncu_ttr + 0.226 * kalyoncu_yco',
    'kalyoncu_k4': '43.368 + 1.008 * kalyoncu_kl + 0.624 * kalyoncu_ocu',
    # ── cohesion ────────────────────────────────────────────────
    'tfidf_similarity':
        ("mean of cos(v_i, v_i+1) over neighboring sentences, v = TF-IDF vector of a sentence's "
         'lemmas; lemmas are lowercase, of 2 or more characters, stop words kept; each sentence is '
         'a document: tf = count, idf = ln((1 + n) / (1 + df)) + 1, where n = number of sentences '
         'and df = number of sentences with the lemma; vectors are L2-normalised'),
    'berturk_similarity':
        ('mean of cos(c_i, c_i+1) over neighboring sentences, c = BERTurk [CLS] vector of a '
         'sentence; model: dbmdz/bert-base-turkish-cased (revision b6e1de1), last layer; input: '
         "the sentence's lemmas with its punctuation in place, at most 512 word pieces"),
    'kalyoncu_coherence':
        '12.318 + 25.386 * tfidf_similarity - 9.651 * berturk_similarity (unrounded inputs)',
    # ── entities ────────────────────────────────────────────────
    'entity_density':
        '(person + place + organization names) / words; a name of several words counts once',
    'entity_person_density': 'person names / words',
    'entity_place_density': 'place names / words',
    'entity_org_density': 'organization names / words',
    'entity_variety_window':
        ('mean over windows of (different names in the window / entity_window); a window is '
         'entity_window consecutive words and moves one word at a time; a name is in the window '
         'that has its first word; names are compared lowercased, type ignored; in '
         "English a leading 'the' and a final 's are dropped for the comparison"),
    # ── punctuation ─────────────────────────────────────────────
    'digit_ratio': 'digits / characters',
    'punct_comma_ratio': 'marks of this type / all marks',
    'punct_period_ratio': 'marks of this type / all marks',
    'punct_semicolon_ratio': 'marks of this type / all marks',
    'punct_exclamation_ratio': 'marks of this type / all marks',
    'punct_colon_ratio': 'marks of this type / all marks',
    'punct_dash_ratio': 'marks of this type / all marks',
    'punct_ellipsis_ratio': 'marks of this type / all marks',
    'punct_paren_ratio': 'marks of this type / all marks',
    'punct_quote_ratio': 'marks of this type / all marks',
    'punct_question_ratio': 'marks of this type / all marks',
    'punct_char_ratio': 'marks / characters',
    'punct_entropy': '-sum(p * ln p), p = share of each of the 10 mark types',
    'consecutive_punct_ratio': 'adjacent marks / marks',
    'char_count': 'characters, whitespace and line breaks included',
    'punct_count': 'marks of the 10 mark types',
    'whitespace_ratio': 'whitespace / characters',
    'punct_variety': 'distinct mark types',
    'uppercase_ratio': 'words whose first letter is upper case / words with a letter',
    'all_caps_word_ratio': 'words with 2+ letters, all upper case / words with a letter',
    'emoji_count': 'emoji shown as pictures; one per grapheme cluster',
    'emoji_ratio': 'emoji / words',
    'emoji_variety': 'distinct emoji, skin tone ignored',
    # ── chars (dinamik grup) ───────────────────────────────────────
    'chars': 'letter count / the 32 letters',
    # ── custom_ngrams (dinamik grup) ───────────────────────────────
    'custom_ngrams':
        ('count of each given n-gram within sentences, overlaps included; an all-caps item '
         'matches a POS tag (NOUN) or a lemma (EV), and GAZETE+ also matches derived words '
         '(gazeteci)'),
}

# Anahtar → ölçüm şartı. Sağlanmazsa değer NaN (K4).
FEATURE_REQUIRES: dict[str, str] = {
    # ── lexical ─────────────────────────────────────────────────
    'lemma_type_count': 'at least 1 word',
    'word_count': 'non-empty text (0 when it has no words)',
    'type_count': 'non-empty text (0 when it has no words)',
    'hapax_count': 'non-empty text (0 when it has no words)',
    'dislegomena_count': 'non-empty text (0 when it has no words)',
    'word_len_mean': 'at least 1 word',
    'word_letter_mean': 'at least 1 word with a letter and no digit',
    'ttr': 'at least 1 word',
    'mattr': 'at least 100 words (2 x mattr_window)',
    'herdan_c': 'at least 2 words',
    'sichel_s': 'at least 1 word',
    'mtld': 'at least 100 words (mtld_min_tokens) with some repetition',
    'dugast_u': 'at least 2 words, at least one repeated',
    'guiraud_r': 'at least 1 word',
    'cttr': 'at least 1 word',
    'summer_s': 'at least 3 words and 2 distinct words',
    'maas_a2': 'at least 2 words',
    'herdan_vm': 'at least 1 word',
    'honore_r': 'at least 1 word occurring more than once',
    'heaps_beta': 'at least 20 words (heaps_points)',
    'heaps_k': 'at least 20 words (heaps_points)',
    'heaps_r2': 'at least 20 words (heaps_points), with new words after the first point',
    'entropy': 'at least 1 word',
    'yule_k': 'at least 1 word',
    'simpson_d': 'at least 2 words',
    'brunet_w': 'more than brunet_w_b distinct words (21 by default)',
    'hapax_ratio': 'at least 1 word',
    'hapax_token_ratio': 'at least 1 word',
    'vocd_d': 'at least 50 words (vocd_min_tokens, vocd_sample_max)',
    'hdd': 'at least 42 words (hdd_sample_size)',
    'msttr': 'at least 100 words (msttr_segment_size)',
    'noun_variation': 'at least 1 lexical word (NOUN, PROPN, VERB, ADJ, ADV)',
    'verb_variation': 'at least 1 verb',
    'adj_variation': 'at least 1 lexical word',
    'adv_variation': 'at least 1 lexical word',
    'wordfreq_mean': 'at least 1 lexical word; wordfreq installed',
    'gpt2_surprisal': ('at least 1 word; FeatureParams.gpt2_surprisal True (off by default because it '
                       'is slow); torch and transformers installed and the GPT-2 model downloaded '
                       'once (Getting started)'),
    'berturk_unpredictability': ('at least 1 word; FeatureParams.berturk_unpredictability True (off '
                                 'by default because it is slow); torch and transformers installed '
                                 'and the BERTurk model downloaded once (Getting started)'),
    'wordfreq_rare_ratio': 'at least 1 lexical word; wordfreq installed',
    'lexical_density': 'at least 1 word',
    # ── frequency_structure ─────────────────────────────────────
    'h_point': 'at least 1 word',
    'vocab_richness_r1': 'at least 1 word',
    'vocab_richness_r4': 'at least 1 word',
    'repeat_rate': 'at least 1 word',
    'rr_mcintosh': 'at least 2 types',
    'gini_coef': 'at least 1 word',
    'curve_length': 'at least 1 word',
    'curve_length_r': 'at least 2 types',
    'lambda_pa': 'at least 1 word',
    'adjusted_modulus': 'at least 2 words',
    'writers_view_alpha': 'at least 1 word; undefined when the h-point meets a curve end',
    'thematic_concentration': 'at least 2 types, one of them repeated',
    'secondary_thematic_concentration': 'at least 1 word',
    'zipf_exponent': 'at least 10 distinct words',
    'zipf_r2': 'at least 10 distinct words, not all equally frequent',
    'zipf_mandelbrot_q': 'at least 10 distinct words',
    'zipf_mandelbrot_s': 'at least 10 distinct words',
    'brevity_b':
        'at least 500 syllabifiable words (brevity_window) and 3 frequency classes after merging',
    'brevity_b_window':
        'at least 500 syllabifiable words (brevity_window) and 3 frequency classes after merging',
    # ── sentence ────────────────────────────────────────────────
    'sent_len_mean': 'at least 1 sentence',
    'sent_count': 'at least 1 sentence',
    'sent_len_char_mean': 'at least 1 sentence',
    'short_sent_ratio': 'at least 1 sentence',
    'long_sent_ratio': 'at least 1 sentence',
    'sent_len_median': 'at least 1 sentence',
    'sent_len_std': 'at least 2 sentences',
    'sent_len_iqr': 'at least 2 sentences',
    'sent_len_entropy': 'at least 2 sentences',
    'question_sent_ratio': 'at least 1 sentence',
    # ── paragraph ───────────────────────────────────────────────
    'para_count': 'at least 1 paragraph with a word',
    'para_len_mean': 'at least 1 paragraph with a word',
    'sents_per_para_mean': 'at least 1 sentence',
    # ── pos ─────────────────────────────────────────────────────
    'pos_noun_ratio': 'at least 1 word',
    'pos_propn_ratio': 'at least 1 word',
    'pos_verb_ratio': 'at least 1 word',
    'pos_adj_ratio': 'at least 1 word',
    'pos_adv_ratio': 'at least 1 word',
    'pos_det_ratio': 'at least 1 word',
    'pos_adp_ratio': 'at least 1 word',
    'pos_aux_ratio': 'at least 1 word',
    'pos_cconj_ratio': 'at least 1 word',
    'pos_sconj_ratio': 'at least 1 word',
    'pos_num_ratio': 'at least 1 word',
    'pos_intj_ratio': 'at least 1 word',
    'pronoun_ratio': 'at least 1 word',
    'verb_dist_mean': 'at least 2 verbs',
    'activity_ratio': 'at least 1 verb or adjective',
    'posddev': 'at least 1 word',
    'posdiv': 'at least 1 word',
    # ── syntactic ───────────────────────────────────────────
    'arc_len_mean': 'at least 1 sentence with 2 words',
    'parse_depth_mean': 'at least 1 sentence with 2 words',
    'head_final_ratio': 'at least 1 sentence with 2 words',
    'ov_ratio': 'at least 1 object',
    'subordinate_clauses_per_sent': 'at least 1 sentence with a word',
    'coordinate_clauses_per_sent': 'at least 1 sentence with a word',
    'sentfinal_noun_ratio': 'at least 1 sentence with a word',
    'sentfinal_propn_ratio': 'at least 1 sentence with a word',
    'sentfinal_verb_ratio': 'at least 1 sentence with a word',
    'sentfinal_adj_ratio': 'at least 1 sentence with a word',
    'sentfinal_adv_ratio': 'at least 1 sentence with a word',
    'sentfinal_det_ratio': 'at least 1 sentence with a word',
    'sentfinal_adp_ratio': 'at least 1 sentence with a word',
    'sentfinal_intj_ratio': 'at least 1 sentence with a word',
    'sentfinal_cconj_ratio': 'at least 1 sentence with a word',
    'sentfinal_sconj_ratio': 'at least 1 sentence with a word',
    'sentfinal_num_ratio': 'at least 1 sentence with a word',
    'sentfinal_aux_ratio': 'at least 1 sentence with a word',
    'sentfinal_pron_ratio': 'at least 1 sentence with a word',
    'sentfinal_other_ratio': 'at least 1 sentence with a word',
    # ── morphological ───────────────────────────────────────────
    'surface_per_lemma': 'at least 1 word',
    'tense_past_ratio': 'at least 1 word with a Tense tag',
    'tense_pres_ratio': 'at least 1 word with a Tense tag',
    'tense_fut_ratio': 'at least 1 word with a Tense tag',
    'aspect_perf_ratio': 'at least 1 word with an Aspect tag',
    'aspect_imp_ratio': 'at least 1 word with an Aspect tag',
    'aspect_prog_ratio': 'at least 1 word with an Aspect tag',
    'case_nom_ratio': 'at least 1 word with a Case tag',
    'case_acc_ratio': 'at least 1 word with a Case tag',
    'case_dat_ratio': 'at least 1 word with a Case tag',
    'case_loc_ratio': 'at least 1 word with a Case tag',
    'case_abl_ratio': 'at least 1 word with a Case tag',
    'case_gen_ratio': 'at least 1 word with a Case tag',
    'person_1_ratio': 'at least 1 word with a Person tag',
    'person_2_ratio': 'at least 1 word with a Person tag',
    'person_3_ratio': 'at least 1 word with a Person tag',
    'number_sing_ratio': 'at least 1 word with a Number tag',
    'number_plur_ratio': 'at least 1 word with a Number tag',
    'voice_pass_ratio': 'at least 1 verb',
    # ── morphological_akana ────────────────────────────────────
    'akana_agglutination_depth': 'at least 1 analyzed word',
    'akana_suffix_char_length_ratio': 'at least 1 analyzed word',
    'akana_suffix_bigram_entropy': 'at least 1 word with 2 visible suffixes',
    'akana_derivational_suffix_ratio': 'at least 1 visible suffix',
    'akana_no_derivation_ratio': 'at least 1 analyzed word',
    'akana_no_inflection_ratio': 'at least 1 analyzed word',
    'akana_suffix_0_ratio': 'at least 1 analyzed word',
    'akana_suffix_1_ratio': 'at least 1 analyzed word',
    'akana_suffix_2_ratio': 'at least 1 analyzed word',
    'akana_suffix_3plus_ratio': 'at least 1 analyzed word',
    'akana_verb_suffix_diversity': 'at least 10 verbs (verb_suffix_window)',
    'akana_tense_past_def_ratio': 'at least 1 verb',
    'akana_tense_past_nar_ratio': 'at least 1 verb',
    'akana_tense_present_ratio': 'at least 1 verb',
    'akana_tense_aorist_ratio': 'at least 1 verb',
    'akana_tense_prog_ratio': 'at least 1 verb',
    'akana_tense_future_ratio': 'at least 1 verb',
    'akana_negation_ratio': 'at least 1 verb',
    'akana_passive_ratio': 'at least 1 verb',
    'akana_plural_ratio': 'at least 1 analyzed word',
    'akana_case_acc_ratio': 'at least 1 analyzed word',
    'akana_case_dat_ratio': 'at least 1 analyzed word',
    'akana_case_loc_ratio': 'at least 1 analyzed word',
    'akana_case_abl_ratio': 'at least 1 analyzed word',
    'akana_case_gen_ratio': 'at least 1 analyzed word',
    'akana_case_ins_ratio': 'at least 1 analyzed word',
    'akana_conditional_suffix_ratio': 'at least 1 verb',
    'akana_causative_suffix_ratio': 'at least 1 verb',
    'akana_modal_possibility_ratio': 'at least 1 verb',
    'akana_modal_necessity_ratio': 'at least 1 verb',
    'akana_question_particle_ratio': 'at least 1 analyzed word',
    'akana_full_reduplication_ratio': 'at least 1 word; Akana',
    'akana_partial_reduplication_ratio': 'at least 1 word; Akana',
    'akana_m_reduplication_ratio': 'at least 1 word; Akana',
    'akana_possessive_ratio': 'at least 1 analyzed word',
    'akana_mood_imp_ratio': 'at least 1 verb',
    'akana_mood_opt_ratio': 'at least 1 verb',
    # ── phonological ────────────────────────────────────────────────
    'vowel_ratio': 'at least 1 alphabet letter',
    'front_vowel_ratio': 'at least 1 vowel',
    'back_vowel_ratio': 'at least 1 vowel',
    'vowel_count': 'non-empty text (0 when it has no alphabet letters)',
    'consonant_count': 'non-empty text (0 when it has no alphabet letters)',
    'consonant_ratio': 'at least 1 alphabet letter',
    'harmony_fronting_ratio': 'at least 1 word with 2 vowels',
    'harmony_rounding_ratio': 'at least 1 word with 2 vowels',
    'syllable_count': 'non-empty text (0 when it has no syllabifiable words)',
    'syllable_mean': 'at least 1 syllabifiable word',
    'syllable_1_ratio': 'at least 1 syllabifiable word',
    'syllable_2_ratio': 'at least 1 syllabifiable word',
    'syllable_3_ratio': 'at least 1 syllabifiable word',
    'syllable_4_ratio': 'at least 1 syllabifiable word',
    'syllable_5_ratio': 'at least 1 syllabifiable word',
    'syllable_6plus_ratio': 'at least 1 syllabifiable word',
    'sent_syllable_mean': 'at least 1 sentence with a syllabifiable word',
    'open_syllable_ratio': 'at least 1 word with a vowel',
    'closed_syllable_ratio': 'at least 1 word with a vowel',
    # ── readability ─────────────────────────────────────────────
    'bezirci_yilmaz': 'at least 1 syllabifiable word',
    **dict.fromkeys(('bezirci_h3', 'bezirci_h4', 'bezirci_h5', 'bezirci_h6'),
                    'at least 1 syllabifiable word'),
    'atesman': 'at least 1 syllabifiable word',
    'cetinkaya_uzun': 'at least 1 syllabifiable word',
    'dagdeviren_kucuktepe': ('at least 1 syllabifiable word; at most 275 words, 11 words per '
                             'sentence and 3 syllables per word'),
    'flesch_reading_ease': 'at least 1 syllabifiable word',
    'flesch_kincaid_grade': 'at least 1 syllabifiable word',
    'smog': 'at least 30 sentences and 1 syllabifiable word',
    'ari': 'at least 1 word',
    'coleman_liau': 'at least 1 word with a letter and no digit',
    'lix': 'at least 1 word',
    'rix': 'at least 1 word',
    'polysyllabic_word_ratio': 'at least 1 syllabifiable word',
    'long_word_ratio': 'at least 1 word',
    'kalyoncu_kl': 'at least 1 word; Akana',
    'kalyoncu_ttr': 'at least 1 word; Akana',
    'kalyoncu_kco': 'at least 1 sentence; Akana',
    'kalyoncu_yco': 'at least 1 sentence; Akana',
    'kalyoncu_ocu': 'at least 1 sentence',
    'kalyoncu_k1': 'all four components',
    'kalyoncu_k2': 'all three components',
    'kalyoncu_k3': 'all three components',
    'kalyoncu_k4': 'both components',
    # ── cohesion ────────────────────────────────────────────────
    'tfidf_similarity': 'at least 2 sentences with words',
    'berturk_similarity': ('at least 2 sentences with words; torch and transformers installed and '
                           'the BERTurk model downloaded once (Getting started); '
                           'FeatureParams.berturk True (off by default)'),
    'kalyoncu_coherence': 'both components',
    # ── entities ────────────────────────────────────────────────
    **dict.fromkeys(('entity_density', 'entity_person_density', 'entity_place_density',
                     'entity_org_density'), 'at least 1 word'),
    'entity_variety_window': 'at least 200 words (2 x entity_window)',
    # ── punctuation ─────────────────────────────────────────────
    'digit_ratio': 'non-empty text',
    'punct_comma_ratio': 'at least 1 punctuation mark',
    'punct_period_ratio': 'at least 1 punctuation mark',
    'punct_semicolon_ratio': 'at least 1 punctuation mark',
    'punct_exclamation_ratio': 'at least 1 punctuation mark',
    'punct_colon_ratio': 'at least 1 punctuation mark',
    'punct_dash_ratio': 'at least 1 punctuation mark',
    'punct_ellipsis_ratio': 'at least 1 punctuation mark',
    'punct_paren_ratio': 'at least 1 punctuation mark',
    'punct_quote_ratio': 'at least 1 punctuation mark',
    'punct_question_ratio': 'at least 1 punctuation mark',
    'punct_char_ratio': 'non-empty text',
    'punct_entropy': 'at least 1 punctuation mark',
    'consecutive_punct_ratio': 'at least 1 punctuation mark',
    'char_count': 'non-empty text',
    'punct_count': 'non-empty text',
    'whitespace_ratio': 'non-empty text',
    'punct_variety': 'non-empty text',
    'uppercase_ratio': 'at least 1 word with a letter',
    'all_caps_word_ratio': 'at least 1 word with a letter',
    'emoji_count': 'non-empty text',
    'emoji_ratio': 'at least 1 word',
    'emoji_variety': 'non-empty text',
    # ── chars (dinamik grup) ───────────────────────────────────────
    'chars': 'at least 1 of the 32 letters',
    # ── custom_ngrams (dinamik grup) ───────────────────────────────
    'custom_ngrams': 'non-empty text (0 when the phrase is longer than every sentence)',
}

# Anahtar → literatür künyesi. Burada olmayan anahtarın künyesi YOKTUR;
# uydurma kaynak yazmak yerine describe_feature None döndürür.
FEATURE_CITATIONS: dict[str, str] = {
    # ── lexical ─────────────────────────────────────────────
    'ttr': 'Malvern et al. (2004); QUITA §6.1.1',
    'mattr':
        ('Covington & McFall (2010), who recommend a window of 500 (p.97); the default '
         'here is 50, so that texts of 100+ words can be measured'),
    'herdan_c':
        'Herdan (1964) p.147, eq. (15.8), log V = C log N; pp.73–74 count the inflected forms of a '
        'word as one word, this library counts surface forms',
    'sichel_s':
        'Tweedie & Baayen (1998) p.329, eq. (12); they cite Sichel (1975), but the ratio does not '
        'appear in that article',
    'mtld':
        ('McCarthy (2005) abstract, p.vii (the body could not be obtained); procedure as '
         'in McCarthy & Jarvis (2010) pp.384–385'),
    'dugast_u':
        ('Dugast (1978) p.32, note 3, U = n² / (n − v) with n = log N, v = log V; the '
         'division sign is missing in print'),
    'guiraud_r':
        'Guiraud (1954) p.53, alternative form (all word types), as cited in Daller '
        '(2010); his actual law is V/√(2N), content words only',
    'cttr':
        'Carroll (1964) p.54, the number of different words divided by the square root of twice '
        'the number of words',
    'summer_s':
        ('Somers (1966), as cited in Torruella & Capsada (2013) p.448, named "Summer" '
         "there; the natural logarithm is this library's choice"),
    'maas_a2':
        'Maas (1972), as cited in Tweedie & Baayen (1998) p.327, eq. (7); natural logarithm, '
        'which reproduces the values in Torruella & Capsada (2013) Table 1',
    'herdan_vm': 'Herdan (1955), as cited in Tweedie & Baayen (1998) p.330, eq. (18)',
    'honore_r': 'Honoré (1979), as cited in Tweedie & Baayen (1998) p.329, eq. (11)',
    'heaps_beta':
        'Heaps (1978) p.207, eq. (7.12)–(7.13); measured at 20 equally spaced points '
        'through the text as in Tweedie & Baayen (1998) p.333',
    'heaps_k':
        'Heaps (1978) p.207, eq. (7.12)–(7.13), where k and β are "constants that depend on '
        'the particular text"',
    'heaps_r2': 'Heaps (1978) p.207, eq. (7.13)',
    # Shannon entropisi beş anahtarda kullanılıyor. Formülün kaynağı hepsinde
    # aynı (Shannon 1948); ayrıldıkları yer formülün NEYE uygulandığı. Künye
    # bunu tek tek söylüyor — "Shannon (1948)" deyip bırakmak, dağılımın
    # seçimini de Shannon'a mal ederdi (2026-09-23, Efe).
    'entropy':
        'Shannon (1948) p.393, Theorem 2',
    'punct_entropy':
        'Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of '
        "punctuation types is this library's own decision",
    # Flesch (1948) p.223, element (1); earlier use: Sherman (1888), Yule (1939) — not read,
    # so not cited (K10, 2026-10-07, Efe).
    'sent_len_mean': 'Flesch (1948) p.223, element (1) "Average Sentence Length in Words"',
    'short_sent_ratio':
        ("This library's threshold calibration (docs/threshold-calibration.md): TR 5, EN "
         '9, mean of the 15th percentiles of three genres'),
    'long_sent_ratio':
        ("This library's threshold calibration (docs/threshold-calibration.md): TR 21, EN "
         '33, mean of the 85th percentiles of three genres'),
    'sent_len_entropy':
        'Shannon (1948) Theorem 2 — the entropy formula; applying it to the distribution of '
        "sentence lengths is this library's own decision",
    'yule_k':
        ('Yule (1944) p.53, eq. (3.22), for one word class (p.3) with inflected forms '
         'together (p.33); this library counts surface forms of all words'),
    'simpson_d':
        'Simpson (1949) p.688, l = Σn(n − 1) / N(N − 1), the chance that two individuals chosen '
        'at random belong to the same group',
    'brunet_w':
        'Brunet (1978) p.65 (with b), p.49 (b = 0); Brunet counts V in lemmas (p.53), this '
        'library in surface forms',
    'hapax_token_ratio': 'QUITA §6.1.6',
    'vocd_d':
        'Malvern et al. (2004) pp.56–57; procedure from McCarthy & Jarvis (2010) p.383',
    'hdd':
        ('McCarthy & Jarvis (2007) pp.465–466; name and 42-word sample from McCarthy & '
         'Jarvis (2010) p.383, a sum (0–42), divided by 42 here'),
    'msttr':
        'Johnson (1944) p.2, the mean segmental TTR: segments of, say, 100 words, the TTR of each '
        'segment averaged',
    'noun_variation': 'Lu (2012) Table 2',
    'verb_variation': 'Lu (2012) Table 2',
    'adj_variation': 'Lu (2012) Table 2',
    'adv_variation': 'Lu (2012) Table 2',
    'wordfreq_mean': 'van Heuven et al. (2014) p.1179 (Zipf scale)',
    'gpt2_surprisal':
        ('Keleş & Dinçtopal Deniz (2025) p.221, eqs. (1)-(2); here the mean over the words of the '
         'text; model: Kesgin et al. (2024), GPT-2-Base of the source'),
    'berturk_unpredictability':
        ('Salazar et al. (2020) p.2700 (pseudo-log-likelihood); Kauf & Ivanova (2023) pp.2-3 '
         '(PLL-word-l2r, words of several pieces); here the negative mean per word; as a '
         'readability measure: Martinc et al. (2021) pp.163-164; model: Schweter (2020)'),
    'wordfreq_rare_ratio':
        'van Heuven et al. (2014) Table 1 (Zipf ≤ 3 = low frequency; the default of '
        'rare_word_max_zipf)',
    'lexical_density':
        ('Lu (2012) p.192; Lu counts only adverbs derived from adjectives, this library '
         'counts all adverbs'),
    # ── frequency_structure ─────────────────────────────────
    'h_point': 'QUITA §6.1.2; Popescu & Altmann (2006)',
    'vocab_richness_r1': 'Popescu et al. (2009) p.33, eq. 3.9',
    'vocab_richness_r4': 'Popescu et al. (2009) eq. 3.24',
    'repeat_rate': 'QUITA §6.1.4',
    'rr_mcintosh': 'QUITA §6.1.5',
    'gini_coef': 'QUITA §6.1.8',
    'curve_length': 'QUITA §6.1.10',
    'curve_length_r': 'QUITA §6.1.11',
    'lambda_pa': 'QUITA §6.1.7, eq. (6.13); Popescu, Čech & Altmann (2011) p.13',
    'adjusted_modulus': 'QUITA §6.1.13, eq. (6.29); Popescu, Čech & Altmann (2011) p.4, eq. (1.6)',
    'writers_view_alpha': 'Popescu, Mačutek & Altmann (2009) eq. 4.5',
    # Lemma, kendi h-point'iyle (2026-12-17, Efe): QUITA'nın örnekleri sözcük biçimiyle, bilinçli ayrılma.
    'thematic_concentration':
        ('QUITA §6.2.5, lexical words pp.50–51; counted on lemmas, as in Čech, Popescu & '
         'Altmann (2013) p.4 and Čech, Garabík & Altmann (2015) p.218'),
    'secondary_thematic_concentration': 'QUITA §6.2.6; thematic words and lemmas as in '
                                        'thematic_concentration',
    'zipf_exponent':
        'Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) '
        'from the same corpus',
    'zipf_r2':
        'Piantadosi (2014) eq. (1); the same source criticizes estimating r and f(r) '
        'from the same corpus',
    'zipf_mandelbrot_q':
        'Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) '
        'from the same corpus',
    'zipf_mandelbrot_s':
        'Piantadosi (2014) eq. (2); the same source criticizes estimating r and f(r) '
        'from the same corpus',
    'brevity_b':
        ('Zipf (1935) p.38 (the law, no formula); Popescu et al. (2009) pp.198–200, L = '
         "a·F^(−b); the merging rule and the least-squares fit are this library's"),
    'brevity_b_window':
        ('Zipf (1935) p.38; Popescu et al. (2009) pp.198–200, as in brevity_b; the '
         "500-word window is this library's own decision"),
    # ── pos ─────────────────────────────────────────────────
    'pos_noun_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_propn_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_verb_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_adj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_adv_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_det_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_adp_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_aux_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_cconj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_sconj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_num_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'pos_intj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'verb_dist_mean': 'QUITA §6.2.1',
    # Yalnız VERB (2026-12-17, Efe): QUITA'nın etiketleyicisinden bilinçli ayrılma.
    'activity_ratio':
        ("QUITA §6.2.2; here VERB only, AUX left out, unlike QUITA's tagger; the choice "
         'matters: Popescu, Mačutek & Altmann (2009) pp.171-172'),
    'posddev':
        'Deutsch, Jasbi & Shieber (2020) Definition 3.3 (POSDdev); computed over '
        'ratios, 12 UD tags',
    'posdiv':
        'Deutsch, Jasbi & Shieber (2020) Definition 3.4 (POSdiv); natural logarithm (nats), the '
        'source does not state the base',
    # ── syntactic ───────────────────────────────────────
    'arc_len_mean':
        'Liu (2008) eq. (1); text level from Jing & Liu (2015) p.165, eq. (3) (MDD2)',
    'parse_depth_mean': 'Jing & Liu (2015) pp.164–165, eq. (2) and (4) (MHD2)',
    'head_final_ratio':
        ('Liu (2010) pp.1569–1570: head-final share of all dependencies; a ratio here, a '
         'percentage in the source'),
    'ov_ratio': 'Liu (2010) Table 4, p.1572 (OV); a ratio here, a percentage in the source',
    'subordinate_clauses_per_sent':
        ("this library's own measure; clause types from de Marneffe et al. (2021) §3.3.2, p.277"),
    'coordinate_clauses_per_sent':
        ("this library's own measure; coordination relation from de Marneffe et al. (2021) "
         '§3.3.1, p.276'),
    'sentfinal_noun_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_propn_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_verb_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_adj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_adv_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_det_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_adp_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_intj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_cconj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_sconj_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_num_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_aux_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_pron_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    'sentfinal_other_ratio': 'de Marneffe et al. (2021) Table 1 (UPOS tag set)',
    # ── morphological ───────────────────────────────────────
    # Was de Marneffe et al. (2021) Table 2, which defines tags, not this measure (2026-12-04, Efe).
    'surface_per_lemma':
        ('Xanthos & Gillis (2010) eq. (3), Appendix eq. (5): unweighted mean size of '
         'paradigm (MSP); here for all words, not one word class'),
    'tense_past_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'tense_pres_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'tense_fut_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'aspect_perf_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'aspect_imp_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'aspect_prog_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'case_nom_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'case_acc_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'case_dat_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'case_loc_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'case_abl_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'case_gen_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'person_1_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'person_2_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'person_3_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'number_sing_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'number_plur_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    'voice_pass_ratio':
        'de Marneffe et al. (2021) Table 2 (universal morphological features)',
    # ── morphological_akana ────────────────────────────────
    'akana_agglutination_depth':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_suffix_char_length_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_suffix_bigram_entropy':
        ('Shannon (1948) entropy; applying it to the suffix pairs within a word is this '
         "library's own decision; suffixes from Akana"),
    'akana_full_reduplication_ratio':
        ("this library's own measure; full reduplication as defined by Rubino (2013), WALS"
         ' Online chapter 27; lemmas and word classes from Akana'),
    'akana_partial_reduplication_ratio':
        ("this library's own measure; recognition rule from Göksel & Kerslake (2005) §9.1,"
         ' pp.90–91 and Stachowski (2014) pp.134, 148, 215'),
    'akana_m_reduplication_ratio':
        ("this library's own measure; m-reduplication as described by Göksel & Kerslake (2005)"
         ' §9.2, pp.91–92'),
    'akana_derivational_suffix_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_no_derivation_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007)",
    'akana_no_inflection_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007)",
    'akana_suffix_0_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007)",
    'akana_suffix_1_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007)",
    'akana_suffix_2_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007)",
    'akana_suffix_3plus_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın (2007)",
    'akana_verb_suffix_diversity':
        ('Brezina & Pallotti (2019) pp.107–108 (MC10), within-sample variety only; '
         'suffixes from Akana, tag set from Akın & Akın (2007)'),
    'akana_tense_past_def_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_tense_past_nar_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_tense_present_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_tense_aorist_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_tense_prog_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_tense_future_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_negation_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_passive_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_plural_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_case_acc_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_case_dat_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_case_loc_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_case_abl_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_case_gen_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_case_ins_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_conditional_suffix_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_causative_suffix_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_modal_possibility_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_modal_necessity_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_question_particle_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_possessive_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_mood_imp_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    'akana_mood_opt_ratio':
        "Akana (a Rust port of Zemberek's morphotactics); tag set from Akın & Akın "
        '(2007)',
    # ── phonological ────────────────────────────────────────────
    # Literature measure, share among vowels as in the source (2026-12-04, Efe).
    'front_vowel_ratio':
        'Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back '
        'class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9',
    'back_vowel_ratio':
        'Harrison, Dras & Kapicioglu (2002) p.222, (6), vowel frequencies by front and back '
        'class; vowel classes as in Göksel & Kerslake (2005) §1.1.2, p.9',
    # Literature measure: Harrison et al. publish it for Turkic corpora (2026-12-04, Efe).
    'harmony_fronting_ratio':
        ('Harrison, Dras & Kapicioglu (2002) p.220, (2), p.222, fn. 4; Mayer et al. (2010)'
         ' p.10; Göksel & Kerslake (2005) §3.1, exceptions in §3.4 count as disharmonic'),
    'harmony_rounding_ratio':
        ('Göksel & Kerslake (2005) §3.1, rounding harmony of suffixes; measuring it on '
         "whole words is this library's own decision"),
    # Flesch (1948) p.223 defines "average word length in syllables" as an
    # element of its own; Ateşman (1997) p.73 adapts Flesch's formula. The
    # measure is not language-specific. The CV of syllables is not a named
    # measure (K10, 2026-10-01, Efe); syllable_cv was removed on 2026-10-07.
    'syllable_mean':
        'Flesch (1948) Formula A, wl; unit there = syllables per 100 words, here per word',
    'syllable_1_ratio': 'Bezirci & Yılmaz (2010) Table 1-c',
    'syllable_2_ratio': 'Bezirci & Yılmaz (2010) Table 1-c',
    'syllable_3_ratio': 'Bezirci & Yılmaz (2010) Table 1-c',
    'syllable_4_ratio': 'Bezirci & Yılmaz (2010) Table 1-c',
    'syllable_5_ratio': 'Bezirci & Yılmaz (2010) Table 1-c',
    'syllable_6plus_ratio': 'Bezirci & Yılmaz (2010) Table 1-c',
    'open_syllable_ratio':
        "this library's own measure; syllable boundaries as in Göksel & Kerslake (2005) p.xl",
    'closed_syllable_ratio':
        "this library's own measure; syllable boundaries as in Göksel & Kerslake (2005) p.xl",
    # ── readability ─────────────────────────────────────────
    'bezirci_yilmaz': 'Bezirci & Yılmaz (2010) p.371, eq. (9)',
    **dict.fromkeys(('bezirci_h3', 'bezirci_h4', 'bezirci_h5', 'bezirci_h6'),
                    'Bezirci & Yılmaz (2010) p.370; p.371, eq. (9)'),
    'atesman': 'Ateşman (1997) p.74, eq. (2)',
    'cetinkaya_uzun': 'Çetinkaya (2010) p.85; counting rules p.93; levels p.88',
    'dagdeviren_kucuktepe':
        ('Bağcı Dağdeviren (2024) p.53; levels p.54, Table 3.6; the printed formula leaves'
         ' out "100 -", which Tables 3.6 and 3.7 require'),
    'flesch_reading_ease':
        'Flesch (1948) Formula A; coefficient .846, unit = syllables per 100 words',
    'flesch_kincaid_grade': 'Kincaid et al. (1975) p.14, Table 3, "New"',
    'smog':
        ('McLaughlin (1969) p.643, Table 1, eq. (d); the source samples 30 sentences, here '
         'the whole text is counted and scaled to 30 sentences'),
    'polysyllabic_word_ratio':
        'McLaughlin (1969) p.641; polysyllabic = 3+ syllables — the ratio form of '
        "SMOG's input, not the source's own measure",
    'ari':
        'Smith & Senter (1967) p.8, AMRL-TR-66-220; reproduced verbatim in Kincaid et '
        'al. (1975) p.14, Table 3 ("Old")',
    'coleman_liau':
        ('Coleman & Liau (1975) p.284, its two equations combined into one; letters '
         'averaged as in word_letter_mean'),
    'lix':
        'Björnsson (1968), as cited in Anderson (1983) p.491; levels p.494; long word = 7+ letters',
    'rix':
        ('Anderson (1983) pp.495–496, Figure; not applied: sampling, leaving out headings '
         'and captions, direct speech going on with a capital'),
    'long_word_ratio': 'Anderson (1983) p.491; long word = 7+ letters (the default of '
                       'long_word_min_letters)',
    'kalyoncu_kl':
        ('Kalyoncu (2025) pp.71–72 (rules 5 and 8 not applied); word list Appendix 1, '
         'pp.129–160; rule 6: Göksel & Kerslake (2005) §9.1, Stachowski (2014) pp.134, '
         "148; suffixes of rule 3: this library's own decision"),
    'kalyoncu_ttr': 'Kalyoncu (2025) p.73; not the type-token ratio but the share of stems '
                    'occurring once',
    'kalyoncu_kco': 'Kalyoncu (2025) p.73; "judgment" counted as verb or verbal, as in his '
                    'CYargi (p.73)',
    'kalyoncu_yco': 'Kalyoncu (2025) p.74',
    'kalyoncu_ocu': 'Kalyoncu (2025) p.77; numbers read aloud, p.xiii',
    'kalyoncu_k1': 'Kalyoncu (2025) p.97, Table 31; grade levels p.102',
    'kalyoncu_k2': 'Kalyoncu (2025) p.98, Table 32; grade levels p.103',
    'kalyoncu_k3': 'Kalyoncu (2025) pp.98–99, Table 33; grade levels p.104',
    'kalyoncu_k4': 'Kalyoncu (2025) p.99, Table 34; grade levels p.105',
    # cohesion — Glottometrics 61 (2026-12-23, Efe). The method section (p.9) numbers the text
    # versions differently from the Table 6 note (p.16); the note's versions match the TOMA values.
    'tfidf_similarity':
        ('Kalyoncu et al. (2026a) p.9 (scikit-learn TfidfVectorizer), p.10 (mean cosine of'
         ' neighboring sentences); TF-IDF4 in Table 6, p.16'),
    'berturk_similarity':
        ('Kalyoncu et al. (2026a) p.9 ([CLS] vector), p.10 (mean cosine of neighboring '
         'sentences); BERTurk3 in Table 6, p.16; model: Schweter (2020)'),
    'kalyoncu_coherence':
        ('Kalyoncu et al. (2026a) p.17, Table 8 (second regression), p.18 (equation, Table'
         ' 9); used by TOMA, Kalyoncu et al. (2026b) p.299'),
    # entities — LFTK (2026-12-23, Efe). LFTK's total does not filter by type: its type list also has
    # dates, money and numbers (pp.12-13). Here only person, place and organization names count.
    'entity_density':
        ('Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_pw, all entity types); here'
         ' only person, place and organization names'),
    'entity_person_density': 'Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_person_pw)',
    'entity_place_density':
        'Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9: a_n_ent_gpe_pw + a_n_ent_loc_pw',
    'entity_org_density': 'Lee & Lee (2023) p.6, §3.3.4; p.13, Table 9 (a_n_ent_org_pw)',
    'entity_variety_window':
        ("this library's own adaptation of the entity counts of Lee & Lee (2023), with the"
         ' moving window of Covington & McFall (2010)'),
    # ── 2026-10-07 citation search (Efe): primary sources read in tlf-kaynaklar ──
    # Dynamic group: every char_* key takes this citation (registry._citation).
    'chars':
        ('Zheng et al. (2006) p.385, Table 3, no. 7–32 (letter frequencies A–Z); here the '
         '32 letters of both alphabets, each as a share of all 32'),
    'word_len_mean':
        ('Zheng et al. (2006) Table 3, p.385, no. 57 "Average word length"; unit not '
         'given, characters as in nos. 55–56'),
    'word_letter_mean':
        ('Mendenhall (1887) pp.237, 239, 241: mean word length in letters; apostrophes and '
         'hyphens are not letters, and words with a digit are left out'),
    'sent_len_median': 'Yule (1939) p.369, median sentence length alongside the mean',
    'sent_len_std':
        'Yule (1939) p.371, standard deviation of the sentence-length distributions; '
        'Yule worked from 5-word classes, this library from raw lengths',
    'sent_len_iqr':
        ('Yule (1939) p.369, interquartile range; Yule interpolated within 5-word classes,'
         ' this library uses raw lengths'),
    # Chain traced: Deutsch et al. -> Vajjala Balakrishna (2015) software ("several other POS tag
    # density features", no source) -> nothing further (2026-10-07, Efe).
    'pronoun_ratio':
        'Deutsch, Jasbi & Shieber (2020) Table 6 "pronouns per word", listed among existing '
        'features; original source not traced',
    'hapax_ratio':
        ('de Vel (2000) Table 2, attribute 14; de Vel counts only words of 3 or more '
         'characters (p.3), this library counts all words'),
    'word_count':
        'de Vel (2000) Table 2, attribute 1 "Total number of words"; Zheng et al. (2006) '
        'Table 3, p.385, no. 54 "Total number of words (M)"',
    'sent_count':
        'de Vel (2000) Table 2, attribute 3 "Number of sentences"; Zheng et al. (2006) Table 3, '
        'p.385, no. 247 "Total number of sentences"',
    'type_count':
        'Tweedie & Baayen (1998) p.325, the vocabulary size V(N); Zheng et al. (2006) Table 3, '
        'p.385, no. 60 "Total different words/M", here not divided by M',
    'hapax_count':
        ('Tweedie & Baayen (1998) p.325, V(1, N); Zheng et al. (2006) Table 3, p.385, no. '
         '61 "Hapax legomena"'),
    'dislegomena_count':
        ('Tweedie & Baayen (1998) p.329, V(2, N); Zheng et al. (2006) Table 3, p.385, no. '
         '62 "Hapax dislegomena"'),
    'para_count': 'Zheng et al. (2006) Table 3, p.385, no. 248 "Total number of paragraphs"',
    'punct_count':
        'de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C", here not divided '
        'by C',
    'syllable_count':
        'Kincaid et al. (1975) p.38, "Instructions for Recalculated Flesch Formula", step 3 '
        '"Count the number of syllables"',
    'char_count':
        'de Vel (2000) Table 2, attribute 8 "Number of characters"; Zheng et al. (2006) Table 3, '
        'p.385, no. 1 "Total number of characters (C)"',
    'whitespace_ratio':
        'de Vel et al. (2001) Table 2, p.60 "Total number of white-space characters/C"',
    'punct_char_ratio': 'de Vel et al. (2001) Table 2, p.60 "Total number of punctuations/C"',
    'digit_ratio':
        'de Vel et al. (2001) Table 2, p.60 "Total number of digit characters in words/C"; '
        'here digits anywhere in the text',
    'para_len_mean': 'Zheng et al. (2006) Table 3, p.385, no. 251 "Number of words per paragraph"',
    'sents_per_para_mean':
        'Zheng et al. (2006) Table 3, p.385, no. 249 "Number of sentences per paragraph"',
    'sent_len_char_mean':
        'Zheng et al. (2006) Table 3, p.385, no. 58 "Average sentence length in terms of character"',
    'punct_comma_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
    'punct_period_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
    'punct_semicolon_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
    'punct_exclamation_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
    'punct_colon_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
    'punct_question_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
    'punct_quote_ratio':
        'Zheng et al. (2006) Table 3, p.385, no. 88-95 (frequencies of eight marks, this one among them); '
        "here the share among all marks",
}


# ── interpretation ───────────────────────────────────────────────────
# What a value says about the text, for measures whose reading is not plain from the
# description (2026-12-03, Efe). Every statement rests on the cited source; where the source
# gives no reading, the key has none and ``describe_feature`` returns ``None``. Score levels and
# grade levels are copied from the source tables.
FEATURE_INTERPRETATIONS: dict[str, str] = {
    # lexical — Covington & McFall (2010) abstract; McCarthy & Jarvis (2010) pp.381-382, 383
    'mattr': ('Higher = fewer repeated words. TTR in a moving 50-word window (by default), so '
              'it is much less affected by text length than ttr.'),
    'mtld': 'Higher = a more varied vocabulary. In McCarthy & Jarvis\'s tests it was the only '
            'diversity index that did not vary with text length.',
    'vocd_d': 'Higher = a more varied vocabulary; D values usually fall between 10 and 100. It '
              'can still vary with text length.',
    'hdd': 'Higher = a more varied vocabulary; an alternative to vocd_d that gives close results.',
    'guiraud_r': 'Higher = a more varied vocabulary.',
    'cttr': 'Higher = a more varied vocabulary.',
    'herdan_c': 'Higher = a more varied vocabulary.',
    'summer_s': 'Higher = a more varied vocabulary.',
    'dugast_u': 'Higher = a more varied vocabulary.',
    'brunet_w': 'Lower = a richer vocabulary.',
    'msttr': ('Higher = a more varied vocabulary. TTR is averaged over 100-word segments (by '
              'default), so it depends less on text length than ttr.'),
    'simpson_d': 'Higher = more repetition, a less varied vocabulary.',
    'entropy': 'Higher = word use spread more evenly over more words, a more varied vocabulary.',
    # morphological — Xanthos & Gillis (2010) pp.12-13, 18-19 (preprint)
    'surface_per_lemma': 'Higher = more inflected forms per lemma, a richer use of inflection. It '
                         'depends on text length.',
    'lexical_density': 'Higher = a larger share of content words (nouns, proper nouns, verbs, '
                       'adjectives, adverbs): a denser, more informational text.',
    'heaps_beta': 'Higher = new words keep appearing as the text goes on; near 1, almost every '
                  'word is new.',
    # frequency_structure — QUITA §6.1.2, §6.1.7, §6.1.8, §6.2.5; Popescu, Čech & Altmann (2011)
    'h_point': ("The rank where a word's frequency equals its rank. The words before it are "
                'mostly function words, the words after it mostly content words.'),
    'rr_mcintosh': 'Higher = less repetition.',
    'gini_coef': '0 when every word occurs once (the richest vocabulary); higher = word use '
                 'concentrated on fewer words.',
    'lambda_pa': 'Higher = a richer vocabulary; it also reflects how neighboring frequencies '
                 'relate, so texts with the same TTR can differ.',
    'thematic_concentration': 'Higher = the text is more focused on its topic: some content words '
                              'are used as often as the most common function words.',
    'zipf_exponent': 'Higher = frequency more concentrated on the few most frequent words.',
    'brevity_b': ('Higher = frequent words are much shorter than rare ones. It falls as the text '
                  'grows; for texts of different length use brevity_b_window.'),
    # pos and syntactic — QUITA §6.2.2; Liu (2008) abstract; Jing & Liu (2015) abstract
    'activity_ratio': 'Higher = more verbs than adjectives (an active, eventful style); lower = a '
                      'more descriptive style.',
    'arc_len_mean': 'Higher = words sit farther from the words they depend on, which makes '
                    'sentences harder to process. Liu found averages below 4 words across 20 '
                    'languages.',
    'parse_depth_mean': ('Higher = deeper sentence trees, a more complex hierarchy; like arc_len_mean, it '
                         'grows with sentence length.'),
    'head_final_ratio': ('Higher = more words come before the words they depend on (head-final order); in '
                         'Turkish it falls with inverted word order. Not comparable between Turkish and '
                         'English (different annotation schemes).'),
    'ov_ratio': ('Higher = more objects stand before their verb. Turkish texts are usually close to 1; '
                 'inverted word order lowers it. English texts are close to 0.'),
    'subordinate_clauses_per_sent': ('Higher = more clauses embedded in other clauses. Turkish clauses built '
                                     'on participles, converbs and verbal nouns count.'),
    'coordinate_clauses_per_sent': 'Higher = more verbs joined side by side with a conjunction or a comma.',
    'open_syllable_ratio': ('Higher = more syllables end in a vowel (ki-ta-bı); lower = more end in a '
                            'consonant (ki-tap). It differs little between Turkish texts: 0.54 to 0.63 '
                            'in 67 texts of 500 words or more.'),
    'closed_syllable_ratio': 'Higher = more syllables end in a consonant (ki-tap). Equals 1 - '
                             'open_syllable_ratio.',
    # readability — Ateşman (1997) p.74; Bezirci & Yılmaz (2010) p.371; Çetinkaya (2010) p.88,
    # Table 13; Bağcı Dağdeviren (2024) p.54, Table 3.6; Kalyoncu (2025) pp.102-105, Tables 36-39;
    # Flesch (1948) p.230, Table 5; Kincaid et al. (1975); McLaughlin (1969) p.639; Smith & Senter
    # (1967); Coleman & Liau (1975) p.284; Anderson (1983) p.494, Table 3
    'atesman': '90-100 very easy, 70-89 easy, 50-69 medium, 30-49 difficult, 1-29 very difficult.',
    'bezirci_yilmaz': 'Roughly the Turkish school grade the text suits: 7.34 means a 7th-8th '
                      'grade reader.',
    'cetinkaya_uzun': '0-34 frustration level (roughly grades 10-12), 35-50 instructional level '
                      '(grades 8-9), 51 and above independent level (grades 5-7).',
    'dagdeviren_kucuktepe': '35 and above grade 1, 30-35 grade 2, 15-30 grade 3, 0-15 grade 4 '
                            '(Turkish primary school).',
    # sentence — the thresholds (2026-12-23, Efe): no threshold gives the same share in every genre.
    'short_sent_ratio': ('Higher = more very short sentences. No threshold gives the same share in '
                         'every genre; set your own with short_sent_threshold.'),
    'long_sent_ratio': ('Higher = more very long sentences. No threshold gives the same share in '
                        'every genre (Turkish long sentences: columns 8.0%, parliament 17.6%, '
                        'Wikipedia 15.3%); set your own with long_sent_threshold.'),
    'kalyoncu_k1': '<30 below grade 3, 30-40 grades 3-4, 40-50 grades 5-6, 50-60 grades 7-8, '
                   '60-70 grades 9-10, 70-76 grades 11-12, 76-85 undergraduate, >85 graduate.',
    'kalyoncu_k2': '<35 below grade 3, 35-45 grades 3-4, 45-55 grades 5-6, 55-60 grades 7-8, '
                   '60-64 grades 9-10, 64-70 grades 11-12, 70-85 undergraduate, >85 graduate.',
    'kalyoncu_k3': '<35 below grade 3, 35-45 grades 3-4, 45-55 grades 5-6, 55-60 grades 7-8, '
                   '60-65 grades 9-10, 65-70 grades 11-12, 70-85 undergraduate, >85 graduate.',
    'kalyoncu_k4': '<40 below grade 3, 40-50 grades 3-4, 50-55 grades 5-6, 55-59 grades 7-8, '
                   '59-65 grades 9-10, 65-72 grades 11-12, 72-85 undergraduate, >85 graduate.',
    'gpt2_surprisal': ('Higher = the words are less expected after the words before them. In the '
                       'source, adding surprisal improved the model of reading times (p.224); for '
                       'this model alone the effect at the verb was not significant (p = .09).'),
    # Martinc et al. (2021) p.163, Table 3; p.164 (2026-12-29, Efe).
    'berturk_unpredictability': ('Higher = the words are less expected in their sentences. Not a '
                                 'difficulty score: in Martinc et al. (2021, p.164) BERT found texts '
                                 'for younger readers less expected, probably because it was trained '
                                 'mostly on texts for adults.'),
    # cohesion — Kalyoncu et al. (2026a) pp.13-18, Tables 4-6, 8 and 9 (2026-12-23, Efe).
    'tfidf_similarity': ('Higher = neighboring sentences repeat more of the same words. 0 = no '
                         'shared word between any two neighbors.'),
    'berturk_similarity': ('Higher = neighboring sentences are closer for the language model. In '
                           'kalyoncu_coherence a higher value lowers the score.'),
    'entity_variety_window': ('Higher = a stretch of text brings in more different names. A '
                              'name repeated within the window counts once.'),
    'kalyoncu_coherence': ('0-5.4 incoherent, 5.4-7.1 partially coherent (the text should be '
                           'reviewed), 7.1-10 coherent. The source calls the score coherence/'
                           'cohesion; at the means of its inputs (0.07 and 0.83) the formula gives '
                           "the experts' mean coherence rating (6.09), not their cohesion rating "
                           '(6.56).'),
    'flesch_reading_ease': '0-30 very difficult, 30-50 difficult, 50-60 fairly difficult, 60-70 '
                           'standard, 70-80 fairly easy, 80-90 easy, 90-100 very easy.',
    'flesch_kincaid_grade': 'Approximately the US school grade level of the text.',
    'smog': 'The school grade a reader must have reached to understand the text fully.',
    'ari': 'Approximately the US school grade level of the text.',
    'coleman_liau': 'Approximately the US school grade level of the text.',
    'lix': 'Below 10 grade 1, 10-14 grade 2, 15-19 grade 3, 20-23 grade 4, 24-27 grade 5, 28-31 '
           'grade 6, 32-35 grade 7, 36-39 grade 8, 40-43 grade 9, 44-47 grade 10, 48-51 grade 11, '
           '52-55 grade 12, 56 and above college (English texts).',
    'rix': 'Below 0.2 grade 1, from 0.2 grade 2, 0.5 grade 3, 0.8 grade 4, 1.3 grade 5, 1.8 '
           'grade 6, 2.4 grade 7, 3.0 grade 8, 3.7 grade 9, 4.5 grade 10, 5.3 grade 11, 6.2 grade '
           '12, 7.2 and above college (English texts).',
}


# ── kaynakça ─────────────────────────────────────────────────────────
# Künye dizeleri kısa işaretçidir; tam bibliyografik kayıt burada durur.
# Her künye en az bir anahtarı birebir içerir ve her kayıt en az bir
# künyede geçer — ikisini de ``test_registry.py`` sınıyor. Uydurma bir
# kaynak adı o testten geçemez (2026-09-19, Efe).
BIBLIOGRAPHY: dict[str, str] = {
    'Akın & Akın (2007)':
        'Akın, A. A., & Akın, M. D. (2007). Zemberek, an open source NLP framework for '
        'Turkic Languages. 8 pp. Source code: github.com/ahmetaa/zemberek-nlp. (The '
        'document does not state a place of publication.)',
    'Altınok (2023)':
        'Altınok, D. (2023). A diverse set of freely available linguistic resources for Turkish. '
        'Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics '
        '(Volume 1: Long Papers), 13739–13750. DOI 10.18653/v1/2023.acl-long.768',
    'Anderson (1983)':
        'Anderson, J. (1983). Lix and Rix: Variations on a little-known readability '
        'index. Journal of Reading, 26(6), 490–496. JSTOR 40031755.',
    "This library's threshold calibration":
        "This library's own measurement, not a published source. In each language the 15th "
        'and 85th percentiles of sentence length were taken in three genres, under the default '
        'sentence and word rules; a threshold is the mean of the three, rounded to the nearest '
        'whole number. TR: columns 4,321 texts / 200,506 sentences, parliament (ParlaMint 5.0, '
        'TBMM, 2015-2022) 111,446 speeches / 1,979,270 sentences, Wikipedia (November 2023) '
        '234,126 articles / 4,832,273 sentences; EN: columns 1,485 / 52,896, parliament (House '
        'of Commons) 340,594 / 2,851,815, Wikipedia 234,126 / 6,221,991. Method and tables: '
        'docs/threshold-calibration.md.',
    'Ateşman (1997)':
        'Ateşman, E. (1997). Türkçede okunabilirliğin ölçülmesi. Dil Dergisi, 58, '
        '71–74. Ankara Üniversitesi TÖMER. ISSN 1300-3542.',
    'Bağcı Dağdeviren (2024)':
        'Bağcı Dağdeviren, Ş. (2024). İlkokul öğrencileri için düzeyleştirilmiş metin ve '
        'okunabilirlik formülü geliştirilmesi üzerine bir araştırma [Unpublished doctoral '
        'dissertation]. İstanbul Üniversitesi-Cerrahpaşa, Lisansüstü Eğitim Enstitüsü. '
        'Advisor: Coşkun Küçüktepe. 122 pp.',
    'Bestgen (2023)':
        'Bestgen, Y. (2023). Measuring lexical diversity in texts: The twofold length '
        'problem. arXiv:2307.04626. Published version: Language Learning, 74(3), '
        '638–671 (2024), DOI 10.1111/lang.12630 — the preprint was used here.',
    'Bezirci & Yılmaz (2010)':
        'Bezirci, B., & Yılmaz, A. E. (2010). Türkçe için yeni bir okunabilirlik '
        'ölçütü önerisi. SIU2010 — IEEE 18. Sinyal İşleme ve İletişim Uygulamaları '
        'Kurultayı, Diyarbakır, 368–371.',
    'Björnsson (1968)':
        'Björnsson, C. H. (1968). Läsbarhet. Lärarbiblioteket. Stockholm: Liber. 269 pp. Series, '
        'publisher and extent from the Swedish national library catalogue (LIBRIS, record 8079176); '
        'author, title and year also from three secondary reference lists: Anderson (1983), '
        'Çetinkaya (2010), Falkenjack et al. (2013). The primary source could not be obtained.',
    'Brezina & Pallotti (2019)':
        'Brezina, V., & Pallotti, G. (2019). Morphological complexity in written L2 texts. '
        'Second Language Research, 35(1), 99–119. DOI 10.1177/0267658316643125',
    'Brunet (1978)':
        'Brunet, E. (1978). Le vocabulaire de Jean Giraudoux: Structure et évolution. '
        'Genève: Slatkine.',
    'Carroll (1964)':
        'Carroll, J. B. (1964). Language and Thought. Foundations of Modern Psychology '
        'Series. Englewood Cliffs, NJ: Prentice-Hall.',
    'Coleman & Liau (1975)':
        'Coleman, M., & Liau, T. L. (1975). A computer readability formula designed '
        'for machine scoring. Journal of Applied Psychology, 60(2), 283–284. '
        'DOI 10.1037/h0076540',
    'Čech, Popescu & Altmann (2013)':
        'Čech, R., Popescu, I.-I., & Altmann, G. (2013). Methods of analysis of the thematic '
        'concentration of the text. Czech and Slovak Linguistic Review, 1/2013, 4–21.',
    'Čech, Garabík & Altmann (2015)':
        'Čech, R., Garabík, R., & Altmann, G. (2015). Testing the thematic concentration of '
        'text. Journal of Quantitative Linguistics, 22(3), 215–232. '
        'DOI 10.1080/09296174.2015.1037157',
    'Covington & McFall (2010)':
        'Covington, M. A., & McFall, J. D. (2010). Cutting the Gordian knot: The '
        'moving-average type–token ratio (MATTR). Journal of Quantitative '
        'Linguistics, 17(2), 94–100. DOI 10.1080/09296171003643098',
    'Daller (2010)':
        "Daller, M. (2010). Guiraud's Index. BAAL 2010, Aberdeen. (Presentation.)",
    'de Marneffe et al. (2021)':
        'de Marneffe, M.-C., Manning, C. D., Nivre, J., & Zeman, D. (2021). '
        'Universal Dependencies. Computational Linguistics, 47(2), 255–308. DOI '
        '10.1162/COLI_a_00402',
    'de Vel (2000)':
        'de Vel, O. (2000). Mining e-mail authorship. In KDD-2000 Workshop on Text Mining, '
        'Boston, August 20, 2000.',
    'de Vel et al. (2001)':
        'de Vel, O., Anderson, A., Corney, M., & Mohay, G. (2001). Mining e-mail content for '
        'author identification forensics. ACM SIGMOD Record, 30(4), 55–64. DOI 10.1145/604264.604272',
    'Deutsch, Jasbi & Shieber (2020)':
        'Deutsch, T., Jasbi, M., & Shieber, S. (2020). Linguistic features for '
        'readability assessment. Proceedings of the 15th Workshop on Innovative Use '
        'of NLP for Building Educational Applications (BEA), 1–17. '
        'DOI 10.18653/v1/2020.bea-1.1',
    'Dugast (1978)':
        "Dugast, D. (1978). Sur quoi se fonde la notion d'étendue théorique du "
        'vocabulaire? Le Français Moderne, 46(1), 25–32. The literature often cites Dugast (1978, 1979) '
        'together; 1979 is a separate work (Vocabulaire et stylistique I, Travaux de '
        'linguistique quantitative 8, Genève: Slatkine-Champion) and is not used here.',
    'Flesch (1948)':
        'Flesch, R. (1948). A new readability yardstick. Journal of Applied '
        'Psychology, 32(3), 221–233. DOI 10.1037/h0057532',
    'Guiraud (1954)':
        'Guiraud, P. (1954). Les Caractères Statistiques du Vocabulaire. Essai de '
        'méthodologie. Paris: Presses Universitaires de France. 116 pp. The record was '
        'verified from library catalogues (WorldCat, HathiTrust). The primary source could '
        'not be obtained.',
    'Göksel & Kerslake (2005)':
        'Göksel, A., & Kerslake, C. (2005). Turkish: A Comprehensive Grammar. '
        'London & New York: Routledge. 535 pp. ISBN 0-415-11494-2 (pbk), 0-415-21761-X (hbk).',
    'Harrison, Dras & Kapicioglu (2002)':
        'Harrison, K. D., Dras, M., & Kapicioglu, B. (2002). Agent-based modeling of the '
        'evolution of vowel harmony. Proceedings of the North East Linguistic Society 32, '
        '217–236. hdl 20.500.14394/37069',
    'Heaps (1978)':
        'Heaps, H. S. (1978). Information Retrieval: Computational and Theoretical '
        'Aspects. New York: Academic Press. ISBN 0-12-335750-0.',
    'Herdan (1955)':
        "Herdan, G. (1955). A new derivation and interpretation of Yule's characteristic K. "
        'Zeitschrift für Angewandte Mathematik und Physik, 6. The record was verified from the '
        'reference list of Tweedie & Baayen (1998). The primary source could not be obtained.',
    'Herdan (1964)':
        'Herdan, G. (1964). Quantitative Linguistics. London: Butterworths.',
    'Honoré (1979)':
        'Honoré, A. (1979). Some simple measures of richness of vocabulary. Association for '
        'Literary and Linguistic Computing Bulletin, 7(2), 172–177. The record was verified from '
        'the reference list of Tweedie & Baayen (1998). The primary source could not be obtained.',
    'Jing & Liu (2015)':
        'Jing, Y., & Liu, H. (2015). Mean hierarchical distance: Augmenting mean '
        'dependency distance. Proceedings of Depling 2015, Uppsala, 161–170.',
    'Johnson (1944)':
        'Johnson, W. (1944). Studies in language behavior: I. A program of '
        'research. Psychological Monographs, 56(2), 1–15. DOI 10.1037/h0093508',
    'Kalyoncu (2025)':
        "Kalyoncu, M. R. (2025). Türkçe için yeni bir okunabilirlik formülü [Master's thesis, "
        'Ondokuz Mayıs University]. Samsun. The word list (Appendix 1) is distributed with the '
        "package's data and is not covered by its MIT license.",
    # Cited in the docs, not in a feature citation: the source of the three end-to-end
    # comparisons and the TOMA dataset (2026-12-05, Efe).
    'Kalyoncu & Memiş (2024)':
        'Kalyoncu, M. R., & Memiş, M. (2024). Türkçe için oluşturulmuş okunabilirlik '
        'formüllerinin karşılaştırılması ve tutarlılık sorgusu. Ana Dili Eğitimi Dergisi, '
        '12(2), 417–436. DOI 10.16916/aded.1434650',
    'Kalyoncu et al. (2026a)':
        'Kalyoncu, M. R., Akdoğan, B. A., Memiş, M., & Kamisli Ozturk, Z. (2026). Automatic '
        'measurement of cohesion and coherence in agglutinative languages: A cohesion and '
        'coherence formula for Turkish. Glottometrics, 61, 1–26. DOI 10.53482/2026_61_435',
    'Kalyoncu et al. (2026b)':
        'Kalyoncu, M. R., Memiş, M., Kurudayıoğlu, M., & Doğan, S. (2026). TOMA: Türkçe '
        "Okunabilirlik ve Metin Analizi Programı'nın geliştirilmesi. International Journal "
        "of Languages' Education and Teaching, 14, 294–309. DOI 10.71084/ijlet.1991409",
    'Kauf & Ivanova (2023)':
        'Kauf, C., & Ivanova, A. A. (2023). A better way to do masked language model scoring. '
        'arXiv:2305.10588.',
    'Keleş & Dinçtopal Deniz (2025)':
        'Keleş, O., & Dinçtopal Deniz, N. (2025). When men bite dogs: Testing good-enough parsing in '
        'Turkish with humans and large language models. Proceedings of the Workshop on Cognitive '
        'Modeling and Computational Linguistics, 219–231.',
    'Kesgin et al. (2024)':
        'Kesgin, H. T., Yuce, M. K., Dogan, E., Uzun, M. E., Uz, A., Seyrek, H. E., Zeer, A., & '
        'Amasyali, M. F. (2024). Introducing cosmosGPT: Monolingual training for Turkish language '
        'models. arXiv:2404.17336. Used as ytu-ce-cosmos/turkish-gpt2 on Hugging Face, revision '
        '683453f58f3615e597c2608c710b82ed96b74f90.',
    'Kincaid et al. (1975)':
        'Kincaid, J. P., Fishburne, R. P., Rogers, R. L., & Chissom, B. S. (1975). '
        'Derivation of new readability formulas for Navy enlisted personnel. '
        'Research Branch Report 8-75. Millington, TN: Naval Air Station Memphis. '
        'DOI 10.21236/ADA006655',
    'Lee & Lee (2023)':
        'Lee, B. W., & Lee, J. H.-J. (2023). LFTK: Handcrafted features in computational '
        'linguistics. In Proceedings of the 18th Workshop on Innovative Use of NLP for Building '
        'Educational Applications (BEA 2023), 1–19. Association for Computational Linguistics. '
        'DOI 10.18653/v1/2023.bea-1.1',
    'Liu (2008)':
        'Liu, H. (2008). Dependency distance as a metric of language comprehension '
        'difficulty. Journal of Cognitive Science, 9(2), 159–191. '
        'DOI 10.17791/jcs.2008.9.2.159',
    'Liu (2010)':
        'Liu, H. (2010). Dependency direction as a means of word-order typology: A method '
        'based on dependency treebanks. Lingua, 120, 1567–1578. '
        'DOI 10.1016/j.lingua.2009.10.001',
    'Lu (2012)':
        'Lu, X. (2012). The relationship of lexical richness to the quality of ESL '
        "learners' oral narratives. The Modern Language Journal, 96(2), 190–208. "
        'DOI 10.1111/j.1540-4781.2011.01232.x',
    'Maas (1972)':
        'Maas, H.-D. (1972). Über den Zusammenhang zwischen Wortschatzumfang und Länge eines '
        'Textes. Zeitschrift für Literaturwissenschaft und Linguistik, Heft 8, 73–96. The title '
        'and first page were verified from the journal contents list at IDS Mannheim; the next '
        'article starts on p.97. Tweedie & Baayen (1998) give the title without "Über den" and '
        'pp.73–79. The primary source could not be obtained.',
    'Malvern et al. (2004)':
        'Malvern, D., Richards, B., Chipere, N., & Durán, P. (2004). Lexical '
        'Diversity and Language Development: Quantification and Assessment. '
        'Basingstoke: Palgrave Macmillan. ISBN 978-1-4039-0232-0. DOI 10.1057/9780230511804.',
    'Mayer et al. (2010)':
        'Mayer, T., Rohrdantz, C., Butt, M., Plank, F., & Keim, D. A. (2010). Visualizing '
        'vowel harmony. Linguistic Issues in Language Technology, 4(2). '
        'DOI 10.33011/lilt.v4i.1223',
    'Martinc et al. (2021)':
        'Martinc, M., Pollak, S., & Robnik-Šikonja, M. (2021). Supervised and unsupervised neural '
        'approaches to text readability. Computational Linguistics, 47(1), 141–179.',
    'McCarthy & Jarvis (2007)':
        'McCarthy, P. M., & Jarvis, S. (2007). vocd: A theoretical and empirical '
        'evaluation. Language Testing, 24(4), 459–488. DOI 10.1177/0265532207080767',
    'McCarthy (2005)':
        'McCarthy, P. M. (2005). An Assessment of the Range and Usefulness of Lexical '
        'Diversity Measures and the Potential of the Measure of Textual, Lexical '
        'Diversity (MTLD). Doctoral dissertation, The University of Memphis, August '
        '2005. Advisor: Charles E. Hall. (Only a preview is available: 24 pages of '
        'front matter + abstract, no body.)',
    'McCarthy & Jarvis (2010)':
        'McCarthy, P. M., & Jarvis, S. (2010). MTLD, vocd-D, and HD-D: A validation '
        'study of sophisticated approaches to lexical diversity assessment. '
        'Behavior Research Methods, 42(2), 381–392. DOI 10.3758/BRM.42.2.381',
    'McLaughlin (1969)':
        'McLaughlin, G. H. (1969). SMOG grading — a new readability formula. '
        'Journal of Reading, 12(8), 639–646.',
    'Mendenhall (1887)':
        'Mendenhall, T. C. (1887). The characteristic curves of composition. Science, 9(214), '
        '237–249. JSTOR 1764604.',
    'Piantadosi (2014)':
        "Piantadosi, S. T. (2014). Zipf's word frequency law in natural language: A "
        'critical review and future directions. Psychonomic Bulletin & Review, '
        '21(5), 1112–1130. DOI 10.3758/s13423-014-0585-6',
    'Popescu & Altmann (2006)':
        'Popescu, I.-I., & Altmann, G. (2006). Some aspects of word frequencies. '
        'Glottometrics, 13, 23–46. RAM-Verlag; journal ISSN 2625-8226.',
    'Popescu et al. (2009)':
        'Popescu, I.-I., Altmann, G., Grzybek, P., et al. (2009). Word Frequency '
        'Studies. Berlin: Mouton de Gruyter. (Quantitative Linguistics 64.) '
        'ISBN 978-3-11-021852-7, ISSN 0179-3616. DOI 10.1515/9783110218534',
    'Popescu, Mačutek & Altmann (2009)':
        'Popescu, I.-I., Mačutek, J., & Altmann, G. (2009). Aspects of Word '
        'Frequencies. Lüdenscheid: RAM-Verlag.',
    'Popescu, Čech & Altmann (2011)':
        'Popescu, I.-I., Čech, R., & Altmann, G. (2011). The Lambda-structure of '
        'Texts. Lüdenscheid: RAM-Verlag. ISBN 978-3-942303-05-7.',
    'QUITA':
        'Kubát, M., Matlach, V., & Čech, R. (2014). QUITA — Quantitative Index Text '
        'Analyzer. Lüdenscheid: RAM-Verlag. ISBN 978-3-942303-28-6.',
    # The model behind berturk_similarity, not the formula's source (2026-12-23, Efe): Zenodo
    # version 1.0.0; the Hugging Face weights date from 2020 (revision b6e1de1 adds an AIBOM file).
    'Rubino (2013)':
        'Rubino, C. (2013). Reduplication. In M. S. Dryer & M. Haspelmath (Eds.), WALS Online '
        '(v2020.6) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.23010827 '
        '(https://wals.info/chapter/27)',
    'Salazar et al. (2020)':
        'Salazar, J., Liang, D., Nguyen, T. Q., & Kirchhoff, K. (2020). Masked language model '
        'scoring. Proceedings of the 58th Annual Meeting of the Association for Computational '
        'Linguistics, 2699–2712.',
    'Schweter (2020)':
        'Schweter, S. (2020). BERTurk - BERT models for Turkish (Version 1.0.0) [Software]. '
        'Zenodo. DOI 10.5281/zenodo.3770924. Used as dbmdz/bert-base-turkish-cased on Hugging '
        'Face, revision b6e1de16c983e0f2c70664591ea3f22810072608.',
    'Shannon (1948)':
        'Shannon, C. E. (1948). A mathematical theory of communication. Bell System '
        'Technical Journal, 27(3), 379–423; 27(4), 623–656. '
        'DOI 10.1002/j.1538-7305.1948.tb01338.x',
    'Sichel (1975)':
        'Sichel, H. S. (1975). On a distribution law for word frequencies. Journal '
        'of the American Statistical Association, 70(351a), 542–547. DOI '
        '10.1080/01621459.1975.10482469',
    'Simpson (1949)':
        'Simpson, E. H. (1949). Measurement of diversity. Nature, 163(4148), 688. '
        'DOI 10.1038/163688a0',
    'Smith & Senter (1967)':
        'Smith, E. A., & Senter, R. J. (1967). Automated readability index. '
        'AMRL-TR-66-220. Wright-Patterson AFB, OH: Aerospace Medical Research '
        'Laboratories. 22 pp.',
    'Somers (1966)':
        'Somers, H. H. (1966). Statistical methods in literary analysis. In J. Leed (Ed.), The '
        'Computer and Literary Style: Introductory Essays and Studies (Kent Studies in English '
        '2, pp. 128–140). Kent, OH: Kent State University Press. The pages are from the '
        'reference list of Torruella & Capsada (2013), which names the editor Leeds; editor, '
        'title and series were verified from library catalogues. The primary source could not '
        'be obtained.',
    'Stachowski (2014)':
        'Stachowski, K. (2014). Standard Turkic C-type reduplications (Studia Turcologica '
        'Cracoviensia 14). Kraków: Jagiellonian University Press. ISBN 978-83-233-3790-4.',
    'Torruella & Capsada (2013)':
        'Torruella, J., & Capsada, R. (2013). Lexical statistics and tipological structures: '
        'A measure of lexical richness. Procedia - Social and Behavioral Sciences, 95, '
        '447–454. DOI 10.1016/j.sbspro.2013.10.668',
    'Tweedie & Baayen (1998)':
        'Tweedie, F. J., & Baayen, R. H. (1998). How variable may a constant be? '
        'Measures of lexical richness in perspective. Computers and the Humanities, '
        '32(5), 323–352. DOI 10.1023/A:1001749303137',
    'van Heuven et al. (2014)':
        'van Heuven, W. J. B., Mandera, P., Keuleers, E., & Brysbaert, M. (2014). '
        'SUBTLEX-UK: A new and improved word frequency database for British '
        'English. Quarterly Journal of Experimental Psychology, 67(6), 1176–1190. '
        'DOI 10.1080/17470218.2013.850521',
    'Xanthos & Gillis (2010)':
        'Xanthos, A., & Gillis, S. (2010). Quantifying the development of inflectional '
        'diversity. First Language, 30(2), 175–198. DOI 10.1177/0142723709359236',
    'Yule (1939)':
        'Yule, G. U. (1939). On sentence-length as a statistical characteristic of style in prose: '
        'With application to two cases of disputed authorship. Biometrika, 30(3/4), 363–390. '
        'JSTOR 2332655.',
    'Yule (1944)':
        'Yule, G. U. (1944). The Statistical Study of Literary Vocabulary. '
        'Cambridge University Press.',
    'Akana':
        'Akana — a Rust port of the Zemberek morphological analyzer, with Python '
        'bindings (Altai Yapay Zeka Teknolojileri A.Ş.). Version 0.12.0. '
        'github.com/altaidevorg/akana',
    'Zipf (1935)':
        'Zipf, G. K. (1935). The Psycho-Biology of Language: An Introduction to Dynamic '
        'Philology. Boston: Houghton Mifflin.',
    'Zheng et al. (2006)':
        'Zheng, R., Li, J., Chen, H., & Huang, Z. (2006). A framework for authorship identification '
        'of online messages: Writing-style features and classification techniques. Journal of the '
        'American Society for Information Science and Technology, 57(3), 378–393. '
        'DOI 10.1002/asi.20316',
    'Çetinkaya (2010)':
        'Çetinkaya, G. (2010). Türkçe metinlerin okunabilirlik düzeylerinin '
        'tanımlanması ve sınıflandırılması [Unpublished doctoral dissertation]. Ankara '
        'Üniversitesi, Sosyal Bilimler Enstitüsü. Advisor: Leylâ Uzun. 252 pp. '
        'hdl:20.500.12812/519962',
}
