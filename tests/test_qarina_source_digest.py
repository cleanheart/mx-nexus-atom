import pytest
from mx.qarina import EvidenceSignal, Sense, QarinaError, interpret

def test_aliases_do_not_multiply_claimed_digest():
    signals = (EvidenceSignal("a", Sense.LITERAL, "edition A", 3, "a"*64),
               EvidenceSignal("b", Sense.LITERAL, "alias A", 3, "a"*64),
               EvidenceSignal("c", Sense.FIGURATIVE, "B", 5, "b"*64))
    assert interpret("example", signals).sense is Sense.FIGURATIVE
    assert interpret("example", signals[::-1]) == interpret("example", signals)

@pytest.mark.parametrize("digest", ["", "A"*64, "g"*64, 42, "a"*63])
def test_invalid_digest(digest):
    with pytest.raises(QarinaError):
        interpret("example", (EvidenceSignal("a", Sense.LITERAL, "A", 3, digest),))

def test_legacy_label_grouping():
    signals = (EvidenceSignal("a", Sense.LITERAL, "A", 3),
               EvidenceSignal("b", Sense.LITERAL, "A", 3),
               EvidenceSignal("c", Sense.FIGURATIVE, "B", 5))
    assert interpret("example", signals).sense is Sense.FIGURATIVE
