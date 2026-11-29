# MX ১০ AI গবেষক: প্রমাণভিত্তিক সংযুক্তি

## বর্তমান বাস্তবতা
দশটি ভিন্ন গবেষণা-ভূমিকা তৈরি: grammar-designer, unicode-reviewer, typed-ir-reviewer, semantic-reasoner, logic-reviewer, evidence-auditor, security-adversary, runtime-reviewer, interop-reviewer, independent-verifier।
প্রত্যেক আসনের জন্য আলাদা free model ID নির্বাচন করা হয়, যদি তালিকায় পাওয়া যায়। প্রতিটি আসনে model ID ও response SHA-256 থাকলেই সত্যিকারের উত্তর হিসেবে ধরা হয়।

**এগুলি ১০ জন সক্রিয় AI নয়:** প্রথমে শুধু ১০টি স্থান ও selection gate আছে। বাস্তব API-এর জবাব পাওয়া না গেলে status candidate_not_activated/unfilled। Mock test-এ সফল হওয়া বাস্তব API response নয়।

## বিনা নতুন সাবস্ক্রিপশনে পথ
OpenRouter-এর বর্তমান public model catalog-এ zero-priced :free মডেল থাকলে সেগুলো নির্বাচন হয়। এদের free quota, availability ও privacy নীতি বদলাতে পারে। বাস্তব কলের জন্য OPENROUTER_API_KEY প্রয়োজন; key repo-তে রাখা যাবে না। Workflow manual only paid-equivalent opt-in এর অনুমতি ছাড়াই স্বয়ংক্রিয় catalog যাচাই করে, কিন্তু model calls default বন্ধ থাকে। API-তে কোনো paid model পাঠায় না।

## গবেষণা-নিয়ম
একই সীমিত MX Native Language সমস্যায় প্রতিটি seat আলাদা ভূমিকা পায়। প্রকৃত প্রত্যুত্তর, digest, মডেল পরিচয় ও সময় রেকর্ড হয়। নতুন ফাংশনের প্রস্তাব হলেই গ্রহণ নয়; স্বাধীন tests, CI এবং মানুষের অনুমোদন প্রয়োজন। একই provider-এর দশটি মডেল দশটি পৃথক মডেল হলেও দশটি স্বাধীন vendor নয়।

## রিপোর্ট
GitHub Actions থেকে output/free_researchers.json; candidate_count ≠ active_verified। বাস্তব সংযোগ না থাকলে active_verified=0।
