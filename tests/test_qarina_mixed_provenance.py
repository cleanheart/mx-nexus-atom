from itertools import permutations
from mx.qarina import EvidenceSignal, Sense, interpret


def test_mixed_provenance_does_not_double_count():
    signals = (
        EvidenceSignal("a", Sense.LITERAL, "book", 3, "a" * 64),
        EvidenceSignal("b", Sense.LITERAL, "book", 3),
        EvidenceSignal("c", Sense.FIGURATIVE, "other", 5),
    )
    for order in permutations(signals):
        assert interpret("example", order).sense is Sense.FIGURATIVE


def test_ambiguous_legacy_label_adds_no_support():
    signals = (
        EvidenceSignal("a", Sense.LITERAL, "book", 2, "a" * 64),
        EvidenceSignal("b", Sense.LITERAL, "book", 2, "b" * 64),
        EvidenceSignal("c", Sense.LITERAL, "book", 5),
        EvidenceSignal("d", Sense.FIGURATIVE, "other", 5),
    )
    for order in permutations(signals):
        assert interpret("example", order).sense is Sense.FIGURATIVE
