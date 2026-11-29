# MX NATIVE LANGUAGE — প্রাথমিক নকশা 0.1

অবস্থা: গবেষণামূলক ভাষা-নির্দেশনা; পূর্ণ compiler বা interpreter নয়।
উদ্দেশ্য: MX NEXUS ATOM-এর নিজস্ব typed semantic core, স্বতন্ত্র syntax, proof provenance ও ভাষা-adapter।
এই ভাষা আরবি ভাষার ব্যাকরণকে সরাসরি প্রোগ্রামিং নিয়ম বলে দাবি করে না; جذر/وزن/نحو ইঞ্জিনিয়ারিং অনুপ্রেরণা।

## স্তর
1. جذر = canonical operation/intent ID
2. صيغة/وزن = operation signature, pattern, type constraints
3. نحو = dependency graph and dataflow
4. معنى = semantics and context / ambiguity
5. منطق = typed inference and permitted transformations
6. تعليل = derivation record and justification
7. تحقيق = independent tests, source provenance, status
8. أثر = effect permissions, deterministic execution, audit

## প্রথম পরীক্ষামূলক MX syntax (নকশা; এখনো runnable নয়)
```mx
جذر SUM_EVEN
مدخل values: List<Int>
صيغة FILTER_EVEN_THEN_SUM
شرط item % 2 == 0
نتيجة Int
تحقيق reference: EVEN_SUM_SPEC_V1
حكم موقوف
```

`حكم موقوف` অপরিবর্তনীয় থাকছে, যতক্ষণ না বাস্তব semantic checker, property tests এবং independently sourced verification passes. 'accepted' কখনো source label নিজে দিয়ে হবে না।

## মাইলস্টোন
- [ ] MX lexer/parser: explicit grammar, Unicode normalization and error messages
- [ ] Typed MX-IR: numbers, precision, effects, source spans, provenance
- [ ] Reference interpreter in isolated sandbox (prototyping implementation language is replaceable)
- [ ] MX native compiler/runtime bootstrap and deterministic test vectors
- [ ] Cross-language adapters to Python/JS/SQL, differential tests
- [ ] Arabic/Bengali/English natural-language interfaces with separate ambiguity boundaries
- [ ] Cinematic trace from each MX operation, derivation and test
- [ ] Reviewed security boundaries and user-controlled approval

## স্থিতি
আজকের GitHub Actions Python tests হলো legacy bootstrap/CI, MX native language implementation নয়।
MX-native language design এখন project architectural priority; complete language support claim করা নিষিদ্ধ।
