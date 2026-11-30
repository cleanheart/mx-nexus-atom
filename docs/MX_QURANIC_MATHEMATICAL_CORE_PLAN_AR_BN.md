بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# النواة الرياضية القرآنية للغة MX ATOM
## خطة البحث والتطوير — الاثنين ٣٠ نوفمبر ٢٠٢٦
Mission: MX-QMC-001
Original language: العربية; বাংলা ও অন্যান্য ভাষা অনুবাদ-স্তর।
Status: RESEARCH PLAN; no Quranic-mathematical coding theorem has yet been demonstrated.

## الرؤية
ندرس العلاقات بين اللفظ والصرف والنحو والبلاغة والفصاحة والقرينة والمنطق في نصّ قرآني موثّق، ثم نحوّل العلاقات المختبرة إلى قواعد قابلة لإعادة الحساب داخل لغة MX ATOM.

الأصلُ في البناءِ المعنى، وفي الفهمِ القرينةُ، وفي التحقّقِ البرهانُ، والكلمةُ لفظٌ وُضع لمعنى مفردٍ.

## ١ — مصدر النص: المصدر قبل العدد
- النص المرجعي المقترح: Tanzil Uthmani v1.1 بنقل حفص عن عاصم، بعد تنزيل النسخة الأصلية وفحص ترخيصها والتحقق من بصمتها.
- https://tanzil.net/docs/uthmani
- https://tanzil.net/docs/download
- النص المقارن: https://quran.com/al-fatihah
- مقارنات الشرح الصرفي والتركيبي: https://corpus.quran.com/documentation/
- Preserve raw UTF-8 exactly with source version, riwaya, edition, verse segmentation, license, URL, sha256.
- Any normalized or stripped-diacritic derivative is a *separate analytical view*. Never overwrite, silently rewrite, or call an arbitrary Unicode normalization the canonical sacred text.
- فاتحة الكتاب: seven verses by standard counting; the position/numbering of basmala differs by counting tradition. Freeze a verse-counting convention before calculating verse indices; store alternatives transparently.
- لا يجوز اعتبار التطابق العددي حقيقة مستقلة دون ذكر الرواية، الرسم، التشكيل، معيار عد الحروف، والفصل بين الكلمات.

## ٢ — وحدات العمل
QuranTextEdition(id, riwaya, rasm, verse_numbering, sha256, license_ref);
Ayah(source_id, location, original_utf8);
Token(source_span, written_form, morphological_segments);
Morph(root, pattern, lemma, part_of_speech, supported_source);
SyntaxEdge(governor, dependent, i3rab, scholar_review);
RhetoricalClaim(kind, scope, interpretation, cited_text);
Qarina(sense, context_span, evidence, uncertainty);
FormalRule(preconditions, proof_claim, counterexample_set, version, independent_review);
ATOMCommand(grammar, semantics, test_receipts, capability_permissions).

## ٣ — أول برنامج اختبار
للبسملة:
1. تثبيت الطبعة واللفظ والمعرّفات وتجزئة الكلمات من دون العبث بالأصل.
2. قياس عدد الوحدات اللفظية وأطوالها، مع تعريف واضح للكلمة والحرف والحركات والألف الصغيرة والشدة، وعدم ادعاء رقم ثابت عبر كل conventions.
3. سجل للعلاقات النحوية بين الاسم والحرف والإضافة والصفة، على أساس مراجع إعراب مستقلة، لا على التخمين.
4. التمييز بين الوصف العددي والفرضية العلمية والبرهان الصوري والحكم العقدي.
5. تعريف مثال قابل للتنفيذ في ATOM: `tokenize_ar`, `source_hash`, `edge`, `resolve_by_qarinah`, `require_evidence`, `reject_unreviewed` — these are proposed APIs until tested.

## ٤ — التدرج الشهري
الأسبوع ١: الأصل الموثّق، البسملة والفاتحة، قواعد العد واختبارات المصدر.
الأسبوع ٢: الصرف والنحو والعلاقات النحوية المنسوبة للمراجع.
الأسبوع ٣: البلاغة والفصاحة والمنطق والقرائن والتعدد الدلالي.
الأسبوع ٤: Graph -> typed IR -> executable micro-functions with independent regression tests.
No promise a discovered universal formula by week 4; publish failures and unresolved questions.

## ٥ — خطة التحقق
- Separate `OBSERVED` (recomputed exact count), `HYPOTHESIS`, `REVIEWED_LINGUISTIC_INTERPRETATION`, `PROVEN_FORMAL_INVARIANT`, `REFUTED_BY_COUNTEREXAMPLE`.
- Never label derived word counts as supernatural, a verified Quranic miracle, or automatic cybersecurity protection.
- Independent reproduction: independent implementations in Python and TypeScript using pinned source and segmentation conventions.
- Test perturbation: change one codepoint, remove haraka, swap token, change word-order; report changed numeric outputs and semantic uncertainty explicitly.
- 4 independent researchers + 3 critics: only genuine API receipts and actual reviews, no assumed connections.
- Owner approval before code deploy. Prevent prompt injection and data exfiltration via capability checks, immutable evidence stores, sandbox, roles, signed releases.

## ٦ — خطة المختبر اليوم: الاثنين ٣٠ نوفمبر ٢٠٢٦
A. Create first manifest for the textual edition and precisely document basmala alternatives.
B. Define JSON schema for source, segmentation and analytical results.
C. Compare existing `mx.sacred_protocol`, `mx.arabic_evidence`, `mx.research_lab`, `mx.qarina` to the manifest and file engineering issues for gaps.
D. First reproducible local tests with independently reviewed transliterations/segmentation rules.
E. Save Arabic-first report and Bangla translation, with PASS / FAIL / NOT_TESTED labels.

## ٧ — مراحل الإطلاق
- Private core remains protected.
- Open-source research commons may be published separately after owner authorization, respecting licensing (Tanzil attribution, Quranic Arabic Corpus terms), no leakage of credentials or private records.
- Local Android Research Lab can display only verifiable completed runs; not pretend 4 paid/other providers are connected.
- No software is inherently unhackable or guaranteed 99% hack-proof due to its language or mathematical patterns. Correct security claims require a threat model, audited code and measured penetration tests.

## ملحوظة عن المسؤولية
Computational annotation is not a substitute for qualified Arabic specialists and Quranic scholars. Numerical regularities are subject to convention and selection bias. A correct programming-rule proof can be meaningful engineering even if the proposed theological implication remains untested.

## Outcomes
Week-1 deliverables: Quran text provenance manifest, basmala and Al-Fatiha source mapping, isolated calculation functions, independent tests, failure cases, publication-ready Arabic research summary.
