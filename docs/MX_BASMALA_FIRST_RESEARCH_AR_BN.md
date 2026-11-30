بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# البحث الأول في البسملة: تحليل النص، العلاقات، والفرضيات الرياضية
**معرّف البحث:** MX-QMC-BASMALA-001
**التاريخ:** ٣٠ نوفمبر ٢٠٢٦
**الحالة:** حسابات نصية قابلة للتكرار (MEASURED) + فرضيات نحوية موثقة (REVIEW PENDING)
**اللغة الأصلية:** العربية؛ বাংলা এই প্রতিবেদনের অনুবাদ ও ব্যাখ্যা।

## ١. النص المرجعي والنص الذي أدخله المستخدم
- النص المثبَّت سابقاً في مشروع MX ATOM:
`بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ`
- نص الطلب كما ورد:
`بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيم`
- الاختلاف: لا توجد كسرة أخيرة في الإدخال الثاني، في حين توجد في المرجع المثبَّت. لا يجوز للبرنامج أن يصحّح إدخال المستخدم بصمت.
- هذا **ليس** ادعاء أن نص المشروع هو نسخة ممسوحة متحقق منها من مصحف المدينة؛ يلزم تثبيت ملف Tanzil وروايته وإصداره وترخيصه لاحقاً. المشروع يملك فقط بصمة لنصه المثبَّت.
- Reference SHA-256: `a83ca7b2c2b3d1ef0c5dd0a0d10ae2704707602ed48cfca8268df5453a69cb34`
- User-input SHA-256: `832555e797a44e414ef092c0e1ad2224630c916233017a5459118dc2191dd0bb`

## ٢. اصطلاحات العدّ المحددة
1. Word = separated by Python whitespace splitting; `بِسْمِ` is one written word although `بِ` is morphologically a prefixed preposition.
2. Base letter = Unicode General Category starts with `L` (in an Arabic token).
3. Mark = Unicode nonspacing mark `Mn`; this includes tashkeel, shadda, sukun, and U+0670 superscript alif.
4. The raw-text digest is over exact original UTF-8 (no silent change).
5. Therefore the common assertion `19 letters` is **conditional on this orthography and letter-counting convention**, not universal over every inscription, recitation or edition.

| اللفظ | عدد الحروف الأساس |
|---|---:|
| بِسْمِ | ٣ |
| اللَّهِ | ٤ |
| الرَّحْمَٰنِ | ٦ |
| الرَّحِيمِ | ٦ |
| **المجموع** | **١٩** |

Results measured locally:
- pinned text: 4 written words; 19 base letters; 16 combining marks; 3 spaces; 38 Unicode codepoints.
- user text: 4 written words; 19 base letters; 15 combining marks; 3 spaces; 37 codepoints.
- Differences: Δletters = 0; Δmarks = −1; Δcodepoints = −1; exact hash mismatch (as expected).

### الصياغة الرياضية الأولية
`L = (3, 4, 6, 6)`; `sum(L) = 19`.
`M_pinned = 16`; `M_input = 15`.
`HASH(pinned) != HASH(input)`.
This is a **measured textual property**, not a proven divine arithmetic code, security defense, or independently derived compiler design.

## ٣. التحليل النحوي والصرفي المبدئي
**التحليل المصدرّي:** Quranic Arabic Corpus, 1:1, notes four written words. Prefixed `بـ` is preposition and `اسم` noun in genitive; `الله` proper noun in genitive; `الرحمن` and `الرحيم` both genitive adjectives in their annotation.
- https://corpus.quran.com/wordbyword.jsp?chapter=1&verse=1
- https://corpus.quran.com/treebank.jsp?chapter=1&verse=1

**تفسير الإعراب:** إعراب القرآن للنحاس: اختلاف تقدير المحذوف بعد الجار والمجرور؛ ونعتية `الرحمن` و`الرحيم` في الوجه المذكور، مع ذكر احتمالات رفع أو نصب في وجوه أخرى.
- https://www.islamweb.net/ar/library/content/232/2/

أسئلة قبل ترميز الدلالة:
- ما متعلَّق الجار والمجرور؟ فعل مقدّر أم اسم مقدّر، وكيف تتغيّر الدلالة؟
- كيف نمثل علاقة الإضافة `اسم الله` وعلاقتي النعت مع الاحتفاظ بالأوجه الأخرى؟
- ما الفروق الدلالية الموثقة بين `الرحمن` و`الرحيم` دون اختلاق حقيقة لغوية؟
- هل الشدة والألف الصغيرة جزء من تعريف الحرف في هذا الاختبار أم علامة منفصلة؟

### graph أولي للدراسة لا للحكم النهائي
`بِ` → (حرف جر) → `اسْمِ`
`اسم` → (إضافة) → `الله`
`الله` → (نعت، وجه مشهور) → `الرحمن`
`الله` → (نعت ثان، وجه مشهور) → `الرحيم`
بالإضافة إلى متعلّق مقدر لم يُحسم هنا. The graph stores sourced candidate relations, not the final authoritative parse.

## ٤. اختبار الاعتراض
A. Remove final kasra: letter count unchanged, mark count changes, digest changes.
B. Change one Arabic letter: letter count unchanged, digest changes.
C. Add whitespace: words/letters unchanged, exact digest changes.
D. Use imlaei versus Uthmani or differing counting convention: measured values may change, so comparison must pin edition.
E. Spelling equality does not prove correct parsing or meaning; qualified review is separate.

## ٥. تحويل النتيجة إلى MX ATOM
New isolated Python module: `mx/basmala_mathematics.py`; test suite `tests/test_basmala_mathematics.py`. Tested formulas:
`text_vector(text)`, `compare_variant(text, reference)`, `study_basmala()`.
Future bridge: source-pinned token boundaries → candidate syntactic graph → contextual evidence validation → typed IR → executable ATOM function with explicit error types and audit.

## ٦. سجل الادّعاءات
| Claim | State | Why |
|---|---|---|
| Four whitespace-delimited written words in pinned text | MEASURED | deterministic rule |
| 19 Unicode base letters, vector 3–4–6–6 | MEASURED | deterministic rule |
| Mark difference on final word | MEASURED | original inputs |
| Standard genitive syntax with two adjectives | SOURCE-SUPPORTED, REVIEW OPEN | Quranic Arabic Corpus and al-Nahhas |
| Only one uncontested grammatical parse | NOT ESTABLISHED | historical alternative analyses |
| Quranic invariant generalizable to all languages / commands | HYPOTHESIS, NOT TESTED | no independent formal proof |
| Intrinsic 99% hacker immunity | UNSUPPORTED | a linguistic metric is not a penetration test |

## ٧. বাংলা সংক্ষিপ্ত বিবরণ
আজ আমরা বিসমিল্লাহর চারটি লিখিত শব্দের অক্ষর-ভেক্টর `[৩,৪,৬,৬]` এবং ১৯ অক্ষরের নির্দিষ্ট Unicode গণনা পেয়েছি। আপনার লিখিত পাঠে শেষ কাসরা না থাকায় অক্ষর সমান থেকেও চিহ্ন ও fingerprint পরিবর্তিত হয়েছে। ভাষাগতভাবে `ب`-এর হরফে জার, `اسم`-এর বিশেষ্য, `الله`-র ইদাফা-সম্পর্ক এবং `الرحمن`/ `الرحيم`-এর নাত-সম্পর্ক প্রাথমিক সূত্রভিত্তিক গবেষণার বিষয়। এখনো সেটিকে অনন্য গাণিতিক সূত্র বা সাইবার-নিরাপত্তার প্রমাণ ঘোষণা করিনি।

## ٨. ماذا بعد؟
First verify independently licensed Quran edition and exact verse spelling/Unicode, then obtain alternate i‘rab variants and trace the syntactic graph with scholarly sources. Only after tests of alternate source text, independent counterexamples and a manually reviewed grammar graph may a new ATOM semantic rule be accepted.

**العبرة ليست في الرقم وحده، بل في تعريفه وسياقه وتكرار برهانه.**
