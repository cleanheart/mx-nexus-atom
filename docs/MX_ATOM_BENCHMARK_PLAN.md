# MX ATOM benchmark plan (proposal)

Priority: finish lexer/parser, typed IR, semantics, interpreter, evidence, verifier, sandbox and native bootstrap before claiming general algorithms or large-model capability.

1. Compare seven six-field ablations, seven-field baseline, eight-field explicit rationale (تعليل). First test syntax rejection; later compare equivalent semantics with missing fields inferred or encoded elsewhere. Do not confuse syntax rejection with lost expressiveness. Freeze task corpus and compare correctness, evidence completeness, source size and complexity.
2. Express arithmetic, branching, bounded loops, composition, graph traversal and sorting only as semantics become available. Compare against independent reference implementations.
3. Scale deterministic DAGs of 100, 1k, 10k, 100k, 1m atoms with fixed seeds, bounded resources, cold/warm runs, p50/p95 latency, peak RSS, throughput and exact result agreement. Stop on budget/resource limits.
4. Inject wrong values, forged evidence, missing edges and cycles. Measure detection recall, false positives and propagation; independent verifier must not trust producer status.
5. Compare ChatGPT, Claude and optional Gemini/DeepSeek/Qwen/Grok, each alone and with MX, using same held-out tasks, comparable token/cost budgets, recorded model versions, multiple trials and blind scoring. Rotate builder and adversarial reviewer; no fabricated calls. Measure exact accuracy, unsupported claims, latency and cost per correct answer.
6. Compare MX against equivalent Python/reference algorithms on same hardware, input and resource caps. Report failures and overhead, not only wins.
7. Publish pinned commits, seeds, raw redacted results, CI URLs and limitations. Software tests do not establish theological truth.

Current executable step: token-parser integration and seven missing-declaration syntax tests. Remaining benchmark experiments pending. No external API calls until credentials and budget are verified. No automatic merge of AI proposals.
