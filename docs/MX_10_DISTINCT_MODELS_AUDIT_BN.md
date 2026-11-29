# MX ATOM: ১০টি ভিন্ন AI মডেলের গবেষণা — প্রমাণ যাচাই (2026-11-29 UTC)

## পরীক্ষার প্রকৃত অবস্থা
- **১০টি ভিন্ন underlying open-weight model checkpoint-এর প্রকৃত completion response এসেছে।** প্রতিটি output আলাদা GitHub Actions artifact-এ আছে; SHA-256 digest পুনরায় মিলানো হয়েছে।
- Qwen2.5 Instruct 0.5B, Qwen2.5 Coder 0.5B, Qwen3 0.6B, SmolLM2 360M, TinyLlama 1.1B, LFM2 350M, LFM2.5 1.2B, Gemma 3 270M, DeepSeek Coder 1.3B, IBM Granite 3.3 2B।
- **শুধু ২টি উত্তর আংশিক গবেষণায় উপযোগী।** বাকি আটটি অসংলগ্ন, অসম্পূর্ণ, অনির্ভুল বা অপর্যাপ্ত। ১০টি ভিন্ন model response পাওয়া **১০টি যোগ্য গবেষকের নিশ্চয়তা নয়**।
- কোনো paid AI API call হয়নি। GitHub Actions-এর উপলব্ধ quota ও free-use সীমা প্রযোজ্য।
- এক মডেলের দশ role session আগের ডেমো—এবারের গণনায় নেই।

## প্রমাণ
- [৮টি সফল model receipts সহ মূল matrix run](https://github.com/cleanheart/mx-nexus-atom/actions/runs/46293918235)
- [Qwen3 non-thinking mode successful retry](https://github.com/cleanheart/mx-nexus-atom/actions/runs/46294100400)
- [DeepSeek Coder successful retry](https://github.com/cleanheart/mx-nexus-atom/actions/runs/46294247552)
- প্রত্যেক workflow-run-এর artifacts-এ আসল response, model ref, slot, digest, GitHub SHA ও run ID আছে।
- বৈধ distinct-source receipt এর জন্য `tools/audit_distinct_research.py`-এর gate ও tests প্রযোজ্য।

## গবেষণার নির্দিষ্ট প্রশ্ন
`SUM_EVEN([10**15]*9999+[2])`-এর নিখুঁত ফল `9999000000000000002`। Python exact integer সঠিক ফল দেয়, কিন্তু signed Int64 overflow এবং binary64 float-এ নির্ভুলতা হারানোর সমস্যা রয়েছে।

## গবেষক-আলোচনার সামগ্রিক নির্যাস
- Qwen2.5 Instruct: প্রাথমিক exact integer কথা বলেছে, কিন্তু ব্যাখ্যা কাটা এবং ভুল মান উল্লেখ।
- Qwen2.5 Coder: সত্য সাধারণীকরণ, কার্যকর counterexample দেয়নি।
- Qwen3: exact integer-কে 64-bit-এ বাধ্য করার ভুল দাবি।
- SmolLM2: গবেষণায় অংশ না নিয়ে সীমাবদ্ধতার সাধারণ বক্তব্য।
- TinyLlama: প্রশ্ন আংশিক পুনরাবৃত্তি।
- LFM2: অযৌক্তিক fractional formula; প্রত্যাখ্যাত।
- LFM2.5: overflow সমস্যাটি ধরেছে, কিন্তু সমাধান অপর্যাপ্ত।
- Gemma: মূল test/rule দেয়নি।
- DeepSeek Coder: অপ্রাসঙ্গিক প্রত্যাখ্যান ও repetitive output।
- IBM Granite: ফলের প্রয়োজনীয় range ধরে exact handling/overflow-বিরোধী মত দিয়েছে, তবে actionable test অসম্পূর্ণ।

## বাস্তব সিদ্ধান্ত
**শুধু একটি পরীক্ষণযোগ্য প্রস্তাব:** ATOM `Int` গণিতের exact integer হবে; `Int64`/binary64/JavaScript adapters-এ explicit checked conversion বা tagged decimal/BigInt ব্যবহার করতে হবে। এটি এখনো চূড়ান্ত ভাষা specification approval নয়।

## শূরা-ধাঁচের বোর্ড
এই ১০টি সাড়া সাধারণ source material। সবচেয়ে ভালো বক্তব্যও পুনরুৎপাদনযোগ্য test, independent language design review ও মালিক অনুমোদন ছাড়া specification-এ যাবে না। ভুল বক্তব্য বহুমতের জোরে গ্রহণ করা নিষিদ্ধ।

## অবস্থা
- Distinct underlying models that actually returned responses: **10**
- Distinct qualified language researchers verified: **not established**
- Final semantic rule approved by owner: **no**
- Production ATOM language shipped: **no**
- Private core repo remains private; public commons repository creation remains blocked by connector capability.
