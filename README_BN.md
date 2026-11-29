# MX NEXUS ATOM — Cloud verification (zero external AI cost)

এটি MX NEXUS-এর প্রাথমিক, উৎস-পরীক্ষা ও গণনাভিত্তিক পরীক্ষার একটি ছোট ভিত্তি।

- `mx/engine.py`: নির্ধারিত সূত্র, একাধিক সমাধানের তুলনা, উৎসের পুনরাবৃত্তি শনাক্ত, সীমিত حقيقة/مجاز সিদ্ধান্ত।
- `tests/test_engine.py`: ১৬টি স্থানীয় ইউনিট পরীক্ষা।
- `tools/run_checks.py`: বাস্তব পরীক্ষার রিপোর্ট হিসেবে `output/report.json` ও `output/index.html` তৈরি করে।
- `.github/workflows/mx-cloud.yml`: GitHub Actions-এ push, manual ও আনুমানিক hourly scheduled runs।

## অবস্থা ও সীমা

এটি **Claude AI-চালিত গবেষণা নয়** এবং **২৪/৭ নিরবচ্ছিন্ন সার্ভারও নয়**।
GitHub Actions প্রতিবার সাময়িক runner-এ পরীক্ষাটি চালায়; scheduled run দেরি হতে পারে।
Private repository-তে GitHub Actions free quota/billing limits প্রযোজ্য। সর্বোচ্চ খরচের অনুমোদন দেওয়া হয়নি।
কোনো আয়াত, তাফসির, ই‘রাব বা আলেমের মতামতের সত্যতা এই ইউনিট টেস্টে প্রমাণিত হয় না।

## স্থানীয়ভাবে চালান

`python tools/run_checks.py`

GitHub-এর Actions পৃষ্ঠায় workflow ও তার run artifacts পাওয়া যাবে। রিপোর্টের `index.html` ফাইল খুললে দৃশ্যমান ফল দেখা যাবে।
