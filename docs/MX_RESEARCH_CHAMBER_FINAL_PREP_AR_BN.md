بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX ATOM · مجلس البحث / Android Research Chamber v0.2

**প্রকৃত কার্যক্রম**: APK-এর নতুন ল্যাব-দৃশ্যে চার স্বাধীন গবেষক + তিন সমালোচকের কাজের কাঠামো, দশ AI আসন, স্থানীয় user-provided উত্তর, পরীক্ষা-গ্রাফ, অডিট, স্মার্ট ফাইল নির্বাচন, Android OS credential owner-demo, বিজনেস ড্যাশবোর্ড। Node/React version `web/react-lab`-এ আলাদাভাবে রয়েছে। **কোনো external AI auto-chat, official account creation বা live video/GPU automation চালু নয়।**

## الاساس
الأصلُ في البناءِ المعنى، وفي الفهمِ القرينةُ، وفي التحقّقِ البرهانُ.

الكلمة لفظٌ وُضع لمعنى مفرد — এটি শব্দ/অর্থ সম্পর্কের ঐতিহ্যবাহী সংজ্ঞার একটি রূপ। গবেষণায় কোন কিতাবের কোন সংস্করণের সংজ্ঞা ব্যবহার হয়েছে তা উল্লেখ করতে হবে।

## সাত গবেষণা ভূমিকা
1. মূল আরবি পাঠ ও সংস্করণ উৎস যাচাই।
2. নাহু ও ই‘রাব গবেষণা।
3. সরফ ও ধাতু বিশ্লেষণ।
4. বালাগাত, ফাসাহাত ও বাক্য-রীতি।
5. মানতেক, ইঙ্গিত ও কারিনা।
6. স্বাধীন সমালোচনা, বিপরীত পরীক্ষা ও উদ্ধৃতি।
7. সংশোধন এবং owner-review নথি প্রস্তুত।

দশটি আসন চেম্বারে; ছবিতে থাকা ১১ অ্যাপকে দশজন আলাদা LLM ধরব না। ChatGPT, Claude, Gemini, DeepSeek, Grok, Kimi, Qwen, Perplexity — আটটি text AI/service পরিচিতি। Local Qwen, Granite — দুটো model আসন, কিন্তু অ্যাপে এখনো inference connected নয়। Google AI Studio (Gemini developer interface), Flow (creative video), Suno (music/audio)—ভিন্ন ধরনের app card/official link।

## Trial matrix and audit
1. পিন করা মূল আরবি text/edition; উচ্চারণ, রসম ও Unicode segmentation সুনির্দিষ্ট।
2. Surface features: শব্দের অবস্থান, সমরূপ পুনরাবৃত্তি, adjacency graph, original UTF-8 digest।
3. Construct graph: lexical, morphology, syntactic, rhetoric, contextual, logical relations—**only** after sourced Arabic evidence.
4. চার আলাদা AI/মানব গবেষক independent prompt+response; উৎপত্তি যাচাই।
5. তিন reviewer: প্রতিটি source, error claim, রূপ ও counterexample রেকর্ড।
6. Qualifying feedback: `supported`, `disputed`, `refuted_by_test`, `needs_scholar_review`, with evidence record and disagreements preserved.
7. Owner approves change before test/deployment. GitHub CI pass proves software mechanics only, not theological/natural-language correctness.
8. New ATOM function gets IR definition + grammar + examples + differential tests + audit.
9. Security failures are handled by authentication, sandbox, least privilege, audited code, signatures, independent penetration tests—not a Quranic-number immunity claim.

## Android device privacy
- User-visible gate offers guest local mode and Android screen-lock owner demo.
- No face/voice raw data stored or background microphone/camera started.
- File manager uses Android file selector and ephemeral in-browser preview.
- User may choose account and media visibility; child safety and moderation for all, no identifying or blocking solely from inferred gender.
- No claim that touching an image detects whether a visitor is male or non-mahram; that is not a reliable or privacy-safe inference.
- No claim that Islam/social restrictions require overriding user consent or data-protection law.

## Zero-money deployment path
- APK local download and USB/phone file storage.
- React app `npm install && npm run build`, Node local server `npm run serve` on loopback; not publicly hosted.
- Remote AI: official website manually copied response or explicitly authorized free API+verified quota; deny any paid API key requirement.
- Video rendering: local phone editor/FFmpeg with real compute constraints; free provider only if terms permit.
- Social public sharing: requires a real host, storage, authentication, abuse reporting and ongoing quota/bandwidth. A phone cannot ensure global always-online service just by retaining source files.
- Free software license/open-source publication of research seed possible; private core remains private unless owner separately decides.

## Acceptance and next limitations
A debug APK does not confer 99% service completeness. As of this release:
- Actual 10-AI conference replies: 0 in Android app, pending provider integration.
- Real public social account registration: not implemented.
- Cloud messaging and E2EE: not implemented.
- Full religious fact authority: not implemented.
- Owner remote branch authority: not implemented.
- AI video rendering, dubbing, subtitles, YouTube uploads: not implemented.
- Proactive daily server monitoring: existing scheduled GitHub source/report workflow, not on-device 24/7 agent.
- New Arabic grammar–math bridge: inspectable surface metrics, not a complete formal compiler.

**لا نكتفي بالنتيجة، بل نطلب البرهان ونحفظ الأمانة.**
