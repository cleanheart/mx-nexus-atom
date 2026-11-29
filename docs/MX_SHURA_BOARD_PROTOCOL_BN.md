# MX শূরা গবেষণা-বোর্ড — প্রস্তাবিত বিধি v0.1

## ঐতিহাসিক অনুপ্রেরণা ও সীমা
ইমাম আবু হানিফার যৌথ ফিকহ-আলোচনা ও শূরা পদ্ধতি থেকে **বহুবিষয়ক আলোচনা, আপত্তি নথিভুক্ত করা এবং দলিলের ভিত্তিতে সিদ্ধান্ত** গ্রহণের শিক্ষা নেওয়া হয়েছে। অনেক গবেষণায় প্রায় ৪০ জনের কথা পাওয়া যায়; এখানে কোনো নির্দিষ্ট ঐতিহাসিক ৫০-সদস্যের তালিকা দাবি করা হয়নি। প্রযুক্তিগত সিদ্ধান্তকে শরয়ি ফতোয়া বলা হবে না।

## ATOM প্রস্তাবের পাঁচ পর্ব
1. **প্রস্তাব:** কমান্ডের ভাষা, সূত্র, expected semantics, input/output এবং provenance।
2. **স্বাধীন সমালোচনা:** পুনরাবৃত্তি, ভুল, বিরোধী উদাহরণ ও বিরুদ্ধ অবস্থান, প্রত্যেকে নিজের প্রকৃত পরিচয়ে।
3. **যাচাই:** lexical/parser/typing/property/differential/sandbox/security পরীক্ষা ও evidence hashes।
4. **শূরা পর্যালোচনা:** সিদ্ধান্তের পক্ষে-বিপক্ষে কারণ, unresolved objections এবং সীমা লিখিত হবে। অধিক ভোট = সত্য নয়।
5. **প্রকাশ:** চূড়ান্ত non-mechanical semantics, external effects, release/merge-এ প্রকল্প-মালিকের অনুমোদন। ভবিষ্যৎ AI শেখার নির্দেশ মানেই স্বয়ংক্রিয়ভাবে provider model upgrade নয়।

## স্বয়ংক্রিয় মঞ্জুরির সংকীর্ণ ক্ষেত্র
শুধু আগে থেকে অনুমোদিত **যান্ত্রিক নিয়ম** (উদাহরণ: বৈধ token kind, grammar shape, bounded deterministic test vector) পরীক্ষায় pass করলে `mechanical_validated` হতে পারে। এটি specification approval, tafsir, Arabic নাহু/সরফের চূড়ান্ত সত্যতা, model policy exception বা production release অনুমোদন নয়।

## সিদ্ধান্ত
- `pending`: অপর্যাপ্ত দলিল/পরীক্ষা/পর্যালোচনা
- `rejected`: পুনরুৎপাদনযোগ্য খণ্ডন, স্পষ্ট কারণ
- `mechanical_validated`: পূর্বনির্ধারিত যান্ত্রিক নিয়মের পরীক্ষা পাস, সীমিত সত্যতা
- `approved_by_owner`: মালিক পর্যালোচনা ও অনুমোদন করেছেন—authenticated identity, commit ও scope স্বাধীনভাবে যাচাই করা বাধ্যতামূলক; বর্তমানে কোডে এই বাহ্যিক যাচাই নেই, তাই কোনো পরীক্ষামূলক boolean দিয়ে এই অবস্থা তৈরি হয় না

## পর্যালোচক-গণনার নীতি
নামমাত্র ৪০/৫০/১০০টি role দিয়ে মিথ্যা quorum তৈরি করা যাবে না। বাস্তব ব্যক্তি/মডেল সাড়া ছাড়া সদস্য গণনা নিষিদ্ধ। বিভিন্ন মডেলের মতও একই উৎস নির্ভর হতে পারে। বিশেষজ্ঞ ভাষাতাত্ত্বিক/শরয়ি দাবি হলে উপযুক্ত মানব-পর্যালোচনা বাকি থাকবে।

## প্রতিটি কমান্ডের Evidence Card
Command ID; source commit SHA; claimed rule; provenance; review identities/response receipt; dissent; test commands and CI URL; decision; owner sign-off scope; costs; security impact.

## পর্যবেক্ষণ
বোর্ডের `mechanical_validated` ও `approved_by_owner` একই নয়। স্বয়ংক্রিয় পরীক্ষায় পাশ করা নিয়ম পরীক্ষামূলক স্তরে ব্যবহারযোগ্য, মালিকের অনুমোদন ছাড়া প্রোডাকশন প্রকাশযোগ্য নয়।
