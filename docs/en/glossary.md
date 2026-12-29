# Glossary

This page gives the terms used in the documentation, their Turkish equivalents and their meanings.

## The tool's concepts

| Term | Turkish | Meaning |
|---|---|---|
| **feature** | öznitelik | Any number the tool computes for a text (`ttr`, `atesman`) |
| **key** | anahtar | A feature's name; a key in the dictionary `analyze` returns |
| **group** | grup | One of the 14 sets features belong to (`lexical`, `readability`…; 15 with `custom_ngrams`) |
| **citation** | künye | A short pointer to the source, for example `Ateşman (1997)` |
| **reference** | kaynakça kaydı | The full information about a publication, as written in a bibliography |
| **pipeline** | çözümleme hattı | The steps from raw text to numbers: spaCy, Akana and the tool's own rules |
| **scale** | ölçek | The kind of value: `ratio_0_1`, `score`, `count`… |
| **segment** | parça | A slice of text produced by `segment_text` |
| **label** | etiket | A name for a text in a corpus, such as its author or genre. Taken from the folder name, the file name or the CSV |
| **parameter** | parametre | A window size, threshold or sample count you can change (`FeatureParams`) |
| **n-gram** | sözcük dizisi | Adjacent words, lemmas or part-of-speech tags; counted with `custom_ngrams` |

## Language processing

| Term | Turkish | Meaning |
|---|---|---|
| **token** | türce | The smallest unit spaCy splits text into; punctuation is a token of its own. In the type-token ratio, each word instance in a text |
| **type** | tür | One of the distinct words in a text; `house` occurring three times is one type |
| **type-token ratio (TTR)** | tür/türce oranı | Number of types ÷ number of tokens |
| **lemma** | sözlükbirim | A word's form with inflection dropped. In Turkish it is the stem. Derivational suffixes stay, verbs are written without -mak/-mek (`gazetecilerin` → `gazeteci`, `geldi` → `gel`). From Akana. In English it is spaCy's lemma (`went` → `go`) |
| **morpheme** | biçimbirim | The smallest meaningful unit of a language, a root or a suffix. Turkish `kitaplar` has two (`kitap` + `-lar`) |
| **part of speech** | sözcük türü | The grammatical class of a word: noun, verb, adjective, adverb… |
| **POS tag** | sözcük türü etiketi | One of the 17 Universal Dependencies part-of-speech tags (`NOUN`, `VERB`, `ADJ`…) |
| **dependency** | bağımlılık | The link the parser draws between two words of a sentence |
| **parser** | ayrıştırıcı | The component that derives a sentence's dependency structure (spaCy) |
| **analyzer** | çözümleyici | A component that gives a text tags, lemmas or morphemes; in this tool spaCy and Akana |
| **named entity recognizer** | ad tanıyıcı | The component that finds person, place and organization names in a text; in this tool, Akana's for Turkish and spaCy's for English |
| **sentence boundary** | tümce sınırı | Where a sentence ends; found with the tool's own rule |
| **content word** | içeriksel sözcük | A word that carries meaning on its own. In the tool: nouns, proper nouns, verbs, adjectives and adverbs |
| **phoneme** | sesbirim | The smallest sound unit of a language that distinguishes meaning. The tool works with letters, not phonemes |
| **syllable** | seslem | A sound or group of sounds said in one go. Turkish `dilbilim` has three (`dil-bi-lim`) |
| **cohesion** | bağlaşıklık | The links between language elements on the surface of a text, for example through pronouns and repeated words |
| **coherence** | bağdaşıklık | The unity of a text in its concepts and the links between them |

## Measurement

| Term | Turkish | Meaning |
|---|---|---|
| **word** | sözcük | A whitespace-separated piece with edge punctuation stripped, containing a letter or digit; the word the tool counts |
| **sentence** | tümce | A unit that ends by the tool's sentence rule (`basic` or `complex`) |
| **corpus** | derlem | Texts selected and brought together for a purpose |
| **measure** | ölçü | A property of a text expressed as a number (MTLD, the Ateşman score) |
| **lexical diversity** | sözcüksel çeşitlilik | How many different words a text uses (TTR, MATTR, MTLD) |
| **lexical richness** | sözcüksel zenginlik | The breadth of the vocabulary; covers the diversity and frequency measures |
| **lexical density** | sözcüksel yoğunluk | The share of content words among all words |
| **dependency distance** | bağımlılık uzaklığı | The difference between the positions of two linked words |
| **hierarchical distance** | hiyerarşik uzaklık | A word's distance from the root of the dependency tree |
| **readability** | okunabilirlik | How easy or hard a text is to read |
| **readability formula** | okunabilirlik formülü | A formula that estimates readability from word and sentence properties |
| **h-point** | h-noktası | When words are ordered by frequency, the place where the rank equals the frequency |
| **thematic concentration** | tematik yoğunlaşma | How much a text concentrates on a few content words |
| **hapax legomenon** | hapax | A word occurring exactly once in the text |
| **stroke** | vuruş | Every non-space character (the input to ARI) |
| **window** | pencere | A run of consecutive words measured at a time |
| **threshold** | eşik | The boundary value between two cases. For example, an English sentence shorter than 9 words counts as short |
| **percentile** | yüzdelik | The boundary with a given percentage of the values below it. For example, 85% of the sentences are not longer than the 85th percentile |
| **median** | ortanca | The middle value of ordered values (the 50th percentile) |
| **calibration** | kalibrasyon | Setting a threshold by measuring it in a corpus |
| **not a number (NaN)** | sayı değil | The mark for a value that cannot be computed for this text |

## Verification

| Term | Turkish | Meaning |
|---|---|---|
| **literature** | alanyazın | The body of publications on a subject |
| **literature measure** | alanyazın ölçüsü | A measure with a name in the literature; it has a citation |
| **tag ratio** | etiket oranı | The share in the text of a tag given by an analyzer (⚫) |
| **plain definition** | yalın tanım | A feature without a source in the literature (⚪) |
| **tool-specific** | araca özgü | A feature whose formula or concept comes from the literature but whose form is this tool's decision (🔧) |
| **calibrated** | kalibre edilmiş | A feature whose threshold was found by measuring corpora for this tool (📐) |
| **primary source** | birincil kaynak | The publication that proposed the measure |
| **secondary source** | ikincil kaynak | A source that reports the measure from another publication |
| **as cited in** | aktaran (akt.) | Shows the secondary source used when the primary source could not be obtained |
| **comparison** | karşılaştırma | Putting the tool's result next to the result the source published for the same text or numbers |
| **match** | örtüşen | The tool's result equals the source's; a difference of up to 1% is accepted (✅) |
| **documented deviation** | belgelenmiş sapma | The difference is over 1%, its cause is known and stated in the report (🟡) |
| **open** | açık | No published example was found to compare with (🔍) |
| **mismatch** | uyuşmazlık | The difference is over 1% and its cause is unknown (❌) |
| **relative tolerance** | göreli tolerans | The largest difference accepted: 1% of the published value |
| **end-to-end comparison** | uçtan uca karşılaştırma | A comparison in which the tool processes the source's text from start to finish |
| **formula comparison** | formül karşılaştırması | A comparison in which the numbers given by the source are put directly into the formula |
