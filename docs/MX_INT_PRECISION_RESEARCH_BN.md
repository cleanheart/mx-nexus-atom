# MX ATOM — প্রথম ক্রস-রানটাইম ভাষাতাত্ত্বিক গবেষণা ফল (2026-11-29)

## প্রশ্ন
MX native `Int` কি নির্দিষ্ট আকারের signed 64-bit integer, JavaScript binary64 `Number`, না গণিতের পূর্ণসংখ্যা (unbounded mathematical integer)?

## কোড-ভিত্তিক সাক্ষ্য
`mx/semantics.py`-এর `evaluate()` প্রতিটি input-এর মান সর্বোচ্চ 10^15 রাখে এবং 10,000 items পর্যন্ত গ্রহণ করে, কিন্তু `sum(selected)`-এ Python arbitrary-precision integer ফেরত দেয়। ফলে ফলের আকার 64-bit সীমার বাইরে যেতে পারে।

## পুনরায় উৎপাদনযোগ্য counterexample
`values = [10**15] * 9999 + [2]`
- সবগুলো জোড় সংখ্যা
- ফলাফল: `9999000000000000002` (সঠিক গাণিতিক মান)
- ফল `2^63-1`-এর বেশি
- IEEE-754 binary64 floating-point-এ ফলের শেষ 2 আলাদা করে ঠিক রাখা যায় না
- JavaScript `Number`-এ ক্ষতি হতে পারে; নির্ভুল interoperability-র জন্য `BigInt`/decimal-string adapter বা নির্দিষ্ট overflow policy প্রয়োজন

## MX Language-এর সিদ্ধান্ত (প্রস্তাব)
1. `Int` একটি exact mathematical integer; `Float` ও `Int64` আলাদা type।
2. Native backend-এ BigInt বা exact checked lowering; নীরব overflow/precision loss নিষিদ্ধ।
3. JSON-এ বিশাল সংখ্যাকে untagged JSON number হিসেবে serialise না করে tagged decimal string করতে হবে।
4. Type checker-এ সব adapter-এর capability এবং result width যাচাই করতে হবে।
5. এই নিয়মের প্রথম deterministic regression tests যোগ করা হলো; পৃথক JavaScript/runtime differential tests এখনো বাকি।

## প্রমাণের সীমা
এটি ভাষার সফটওয়্যার semantics সংক্রান্ত গবেষণার ফল, কুরআনের ব্যাকরণ বা ধর্মীয় দাবির সত্যতা নয়। এখানে কোনো বহিঃস্থ AI মডেল সমালোচনার সাড়া দেয়নি।
