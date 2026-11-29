# MX সহকারী গবেষকদল — কার্যকর কাঠামো v0.1

## ভূমিকা
- **Builder / OpenAI:** একটি MX Native Language milestone-এ সীমিত সমাধান প্রস্তাব।
- **Critic / Anthropic:** Builder-এর যুক্তি, নিরাপত্তা ও boundary errors সমালোচনা।
- **Verifier / local CI:** কোড-পরীক্ষার লগ, উৎস ও প্রমাণ যাচাই; AI-দের মতৈক্যকে সত্যের সনদ নয়।

## কী তৈরি হয়েছে
`mx/research_team.py`-এ প্রকৃত OpenAI/Anthropic HTTP API adapters, request limits, distinct roles, response digest এবং fail-closed status। `tools/research_round.py` প্রকৃত রিসিপ্টভিত্তিক JSON গবেষণা লগ লেখে। `tests/test_research_team.py` mock transport দিয়ে adapters পরীক্ষা করে—**এগুলি প্রকৃত AI response নয়**। GitHub Actions-এ হাতে চালানোর workflow আছে।

## কী চালু হয়নি
সত্যিকারের AI গবেষক সক্রিয় হওয়ার জন্য GitHub Actions-এ `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` secrets এবং `MX_OPENAI_MODEL`, `MX_ANTHROPIC_MODEL` variables থাকা প্রয়োজন; সেগুলির উপস্থিতি বর্তমান সংযোগে যাচাই সম্ভব হয়নি। Workflow-এর paid-call input default false। কোনো AI secret repo-তে রাখা যাবে না। API key-এর ব্যয় আছে; অনুমতি ছাড়া অটো-কল নয়। বর্তমান CI hourly checks-ই করে, paid external models ডাকে না।

## নিরাপত্তা
প্রতিটি সাড়া আলাদা digest সহ লগ; provider output auto-execute/auto-merge নয়; credential redaction; single bounded request/provider/manual run; verifier pending until CI/human review। Test fixtures-এ fake responses থাকলেও কখনো প্রকৃত AI participation গণনা করা হয় না।

## আসল অর্জন
একটি গবেষকদল চালানোর পরীক্ষণযোগ্য কাঠামো। প্রকৃত বহিঃস্থ সহকারী গবেষকের প্রথম response receipts না পাওয়া পর্যন্ত অবস্থা **integration-ready, not live multi-AI**।
