"""Canonical MXBC v2.0 encoder/decoder and semantic bytecode verifier."""
import hashlib
import struct
import unicodedata

from .control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, verify_cfg, CFGValidationError
from .ir_v2 import Instruction
from .opcodes_v2 import (
    BY_OPCODE, BY_MNEMONIC, HEADER_SIZE, INSTRUCTION_SIZE,
    SECTION_HEADER_SIZE, MAX_ARTIFACT_BYTES, MAX_FUNCTIONS, MAX_CONSTANTS,
    MAX_BLOCKS_PER_FUNCTION, MAX_INSTRUCTIONS, MAX_LOCALS_PER_FUNCTION,
    MAX_PARAMETERS_PER_FUNCTION, MAX_DEBUG_RECORDS,
)

MAGIC = b"MXBC"
MAJOR, MINOR = 2, 0
TYPE_IDS = {"Int": 1, "Bool": 2}
ID_TYPES = {v: k for k, v in TYPE_IDS.items()}
SEC_CONSTANTS, SEC_TYPES, SEC_FUNCTIONS, SEC_CODE, SEC_DEBUG, SEC_INTEGRITY = range(1, 7)


class MXBCV2Error(ValueError):
    pass


def _fail(message):
    raise MXBCV2Error(message)


def _u(value, bits, label):
    if type(value) is not int or not 0 <= value < (1 << bits):
        _fail(f"Invalid {label}")
    return value


def _name(value):
    if type(value) is not str or not value or "\x00" in value:
        _fail("Invalid function name")
    if unicodedata.normalize("NFC", value) != value:
        _fail("Function name is not NFC")
    try:
        raw = value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise MXBCV2Error("Function name is not valid UTF-8") from exc
    if len(raw) > 65535:
        _fail("Function name too long")
    return raw


def _const_key(value, typ):
    if typ == "Int":
        if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
            _fail("Invalid Int constant")
        return (1, struct.pack("<q", value))
    if typ == "Bool":
        if type(value) is not bool:
            _fail("Invalid Bool constant")
        return (2, bytes([int(value)]) + bytes(7))
    _fail("Unknown constant type")


def _pack_section(section_id, payload):
    return struct.pack("<HHI", section_id, 0, len(payload)) + payload


def encode_mxbc_v2(program, *, debug_records=()):
    """Encode a verified CFGProgram into its unique canonical v2.0 byte form."""
    try:
        verify_cfg(program)
    except (CFGValidationError, TypeError, AttributeError) as exc:
        raise MXBCV2Error(f"CFG verification failed: {exc}") from exc
    if len(program.functions) > MAX_FUNCTIONS:
        _fail("Function limit exceeded")
    names = [fn.name for fn in program.functions]
    if len(set(names)) != len(names):
        _fail("Duplicate function name")
    function_ids = {name: i for i, name in enumerate(names)}
    constants = set()
    total_instructions = 0
    for fn in program.functions:
        if len(fn.blocks) > MAX_BLOCKS_PER_FUNCTION:
            _fail("Block limit exceeded")
        if len(fn.local_types) > MAX_LOCALS_PER_FUNCTION:
            _fail("Local limit exceeded")
        if len(fn.parameter_types) > MAX_PARAMETERS_PER_FUNCTION:
            _fail("Parameter limit exceeded")
        for block in fn.blocks:
            for ins in (*block.instructions, block.terminator):
                if ins.opcode in ("CONST_INT", "CONST_BOOL"):
                    constants.add(_const_key(ins.operand, "Int" if ins.opcode == "CONST_INT" else "Bool"))
                elif ins.opcode == "CALL":
                    if (type(ins.operand) is not tuple or len(ins.operand) != 2
                            or ins.operand[0] not in function_ids):
                        _fail("Invalid CALL target")
                elif ins.opcode not in BY_MNEMONIC:
                    _fail(f"Unknown opcode {ins.opcode!r}")
                total_instructions += 1
    if total_instructions > MAX_INSTRUCTIONS:
        _fail("Instruction limit exceeded")
    if len(constants) > MAX_CONSTANTS:
        _fail("Constant limit exceeded")
    constants = sorted(constants, key=lambda item: (
        item[0], struct.unpack('<q', item[1])[0] if item[0] == 1 else item[1][0]
    ))
    const_ids = {item: i for i, item in enumerate(constants)}

    c_payload = struct.pack("<I", len(constants)) + b"".join(
        struct.pack("<B7x", typ) + raw for typ, raw in constants
    )
    t_payload = struct.pack("<H", 2) + bytes((1, 0, 2, 0))

    code_records = []
    function_records = [struct.pack("<II", len(program.functions), function_ids[program.entry])]
    function_ranges = []
    global_index = 0
    for fid, fn in enumerate(program.functions):
        name = _name(fn.name)
        params = bytes(TYPE_IDS[t] for t in fn.parameter_types)
        locals_ = bytes(TYPE_IDS[t] for t in fn.local_types)
        block_desc = []
        fn_start = global_index
        ordered_blocks = sorted(fn.blocks, key=lambda item: item.block_id)
        if fn.entry_block != 0:
            _fail("Canonical v2 entry block ID must be zero")
        if [b.block_id for b in ordered_blocks] != list(range(len(ordered_blocks))):
            _fail("Block IDs must be contiguous from zero")
        for block in ordered_blocks:
            first = global_index
            instructions = list(block.instructions) + [block.terminator]
            for ins in instructions:
                spec = BY_MNEMONIC[ins.opcode]
                a = b = c = 0
                if ins.opcode in ("CONST_INT", "CONST_BOOL"):
                    key = _const_key(ins.operand, "Int" if ins.opcode == "CONST_INT" else "Bool")
                    a = const_ids[key]
                elif ins.opcode in ("LOAD_LOCAL", "STORE_LOCAL", "KILL_LOCAL", "JUMP"):
                    a = _u(ins.operand, 32, ins.opcode + " operand")
                elif ins.opcode == "CALL":
                    target, argc = ins.operand
                    a = function_ids[target]
                    b = _u(argc, 32, "CALL argc")
                elif ins.opcode == "BRANCH":
                    if type(ins.operand) is not tuple or len(ins.operand) != 2:
                        _fail("Malformed BRANCH operand")
                    a, b = (_u(x, 32, "branch target") for x in ins.operand)
                code_records.append(struct.pack("<BBHIII", spec.opcode, 0, 0, a, b, c))
                global_index += 1
            block_desc.append(struct.pack("<III", block.block_id, first, len(instructions)))
        function_ranges.append((fn_start, global_index))
        function_records.append(
            struct.pack("<I H", fid, len(name)) + name
            + struct.pack("<H", len(params)) + params
            + struct.pack("<B", TYPE_IDS[fn.return_type])
            + struct.pack("<H", len(locals_)) + locals_
            + struct.pack("<I I", fn.entry_block, len(fn.blocks))
            + b"".join(block_desc)
        )
    f_payload = b"".join(function_records)
    code_payload = struct.pack("<I", len(code_records)) + b"".join(code_records)

    debug_records = tuple(debug_records)
    if len(debug_records) > MAX_DEBUG_RECORDS:
        _fail("Debug record limit exceeded")
    if debug_records:
        normalized = []
        for rec in debug_records:
            if type(rec) not in (tuple, list) or len(rec) != 6:
                _fail("Malformed debug record")
            vals = tuple(_u(x, 32, "debug field") for x in rec)
            if vals[2] > vals[3]:
                _fail("DEBUG source range is reversed")
            if vals[4] == 0 or vals[5] == 0:
                _fail("Debug line and column are one-based")
            if vals[0] >= len(function_ranges) or not (function_ranges[vals[0]][0] <= vals[1] < function_ranges[vals[0]][1]):
                _fail("Debug instruction does not belong to its function")
            normalized.append(vals)
        debug_keys = [(item[0], item[1]) for item in normalized]
        if debug_keys != sorted(set(debug_keys)):
            _fail("Debug records must be strictly sorted and unique by function/instruction")
        d_payload = struct.pack("<I", len(normalized)) + b"".join(
            struct.pack("<IIIIII", *rec) for rec in normalized
        )
    else:
        d_payload = None

    sections = [
        _pack_section(SEC_CONSTANTS, c_payload),
        _pack_section(SEC_TYPES, t_payload),
        _pack_section(SEC_FUNCTIONS, f_payload),
        _pack_section(SEC_CODE, code_payload),
    ]
    if d_payload is not None:
        sections.append(_pack_section(SEC_DEBUG, d_payload))
    preceding = b"".join(sections)
    integrity_payload_size = 4 + 32
    total = HEADER_SIZE + len(preceding) + SECTION_HEADER_SIZE + integrity_payload_size
    header = struct.pack("<4sBBH I H H Q", MAGIC, MAJOR, MINOR, HEADER_SIZE,
                         0, len(sections) + 1, 0, total)
    prefix = header + preceding
    digest = hashlib.sha256(prefix).digest()
    artifact = prefix + _pack_section(SEC_INTEGRITY, struct.pack("<HH32s", 1, 32, digest))
    if len(artifact) > MAX_ARTIFACT_BYTES:
        _fail("Artifact size limit exceeded")
    return artifact


def decode_mxbc_v2(data):
    """Decode only canonical MXBC 2.0; validates integrity and all structural fields."""
    if type(data) is not bytes:
        _fail("Artifact must be bytes")
    if len(data) > MAX_ARTIFACT_BYTES or len(data) < HEADER_SIZE:
        _fail("Artifact size out of range")
    try:
        magic, major, minor, hsize, flags, nsections, reserved, total = struct.unpack_from("<4sBBH I H H Q", data, 0)
    except struct.error as exc:
        raise MXBCV2Error("Truncated header") from exc
    if magic != MAGIC or major != 2 or minor != 0:
        _fail("Unsupported MXBC version or magic")
    if hsize != HEADER_SIZE or flags or reserved or total != len(data):
        _fail("Noncanonical or malformed header")
    if nsections not in (5, 6):
        _fail("Invalid section count")
    sections, pos, last = {}, HEADER_SIZE, 0
    integrity_start = None
    for index in range(nsections):
        if pos + 8 > len(data):
            _fail("Truncated section envelope")
        sid, sflags, length = struct.unpack_from("<HHI", data, pos)
        start = pos
        pos += 8
        if sflags or sid <= last or sid not in range(1, 7):
            _fail("Unknown, duplicate, reordered section or flags")
        last = sid
        end = pos + length
        if end < pos or end > len(data):
            _fail("Section length out of bounds")
        sections[sid] = data[pos:end]
        pos = end
        if sid == SEC_INTEGRITY:
            integrity_start = start
            if index != nsections - 1:
                _fail("INTEGRITY must be final")
    if pos != len(data) or set(sections) - set(range(1, 7)):
        _fail("Trailing bytes or unknown section")
    if not {1, 2, 3, 4, 6}.issubset(sections) or integrity_start is None:
        _fail("Missing required section")
    integrity = sections[6]
    if len(integrity) != 36:
        _fail("Invalid INTEGRITY payload size")
    algorithm, digest_length, expected = struct.unpack("<HH32s", integrity)
    if algorithm != 1 or digest_length != 32 or hashlib.sha256(data[:integrity_start]).digest() != expected:
        _fail("Integrity verification failed")

    cp = sections[1]
    if len(cp) < 4:
        _fail("Truncated CONSTANTS")
    count, = struct.unpack_from("<I", cp)
    if count > MAX_CONSTANTS or len(cp) != 4 + count * 16:
        _fail("Invalid CONSTANTS length/count")
    constants, previous = [], None
    for i in range(count):
        off = 4 + i * 16
        typ = cp[off]
        if cp[off+1:off+8] != bytes(7) or typ not in (1, 2):
            _fail("Invalid constant type or reserved bytes")
        raw = cp[off+8:off+16]
        if typ == 1:
            value = struct.unpack("<q", raw)[0]
        else:
            if raw[0] not in (0, 1) or raw[1:] != bytes(7):
                _fail("Noncanonical Bool constant")
            value = bool(raw[0])
        key = (typ, struct.unpack('<q', raw)[0] if typ == 1 else raw[0])
        if previous is not None and key <= previous:
            _fail("Constants not strictly canonical")
        previous = key
        constants.append((typ, value))
    tp = sections[2]
    if tp != b"\x02\x00\x01\x00\x02\x00":
        _fail("Unsupported/noncanonical TYPES table")

    fp = sections[3]
    if len(fp) < 8:
        _fail("Truncated FUNCTIONS")
    fcount, entry_fid = struct.unpack_from("<II", fp)
    if not 1 <= fcount <= MAX_FUNCTIONS or entry_fid >= fcount:
        _fail("Invalid function count or entry function ID")
    cp2, function_names = 8, []
    raw_functions = []
    expected_code_start = 0
    for expected_id in range(fcount):
        if cp2 + 6 > len(fp):
            _fail("Truncated function record")
        fid, nlen = struct.unpack_from("<IH", fp, cp2)
        cp2 += 6
        if fid != expected_id or cp2 + nlen + 2 > len(fp):
            _fail("Invalid function identity/name length")
        try:
            name = fp[cp2:cp2+nlen].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise MXBCV2Error("Invalid UTF-8 function name") from exc
        cp2 += nlen
        if not name or "\x00" in name or unicodedata.normalize("NFC", name) != name:
            _fail("Noncanonical function name")
        if name in function_names:
            _fail("Duplicate function name")
        function_names.append(name)
        pcount, = struct.unpack_from("<H", fp, cp2)
        cp2 += 2
        if pcount > MAX_PARAMETERS_PER_FUNCTION or cp2 + pcount + 1 > len(fp):
            _fail("Invalid parameter count/length")
        params_raw = fp[cp2:cp2+pcount]
        cp2 += pcount
        result_id = fp[cp2]
        cp2 += 1
        if cp2 + 2 > len(fp):
            _fail("Truncated local count")
        lcount, = struct.unpack_from("<H", fp, cp2)
        cp2 += 2
        if lcount > MAX_LOCALS_PER_FUNCTION or cp2 + lcount + 8 > len(fp):
            _fail("Invalid local count/length")
        locals_raw = fp[cp2:cp2+lcount]
        cp2 += lcount
        entry, bcount = struct.unpack_from("<II", fp, cp2)
        cp2 += 8
        if bcount < 1 or bcount > MAX_BLOCKS_PER_FUNCTION or cp2 + bcount * 12 > len(fp):
            _fail("Invalid block count/length")
        if any(x not in ID_TYPES for x in params_raw + locals_raw) or result_id not in ID_TYPES:
            _fail("Unknown function type ID")
        if tuple(locals_raw[:pcount]) != tuple(params_raw) or lcount < pcount:
            _fail("Parameter/local type mismatch")
        blocks = []
        for _ in range(bcount):
            bid, first, nins = struct.unpack_from("<III", fp, cp2)
            cp2 += 12
            blocks.append((bid, first, nins))
        cstart = blocks[0][1]
        ccount = sum(x[2] for x in blocks)
        if entry != blocks[0][0]:
            _fail("Invalid entry block")
        if cstart != expected_code_start:
            _fail("Function code ranges must be contiguous and ordered")
        expected_code_start += ccount
        if any(bid != i or nins < 1 for i, (bid, _, nins) in enumerate(blocks)):
            _fail("Noncanonical block descriptors")
        if any(blocks[i][1] + blocks[i][2] != blocks[i+1][1] for i in range(len(blocks)-1)):
            _fail("Noncontiguous block code ranges")
        raw_functions.append((name, tuple(ID_TYPES[x] for x in params_raw), ID_TYPES[result_id],
                              tuple(ID_TYPES[x] for x in locals_raw), entry, blocks, cstart, ccount))
    if cp2 != len(fp):
        _fail("Trailing FUNCTIONS bytes")

    codep = sections[4]
    if len(codep) < 4:
        _fail("Truncated CODE")
    icount, = struct.unpack_from("<I", codep)
    if icount > MAX_INSTRUCTIONS or len(codep) != 4 + icount * INSTRUCTION_SIZE:
        _fail("Invalid CODE count/length")
    if expected_code_start != icount:
        _fail("Function code ranges must cover CODE exactly")
    decoded = []
    for i in range(icount):
        op, fl, rsv, a, b, c = struct.unpack_from("<BBHIII", codep, 4 + i*16)
        if fl or rsv or op not in BY_OPCODE:
            _fail("Unknown opcode or nonzero instruction reserved field")
        spec = BY_OPCODE[op]
        used = len(spec.operands)
        vals = (a, b, c)
        if any(vals[j] != 0 for j in range(used, 3)):
            _fail("Nonzero unused instruction operand")
        decoded.append((spec.mnemonic, a, b, c))

    functions = []
    for fid, (name, params, result, locals_, entry, blocks, cstart, ccount) in enumerate(raw_functions):
        out_blocks = []
        for bid, first, nins in blocks:
            if first < cstart or first + nins > cstart + ccount:
                _fail("Block escapes function code range")
            items = decoded[first:first+nins]
            ins_list, term = [], None
            for j, (op, a, b, c) in enumerate(items):
                operand = None
                if op in ("CONST_INT", "CONST_BOOL"):
                    if a >= len(constants):
                        _fail("Constant index out of range")
                    expected_type = 1 if op == "CONST_INT" else 2
                    if constants[a][0] != expected_type:
                        _fail("Constant/opcode type mismatch")
                    operand = constants[a][1]
                elif op in ("LOAD_LOCAL", "STORE_LOCAL", "KILL_LOCAL", "JUMP"):
                    operand = a
                elif op == "CALL":
                    if a >= fcount:
                        _fail("CALL function ID out of range")
                    operand = (function_names[a], b)
                elif op == "BRANCH":
                    operand = (a, b)
                instruction = Instruction(op, operand)
                if BY_MNEMONIC[op].terminator:
                    if j != len(items)-1:
                        _fail("Terminator is not final in block")
                    term = instruction
                else:
                    ins_list.append(instruction)
            if term is None:
                _fail("Block missing terminator")
            out_blocks.append(BasicBlock(bid, tuple(ins_list), term))
        functions.append(CFGFunction(name, params, result, locals_, entry, tuple(out_blocks)))
    entry_name = function_names[entry_fid]
    program = CFGProgram(2, tuple(functions), entry_name)
    # Entry function is selected by the explicit program_entry_function_id.
    try:
        verify_cfg(program)
    except (CFGValidationError, TypeError, AttributeError) as exc:
        raise MXBCV2Error(f"Bytecode semantic verification failed: {exc}") from exc

    debug = ()
    if SEC_DEBUG in sections:
        dp = sections[SEC_DEBUG]
        if len(dp) < 4:
            _fail("Truncated DEBUG")
        n, = struct.unpack_from("<I", dp)
        if n > MAX_DEBUG_RECORDS or len(dp) != 4 + n*24:
            _fail("Invalid DEBUG length/count")
        debug = tuple(struct.unpack_from("<IIIIII", dp, 4+i*24) for i in range(n))
        debug_keys = tuple((item[0], item[1]) for item in debug)
        if debug_keys != tuple(sorted(set(debug_keys))):
            _fail("Noncanonical DEBUG records")
        for fid, idx, offset, debug_end, line, col in debug:
            if fid >= fcount or idx >= icount or not line or not col or offset > debug_end:
                _fail("DEBUG record out of range")
            start, end = raw_functions[fid][-2], raw_functions[fid][-2] + raw_functions[fid][-1]
            if not start <= idx < end:
                _fail("DEBUG instruction does not belong to function")
    return program, debug


def verify_mxbc_v2(data):
    """Decode and semantically verify a v2 artifact; return verified CFG program."""
    return decode_mxbc_v2(data)[0]


def compile_source_mxbc_v2(source, *, entry=None, debug_records=(), filename="<source>"):
    """End-to-end ATOM source -> typed CFG -> strict canonical MXBC v2.0.

    Semantic diagnostics retain their AST UTF-8 source span and are rendered
    against the exact source text and caller-supplied filename.
    """
    from .parser_v2 import parse_v2, ParseError
    from .lexer_v2 import LexError
    from .control_flow_compiler_v2 import compile_cfg_v2
    from .typecheck_v2 import TypeCheckError
    try:
        program = compile_cfg_v2(parse_v2(source), entry=entry)
    except (LexError, ParseError) as exc:
        exc.filename = filename
        exc.source = source
        exc.formatted = exc.format_diagnostic(source, filename)
        raise
    except TypeCheckError as exc:
        exc.filename = filename
        exc.source = source
        exc.formatted = exc.format_diagnostic(source, filename)
        raise
    return encode_mxbc_v2(program, debug_records=debug_records)
