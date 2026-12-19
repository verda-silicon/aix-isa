"""ISA-S1 stage S1-b: the encoding baseline and the reference corpus (X-1, X-3).

    python tests/s1b_corpus.py --write    regenerate tests/baseline/*.json (ONLY at the pre-migration revision)

The files under tests/baseline/ were produced by the codec and tables at the revision recorded in their
"produced_at" member, before the declarative migration. They are the comparison authority for the
migration and, later, for native codecs: never regenerate them to make a test pass.

Normalized form (language-neutral): an instruction is {"pc", "op", "queue", "args", "incr"}; an argument is
  {"tref": [sp, slot]}  {"queue": name}  {"region": {...}}  {"f32": "0x%08x"}  or a plain int / bool / str.
An f32 immediate is carried by its bit pattern, so -0.0, infinities and subnormals compare exactly; a float that
is not a binary32 value (negative corpus only) is {"f64": float.hex()}.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "python"))

from aix_isa import ACC, INP, STATE, VEC, WGT, Program, Q, Region  # noqa: E402
from aix_isa import encoding as E  # noqa: E402
from aix_isa import model as M  # noqa: E402
from aix_isa.encoding import EncodeError, decode, encode, f32  # noqa: E402
from aix_isa.model import SP, Instr, TRef  # noqa: E402

BASELINE = os.path.join(HERE, "baseline")
TABLES = os.path.join(BASELINE, "tables_v1.json")
CORPUS = os.path.join(BASELINE, "corpus_v1.json")
NEGATIVE = os.path.join(BASELINE, "negative_v1.json")


# ---------------------------------------------------------------- normalized form

def _bits32(x: float) -> str:
    return "0x%08x" % struct.unpack("<I", struct.pack("<f", x))[0]


def norm_value(v):
    if isinstance(v, TRef):
        return {"tref": [v.sp.value, v.slot]}
    if isinstance(v, Q):
        return {"queue": v.value}
    if isinstance(v, Region):
        return {"region": {"base": v.base, "dtype": v.dtype, "shape": list(v.shape), "stride": list(v.stride),
                           "scale_t": norm_value(float(v.scale_t)), "scales_base": v.scales_base, "scales_stride": v.scales_stride}}
    if isinstance(v, bool) or isinstance(v, int) or isinstance(v, str) or v is None:
        return v
    if isinstance(v, float):
        if f32(v) == v or v != v:
            return {"f32": _bits32(v)}
        return {"f64": v.hex()}                 # a value that is not binary32 (negative corpus only)
    if isinstance(v, list):
        return {"list": [norm_value(x) for x in v]}
    raise TypeError(v)


def denorm_value(v):
    if isinstance(v, dict):
        if "tref" in v:
            return TRef(SP(v["tref"][0]), v["tref"][1])
        if "queue" in v:
            return Q(v["queue"])
        if "region" in v:
            r = v["region"]
            return Region(r["base"], r["dtype"], tuple(r["shape"]), tuple(r["stride"]),
                          denorm_value(r["scale_t"]), r["scales_base"], r["scales_stride"])
        if "f64" in v:
            return float.fromhex(v["f64"])
        if "f32" in v:
            return struct.unpack("<f", struct.pack("<I", int(v["f32"], 16)))[0]
        if "list" in v:
            return [denorm_value(x) for x in v["list"]]
    return v


def norm_instr(i: Instr) -> dict:
    return {"pc": i.pc, "op": i.op, "queue": i.queue.value,
            "args": {k: norm_value(v) for k, v in i.args.items()}, "incr": dict(i.incr)}


def denorm_instr(d: dict) -> Instr:
    return Instr(d["op"], Q(d["queue"]), {k: denorm_value(v) for k, v in d["args"].items()}, pc=d["pc"], incr=dict(d["incr"]))


def canon(obj) -> str:
    return json.dumps(obj, indent=1, sort_keys=False, ensure_ascii=True) + "\n"


# ---------------------------------------------------------------- table snapshot

def table_snapshot() -> dict:
    return {
        "OPCODES": list(E.OPCODES),
        "OPCODE_CODE": [[k, v] for k, v in E.OPCODE_CODE.items()],
        "EXT": E.EXT,
        "FIELD_SPECS": [[op, [[f.name, f.kind, f.pos, f.opt] for f in fs]] for op, fs in E.FIELD_SPECS.items()],
        # QUEUE_OF is a mapping; its key order in the original code follows set iteration over VEC_OPS and
        # therefore PYTHONHASHSEED, so the snapshot records it sorted (plan of record §7, D-1)
        "QUEUE_OF": sorted([op, q.value] for op, q in M.QUEUE_OF.items()),
        "VEC_OPS": sorted(M.VEC_OPS),
        "EDGES": sorted([a.value, b.value] for a, b in M.EDGES),
        "QUEUES": [q.value for q in E.QUEUES],
        "QUEUE_CODE": [[q.value, c] for q, c in E.QUEUE_CODE.items()],
        "SPS": [s.value for s in E.SPS],
        "SP_CODE": [[s.value, c] for s, c in E.SP_CODE.items()],
        "Q_members": [q.value for q in Q],
        "SP_members": [s.value for s in SP],
        "DTYPES": list(E.DTYPES),
        "DTYPE_CODE": [[d, c] for d, c in E.DTYPE_CODE.items()],
        "FLAG": [[k, v] for k, v in E.FLAG.items()],
        "FLAG_NEXT_SHIFT": E.FLAG_NEXT_SHIFT,
        "QUAL_TABLES": [[k, list(v)] for k, v in E.QUAL_TABLES.items()],
        "INCR_FIELDS": list(E.INCR_FIELDS),
        "INCR_FIELD_CODE": [[k, v] for k, v in E.INCR_FIELD_CODE.items()],
        "INCR_KINDS": list(E.INCR_KINDS),
        "VERSION": E.VERSION,
        "MAGIC": E.MAGIC.hex(),
        "HEADER_BYTES": E.HEADER_BYTES,
        "DESC_BYTES": E.DESC_BYTES,
        "WORD_BYTES": E.WORD_BYTES,
        "MAX_DESC": E.MAX_DESC,
        "NONE64": "0x%x" % E.NONE64,
    }


# ---------------------------------------------------------------- corpus programs

def _pcs(instrs):
    for i, ins in enumerate(instrs):
        ins.pc = i
    return instrs


def case_gemm():
    ra = Region(0, "bf16", (64, 128), (128 * 2, 2))
    rb = Region(1 << 16, "bf16", (128, 128), (128 * 2, 2))
    ro = Region(1 << 20, "f32", (64, 128), (128 * 4, 4))
    p = Program()
    p.load2d(INP(0), ra, 64, 128); p.push(Q.LOAD, Q.MMA)
    p.load2d(WGT(0), rb, 128, 128); p.push(Q.LOAD, Q.MMA)
    p.pop(Q.MMA, Q.LOAD); p.pop(Q.MMA, Q.LOAD)
    p.mma(ACC(0), INP(0), WGT(0)); p.push(Q.MMA, Q.STORE)
    p.pop(Q.STORE, Q.MMA); p.store2d(ACC(0), ro, 64, 128)
    p.finish()
    return p.instrs


def case_every_opcode():
    """The program of tests/test_encoding.py::test_every_opcode_and_incr_form_round_trips."""
    p = Program()
    r = Region(4096, "f8.t", (16, 256), (256, 1), scale_t=0.5)
    r3 = Region(1 << 40, "f4.b32", (8, 128, 128), (1 << 20, 256, 0), scales_base=1 << 41, scales_stride=16)
    p.setreg(0, 7); p.setreg(1, -3)
    p.loop(n=4)
    p.load2d(INP(0), r, 16, 256, incr={"region.base": 4096, "dst_slot@1": 1})
    p.loadidx(ACC(1), r3, VEC(8), 64, 512, 128, col0=128, incr={"col0": 64, "region.scales_base@1": 16, "idx_mod": 2})
    p.loop(r=0, step=64)
    p.mma_t(ACC(0), INP(0), WGT(1), accumulate=True)
    p.mma_masked(ACC(0), INP(0), WGT(0), VEC(1), accumulate=True, mask_mode="mul", row0=64)
    p.mma(ACC(2), ACC(0), WGT(0), accumulate=False, wide=True, row0=0)
    p.endloop()
    p.endloop()
    p.vmask(ACC(0), "causal", q_off=-5, k_off=3)
    p.vmask(ACC(0), "band", q_off=0, k_off=0, width=128)
    p.vmask(ACC(0), "tile", vec=VEC(2))
    p.vexp2(VEC(0), vec=VEC(9)); p.vexp2(VEC(0))
    p.vexp2_sum(VEC(0), VEC(10), vec=VEC(9)); p.vexp2_sum(VEC(0), VEC(10))
    p.vrcp(VEC(10)); p.vlog2(VEC(10)); p.vsigmoid(ACC(0)); p.vneg(ACC(0))
    p.vsub(ACC(0), vec=VEC(9)); p.vadd(ACC(0), imm=1.5); p.vmax(ACC(0), imm=0.0); p.vmul(ACC(0), vec=VEC(8))
    p.vfill(VEC(8), imm=-1e30, rows_valid=1, cols_valid=512)
    p.vscale_acc(ACC(2), VEC(9), wide=True)
    p.vgate(ACC(0), VEC(1), "decay")
    p.vcvt(WGT(1), ACC(0)); p.vcvt(ACC(0), ACC(0), inplace=True); p.vcvt(ACC(1), ACC(0), row0=64, to_bf16=True)
    p.vcopy(VEC(3), VEC(2)); p.vrowmax(VEC(8), ACC(0)); p.vrowsum(VEC(8), ACC(0))
    p.vtopk(VEC(9), VEC(8), 6); p.vtopk(VEC(9), VEC(8), 6, val=VEC(10), base_reg=1)
    p.vcount(1, VEC(9), 2 ** 31 - 1)
    p.vsel(ACC(0), ACC(1), ACC(2), VEC(1))
    p.send(ACC(0), 1, 17); p.recv(ACC(1), 1, 17)
    p.storeidx(ACC(0), r3, VEC(9), 64, 128)
    p.store2d(ACC(2), r, 64, 512, wide=True)
    p.push(Q.VEC, Q.STORE); p.pop(Q.STORE, Q.VEC)
    p.finish()
    return p.instrs


def case_remaining_opcodes():
    """The four opcodes the assembler has no method for."""
    r3 = Region(0x2000, "bf16", (4, 64, 128), (1 << 14, 256, 2))
    return _pcs([
        Instr("LOAD.3D", Q.LOAD, dict(dst=WGT(3), region=r3, row0=5, col0=7, rows_valid=64, cols_valid=128)),
        Instr("RECV.ANY", Q.COMM, dict(dst=INP(1), tag=0xBEEF)),
        Instr("SETBASE", Q.FE, dict(r=2, imm=-(1 << 31))),
        Instr("SETMASK", Q.FE, dict(r=15, imm=(1 << 31) - 1)),
        Instr("FINISH", Q.FE, {}),
    ])


def case_optional_fields():
    p = Program()
    p.vsub(VEC(0), vec=VEC(1)); p.vsub(VEC(0), imm=2.0)
    p.vmask(ACC(0), "band", width=7); p.vmask(ACC(0), "causal")
    p.vtopk(VEC(9), VEC(8), 3); p.vtopk(VEC(9), VEC(8), 3, val=VEC(10)); p.vtopk(VEC(9), VEC(8), 3, base_reg=4)
    p.vtopk(VEC(9), VEC(8), 3, val=VEC(10), base_reg=4)
    p.vcvt(INP(0), ACC(0)); p.vcvt(STATE(0), ACC(0), to_bf16=False); p.vcvt(STATE(0), ACC(0), to_bf16=True, row0=64)
    p.vexp2(ACC(0)); p.vexp2(ACC(0), vec=VEC(1)); p.vexp2_sum(ACC(0), VEC(2)); p.vexp2_sum(ACC(0), VEC(2), vec=VEC(1))
    p.loop(n=0); p.endloop(); p.loop(r=3, step=1); p.endloop()
    p.mma(ACC(0), INP(0), WGT(0), accumulate=True); p.mma(STATE(0), INP(1), WGT(1), row0=64)
    for op in ("mul", "add", "decay"):
        p.vgate(ACC(0), VEC(1), op)
    p.mma_masked(ACC(0), INP(0), WGT(0), ACC(1), mask_mode="add")
    p.finish()
    return p.instrs


def case_descriptor_sharing():
    """Equal regions share one entry; entries are in first-use order."""
    a = Region(0x100, "bf16", (64, 128), (256, 2))
    b = Region(0x200, "f32", (64, 128), (512, 4))
    a2 = Region(0x100, "bf16", (64, 128), (256, 2))          # equal to a, another object
    c = Region(0x300, "i32", (1, 512), (2048, 4))
    p = Program()
    p.load2d(INP(0), b, 64, 128); p.load2d(INP(1), a, 64, 128); p.load2d(INP(0), a2, 64, 128)
    p.load2d(VEC(8), c, 1, 512); p.store2d(ACC(0), b, 64, 128)
    p.finish()
    return p.instrs


def case_boundaries():
    big = Region((1 << 64) - 1, "f4.r16", (0xFFFFFFFF,), (0xFFFFFFFF,), scales_base=(1 << 64) - 2, scales_stride=0xFFFF)
    two = Region(0, "f8.b32", (32, 32), (32, 1), scale_t=f32(0.1), scales_base=0, scales_stride=1)
    return _pcs([
        Instr("LOAD.2D", Q.LOAD, dict(dst=TRef(SP.STATE, 4095), region=big, row0=0xFFFF, col0=0xFFFF,
                                      rows_valid=0xFFFF, cols_valid=0xFFFF)),
        Instr("LOAD.IDX", Q.LOAD, dict(dst=WGT(0), region=two, nrows=255, idx=VEC(4095), col0=0, row_bytes=0xFFFF, cols_valid=0)),
        Instr("VMASK", Q.VEC, dict(acc=ACC(0), kind="causal", q_off=-(1 << 15), k_off=(1 << 15) - 1)),
        Instr("VCOUNT", Q.VEC, dict(r=0xFFFF, idx=VEC(0), bound=0xFFFFFFFF)),
        Instr("LOOP", Q.FE, dict(n=0xFFFFFFFF)),
        Instr("ENDLOOP", Q.FE, {}),
        Instr("SEND", Q.COMM, dict(src=ACC(4095), chip=0xFFFF, tag=0)),
        Instr("PUSH", Q.COMM, {"to": Q.MMA}),
        Instr("POP", Q.MMA, {"from": Q.COMM}),
        Instr("FINISH", Q.FE, {}),
    ])


def case_immediates():
    vals = [0.0, -0.0, 1.0, -1.0, float("inf"), float("-inf"), f32(1e-45), f32(3.4028234663852886e38), f32(1 / 3)]
    return _pcs([Instr("VADD", Q.VEC, dict(src=ACC(0), imm=v)) for v in vals] +
                [Instr("VFILL", Q.VEC, dict(dst=VEC(1), imm=-0.0, rows_valid=1, cols_valid=1)), Instr("FINISH", Q.FE, {})])


def case_loop_variant():
    """Odd and even entry counts, the three kinds, levels 0..15, step extremes, six fields (three extension words)."""
    r = Region(0, "bf16", (64, 128), (256, 2))
    return _pcs([
        Instr("LOAD.2D", Q.LOAD, dict(dst=INP(0), region=r, row0=0, col0=0, rows_valid=64, cols_valid=128),
              incr={"region.base": 256}),
        Instr("LOAD.2D", Q.LOAD, dict(dst=INP(0), region=r, row0=0, col0=0, rows_valid=64, cols_valid=128),
              incr={"region.base": -(1 << 31), "dst_slot@15": (1 << 31) - 1, "dst_mod@3": 2}),
        Instr("LOAD.2D", Q.LOAD, dict(dst=INP(0), region=r, row0=0, col0=0, rows_valid=64, cols_valid=128),
              incr={"region.base": 1, "row0": 2, "col0": 3, "rows_valid@1": 4, "cols_valid@2": 5, "dst_slot@3": 6}),
        Instr("MMA", Q.MMA, dict(acc=ACC(0), a=INP(0), b=WGT(0), row0=0, accumulate=True, wide=False),
              incr={"acc_slot": 1, "a_mod": 2, "b_slot@1": 1, "row0@1": 64, "imm": 0}),
        Instr("FINISH", Q.FE, {}),
    ])


CASES = [("gemm", case_gemm), ("every_opcode", case_every_opcode), ("remaining_opcodes", case_remaining_opcodes),
         ("optional_fields", case_optional_fields), ("descriptor_sharing", case_descriptor_sharing),
         ("boundaries", case_boundaries), ("immediates", case_immediates), ("loop_variant", case_loop_variant)]


# ---------------------------------------------------------------- negative corpus

def _r(**kw):
    d = dict(base=0, dtype="bf16", shape=(1, 1), stride=(2, 2))
    d.update(kw)
    return Region(d["base"], d["dtype"], d["shape"], d["stride"], d.get("scale_t", 1.0), d.get("scales_base"), d.get("scales_stride", 0))


def _ld(**over):
    a = dict(dst=INP(0), region=_r(), row0=0, col0=0, rows_valid=1, cols_valid=1)
    a.update(over)
    return Instr("LOAD.2D", Q.LOAD, a, pc=0)


def negative_encode_inputs():
    """(name, instrs). Every one must raise EncodeError."""
    many = [Instr("LOAD.2D", Q.LOAD, dict(dst=INP(0), region=_r(base=i * 4096), row0=0, col0=0, rows_valid=1, cols_valid=1), pc=i)
            for i in range(E.MAX_DESC + 1)]
    return [
        ("unknown_opcode", [Instr("VXOR", Q.VEC, dict(src=ACC(0)), pc=0)]),
        ("missing_argument", [Instr("MMA", Q.MMA, dict(acc=ACC(0), a=INP(0)), pc=0)]),
        ("slot_4096", [_ld(dst=TRef(SP.WGT, 4096))]),
        ("u16_overflow", [_ld(rows_valid=0x10000)]),
        ("u8_overflow", [Instr("LOAD.IDX", Q.LOAD, dict(dst=WGT(0), region=_r(), nrows=256, idx=VEC(8), col0=0, row_bytes=64, cols_valid=1), pc=0)]),
        ("negative_unsigned", [_ld(col0=-1)]),
        ("s16_overflow", [Instr("VMASK", Q.VEC, dict(acc=ACC(0), kind="causal", q_off=1 << 15, k_off=0), pc=0)]),
        ("s32_overflow", [Instr("SETSCALE", Q.FE, dict(r=0, imm=1 << 31), pc=0)]),
        ("u32_overflow", [Instr("VCOUNT", Q.VEC, dict(r=0, idx=VEC(0), bound=1 << 32), pc=0)]),
        ("imm_not_binary32", [Instr("VMUL", Q.VEC, dict(src=ACC(0), imm=0.1), pc=0)]),
        ("imm_nan", [Instr("VMUL", Q.VEC, dict(src=ACC(0), imm=float("nan")), pc=0)]),
        ("qualifier_value", [Instr("VGATE", Q.VEC, dict(acc=ACC(0), vec=VEC(1), op="xor"), pc=0)]),
        ("tref_not_tref", [_ld(dst=5)]),
        ("dtype_unknown", [_ld(region=_r(dtype="u4"))]),
        ("ndim_zero", [_ld(region=_r(shape=(), stride=()))]),
        ("ndim_four", [_ld(region=_r(shape=(1, 1, 1, 1), stride=(1, 1, 1, 1)))]),
        ("stride_shape_mismatch", [_ld(region=_r(shape=(1, 1), stride=(2,)))]),
        ("scale_t_not_binary32", [_ld(region=_r(scale_t=0.1))]),
        ("base_65_bits", [_ld(region=_r(base=1 << 64))]),
        ("shape_33_bits", [_ld(region=_r(shape=(1 << 32, 1)))]),
        ("scales_stride_17_bits", [_ld(region=_r(scales_stride=1 << 16))]),
        ("descriptor_table_overflow", many),
        ("seven_loop_variant_fields", [Instr("LOAD.2D", Q.LOAD, _ld().args, pc=0,
                                             incr={"region.base": 1, "row0": 1, "col0": 1, "rows_valid": 1, "cols_valid": 1,
                                                   "dst_slot": 1, "region.scales_base": 1})]),
        ("loop_variant_field_unknown", [Instr("LOAD.2D", Q.LOAD, _ld().args, pc=0, incr={"bogus": 1})]),
        ("loop_level_16", [Instr("LOAD.2D", Q.LOAD, _ld().args, pc=0, incr={"row0@16": 1})]),
        ("loop_step_overflow", [Instr("LOAD.2D", Q.LOAD, _ld().args, pc=0, incr={"row0": 1 << 31})]),
        ("vfill_array_form", [Instr("VFILL", Q.VEC, dict(dst=ACC(0), array=[[0.0]]), pc=0)]),
    ]


def negative_decode_inputs():
    """(name, bytes, expected): the comparison authority's behaviour on malformed streams, as observed.
    expected = "EncodeError", "other:<ExceptionName>" or "accepted" (a malformed stream that decodes)."""
    good = encode(case_gemm())
    out = []
    b = bytearray(good); b[:4] = b"XXXX"; out.append(("bad_magic", bytes(b)))
    b = bytearray(good); b[4] = 2; out.append(("bad_version", bytes(b)))
    n_desc = struct.unpack("<H", good[6:8])[0]
    w0 = E.HEADER_BYTES + n_desc * E.DESC_BYTES
    b = bytearray(good); word = int.from_bytes(b[w0:w0 + 16], "little")
    word = (word & ~(0x3F << 119)) | (50 << 119); b[w0:w0 + 16] = word.to_bytes(16, "little")
    out.append(("opcode_out_of_range", bytes(b)))
    b = bytearray(good); struct.pack_into("<I", b, 12, 99); out.append(("instruction_count_mismatch", bytes(b)))
    b = bytearray(good); word = int.from_bytes(b[w0:w0 + 16], "little") | (1 << (96 + E.FLAG_NEXT_SHIFT))
    b[w0:w0 + 16] = word.to_bytes(16, "little"); out.append(("extension_word_missing", bytes(b)))
    out.append(("truncated_mid_word", good[:-5]))
    out.append(("truncated_in_descriptors", good[:E.HEADER_BYTES + 10]))
    out.append(("empty", b""))
    b = bytearray(good); word = int.from_bytes(b[w0:w0 + 16], "little")
    word = (word & ~(0x7 << 125)) | (1 << 125); b[w0:w0 + 16] = word.to_bytes(16, "little")
    out.append(("queue_code_disagrees_with_opcode", bytes(b)))
    b = bytearray(good); word = int.from_bytes(b[w0:w0 + 16], "little") | (1 << 100)   # flags bit 4 on LOAD.2D: unused
    b[w0:w0 + 16] = word.to_bytes(16, "little"); out.append(("unused_flag_bit_set", bytes(b)))
    b = bytearray(good); b[5] = 0xAB; out.append(("reserved_header_byte_set", bytes(b)))
    res = []
    for name, blob in out:
        try:
            decode(blob)
            exp = "accepted"
        except EncodeError:
            exp = "EncodeError"
        except Exception as e:                                  # noqa: BLE001 -- recorded, not hidden
            exp = "other:" + type(e).__name__
        res.append((name, blob, exp))
    return res


# ---------------------------------------------------------------- writing the baseline

def _sha(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def build(produced_at: str) -> tuple[dict, dict, dict]:
    tables = {"format": "aix-isa-s1b-table-snapshot", "produced_at": produced_at, "tables": table_snapshot(),
              "generated_sha256": {f: _sha(os.path.join(ROOT, "generated", f)) for f in ("aix_isa_pkg.sv", "aix_isa.h")}}
    cases = []
    for name, fn in CASES:
        instrs = fn()
        blob = encode(instrs)
        cases.append({"name": name, "instrs": [norm_instr(i) for i in instrs], "bytes": blob.hex(),
                      "decoded": [norm_instr(i) for i in decode(blob)]})
    corpus = {"format": "aix-isa-s1b-corpus", "produced_at": produced_at, "encoding_version": E.VERSION, "cases": cases}
    neg_enc = []
    for name, instrs in negative_encode_inputs():
        try:
            encode(instrs)
            raise SystemExit(f"negative case {name} encoded: the baseline cannot be written")
        except EncodeError as e:
            msg = str(e)
        neg_enc.append({"name": name, "instrs": [norm_instr(i) for i in instrs], "expected": "EncodeError", "message": msg})
    neg_dec = [{"name": n, "bytes": b.hex(), "expected": x} for n, b, x in negative_decode_inputs()]
    negative = {"format": "aix-isa-s1b-negative-corpus", "produced_at": produced_at, "encode": neg_enc, "decode": neg_dec}
    return tables, corpus, negative


if __name__ == "__main__":
    if "--write" not in sys.argv:
        print(__doc__.strip())
        sys.exit(0)
    import subprocess
    head = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    os.makedirs(BASELINE, exist_ok=True)
    for path, obj in zip((TABLES, CORPUS, NEGATIVE), build(head)):
        with open(path, "w") as fh:
            fh.write(canon(obj))
        print(path, _sha(path))
