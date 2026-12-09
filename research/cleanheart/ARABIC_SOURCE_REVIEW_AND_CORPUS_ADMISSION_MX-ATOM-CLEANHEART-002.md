بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# Arabic Source Review and Qur'anic Corpus Admission Note

**Mission:** MX-ATOM-CLEANHEART-002  
**Branch:** research/atom-semantic-prototype-001  
**Status:** DESK RESEARCH / PROVISIONAL ANNOTATION; NOT A SCHOLARLY SIGN-OFF

## 1. Isti'adhah: source-backed baseline

Text under study:

`أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ`

The consulted *I'rab al-Qur'an* material attributed to Ahmad Ubayd al-Da'as records:

- أَعُوذُ: فعل مضارع مرفوع؛ its subject is an obligatory implicit pronoun تقديره أنا.
- بِاللَّهِ: جار ومجرور متعلقان بالفعل أَعُوذُ.
- مِنَ الشَّيْطَانِ: جار ومجرور متعلقان بالفعل أَعُوذُ.
- الرَّجِيمِ: صفة للشيطان.
- The sentence is ابتدائية لا محل لها من الإعراب.

Muhyi al-Din al-Darwish's *I'rab al-Qur'an wa Bayanuhu* additionally discusses the verb's morphological pattern and the lexical alternatives for الرَّجِيم (including فعيل بمعنى مفعول and فعيل بمعنى فاعل). These lexical alternatives must remain attributed alternatives, not one forced lemma gloss.

Reference pages consulted:
- https://khzanah.com/books/23584/text/ar/1
- https://qurangallery.com/maktabah/book/2163/00

This is a source-based baseline, not a claim that all grammatical or lexical discussions are exhausted. The source and edition metadata of the printed works must be fully catalogued before building a gold annotation set.

## 2. Basmalah: source-backed baseline and alternatives

Text under study:

`بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ`

Common school parsing in the consulted references:

- الباء: حرف جر.
- اسم: اسم مجرور بالباء، وهو مضاف.
- لفظ الجلالة: مضاف إليه مجرور.
- الرَّحْمَٰنِ and الرَّحِيمِ: commonly parsed as نعتان مجروران للفظ الجلالة.

The شبه الجملة بِسْمِ اللَّهِ may be attached to an omitted verb, commonly estimated as أبتدئ / أبدأ, or explained through an omitted nominal predicate such as ابتدائي. The exact omitted governor is contextual and should be stored as an attributed analysis choice.

A separate grammatical discussion reports alternatives for الرَّحْمَٰنِ and الرَّحِيمِ as نعت or بدل, and discusses contextual governing relations. ATOM must preserve the selected recitational form and distinguish syntactically admissible analysis from what is actually recited; a grammatical possibility is not permission to alter Qur'anic recitation.

References consulted:
- https://khzanah.com/books/23584/text/ar/1
- https://www.alukah.net/library/1175/126196/إعراب-بسم-الله-الرحمن-الرحيم/
- https://www.alukah.net/publications_competitions/1001/165280/إعراب-البسملة/

## 3. Corpus source candidate — not yet admitted

Candidate for the first digital corpus manifest:

- Publisher: Tanzil Project
- Text: Tanzil Qur'an Text, Uthmani, Version 1.1
- Candidate riwayah: Hafs 'an 'Asim (must be confirmed against the downloaded source metadata and an independent Mushaf check)
- Format: UTF-8
- Licence: CC BY 3.0 with a verbatim-only condition; the text must not be changed, source attribution/link and copyright notice must be retained.
- Official download page: https://tanzil.net/pub/download/index.php
- Official documentation: https://tanzil.net/docs/download
- FAQ: https://tanzil.ca/docs/faq

Admission is BLOCKED until the exact downloaded archive/file is stored without alteration and the following are recorded: retrieval timestamp, exact filename, byte size, SHA-256, release/version, selected script/options, copyright block, riwayah evidence, surah/ayah map, and independent comparison against a named Mushaf edition.

Do not copy a third-party hash as if it were the hash of our downloaded artifact. Do not normalize the source in place. Any search/analysis form must be a derived dataset with its own transformation ID and digest. The source file itself must remain verbatim under the source licence.

## 4. Counting and orthography policy

No generic "Arabic letter count" exists for this system until the unit is declared. Each result must distinguish at least:

- UTF-8 bytes;
- Unicode code points;
- grapheme clusters;
- Arabic orthographic letters under a named policy;
- rasm units under a named policy;
- harakat/diacritics and Qur'anic annotation signs;
- tokens/words under a named segmentation policy;
- morphemes/clitics under a named morphology model;
- roots/lemmas under a named lexicon/analyser;
- ayahs under a named numbering convention.

NFC is not a licence to rewrite source bytes. The exact raw byte hash is computed before transformations. A transformation must emit a new artifact, retain the source hash, and describe every operation. The current ATOM lexer is not a Qur'anic Unicode corpus parser and must not be used to tokenize full Uthmani text.

## 5. Initial scope gate

The first admitted research set should contain only the two supplied invocations as standalone linguistic study strings, with provenance and attributed grammar notes. Surah al-Fatihah should be ingested only after corpus admission. The isti'adhah remains an invocation outside the Qur'anic surah corpus. Basmalah handling must follow the chosen source edition and verse-numbering convention; do not insert or remove it programmatically.

No full-corpus text, verified numerical pattern, final i'rab gold label, or independent specialist approval is claimed by this note.
