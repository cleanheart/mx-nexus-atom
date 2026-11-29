# MX ATOM: বিসমিল্লাহ-প্রারম্ভ, আরবি ভাষা, রেফারেন্স ডিফেন্স ও মজলিস UI

## ১. অপরিবর্তনীয় invocation
Modern API `mx.atom_language.compile_invoked`-এ ATOM source শুরু হবে নির্ধারিত `بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ` দিয়ে, তারপর newline এবং মূল program। byte-level SHA-256 pinned; অন্য বানান, হারাকাত/হরফের পরিবর্তন বা silent normalization গৃহীত হয় না। উত্তরাধিকারসূত্রে থাকা `mx.native.parse`-এর পুরোনো fixture সংগতির জন্য এই strict প্রারম্ভের বাইরে আছে—এটি নতুন public API নয়।

## ২. গাণিতিক প্যাটার্নে কী পরীক্ষাযোগ্য
কোন text edition, Unicode codepoint নাকি grapheme, بِسْمِ-এর লিখনরীতি, টাশকিলসহ/বিহীন সংস্করণ—এসব নির্ধারণ না করে ১৯ বা অন্য কোনো ম্যাজিক সংখ্যার দাবি করা হবে না। `text_fingerprint` মোট codepoints/bytes ও SHA-256 মাপে। এটিকে কুরআনের অলৌকিকতার প্রমাণ বা আধ্যাত্মিক রক্ষাকবচ হিসেবে গণনা করা যায় না।

## ৩. প্রতিরক্ষা প্রটোকল
- `ISTIADHA` (আউযুবিল্লাহ), `AYAT_AL_KURSI_2_255`, এবং `FOUR_QUL_109/112/113/114` হলো source-reference **পরিচয়চিহ্ন**, নিজেরা পূর্ণ আয়াতের উদ্ধৃতি নয়।
- `MANZIL_COLLECTION`-এর নির্দিষ্ট edition, আয়াতের প্রকৃত তালিকা ও scholarly source যাচাই ছাড়া ৩০টি আয়াতের নির্দিষ্ট তালিকা বা কুরআনি শব্দ কল্পনা করা হবে না। প্রথাগত মানজিল সংকলন ভেদে তালিকা আলাদা হতে পারে।
- `TextReference.verify` exact source fingerprint মিলিয়ে বদল, বিকৃতি, ভুল source বা unreviewed content আটকাবে।
- এই সফটওয়্যার defense হলো **data provenance, source-integrity ও prompt-injection প্রতিরোধ**; কোনো অতিপ্রাকৃত সুরক্ষার দাবি নয়।

## ৪. নাহু/সরফ/বালাগাত/ফাসাহাত ও قرينة
একই আরবি লক্ষণের প্রাসঙ্গিক অর্থের জন্য `mx.qarina.interpret` context source, conflicting evidence, score ও uncertainty record করে। এটি প্রাথমিক সাধারণ semantic mechanism; প্রকৃত ই‘রাব, صرف-এর وزن বা بلاغة-এর অসংখ্য রূপ এখনো implement হয়নি। ৩২ ধরনের উট/৩২টি নামের দাবি এবং তাদের প্রসঙ্গভিত্তিক পার্থক্যকে verified corpus ছাড়া সত্য ধরে hardcode করা হয়নি। মূল বইয়ের নাম, শব্দ, উদ্ধৃতি, বিশ্লেষণ ও বিশ্বস্ত সংস্করণ সংগ্রহ করে তবেই type/lexeme table হবে।

## ৫. হাদিস, رجال ও AI
AI-র উত্তর নির্ভরযোগ্যতা রেকর্ডে **আমানাহ, দবত, যাচাইকৃত উৎস, ভুল স্বীকার ও সংশোধন** রাখা যাবে। এগুলোকে রিজাল শাস্ত্রের যথার্থ ঐতিহাসিক `ثقة` রাবি বা মুহাদ্দিসের `صحيح` সনদের সমতুল্য স্বীকৃতি হিসেবে চালানো যাবে না; প্রকৃত হাদিসের মর্যাদা নির্ধারণে সনদ-সমালোচনা ও যোগ্য মানব আলেম প্রয়োজন। জাল/ভুল বলে চিহ্নিত করার আগে নির্ভরযোগ্য উদ্ধৃতি, মতভেদ, সনদ/মতন ও অনুসন্ধানযোগ্য খণ্ডন প্রয়োজন।

## ৬. সামাজিক অ্যাপ এবং দশটি ব্যবসা
`apps/atom-majlis/index.html`-এ কোমল সবুজ-সোনালি, responsive, বাংলা ও আরবি-সমর্থিত offline UI। গবেষণা পোস্ট, লোকাল journal, মজলিস, ১০টি প্রস্তাবিত ব্যবসা বিভাগ, মাদরাসা ও সম্মেলনের স্থান আছে। এটি live Facebook alternative নয়; account verification, backend, user storage, payment, real-time messaging বা hosting নেই।

অপরিচিত/ছদ্মপরিচয় দিয়ে জনসমক্ষে বিভ্রান্তিমূলক গবেষণাপোস্ট ঠেকাতে সবার জন্য **সমান identity verification**, moderated pseudonym, privacy settings ও abuse reporting প্রস্তাবিত। নারী হওয়ার কারণে কোনো ব্যবহারকারীকে নিষিদ্ধ করা নয়; চাইলে যে কেউ নিজস্ব public visibility বন্ধ রাখতে পারবে। ব্যবহারকারীর আচরণ অনুযায়ী accessible থিম/পাঠ-পছন্দ বদলানো যায়, কিন্তু emotional manipulation, hidden persuasion বা discriminatory profiling নয়।

## ৭. Approval boundary
প্রাক্‌নির্ধারিত structural/byte integrity checks স্বয়ংক্রিয়। নতুন religious claim, language semantics, production release এবং private core import—সবই human owner-এর authenticated approval ও প্রয়োজনমতো বিষয়ভিত্তিক আলেম পর্যালোচনার অপেক্ষায়।

## ৮. যাচাইযোগ্য পথ
- `python -m unittest discover -s tests -v`
- `mx.atom_language.compile_invoked`, `mx.qarina.interpret`, `mx.sacred_protocol.defend_statement`, `mx.journal.validate_entry`
- CI artifact/result: GitHub Actions `mx-cloud.yml`; বাস্তব সফটওয়্যার test, deployment/traffic নয়।
