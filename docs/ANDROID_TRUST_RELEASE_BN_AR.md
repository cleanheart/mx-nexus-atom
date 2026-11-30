بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX ATOM — Android Trust and Signing Policy

## ما ثبت / নিশ্চিত বিষয়
Google Play Protect-এর **App scan recommended** বার্তা মানে APK-টি অচেনা, এটি নিজে malware verdict নয়। Play Protect ক্ষতিকর অ্যাপ শনাক্ত করতে কোড-স্ক্যান করতে পারে। ডিবাগ বা নতুন স্বাক্ষরযুক্ত release APK-তে সতর্কতা দেখা যেতেই পারে; কোনো কোড দিয়ে অপারেটিং সিস্টেমের এই নিরাপত্তা বার্তা সরানো যাবে না।

Authoritative source: https://developers.google.com/android/play-protect/warning-dev-guidance

## বাস্তব সংশোধন
- Debug APK শুধুমাত্র অভ্যন্তরীণ পরীক্ষার জন্য; জনসাধারণের release নয়।
- `android/app/build.gradle`-এ owner-controlled release signing যোগ হয়েছে।
- `.github/workflows/atom-android-release.yml` কেবল manual `workflow_dispatch`-এ চলে; স্থায়ী কিস্টোর ছাড়া ব্যর্থ হবে, forged release artifact প্রকাশ করবে না।
- GitHub repo **Secrets**-এ `MX_RELEASE_KEYSTORE_BASE64`, `MX_RELEASE_STORE_PASSWORD`, `MX_RELEASE_KEY_ALIAS`, `MX_RELEASE_KEY_PASSWORD` যোগ করতে হবে। ব্যক্তিগত private signing key কখনো git commit বা chat-এ পাঠানো যাবে না।
- একই signing certificate দিয়ে সব পরবর্তী সংস্করণ প্রকাশ করতে হবে, যাতে স্বাভাবিক update কাজ করে।
- Play Protect scan পাস না করে কোনো অ্যাপকে Google-approved বলা যাবে না। ব্যবহারকারীকে **Scan app** ব্যবহার করতে উৎসাহিত করতে হবে; 'Install without scanning' বলা নয়।

## Next owner steps
1. **নিজের নিয়ন্ত্রণে** জাভা `keytool` দিয়ে শক্তিশালী কিস্টোর তৈরি ও অফলাইন এনক্রিপ্টেড ব্যাকআপ রাখুন। GitHub Actions-এর ephemeral debug keystore দিয়ে release করবেন না।
2. কিস্টোর কেবল আপনার GitHub Secrets-এ দিন; key alias/password আলাদা secret।
3. workflow `MX ATOM Android — Owner-Signed Release` manual run করে signed APK-তে signature verification ও app audit করুন।
4. APK SHA-256 digest, signing certificate fingerprint এবং সংস্করণ প্রকাশ করুন। আগে কোনো debug APK ব্যবহার করলে নতুন release-এর signing key আলাদা হওয়ায় uninstall লাগতে পারে—local backup আগে নিন।
5. বৃহৎ public distribution-এর জন্য Play Store বা অন্য স্বীকৃত store; Google Play Console-এ developer registration fee থাকতে পারে, তাই **zero-money project** শর্তে তা বিনা খরচের নিশ্চয়তা নয়। APK বাহ্যিকভাবে দিলে Play Protect prompt ফের আসতে পারে।
6. security audit, source verification, reproducible builds, update integrity এবং privacy notice ছাড়া production-ready দাবি নয়।

## User-facing explanation
'অচেনা নতুন অ্যাপ' লেখা নিজে ঝুঁকিমুক্ত সনদও নয়, ভাইরাস প্রমাণও নয়। Play Protect **Scan app** বেছে স্ক্যানের ফল দেখুন। নিশ্চিত ক্ষতিকর সংকেত পেলে ইনস্টল করবেন না।

## لا نتجاوز الحماية، بل نثبت الأمان بالدليل.
