"""M1: metadata-only corrective unit after E16 (owner-authorized, WP21 item 1). Not an erratum: the specification is
unchanged and stays v0.1.0-E16; schema 0.2.0, the encoding and the generated SV/C views are unchanged.

Run once from the repository root of main 46b8cee, with `python3 -I`. Fails closed on any input hash or replaced-text
count. Imports nothing from aix_isa and runs no test.

M1-1 (ERV16-3 / EA-4): the TS-3 note keeps the T_K = T_N condition of §2.1 item 4 for MMA.T, and says nothing is
      narrowed for MMA.T with T_K != T_N or for MMA.MASKED.
M1-2 (ERV16-4 / EA-4): full-tile-closure of MMA and MMA.T no longer says "(n-zero-zero-work applies)". It says that the
      constraint does not apply to N = 0, and that N = 0 is legal zero work only under E11 item 1's own condition.
M1-3 (same class as M1-2, disclosed as an extension): the six notes "When N = 0 (constraint n-zero-zero-work) ..." on the
      unresolved extent and valid_region facts of MMA, MMA.T and MMA.MASKED gain E11 item 1's condition and its
      "establishes nothing for ..." limit. Without it an unresolved fact's note reads as "unchanged" unconditionally,
      which the WP19 standing rule forbids.
M1-4: one new test pins M1-1 to M1-3 and the unchanged statuses. A data-only replica of it runs before writing.
"""
import hashlib
import json

BASE = {
    "spec/aix-isa-v0.1.md": "43f139fdb079c9c7fc4e2f3ebd03e17192f58dbc88c6b0bac80335f5945ce445",
    "python/aix_isa/data/isa_semantics.json": "4b1e1ebd074a742f73c3ccefe6bf90364f8382bd17d916034a903264d6d9948e",
    "tests/test_s1c_semantics.py": "3700fd2d4ee4aae598ff7e190cfd50db8ecd24ae894f20519d3004fdc7bb3112",
    "tests/test_s1c_spec_consistency.py": "5f66845a640f6a4d3efb67950da106d0ad2c4780e876fe599cc1c57c6854721d",
    "generated/draft/aix_isa_metadata.json": "d4cb82d4d4b131f448924b7a2368e7fb1b60bd031b4152033a13ff1b70228b8f",
}


def raw(p):
    b = open(p, "rb").read()
    assert hashlib.sha256(b).hexdigest() == BASE[p], p
    return b


def git_blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def rep(text, old, new, what):
    assert text.count(old) == 1, (what, text.count(old))
    return text.replace(old, new)


spec = raw("spec/aix-isa-v0.1.md").decode("utf-8")
raw("tests/test_s1c_spec_consistency.py")

# The E11 text the new wording cites, verbatim from the unchanged specification (normative correspondence).
E11_SCOPE = ("**only where the same instruction with N ≥ 1 is legal and its semantics are established by the other "
             "provisions of this specification.**")
E11_MMAT = "For `MMA.T` it applies only when T_K = T_N. For `MMA.T` with T_K ≠ T_N it states nothing."
E11_LIMIT = ("In particular it establishes nothing for `MMA.MASKED`, for a `row0` other than 0, for `wide = 1`, for an "
             "`a` with no valid rows (M = 0), or for partial-tile operands, beyond the case N = 0 of a form that is "
             "otherwise established.")
S21_4 = ("4. `MMA` and `MMA.T` with `row0 = 0` and `wide = 0`, with `a` and `b` full (and `acc` full if "
         "`accumulate = 1`), leave `acc` full (`[T_M, T_N]`). For `MMA.T` this rule needs T_K = T_N (§5.4).")
for s in (E11_SCOPE, E11_MMAT, E11_LIMIT, S21_4):
    assert spec.count(s) == 1, s

mp = "python/aix_isa/data/isa_semantics.json"
mtext = raw(mp).decode("utf-8")
d = json.loads(mtext)
assert json.dumps(d, indent=1, ensure_ascii=False) + "\n" == mtext
OI, I = d["open_items"], d["instructions"]
before = json.loads(mtext)

# M1-1
ts3 = OI["TS-3"]
ts3["note"] = rep(ts3["note"],
                  "Narrowed by E16 (§2.1 item 4): with row0 = 0, wide = 0 and full operands, acc is left full "
                  "(described constraint full-tile-closure).",
                  "Narrowed by E16 (§2.1 item 4): MMA with row0 = 0, wide = 0 and full operands, and MMA.T with full "
                  "operands only when T_K = T_N (§5.4), leave acc full (described constraint full-tile-closure of each). "
                  "Nothing is narrowed for MMA.T with T_K ≠ T_N, for MMA.MASKED, or for any other operand form.",
                  "TS-3 note")

# M1-2
COND = "the same instruction with N ≥ 1 is legal and its semantics are established"
NEW_FTC = {
    "MMA": ("An MMA with N = 0 has no full b, so this constraint does not apply to it. It is legal zero work only where "
            f"the condition of constraint n-zero-zero-work holds (E11 item 1: {COND}); this constraint establishes no "
            "form for it."),
    "MMA.T": ("An MMA.T with N = 0 has no full b, so this constraint does not apply to it. It is legal zero work only "
              f"where the condition of constraint n-zero-zero-work holds (E11 item 1: T_K = T_N, and {COND}); this "
              "constraint establishes no form for it."),
}
for op, new in NEW_FTC.items():
    (c,) = [c for c in I[op]["constraints"] if c["id"] == "full-tile-closure"]
    old_basis, old_status = list(c["basis"]), c["status"]
    c["statement"] = rep(c["statement"], f"An {op} with N = 0 has no full b (n-zero-zero-work applies).", new,
                         f"{op} full-tile-closure")
    assert c["basis"] == old_basis and c["status"] == old_status == "established"
assert not [c for c in I["MMA.MASKED"]["constraints"] if c["id"] == "full-tile-closure"]

# M1-3
LIMIT_SENT = ("This note establishes no form: E11 establishes nothing for MMA.MASKED, row0 ≠ 0, wide = 1, M = 0 or "
              "partial-tile operands, beyond the case N = 0 of a form that is otherwise established.")


def cond(op):
    extra = "T_K = T_N, and " if op == "MMA.T" else ""
    return f"Where constraint n-zero-zero-work applies (E11 item 1: N = 0, {extra}{COND})"


for op in ("MMA", "MMA.T", "MMA.MASKED"):
    (acc,) = [o for o in I[op]["operands"] if o["name"] == "acc"]
    ex, vr = acc["extent"], acc["state"]["valid_region"]
    assert ex["status"] == vr["status"] == "unresolved" and ex["open"] == vr["open"] == ["TS-3"]
    ex["note"] = rep(ex["note"], "When N = 0 (constraint n-zero-zero-work) no element is written (E11).",
                     f"{cond(op)}, no element is written (E11). {LIMIT_SENT}", f"{op} extent note")
    vr["note"] = rep(vr["note"], "When N = 0 (constraint n-zero-zero-work) the valid region is unchanged (E11). ",
                     f"{cond(op)}, the valid region is unchanged (E11). {LIMIT_SENT} ", f"{op} valid_region note")

# Only notes and two statements changed: every other node is byte-equal.
def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in ("note", "statement")}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


assert strip(d) == strip(before)
changed = []


def diff(a, b, path=""):
    if isinstance(a, dict):
        for k in a:
            diff(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]")
    elif a != b:
        changed.append(path)


diff(before, d)
assert len(changed) == 9, changed          # 1 TS-3 note + 2 statements + 6 notes
for p in changed:
    print("changed:", p)
assert not any("(n-zero-zero-work applies)" in s or "When N = 0 (constraint n-zero-zero-work)" in s
               for s in [json.dumps(d, ensure_ascii=False)])

SEM_OUT = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def predict_export():
    """The committed export with semantics replaced and its source hash updated (indent=1, sorted keys, ASCII). The
    revision is unchanged and derived.access_summary cannot change (no domain or effect fact changes)."""
    ex = json.loads(raw("generated/draft/aix_isa_metadata.json").decode("utf-8"))
    assert ex["specification_revision"] == d["specification_revision"] == "v0.1.0-E16"
    ex["semantics"] = json.loads(SEM_OUT.decode("utf-8"))
    (src,) = [x for x in ex["sources"] if x["name"] == "isa_semantics.json"]
    src["sha256"] = hashlib.sha256(SEM_OUT).hexdigest()
    return (json.dumps(ex, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


EXPORT_PRED = predict_export()

# M1-4: the new test
tp = "tests/test_s1c_semantics.py"
t = raw(tp).decode("utf-8")
NEW_TEST = '''

# ---------------------------------------------------------------- M1 (metadata-only, after E16): scope wording


def test_m1_ts3_and_n_zero_wording_keep_their_conditions():                     # M1-1 to M1-3; not an erratum
    oi = SEM["open_items"]
    assert oi["TS-3"]["kind"] == "unresolved" and oi["TS-3"]["clauses"] == ["§5.4", "§6.2"]
    assert "MMA.T with full operands only when T_K = T_N (§5.4)" in oi["TS-3"]["note"]
    assert "Nothing is narrowed for MMA.T with T_K ≠ T_N, for MMA.MASKED" in oi["TS-3"]["note"]
    text = json.dumps(SEM, ensure_ascii=False)
    assert "(n-zero-zero-work applies)" not in text and "When N = 0 (constraint n-zero-zero-work)" not in text
    cond = "the same instruction with N ≥ 1 is legal and its semantics are established"
    for op, basis in (("MMA", ["§2.1", "E16"]), ("MMA.T", ["§2.1", "§5.4", "E16"])):
        (c,) = [c for c in SEM["instructions"][op]["constraints"] if c["id"] == "full-tile-closure"]
        assert c["status"] == "established" and c["basis"] == basis and c["kind"] == "described", op
        assert "so this constraint does not apply to it" in c["statement"] and "E11 item 1: " in c["statement"], op
        assert cond in c["statement"] and "this constraint establishes no form for it" in c["statement"], op
        assert ("T_K = T_N, and " + cond in c["statement"]) == (op == "MMA.T"), op
    assert not [c for c in SEM["instructions"]["MMA.MASKED"]["constraints"] if c["id"] == "full-tile-closure"]
    for op in ("MMA", "MMA.T", "MMA.MASKED"):
        acc = _operand(op, "acc")
        for fact in (acc["extent"], acc["state"]["valid_region"]):
            assert fact["status"] == "unresolved" and fact["open"] == ["TS-3"], op
            assert fact["note"].startswith("Where constraint n-zero-zero-work applies (E11 item 1: N = 0, "), op
            assert cond in fact["note"] and "This note establishes no form: E11 establishes nothing for MMA.MASKED" \\
                in fact["note"], op
            assert ("T_K = T_N, and " in fact["note"]) == (op == "MMA.T"), op
'''
assert t.endswith("\n") and "test_m1_" not in t
t += NEW_TEST
TEST_OUT = t.encode("utf-8")

# Data-only replica of the new test, evaluated on the produced JSON before anything is written (R2b-5 practice).
SEM = json.loads(SEM_OUT.decode("utf-8"))


def _operand(op, name):
    (o,) = [o for o in SEM["instructions"][op]["operands"] if o["name"] == name]
    return o


assert "\ndef _operand(op, name):\n" in t and "\nSEM = M.load_semantics_source()\n" in t
ns = {"SEM": SEM, "_operand": _operand, "json": json}
exec(compile(NEW_TEST, "replica", "exec"), ns)
ns["test_m1_ts3_and_n_zero_wording_keep_their_conditions"]()
print("replica of the new test: passed")

open(mp, "wb").write(SEM_OUT)
open(tp, "wb").write(TEST_OUT)
print("isa_semantics.json  blob", git_blob(SEM_OUT), "sha256", hashlib.sha256(SEM_OUT).hexdigest())
print("test_s1c_semantics  blob", git_blob(TEST_OUT), "sha256", hashlib.sha256(TEST_OUT).hexdigest())
print("predicted export    sha256", hashlib.sha256(EXPORT_PRED).hexdigest())
