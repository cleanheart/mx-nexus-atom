# MX pattern reasoning RFC — prototype design, not implemented

Inspiration: user-supplied video (116 seconds), visible title asks why seven recurs across religious contexts. Visual frames inspected; audio not verified. No religious or universal numerical claim is established here.

Proposed future typed MX-IR operations: COUNT(sequence), PERIOD(sequence), MOD(value, modulus), and explicit observation records with source, selection rule, denominator and provenance. Seven is an ordinary parameter, never a privileged constant. Distinguish exact repetition from statistical association and causal claims. Reject missing evidence for verified status; keep unsupported claims pending. Compare against other candidate numbers, negative examples and held-out data; report selection bias and multiple comparisons. Test empty sequences, nonperiodic sequences, periods 2/7/11, incomplete cycles, invalid modulus, resource bounds and deterministic replay. Software tests validate computation only, not theology or linguistic truth.

Roadmap gate: first integrate lexer and parser, then typed IR, then implement these operations under semantics. Do not change the current grammar or runtime prematurely. Model training and external AI integration remain pending. This RFC is a design record, not a trained model or executable feature.
