"""Qarina-aware typed interpretation: explicit context beats surface sign.

Arabic linguistic inspiration (قرينة) does not imply correct Arabic parsing.
No automatic interpretation without a grounded, unambiguous signal.
"""
from dataclasses import dataclass
from enum import Enum

class Sense(Enum):
    LITERAL="literal"
    FIGURATIVE="figurative"
    UNRESOLVED="unresolved"

class QarinaError(ValueError): pass

@dataclass(frozen=True)
class EvidenceSignal:
    signal_id: str
    sense: Sense
    source: str
    strength: int
    source_sha256: str | None = None

@dataclass(frozen=True)
class Interpretation:
    expression: str
    sense: Sense
    evidence_ids: tuple[str,...]
    status: str

def interpret(expression: str, signals: tuple[EvidenceSignal,...]) -> Interpretation:
    if not isinstance(expression,str) or not expression.strip():
        raise QarinaError("No expression")
    if type(signals) is not tuple or len(signals)>32:
        raise QarinaError("Invalid context budget")
    identified=set()
    # A repeated source label is not independent corroboration.
    # Optional claimed full-source digest groups aliases; it is not authentication.
    # Legacy signals without a digest retain label-based grouping.
    strongest={}
    label_digests={}
    validated=[]
    scores={Sense.LITERAL:0,Sense.FIGURATIVE:0}
    for item in signals:
        if type(item) is not EvidenceSignal or type(item.signal_id) is not str or not item.signal_id.strip() or item.signal_id in identified:
            raise QarinaError("Invalid or duplicate evidence")
        if type(item.sense) is not Sense or type(item.strength) is not int or not 1<=item.strength<=5:
            raise QarinaError("Invalid sense or strength")
        if not isinstance(item.source,str) or not item.source.strip():
            raise QarinaError("Missing context provenance")
        digest = item.source_sha256
        if digest is not None and (type(digest) is not str or len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest)):
            raise QarinaError("Invalid source digest")
        identified.add(item.signal_id)
        validated.append(item)
        if digest is not None:
            label_digests.setdefault(item.source.strip(),set()).add(digest)
    for item in validated:
        digest=item.source_sha256
        if digest is None:
            candidates=label_digests.get(item.source.strip(),set())
            if len(candidates)>1:
                # Ambiguous legacy provenance cannot add independent support.
                continue
            if candidates:
                digest=next(iter(candidates))
        if item.sense in scores:
            key=(('digest', digest) if digest is not None else ('label', item.source.strip()),item.sense)
            strongest[key]=max(strongest.get(key,0),item.strength)
    for (_,sense),strength in strongest.items():
        scores[sense]+=strength
    a,b=scores[Sense.LITERAL],scores[Sense.FIGURATIVE]
    if a==b or not identified:
        return Interpretation(expression,Sense.UNRESOLVED,tuple(sorted(identified)),"NEEDS_REVIEW")
    return Interpretation(expression,Sense.LITERAL if a>b else Sense.FIGURATIVE,
                         tuple(sorted(identified)),"PROVISIONAL_NOT_SCHOLARLY_VALIDATED")
