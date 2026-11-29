بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX ATOM — سياسة عدم الإنفاق المالي / Zero-cash execution contract

## মৌলিক প্রতিশ্রুতি
**কোনো নতুন টাকা বিনিয়োগ, paid provider API, paid video credit, credit-card billing, নতুন subscription বা স্বয়ংক্রিয় financial charge এই প্রকল্পে অনুমোদিত নয়।** কোডে `mx.free_only.authorize_zero_payment` ব্যবহার করলে অপারেটর-অনুমতি, verified free allowance, অবশিষ্ট quota, payment-method প্রয়োজন না হওয়া এবং billed units শূন্য হওয়ার শর্ত ছাড়া remote inference যাবে না। এটি policy helper; সব তৃতীয়পক্ষ সেবার ওপর নিজে থেকে enforce হয় না—প্রতিটি adapter-এ সংযোগ দিতে হবে।

## ফিচার বাদ নয়; বাস্তব অবস্থা স্বচ্ছ
1. Offline Android feed, personal AI cards, journal, drafts, device-selected books/video, TTS, user skills and owner-device unlock: **implemented in prototype**.
2. Public login, multi-user chat, online AI teacher, global feed, E2EE, permanent hosting: **planned, not shipped**; zero-cost allowances/peer-to-peer modes যাচাই ছাড়া launch নয়।
3. AI video: storyboard/TTS/local files available; local open-weight rendering requires suitable hardware/large model weights, or explicit provider-free tier; never conceal provider, cost or data sharing.
4. YouTube OAuth/upload/creator revenue: user-owned approved account, API quota, copyright + monetization rules; no guaranteed revenue or free unlimited output.
5. AI model integrations: 11 app-name catalog cards now; authentic provider agents require authorized API/official connector and real response receipt.
6. Universal MX ATOM compiler: current Arabic-first grammar/IR is preliminary; interoperable future compilers tracked separately.
7. 10 business modules: interface placeholders now; billing and sales **not operating**.
8. Under-10 GB target applies to device client + selected personal files, not unlimited global video storage and model weights.

## Free-compute truth
No provider service is obliged to provide free API access, unlimited GPU, uptime or free storage. Phone/PC compute has energy and bandwidth costs and existing cloud services have quotas. If a feature has no available free compliant backend, display `UNAVAILABLE_NO_FREE_PROVIDER`, retain design, and do not silently use paid APIs. An emulator/mock is not a delivered real service.

## Acceptance
Every advertised feature has an implementation status: `LIVE_LOCAL`, `LIVE_ZERO_COST_WITH_QUOTA`, `BLOCKED_NO_FREE_BACKEND`, `DESIGNED_NOT_BUILT`, `NEEDS_USER_AUTH`. Do not call the task `complete` before real on-device test and evidence.
