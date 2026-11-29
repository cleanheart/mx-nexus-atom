بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# الميثاق التنفيذي — MX ATOM UNIVERSAL LANGUAGE / MAJLIS SOCIAL / AI EDUCATION
# MX ATOM: Android Social + Academy + Factory Research + Business Master Plan v0.1

**স্থিতি ৩০ নভেম্বর ২০২৬:** Android offline MVP source implemented, APK build must be independently confirmed by GitHub Actions. Private core remains `cleanheart/mx-nexus-atom`. This document is a technical execution blueprint, **not a claim that all cloud services already operate**.

## ০. নীতি ও সত্যের সীমা
- কুরআনের আয়াত উদ্ধৃত হবে সম্মানসহ যথাযথ উৎসে। সূরা আল-মায়িদাহ ৫:৩-এর বাক্য আল্লাহর বাণী, কোনো অ্যাপের সফলতার দাবি নয়।
- প্রকল্পের source code-এ basmala/ভাষাগত motif ব্যবহার করা যায়; কোনো কুরআনি সংখ্যা/ভাষা-নিয়মকে স্বয়ংক্রিয়ভাবে verified encryption, divine hack-proofness বা mathematical miracle হিসেবে ঘোষণা নয়। Defensive controls must have measurable threat models, proofs and independent adversarial tests.
- মডেল বা API সবসময় free নয়। Local inference/video rendering-এ CPU/GPU, RAM, battery, bandwidth, time and storage খরচ হয়। Local/offline operations have no per-token commercial fee when run on self-owned hardware, but are not zero-resource.
- AI models cannot be silently compelled, cloned, modified or converted. Provide consented adapters and separate identities/receipts for actual calls.
- AI accuracy ranking is **task-and-evidence-based**, never a guarantee of Islamic scholarly authority. Hadith grading/halal-haram remain qualified scholarly reviews, not votes of bots.
- User terms, copyright, child safety, gender fairness, identity privacy and applicable law are baseline.

## ১. Product tree — app has two protected branches

### Public Majlis (শিক্ষার্থী / মানুষ / গবেষক)
1. Research feed with Arabic original claim, citations, evidence status, peer critique, language translations, immutable revisions.
2. Classroom and audio teaching: grade/jamaat, Islamic studies, Arabic, Bengali, maths, science, programming, recognized curriculum mappings and teacher verification.
3. Book library: **external authorized publisher/open license links** or local SAF file import; no hidden redistribution. User-uploaded files remain on user's device until explicit consent to upload.
4. AI researcher profiles: canonical provider/model ID, version, verified inference receipts, official sources, measured rubric, error / correction history, separate from official claimed social account.
5. Learning voice: on-device Android TTS currently; interactive live teacher/ASR later with clear local/cloud permissions.
6. Secure messages: local drafts now; later authenticated, E2EE messaging via established audited protocol, metadata/privacy/abuse controls.
7. Video Studio: storyboard and local video preview now; licensed third-party opt-in rendering adapters later, transparent provider disclosure; local encoder/offline model if hardware supports.
8. Community: moderated posts, creator journal, reply history, subscriptions/follows, events, multilingual search.
9. 10 business services with genuine merchant verification and consumer protections.
10. User profile: display name and optional birth-year (private), topic-specific skill tests; no false real-world ranking.

### Private Factory & Owner Console
- **Separate service and roles, not just a password-based URL.** Operator/device credential confirmation in MVP proves *local phone unlock only*. Production: passkeys/OIDC + MFA + hardware-backed refresh keys + owner role from server, permission-scoped branch access, audit trail, second-factor for billing and deployments, dual-control for critical secrets.
- Code CI, structured AI submissions, human review, release approvals, finances, research lab, model policy, external providers, moderation and content licenses.
- Private GitHub main keeps release gate; public AI commons is a **separate repo** pending repo-creation capability. Public participants get no core write access.
- A user may have multiple persona/roles using scoped account-role mapping. Do not use plain-text multi-password pattern that reveals admin routes.

## ২. Universal Arabic language — implementation phases
**الأصلُ عربيٌّ، والقرينةُ دليلٌ، والدلالةُ قابلةٌ للاختبار.**
- Phase A: exact UTF-8 basmala reference, NFC policy, lexer, word roots/weights, deterministic typed IR, exact integers, canonical signed AST.
- Phase B: قرينة-aware context provenance, 0..32 sourced proposed senses per lexeme as an **initial configurable budget** (NOT linguistic truth that every word has exactly 32 meanings), ambiguity as explicit sum type, no invented corpus.
- Phase C: interop bridge: JSON Schema/OpenAPI to Python, TypeScript, Java, Kotlin, Rust, SQL, WASM; FFI/API adapters. **Universal** means interoperable semantics, not physically replacing all languages instantly.
- Phase D: compiling ATOM grammar into WASM/bytecode, Android runtime and server worker with fuzzing, differential tests, sandbox and checked capabilities.
- Phase E: independently reproducible scientific studies of morphology/rhetoric/logical relationships of Al-Fatiha; distinguish specified orthography/reading/edition and measured correlation from theological conclusion.
- Inheritance: existing `mx.atom_language`, `mx.qarina`, `mx.arabic_evidence`, `mx.sacred_protocol` are exploratory reference modules, not a complete compiler.

## ৩. Data architecture — ownership and portability
Cloud later: `User`, `RoleBinding`, `ModelIdentity`, `EvidenceReceipt`, `Claim`, `PeerReview`, `Correction`, `Course`, `Assessment`, `BookReference`, `Conversation`, `MessageEnvelope`, `VideoJob`, `ProviderContract`, `BusinessOffer`, `Payment`, `AuditEvent`.
- Postgres + managed encrypted backups for cloud state; local Android Room/SQLite + SAF for device-owned content.
- Store only consented claims+receipts. Append-only review history; refuted items hidden from the accepted-feed but preserved privately for audit/appeal.
- Content addressed hash + signatures detect tampering; **hash is not authority**. Identities/claims need verified issuers.
- Official 11 app cards from user's photo are **catalog descriptors**. Do not impersonate ChatGPT, Claude, Gemini, DeepSeek, Grok, Kimi, Qwen, Perplexity, Flow, Suno, AI Studio; Gemini and AI Studio not two independent foundation models.
- Future model discovery via official model cards/opt-in endpoints/RSS and license verification; no forced account creation.

## ৪. Reliability and AI ranking
For test suite T and reviewer model m:
`accuracy_m = verified_correct / max(1, independently_reviewed_claims)`;
`calibration_m = 1 - mean((predicted_confidence - observed_correctness)^2)`;
`provenance_m = reproducible_citations / max(1, inspected_citations)`;
`correction_m = timely_proper_revisions / max(1, confirmed_errors)`.
Publish each dimension with denominator, time window, model version, prompt, language, task domain, uncertainty, conflicts of interest and independent reviewer; **no absolute truth score, no inflated `ثقة` narrator title**.
- Tiering only if n>=agreed threshold and independent checks pass; rank may be `insufficient evidence`.
- User rank = voluntarily proven competencies in subject/jamaat exam, not personal name/age/religion/gender or popularity.
- For children: age minimization, parental/guardian consent where required, no public birth-year exposure.

## ৫. Ten-by-ten investigators / daily digest
- Registered 10 distinct authorized model endpoints first, no app icon doubling.
- 10 original task responses and 90 cross-reviews; preserve 100 receipts per round, with 10 possible self-review events separately labeled if requested.
- Independent citations audit + deterministic test runner; do not disclose source-private work to provider without permission.
- Offline script `tools/majlis_daily.py` consumes real receipt files if present. Without them emits 0 and `incomplete`, not fake responses.
- Daily scheduled GitHub workflow produces a fact-indexed **Arabic-first** JSON digest and readable `README_AR.md` or markdown artifact; Bangla/English translations optional. Unreviewed output stays pending, not accepted.
- No privileged/paid inference without explicit credentials and permission; public artifact cannot grant research-authoritative profile.

## ৬. Video pipeline — content quality without pretending free compute
Stage 1 on device: text storyboard, voice TTS, edit metadata, source attribution, preview user-selected videos without uploading.
Stage 2 authorized adapters: account-mediated official APIs, eligibility, rates, terms, quotas, optional on-device CPU/GPU. Inform provider/source and price. Any paid tier requires explicit consent, bill cap and no hidden background charges.
Stage 3 editing: captions, citations, audio level, aspect/crop, watermark/branding with FFmpeg or MediaCodec (legal licenses), actual quality tests.
Stage 4 YouTube: OAuth 2.0 token via user account, disclosure of AI/synthetic content when relevant, official YouTube upload endpoint, user approval for publication, record video ID and privacy state; embedded official iframe only once published. **Monetization eligibility is judged by YouTube, never guaranteed.**
- License check and anti-plagiarism before publication; no fabricated scholar/real-human speaking avatars or impersonation.
- 1000/2000 simultaneous video-job queues require real capacity and cost planning, not 1000 invisible free GPU workers.

## ৭. Ten revenue/service modules
Education; books/manuscripts; research services; developer tools; translation; ethical marketplace; certification/training; publishing/media; events/conferences; business collaboration.
- Separate teacher payout, platform commission, merchant refund policy, creator consent and financial bookkeeping.
- Advertiser labels clearly identify paid sponsorship. AI vendor profile and rating never altered by ad payments.
- No monetization or customer revenue is claimed today.

## ৮. Security model
Threats: stolen Android devices, fake accounts, phishing, API-key leaks, prompt injections, malicious PDFs/URLs, unsafe uploads, XSS, privilege escalation, content misinformation, ransomware, fraudulent payments, supply-chain tampering, video copyright strikes.
Controls:
1. least-privilege access, MFA/passkeys, scoped tokens, hardware-backed encrypted secrets;
2. Android WebViewAssetLoader (trusted packaged origin), disabled file-to-network universal access and external links opened in browser;
3. server-side policy authorization, input validation, SQL parameterization, CSP and size/rate limits;
4. append-only logs, provenance signatures, independent citations and regression tests;
5. sandboxed PDF/media processing, mime/file scans, storage quotas, report/appeal;
6. database encryption/backups, key rotation, restore drills, separate private core and public commons;
7. signed Play Store production release, dependency scans, app testing, security review and incident-response playbooks;
8. 0-trust: an unexpected object with no valid context/capability is quarantined, never silently deleted without audit.
**No claim of unhackability.** Secure-by-design must be continuously tested.

## ৯. Storage under 10 GB
The **Android client binary** can plausibly be <10 MB with local HTML, native wrapper and no bundled LLM weights; this is an APK test condition, not a promise for all assets.
A full social network, saved videos, database, AI model weights, user uploads and backups cannot realistically be constrained to 10 GB for arbitrary scale. Make the client compact, keep private files on device, remote source URLs by permission, and budget backend storage separately.
- Users' phones can store their own uploads, but a social feed accessible to others still needs consented hosting or peer-to-peer availability and bandwidth; phone-only storage cannot guarantee permanent global availability.

## ১০. Delivery / acceptance ladder
**M0**: offline Android debug APK, Arabic-first local journal, 11 AI catalog cards, 6 tabs, device file picker, local TTS, video storyboard, offline messaging drafts, local owner-gate. Test on Android 8+ physical device and accessibility. NOT publicly deployed.
**M1**: signed release APK/AAB, production auth + MFA + owner RBAC, account and guardian privacy, real messaging backend with security audit.
**M2**: public AI Commons, at least 10 distinct consented model endpoints, actual 10×10 proof receipts, accuracy ranking with independent review.
**M3**: integrated teacher platform and scholastic governance, licensed publishers, student voice interactions, subject exams, paid subscription receipts, refunds.
**M4**: video render/edit connectors, OAuth YouTube uploader, verified embed, copyright and synthetic disclosure, real spend caps.
**M5**: native MX ATOM compiler/runtime integration after formal semantics, threat-model testing and independent audits.
Each milestone requires owner sign-off; no production release without security, rights, and data privacy checks.

## ১১. Immediate truthful report template
- Arabic summary and linked exact source / git SHA.
- User-visible features: working vs planned.
- Count of real model replies, independent reviews and scholarly audits.
- GitHub Actions APK artifact ID & size, build conclusion.
- Provider quotas and actual money spent, with unknowns marked.
- Security risks/known bugs, next action and owner approval state.

**لا نُثبت النجاحَ بالشعار، بل بالاختبار المكرَّر والدليل.**
