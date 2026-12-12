# MX NEXUS Education — বিনামূল্যে Self-hosted Foundation

এই প্রথম কার্যকর সংস্করণে Principal/Guardian login, server-side authorization, guardian–student linkage, student records, attendance, fees, password change ও logout রয়েছে।

## ব্যবহৃত প্রযুক্তি

- React app-এর পাশাপাশি standalone `web/react-lab/education.html`
- Node.js 22.13+ এর built-in `node:sqlite`, `crypto.scrypt`
- কোনো paid API/SDK বাধ্যতামূলক নয়।

## চালু করার ধাপ

```sh
cd web/react-lab
npm install
npm run build
MX_EDU_SETUP_KEY='your-random-setup-key-with-at-least-24-characters' node education-api.mjs
```

এটি ডিফল্টভাবে **127.0.0.1:4180**-তে API চালু করে। শুরুতে অন্য একটি local terminal থেকে:

```sh
curl -X POST http://127.0.0.1:4180/api/education/bootstrap \
  -H 'Content-Type: application/json' \
  -H 'x-setup-key: your-random-setup-key-with-at-least-24-characters' \
  -d '{"institutionName":"Demo School","name":"Principal","email":"principal@example.org","password":"A-unique-strong-passphrase-2026"}'
```

প্রতিক্রিয়ায় `institutionId` পাবেন। অ্যাপের “প্রতিষ্ঠান” বিভাগ থেকে “প্রিন্সিপাল / অভিভাবক লগইন” খুলুন এবং institutionId, email, password দিন। Principal নতুন guardian account ও student যোগ করে link করতে পারবেন। Guardian কেবল linked student দেখতে পারবেন।

**একই origin থেকে API পাওয়া বাধ্যতামূলক।** Production-এ HTTPS reverse proxy দিয়ে `/api/education/*` path-কে local Node process-এর `127.0.0.1:4180`-তে পাঠান এবং static Vite `dist` একই origin-এ পরিবেশন করুন। `MX_EDU_ALLOWED_ORIGIN` সেট করুন (উদাহরণ `https://school.example.org`)। এটি ভিন্ন origin থেকে আবেদন প্রত্যাখ্যান করে।

## নিরাপত্তা নীতিমালা

- Principal তৈরি করা যায় কেবল নতুন database-এর initial bootstrap-এ গোপন setup key দিয়ে।
- Guardian প্রাথমিক password principal তৈরি করেন; guardian পরে “পাসওয়ার্ড পরিবর্তন” ব্যবহার করবেন।
- Session token memory-only, database-এ SHA-256 hash; ১২ ঘণ্টা মেয়াদ।
- Password scrypt hash; principal/guardian permission server-side enforce করা হয়।
- একই principal নিজের প্রতিষ্ঠানের students দেখতে পারেন; guardian কেবল linked children দেখতে পারেন।
- SQLite database path: `MX_EDU_DB` (default: working directory-এর `education.sqlite`)।
- Database ফাইল git-এ commit করবেন না; private filesystem permissions ও encrypted offsite backup নিশ্চিত করুন।

## এখনও সম্পূর্ণ নয়

**এটি পূর্ণাঙ্গ production ERP নয়।** MFA, account recovery, invitation verification, guardian legal consent, payment gateway, payroll, double-entry accounting, exam/mark sheet, reports, SMS, teacher login, granular roles, multi-school enrollment, database migration, backup recovery, security review এবং monitoring ভবিষ্যৎ কাজ। বাস্তব শিক্ষার্থীর সংবেদনশীল তথ্য ব্যবহার করার আগে এই নিরাপত্তা ও আইনি শর্ত পূরণ করতে হবে।

কোড বিনামূল্যে; domain, host, SMS বা অতিরিক্ত storage ব্যবহার করলে আলাদা খরচ হতে পারে।

## টেস্ট

```sh
cd web/react-lab
node --test education-api.test.mjs
npm run build
```
