# MX ATOM — ১১ অ্যাপ গবেষণা পরিষদ, ১০×১০ cross-examination ও Madani curriculum v0.1

**স্থিতি: পরিকল্পনা এবং execution contract; কোনো নতুন hosted provider-এর authenticated research reply এখানে দাবি করা হয়নি।**

## ছবি থেকে ১১টি অ্যাপ
ChatGPT, Claude, Gemini, Flow, DeepSeek, AI Studio, Grok, Kimi, Qwen, Suno, Perplexity। ১১টি অ্যাপের আইকন মানেই ১১টি স্বাধীন underlying reasoning model নয়। বিশেষ করে AI Studio হলো Gemini developer interface; Flow হলো media creation platform, নিজস্ব আলাদা reasoning model নয়। Suno মূলত সঙ্গীত/অডিও-কেন্দ্রিক; grammar review-এর জন্য স্বয়ংক্রিয় সমমানের panelist নয়।

## সংযোগের ক্রম
1. Provider-এর documented, অনুমোদিত, **zero-cost available** endpoint থাকলে usage cap, rate limit, data-retention policy, model ID ও actual reply receipt যাচাই করে adapter সক্রিয়।
2. Trial credit থাকলে পুনরাবৃত্ত free tier-এর সঙ্গে গুলিয়ে ফেলবে না। শেষ হলে auto-pause; zero-cost ceiling hard-coded।
3. Developer SDK, open-weight model বা official tools থাকলে নিজস্ব inference host/authorized connector; API key repo-তে নয়।
4. অফিসিয়াল developer/research channel থাকলে সহযোগিতার প্রস্তাব তৈরি ও যোগাযোগ—আসলে পাঠানোর আগে প্রেরণক্ষমতা/অনুমোদন লাগে; ইমেইল draft-কে প্রেরিত বলা যাবে না।
5. API নেই: authorized human-operated chat relay, documented manual import অথবা permitted browser automation (যেখানে provider's terms অনুমতি দেয়)। Captcha bypass, session hijack, covert scraping, non-API site reverse-engineering নয়।

## Provider inventory (বর্তমানে সংযোগ-উপস্থিতি verified নয়)
| App | সংযোগ / বৈশিষ্ট্য | Role | Zero-cost policy |
|---|---|---|---|
| ChatGPT | OpenAI API available, consumer ChatGPT account != API entitlement | language architecture | no paid API call |
| Claude | Anthropic API available, trials/credits conditional | independent critic | no recurring free API assumed |
| Gemini | official Gemini API documented free tier on selected models | grammar / logical critique | rate-limited only |
| AI Studio | Google Gemini API's developer interface; not independent researcher | testing console | deduplicate from Gemini |
| Flow | Google AI video/media service; not a separate text LLM | Research Cinema | free creative usage if offered; separate service |
| DeepSeek | cloud API and open-weight models | reasoner | local weight path preferred |
| Grok | xAI API priced or credit-based | adversarial logic | disable unless genuinely zero cost |
| Kimi | Moonshot API and coding tools, billing-dependent | long-context Arabic literature | no assumed free inference |
| Qwen | Alibaba Model Studio + open weights | grammar and compiler | local or verified free quota |
| Suno | music platform, not authoritative nahw/fiqh reviewer | optional sound/recitation interface subject to rights | excluded from scholarly quorum |
| Perplexity | search-grounded API/products | evidence discovery | source checking, paid API not presumed free |

**A separate platform/app panel does not create an independent model vote.** Count canonical model weights/version/provider.

## ১০×১০ পরামর্শ-প্রটোকল
Founding scholarly technical board = 10 independently identifiable reasoning models, not 10 app icons. One task is posed to all 10 (stage A: ten independent responses). Then a **bounded review matrix** is formed: each model is assigned the other nine replies as *untrusted excerpts*, then generates a challenge to each, producing at most 90 directed model-to-model reviews, plus 10 original responses = 100 inference events. If user's preferred "ten ask ten" includes self-review, add 10 explicitly marked self-review events, yielding 110 events; never count self-review as independent evidence. A summarizer makes one evidence-indexed consensus report; a separate verifier reruns deterministic tests.

- Every message carries `round_id, question_id, sender_model_id, recipient_model_id, role, claim, references, response_sha256, token_cost, status`.
- Sent reply is an artifact; **do not place raw untrusted model text into system/developer instructions**. Mark excerpts clearly as third-party arguments.
- Store original, critiques, contradiction graph, unresolved citations and owner approval separately.
- A reply with no real inference proof or hallucinated source is marked `unverified`; not fabricated.
- External provider data sharing depends on explicit authorization and privacy rules; private source code cannot be sent to open endpoints by default.
- Global free-use cap: hard stop before any billable API invocation, retries 1, per-provider request limits and cooldown, time-boxed rounds.

## Evidence epistemology
Do not call an Arabic source wrong solely because it differs from one textbook or scholarly school. Track: **source/book + edition/page, exact passage, grammar evidence, school/view, counterarguments, confidence, reviewer status**. Evaluate with `نحو`, `صرف`, `بلاغة`, `فصاحة`, `منطق`, `تعليل` as categories of analysis, not as punishment or automatic authority. Decisions: `corroborated`, `disputed`, `unsupported`, `refuted_by_test`, `needs_scholar_review`. Religious halal/haram rulings require appropriate qualified human scholarly review; no model-only or numeric-vote fatwa.

## Madani learner track (former ten small local models)
The 10 previously used tiny open-weight models are **10 different small checkpoints**, not 10 independently trainable learners already updated. Model inference prompts can simulate classroom practice but do not change their neural weights. Persist improvement externally as a per-model lesson ledger, retrieval aids, evaluation history; fine-tuning only with permission, dataset rights and compute capacity.

- Level 1: Arabic alphabet, script, Unicode source normalization, vocabulary and 20 basic sarf/nahw cases.
- Level 2: صرف (root/pattern; agreement and exceptions), نحو (إعراب, عامل/معمول, sentence dependencies).
- Level 3: بلاغة / فصاحة (معاني، بيان، بديع), semantic ambiguity, examples and disagreements.
- Level 4: منطق / تعليل / أصول الفقه methodology, distinguish hypotheses from legal rulings; citations mandatory.
- Level 5: MX typed IR, exact Int, deterministic interpreter tests, security review, counterexample generation.
- Level 6: supervised shura simulation: objections, rebuttals, evidence cards, reviewer notes, abstention.
- At each level pretest, lesson, posttest, delayed test; score **correctness, evidence quality, self-correction, abstention**.
- Rewards: nonfinancial badges/achievement records only if scores verified; no fabricated qualification or authority.

## Automation and delivery
- Scheduler on GitHub free quota / existing cloud only; no promise of uninterrupted 24/7. Persist round data in GitHub artifacts or existing storage without secrets.
- For each model call: create `model/{canonical_id}/round/{round_id}.json`, trace, corrections and provenance.
- For each issue: independent research replies -> 9 peer critiques/model -> deterministic verifier -> citation audit -> one compact Bengali summary of unanimity, dispute, test and status.
- Send significant result by existing configured ChatGPT scheduled automation, if reachable; no unsupported push or background promises.
- Core `cleanheart/mx-nexus-atom` remains private, and review import requires authenticated owner approval. Public Commons is a separate project pending repository-creation access.

## Immediate acceptance tests
1. Catalog describes exactly 11 app entries and deduplicates AI Studio/Gemini.
2. 10 canonically distinct active inference receipts with zero cost; else mark unfilled.
3. 100 real event receipts for 10 originals + 90 cross-critiques; no auto-approval and not counted until done.
4. Independent citation audit / source conflict evidence; no unilateral `false` label solely due to disagreement.
5. One Bengali board synthesis with exact links to each response and test.
6. Learner ledger records pretest/posttest, never implies model weights were updated.
