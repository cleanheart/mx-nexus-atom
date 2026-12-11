"""Deterministic v0.8 property campaign.

The campaign generates a reproducible, seeded set of Int arithmetic programs,
compiles every case through the v0.8 compiler entry point and records, for
each case:

* the input program and the deterministic seed that produced it,
* the expected reference result and the actual VM result,
* the canonical semantic digest, the canonical byte hash and byte length,
* the provenance digest and the MXBC artifact digest,
* a double-compile determinism verdict (semantic digest, canonical bytes and
  emitted bytecode compared across two independent compilations),
* a minimized counterexample when a case fails, otherwise null.

The campaign is a property campaign over the Int arithmetic expression subset.
It is not arbitrary-AST property testing and it does not prove semantic
preservation for the whole language.

Minimization safety properties (see :func:`minimize_counterexample`):

* candidate expected values are never trusted.  Every candidate is re-evaluated
  and its expected result is recomputed by :func:`independent_expected`, an
  interpreter that does not use the V0.8 compiler, typed IR, CFG or VM;
* the original failure signature is recomputed from the stored expected/actual
  pair, so a forged signature is rejected before any candidate is considered;
* a candidate must reproduce the original signature *and* the original ADD
  construct identity taken from the compiled IR, which rejects same-delta
  candidates that fail for a different opcode/construct (or with no ADD at
  all);
* the selected candidate is replayed and the minimized record stores the
  independently recomputed expected value, the freshly executed actual value
  and the construct identity, not the candidate-supplied expected value.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random

from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, ForStatement, IfStatement, IntLiteral, Let,
    Name, Return, Unary, WhileStatement,
)
from .bytecode_v2 import decode_mxbc_v2
from .parser_v2 import parse_v2
from .runtime_mxbc_v2 import MXBCV2RuntimeError
from .semantic_identity_v08 import (
    SemanticCoreV06Error, SemanticIdentityError, compile_source_v08,
)

GENERATOR_VERSION = "ATOM-PROP-V08-2"
CAMPAIGN_SEED = 20261210
DEFAULT_COUNT = 1000
DEFAULT_ARTIFACT = Path("artifacts/v08-property-campaign.jsonl")

RECORD_FIELDS = (
    "seed", "generator_version", "campaign_seed", "input_program",
    "expected_result", "actual_result", "vm_output", "reference_output",
    "status", "canonical_semantic_digest", "canonical_bytes_sha256",
    "canonical_bytes_length", "provenance_digest", "mxbc_sha256",
    "determinism", "minimized_counterexample", "failure_evidence",
)

_MAX_ORACLE_STEPS = 200_000
_MAX_ORACLE_DEPTH = 64
_MAX_ORACLE_LOOPS = 100_000


class CampaignOracleError(ValueError):
    """Controlled failure: the independent oracle cannot evaluate a candidate.

    This covers parse errors, unsupported language constructs, unknown
    names, division by zero and loop/step/depth limits.  Unexpected
    exceptions from the oracle or the evaluator are not caught by
    :func:`minimize_counterexample` and propagate to the caller.
    """


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def build_case(rng):
    """Return (source, expected, value, delta) for one generated case."""
    value = rng.randint(-100000, 100000)
    delta = rng.randint(-1000, 1000)
    source = f"fn main() -> Int {{ return {value} + ({delta}) }}"
    return source, value + delta, value, delta


def _compile_and_run(source):
    build = compile_source_v08(source, "en")
    from .runtime_mxbc_v2 import run_mxbc_v2
    actual = run_mxbc_v2(build.core_build.mxbc)["value"]
    return build, actual


def _failure_signature(expected, actual):
    """Return a stable identity for a mismatch; return None for no failure."""
    if type(expected) is type(actual) and expected == actual:
        return None
    if type(expected) is int and type(actual) is int:
        return ("INT_RESULT_MISMATCH", actual - expected)
    return (
        "VALUE_MISMATCH", type(expected).__name__, type(actual).__name__,
        repr(expected), repr(actual),
    )


# ---------------------------------------------------------------------------
# Independent oracle
# ---------------------------------------------------------------------------

class _OracleReturn:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value


def _oracle_int(value, context):
    if type(value) is not int:
        raise CampaignOracleError(f"{context} requires Int, got {type(value).__name__}")
    return value


def _oracle_bool(value, context):
    if type(value) is not bool:
        raise CampaignOracleError(f"{context} requires Bool, got {type(value).__name__}")
    return value


def _oracle_quotient(left, right, context):
    if type(left) is not int or type(right) is not int:
        raise CampaignOracleError(f"{context} requires Int operands")
    if right == 0:
        raise CampaignOracleError(f"{context} division by zero")
    quotient = abs(left) // abs(right)
    if (left < 0) != (right < 0):
        quotient = -quotient
    return quotient


def independent_expected(source, entry="main"):
    """Evaluate ``source`` with an interpreter independent of the V0.8 toolchain.

    The oracle parses the source with the v0.2 parser and evaluates the entry
    function with Python arithmetic.  It implements the language semantics
    directly: division truncates toward zero and remainder is
    ``dividend - truncated_quotient * divisor``.  It never calls
    :func:`compile_source_v08`, builds a typed IR/CFG, or executes the MXBC v2
    VM, so a compiler/VM defect cannot influence the expected value.

    Raises :class:`CampaignOracleError` for candidates that cannot be
    evaluated (parse errors, unknown names, division by zero, unsupported
    constructs, or step/depth/loop limits).  Unexpected bugs propagate.
    """
    if type(source) is not str or not source.strip():
        raise CampaignOracleError("candidate source must be a non-empty string")
    try:
        program = parse_v2(source)
    except CampaignOracleError:
        raise
    except Exception as exc:
        raise CampaignOracleError(f"candidate does not parse: {exc}") from exc

    functions = {function.name: function for function in program.functions}
    if entry not in functions:
        entry = program.functions[-1].name
    if entry not in functions:
        raise CampaignOracleError("candidate has no functions")

    steps = 0
    loops = 0

    def evaluate(node, locals_, depth):
        nonlocal steps
        steps += 1
        if steps > _MAX_ORACLE_STEPS:
            raise CampaignOracleError("oracle step limit exceeded")
        if isinstance(node, IntLiteral):
            return node.value
        if isinstance(node, BoolLiteral):
            return node.value
        if isinstance(node, Name):
            if node.identifier not in locals_:
                raise CampaignOracleError(f"unknown local {node.identifier!r}")
            return locals_[node.identifier]
        if isinstance(node, Unary):
            value = evaluate(node.operand, locals_, depth)
            if node.operator == "-":
                return -_oracle_int(value, "unary negation")
            if node.operator == "+":
                return _oracle_int(value, "unary plus")
            raise CampaignOracleError(f"unsupported unary operator {node.operator!r}")
        if isinstance(node, Binary):
            left = evaluate(node.left, locals_, depth)
            right = evaluate(node.right, locals_, depth)
            operator = node.operator
            if operator in ("+", "-", "*"):
                left = _oracle_int(left, f"binary {operator}")
                right = _oracle_int(right, f"binary {operator}")
                if operator == "+":
                    return left + right
                if operator == "-":
                    return left - right
                return left * right
            if operator in ("/", "%"):
                quotient = _oracle_quotient(left, right, f"binary {operator}")
                if operator == "/":
                    return quotient
                return left - quotient * right
            if operator in ("==", "!="):
                if type(left) is not type(right):
                    raise CampaignOracleError(
                        f"equality {operator} requires matching operand types")
                return left == right if operator == "==" else left != right
            if operator in ("<", "<=", ">", ">="):
                left = _oracle_int(left, f"binary {operator}")
                right = _oracle_int(right, f"binary {operator}")
                if operator == "<":
                    return left < right
                if operator == "<=":
                    return left <= right
                if operator == ">":
                    return left > right
                return left >= right
            raise CampaignOracleError(f"unsupported binary operator {operator!r}")
        if isinstance(node, Return):
            raise CampaignOracleError("return used outside a function body")
        if isinstance(node, Call):
            arguments = [argument for argument in node.arguments]
            arguments = [evaluate(argument, locals_, depth) for argument in arguments]
            return call(node.function, arguments, depth)
        raise CampaignOracleError(f"unsupported expression {type(node).__name__}")

    def execute_block(statements, functions, locals_, depth):
        nonlocal loops
        for statement in statements:
            if isinstance(statement, Return):
                return _OracleReturn(evaluate(statement.value, locals_, depth))
            if isinstance(statement, Let):
                locals_[statement.name] = evaluate(statement.value, locals_, depth)
                continue
            if isinstance(statement, Assign):
                locals_[statement.name] = evaluate(statement.value, locals_, depth)
                continue
            if isinstance(statement, IfStatement):
                condition = _oracle_bool(
                    evaluate(statement.condition, locals_, depth), "if condition")
                branch = statement.then_block if condition else statement.else_block
                result = execute_block(branch.statements, functions, locals_, depth)
                if isinstance(result, _OracleReturn):
                    return result
                continue
            if isinstance(statement, WhileStatement):
                while True:
                    condition = _oracle_bool(
                        evaluate(statement.condition, locals_, depth), "while condition")
                    if not condition:
                        break
                    result = execute_block(statement.body.statements, functions, locals_, depth)
                    if isinstance(result, _OracleReturn):
                        return result
                    loops += 1
                    if loops > _MAX_ORACLE_LOOPS:
                        raise CampaignOracleError("oracle loop limit exceeded")
                continue
            if isinstance(statement, ForStatement):
                execute_block((statement.initializer,), functions, locals_, depth)
                while True:
                    condition = _oracle_bool(
                        evaluate(statement.condition, locals_, depth), "for condition")
                    if not condition:
                        break
                    result = execute_block(statement.body.statements, functions, locals_, depth)
                    if isinstance(result, _OracleReturn):
                        return result
                    execute_block((statement.update,), functions, locals_, depth)
                    loops += 1
                    if loops > _MAX_ORACLE_LOOPS:
                        raise CampaignOracleError("oracle loop limit exceeded")
                continue
            raise CampaignOracleError(f"unsupported statement {type(statement).__name__}")
        return None

    def call(name, arguments, depth):
        if depth > _MAX_ORACLE_DEPTH:
            raise CampaignOracleError("oracle call depth limit exceeded")
        if name not in functions:
            raise CampaignOracleError(f"unknown function {name!r}")
        function = functions[name]
        if len(arguments) != len(function.parameters):
            raise CampaignOracleError(f"wrong argument count for {name!r}")
        locals_ = {}
        for parameter, argument in zip(function.parameters, arguments):
            if parameter.type_name.name == "Int":
                locals_[parameter.name] = _oracle_int(
                    argument, f"argument {parameter.name!r}")
            elif parameter.type_name.name == "Bool":
                locals_[parameter.name] = _oracle_bool(
                    argument, f"argument {parameter.name!r}")
            else:
                raise CampaignOracleError(
                    f"unsupported parameter type {parameter.type_name.name!r}")
        result = execute_block(function.body, functions, locals_, depth + 1)
        if isinstance(result, _OracleReturn):
            return result.value
        raise CampaignOracleError(f"function {name!r} did not return")

    result = execute_block(functions[entry].body, functions, {}, 0)
    if isinstance(result, _OracleReturn):
        return result.value
    raise CampaignOracleError(f"entry function {entry!r} did not return")


# ---------------------------------------------------------------------------
# ADD construct identity from the compiled IR
# ---------------------------------------------------------------------------

def _constant_stack_trace(instructions):
    """Stack snapshot before each instruction with constant propagation.

    Integers are known constants, ``("BOOL", value)`` known booleans and
    ``None`` anything unknown.  A control-flow terminator clears the stack so
    ADDs after a merge fall back to a positional site descriptor.
    """
    stack = []
    traces = []
    binary_ops = {"ADD", "SUB", "MUL", "DIV", "MOD", "EQ", "NE", "LT", "LE", "GT", "GE"}
    for index, instruction in enumerate(instructions):
        traces.append(tuple(stack))
        opcode = instruction.opcode
        if opcode == "CONST_INT":
            stack.append(instruction.operand)
        elif opcode == "CONST_BOOL":
            stack.append(("BOOL", instruction.operand))
        elif opcode in ("NEG", "POS"):
            if not stack:
                stack.append(None)
                continue
            value = stack.pop()
            stack.append(-value if opcode == "NEG" else value)
        elif opcode in binary_ops:
            if len(stack) < 2:
                stack.extend([None] * (2 - len(stack)))
            right = stack.pop()
            left = stack.pop()
            if opcode in ("EQ", "NE", "LT", "LE", "GT", "GE"):
                if type(left) is int and type(right) is int:
                    if opcode == "EQ":
                        result = left == right
                    elif opcode == "NE":
                        result = left != right
                    elif opcode == "LT":
                        result = left < right
                    elif opcode == "LE":
                        result = left <= right
                    elif opcode == "GT":
                        result = left > right
                    else:
                        result = left >= right
                    stack.append(("BOOL", result))
                else:
                    stack.append(None)
            else:
                if type(left) is int and type(right) is int:
                    if opcode == "ADD":
                        value = left + right
                    elif opcode == "SUB":
                        value = left - right
                    elif opcode == "MUL":
                        value = left * right
                    elif opcode == "DIV":
                        if right == 0:
                            value = None
                        else:
                            quotient = abs(left) // abs(right)
                            value = -quotient if (left < 0) != (right < 0) else quotient
                    else:  # MOD
                        if right == 0:
                            value = None
                        else:
                            quotient = abs(left) // abs(right)
                            if (left < 0) != (right < 0):
                                quotient = -quotient
                            value = left - quotient * right
                    stack.append(value)
                else:
                    stack.append(None)
        elif opcode == "CALL":
            argc = (instruction.operand[1]
                    if type(instruction.operand) is tuple
                    and len(instruction.operand) == 2 else 0)
            if len(stack) < argc:
                stack.extend([None] * (argc - len(stack)))
            del stack[len(stack) - argc:]
            stack.append(None)
        elif opcode == "LOAD_LOCAL":
            stack.append(None)
        elif opcode == "STORE_LOCAL":
            if stack:
                stack.pop()
            else:
                stack.append(None)
        elif opcode == "KILL_LOCAL":
            pass
        elif opcode in ("RETURN", "BRANCH", "JUMP"):
            stack.clear()
        else:
            stack.append(None)
    return traces


_ARITHMETIC_OPCODES = frozenset({"ADD", "SUB", "MUL", "DIV", "MOD"})


def _arithmetic_construct_identity_from_build(build):
    """Return the arithmetic construct/defect identity from a compiled V0.8 build.

    ADD instructions keep the ADD-specific construct fingerprint
    ("ADD" for a constant ADD or ("ADD_SITE", block, index) for a
    non-constant ADD site), while SUB/MUL/DIV/MOD instructions use
    (opcode,) or (opcode, block, index).  The identity is derived from
    the compiled IR/MXBC, not from the candidate-supplied expected value or
    from the integer delta alone.  It therefore rejects a same-delta candidate
    that uses a different opcode (for example SUB instead of ADD) while still
    allowing a minimized ADD-retaining candidate to change operands or sites
    that do not affect the ADD-specific defect identity.
    """
    decoded, _ = decode_mxbc_v2(build.core_build.mxbc)
    descriptors = []
    for function in decoded.functions:
        for block in function.blocks:
            instructions = list(block.instructions) + [block.terminator]
            traces = _constant_stack_trace(instructions)
            for index, instruction in enumerate(instructions):
                if instruction.opcode not in _ARITHMETIC_OPCODES:
                    continue
                stack = traces[index]
                constant = (len(stack) >= 2
                            and type(stack[-2]) is int
                            and type(stack[-1]) is int)
                if constant:
                    descriptors.append((instruction.opcode,))
                else:
                    descriptors.append(
                        (instruction.opcode, block.block_id, index)
                    )
    return tuple(sorted(descriptors))


def _arithmetic_construct_identity(source):
    build = compile_source_v08(source, "en")
    return _arithmetic_construct_identity_from_build(build)


@dataclass(frozen=True)
class FailureEvidence:
    """Immutable snapshot of the exact original campaign failure.

    ``construct_identity`` is the ADD construct/defect fingerprint from the
    compiled IR.  It is ``None`` for callers that build evidence directly and
    the minimizer recomputes it from the original source.
    """

    input_program: str
    expected_result: object
    actual_result: object
    failure_signature: tuple
    seed: int
    generator_version: str
    construct_identity: tuple | None = None


def make_failure_evidence(source, expected, actual, seed, construct_identity=None):
    signature = _failure_signature(expected, actual)
    if signature is None:
        raise ValueError("cannot minimize a case without an original failure")
    if construct_identity is None:
        construct_identity = _arithmetic_construct_identity(source)
    return FailureEvidence(
        source, expected, actual, signature, seed, GENERATOR_VERSION,
        tuple(construct_identity),
    )


def _evaluate_candidate(source):
    """Evaluate a candidate through the production V0.8 compiler and VM."""
    _build, actual = _compile_and_run(source)
    return actual


def _failure_record(source, expected, actual, signature, construct_identity=None):
    record = {
        "input_program": source,
        "expected_result": expected,
        "actual_result": actual,
        "failure_signature": list(signature),
    }
    if construct_identity is not None:
        record["construct_identity"] = [list(item) for item in construct_identity]
    return record


_CONTROLLED_CANDIDATE_ERRORS = (
    CampaignOracleError,
    MXBCV2RuntimeError,
    SemanticCoreV06Error,
    SemanticIdentityError,
)


def minimize_counterexample(original_failure, candidates, evaluator=None, oracle=None,
                            verify_original=True):
    """Accept only smaller candidates that reproduce the original failure.

    ``candidates`` is an iterable of ``(source, candidate_supplied_expected)``
    pairs.  The supplied expected value is diagnostic only: the independent
    oracle recomputes the expected result for every candidate, and the
    candidate is accepted only when

    * it is strictly smaller than the original,
    * executing it through ``evaluator`` and evaluating it through ``oracle``
      produces a failure (not a no-failure candidate),
    * the recomputed signature equals the original signature, which was itself
      recomputed from the original expected/actual and checked against the
      stored signature (forged signatures are rejected),
    * the ADD construct identity from the compiled IR equals the original
      identity (same-delta different-opcode/construct defects are rejected),
    * the final replay reproduces the signature and the original expected
      value with the independently recomputed expected value.

    Candidates that fail with a controlled error (parse/type rejection, MXBC
    runtime trap, oracle limitation) are recorded in ``candidate_rejections``
    and skipped.  Unexpected exceptions are not swallowed.
    """
    from .semantic_identity_v08 import SemanticIdentityError

    if not isinstance(original_failure, FailureEvidence):
        raise TypeError("original_failure must be FailureEvidence")
    if evaluator is None:
        evaluator = _evaluate_candidate
    if oracle is None:
        oracle = independent_expected
    if not callable(evaluator):
        raise TypeError("evaluator must be callable")
    if not callable(oracle):
        raise TypeError("oracle must be callable")
    if type(original_failure.input_program) is not str or not original_failure.input_program.strip():
        raise ValueError("original failing input must not be empty")
    if not original_failure.failure_signature:
        raise ValueError("original failure signature must not be empty")

    # The source is authoritative: replay it before considering candidates.
    # A caller-supplied identity and stored expected/actual values are evidence
    # claims, not proof.
    try:
        original_identity = _arithmetic_construct_identity(
            original_failure.input_program
        )
    except Exception as exc:
        raise ValueError(
            "original source cannot be compiled to recompute construct identity"
        ) from exc

    supplied_identity = original_failure.construct_identity
    if supplied_identity is not None:
        try:
            supplied_identity = tuple(tuple(item) for item in supplied_identity)
        except (TypeError, ValueError) as exc:
            raise ValueError("original construct identity is malformed") from exc
        if supplied_identity != original_identity:
            raise ValueError(
                "original construct identity does not match identity recomputed from source"
            )

    claimed_signature = _failure_signature(
        original_failure.expected_result, original_failure.actual_result
    )
    if original_failure.failure_signature != claimed_signature:
        original_record = _failure_record(
            original_failure.input_program, original_failure.expected_result,
            original_failure.actual_result, claimed_signature,
            construct_identity=original_identity,
        )
        original_record["seed"] = original_failure.seed
        original_record["generator_version"] = original_failure.generator_version
        return {
            "status": "NO_REDUCTION",
            "original_failure": original_record,
            "minimized_failure": None,
            "reproducible": False,
            "candidate_rejections": [("original", "forged_signature")],
        }

    try:
        original_expected = oracle(original_failure.input_program)
        original_actual = evaluator(original_failure.input_program)
    except Exception as exc:
        raise ValueError(
            "original source replay failed through the independent oracle/evaluator"
        ) from exc

    if (type(original_expected) is not type(original_failure.expected_result)
            or original_expected != original_failure.expected_result):
        raise ValueError(
            "original failure expected result does not match independent oracle: "
            f"{original_expected!r} != {original_failure.expected_result!r}"
        )
    if (type(original_actual) is not type(original_failure.actual_result)
            or original_actual != original_failure.actual_result):
        raise ValueError(
            "original failure actual result is not reproducible through evaluator: "
            f"{original_actual!r} != {original_failure.actual_result!r}"
        )

    original_signature = _failure_signature(original_expected, original_actual)
    original_record = _failure_record(
        original_failure.input_program, original_expected, original_actual,
        original_signature, construct_identity=original_identity,
    )
    original_record["seed"] = original_failure.seed
    original_record["generator_version"] = original_failure.generator_version

    if original_signature is None:
        raise ValueError("original source replay does not reproduce a failure")
    if original_failure.failure_signature != original_signature:
        return {
            "status": "NO_REDUCTION",
            "original_failure": original_record,
            "minimized_failure": None,
            "reproducible": False,
            "candidate_rejections": [("original", "forged_signature")],
        }

    rejections = []
    reproducing = []
    for candidate in candidates:
        if not isinstance(candidate, (tuple, list)) or len(candidate) != 2:
            rejections.append((None, "malformed_candidate"))
            continue
        source, _supplied_expected = candidate
        if type(source) is not str or not source.strip():
            rejections.append((source if type(source) is str else repr(source),
                               "empty_source"))
            continue
        if len(source) >= len(original_failure.input_program):
            rejections.append((source, "not_smaller"))
            continue
        try:
            actual = evaluator(source)
            expected = oracle(source)
        except _CONTROLLED_CANDIDATE_ERRORS as exc:
            rejections.append((source, f"controlled_error:{type(exc).__name__}"))
            continue
        if type(expected) is type(actual) and expected == actual:
            rejections.append((source, "no_failure"))
            continue
        signature = _failure_signature(expected, actual)
        if signature != original_failure.failure_signature:
            rejections.append((source, "different_failure_signature"))
            continue
        try:
            identity = _arithmetic_construct_identity(source)
        except SemanticIdentityError as exc:
            rejections.append((source, f"construct_identity_error:{type(exc).__name__}"))
            continue
        if identity != original_identity:
            rejections.append((source, "different_construct_identity"))
            continue
        reproducing.append((len(source), source, expected, actual, signature, identity))

    if not reproducing:
        return {
            "status": "NO_REDUCTION",
            "original_failure": original_record,
            "minimized_failure": None,
            "reproducible": False,
            "candidate_rejections": rejections,
        }

    _size, source, expected, actual, signature, identity = min(
        reproducing, key=lambda item: (item[0], item[1])
    )
    # Final replay: re-execute the selected candidate and recompute the
    # independent expected value.  The candidate-supplied expected is never
    # used in the result or in the signature.
    try:
        final_actual = evaluator(source)
        final_expected = oracle(source)
        final_identity = _arithmetic_construct_identity(source)
    except _CONTROLLED_CANDIDATE_ERRORS as exc:
        return {
            "status": "NO_REDUCTION",
            "original_failure": original_record,
            "minimized_failure": None,
            "reproducible": False,
            "candidate_rejections": rejections
            + [(source, f"final_replay_error:{type(exc).__name__}")],
        }
    final_signature = _failure_signature(final_expected, final_actual)
    if (final_signature != original_failure.failure_signature
                or final_identity != original_identity):
        return {
            "status": "NO_REDUCTION",
            "original_failure": original_record,
            "minimized_failure": None,
            "reproducible": False,
            "candidate_rejections": rejections + [(source, "final_replay_mismatch")],
        }
    return {
        "status": "REDUCED",
        "original_failure": original_record,
        "minimized_failure": _failure_record(
            source, final_expected, final_actual, final_signature,
            construct_identity=final_identity,
        ),
        "reproducible": True,
        "candidate_rejections": rejections,
    }


@dataclass(frozen=True)
class CampaignResult:
    records: tuple
    failures: tuple


def run_campaign(count=DEFAULT_COUNT, seed=CAMPAIGN_SEED, write_artifact=True,
                 artifact_path=DEFAULT_ARTIFACT):
    """Run the campaign and return the per-case records."""
    rng = random.Random(seed)
    records = []
    failures = []
    for case_seed in range(count):
        source, expected, value, delta = build_case(rng)
        build, actual = _compile_and_run(source)
        second, second_actual = _compile_and_run(source)
        digest_stable = build.identity.semantic_digest == second.identity.semantic_digest
        canonical_stable = build.identity.canonical == second.identity.canonical
        bytecode_stable = build.core_build.mxbc == second.core_build.mxbc
        status = "PASS" if actual == expected else "FAIL"
        counterexample = None
        failure_evidence = None
        if status == "FAIL":
            original_failure = make_failure_evidence(
                source, expected, actual, case_seed,
                construct_identity=_arithmetic_construct_identity_from_build(build),
            )
            candidate_sources = (
                (f"fn main() -> Int {{ return {value} }}", value),
                (f"fn main() -> Int {{ return {delta} }}", delta),
                (f"fn main() -> Int {{ return 0 + ({delta}) }}", delta),
                # Same ADD construct/constants, whitespace-free form: a real
                # minimization candidate that must survive the construct check.
                (f"fn main() -> Int {{ return {value}+{delta} }}", value + delta),
            )
            counterexample = minimize_counterexample(
                original_failure, candidate_sources, evaluator=_evaluate_candidate,
            )
            failure_evidence = {
                "original": counterexample["original_failure"],
                "minimized": counterexample["minimized_failure"],
                "minimization_status": counterexample["status"],
                "candidate_rejections": counterexample["candidate_rejections"],
            }
            failures.append(case_seed)
        records.append({
            "seed": case_seed,
            "generator_version": GENERATOR_VERSION,
            "campaign_seed": seed,
            "input_program": source,
            "expected_result": expected,
            "actual_result": actual,
            "vm_output": actual,
            "reference_output": expected,
            "status": status,
            "canonical_semantic_digest": build.identity.semantic_digest,
            "canonical_bytes_sha256": _sha256(build.identity.canonical),
            "canonical_bytes_length": len(build.identity.canonical),
            "provenance_digest": build.identity.provenance_digest,
            "mxbc_sha256": _sha256(build.core_build.mxbc),
            "determinism": {
                "semantic_digest_stable": digest_stable,
                "canonical_bytes_stable": canonical_stable,
                "bytecode_stable": bytecode_stable,
                "vm_output_stable": actual == second_actual,
            },
            "minimized_counterexample": counterexample,
            "failure_evidence": failure_evidence,
        })
    if write_artifact:
        write_artifact_file(records, artifact_path)
    return CampaignResult(tuple(records), tuple(failures))


def write_artifact_file(records, artifact_path=DEFAULT_ARTIFACT):
    """Write the campaign records as JSON Lines to the CI artifact path."""
    target = Path(artifact_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "".join(json.dumps(item, sort_keys=True) + "\n" for item in records),
        encoding="utf-8",
    )
    return target