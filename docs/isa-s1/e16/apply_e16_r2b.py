"""E16 candidate revision 2b, on the revision-2 outputs (isa-s1/e16-candidate fd177fd). Answers the revision-2 delta review
(ERV16-R2-1 to R2-7) before any execution. Run once from the repository root, with `python3 -I`. Fails closed on any input
hash or replaced-text count. Imports nothing from aix_isa and runs no test; the spec and the consistency test are unchanged.

R2b-1 (ERV16-R2-1, blocking): XP-5's note keeps the exact representation-limit sentence the E16 test checks; the dst = src
      qualifier becomes a separate sentence.
R2b-2 (ERV16-R2-2): GR-4 is narrowed to the clause §6.3 names (VCVT t, t, bf16.inplace, dst = src), with OQ-2 / XP-5 cited.
R2b-3 (ERV16-R2-4): XP-5's title no longer implies a result for dst != src.
R2b-4 (ERV16-R2-6, optional): `all(c["basis"] ...)` -> `all(c.get("basis") ...)` in the E16 test (fails as an assertion,
      not a KeyError). Same strength.
R2b-5 (new static step): a data-only replica of every assertion of the two E16 semantics tests and of the changed S1-c
      assertion is evaluated against the produced JSON before anything is written (the revision-2 defect class).
"""
import hashlib
import json

BASE = {
    "spec/aix-isa-v0.1.md": "43f139fdb079c9c7fc4e2f3ebd03e17192f58dbc88c6b0bac80335f5945ce445",
    "python/aix_isa/data/isa_semantics.json": "13fffcb080acf752a0abce45397e0aa9b7f7cfd32a5aa82b76df81f497ca90e5",
    "tests/test_s1c_semantics.py": "30eb78618d6ea99efafe1feb1431f2ab419708d484eaa73396163ed62b2ddcf1",
    "tests/test_s1c_spec_consistency.py": "5f66845a640f6a4d3efb67950da106d0ad2c4780e876fe599cc1c57c6854721d",
    "generated/draft/aix_isa_metadata.json": "ee319432a89c4c17cb4f7349bb45ef017bc87ddc1fe565b0414155079bffdb21",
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


raw("spec/aix-isa-v0.1.md")
raw("tests/test_s1c_spec_consistency.py")

mp = "python/aix_isa/data/isa_semantics.json"
mtext = raw(mp).decode("utf-8")
d = json.loads(mtext)
assert json.dumps(d, indent=1, ensure_ascii=False) + "\n" == mtext
OI, I = d["open_items"], d["instructions"]
LIMIT = "Representation limit of schema 0.2.0, not an open question of the specification."

# R2b-1, R2b-3
x5 = OI["XP-5"]
x5["note"] = rep(x5["note"], "Representation limit of schema 0.2.0, not an open question of the specification for dst = src. ",
                 LIMIT + " That holds for dst = src; the form with the in-place qualifier and dst ≠ src is the separate "
                 "open question OQ-2, which the case also cites, and nothing is stated or concluded for it here. ", "XP-5 note")
x5["title"] = rep(x5["title"], "(set only when dst = src)", "(rule 1 names dst = src only; the dst ≠ src form is OQ-2)",
                  "XP-5 title")
assert x5["title"].startswith("Not expressible: ")

# R2b-2
(gr4,) = [g for g in d["general_rules"] if g["id"] == "GR-4"]
assert gr4 == {"id": "GR-4", "statement": "VCVT in place writes the BF16 rounding into the low 16 bits of the same ACC "
               "storage, marks the tile P-ready and destroys its FP32 values; the tile remains an FP32 tile for every other "
               "consumer.", "status": "established", "basis": ["§6.3"]}
gr4["statement"] = ("VCVT t, t, bf16.inplace (dst = src, the form §6.3 names) writes the BF16 rounding into the low 16 bits "
                    "of the same ACC storage, marks the tile P-ready and destroys its FP32 values; the tile remains an FP32 "
                    "tile for every other consumer. Nothing is stated for the in-place qualifier with dst ≠ src (OQ-2). Per "
                    "operand, the effect is the described constraint inplace-p-ready of VCVT; the operand case fails closed "
                    "(XP-5).")
SEM_OUT = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode("utf-8")

# R2b-4
tp = "tests/test_s1c_semantics.py"
t = raw(tp).decode("utf-8")
t = rep(t, '    assert all(c["basis"] for op, c in every_con if c["status"] == "established")\n',
        '    assert all(c.get("basis") for op, c in every_con if c["status"] == "established")\n', "R2b-4")
TEST_OUT = t.encode("utf-8")


# predicted export (data substitution, as in revision 1 and 2)
def predict_export():
    ex = json.loads(raw("generated/draft/aix_isa_metadata.json").decode("utf-8"))
    ex["semantics"] = json.loads(SEM_OUT.decode("utf-8"))
    (src,) = [s for s in ex["sources"] if s["name"] == "isa_semantics.json"]
    src["sha256"] = hashlib.sha256(SEM_OUT).hexdigest()
    return (json.dumps(ex, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


EXPORT_PRED = predict_export()

# ------------------------------------------------------------------ R2b-5: data-only replica of the E16 test assertions
SEM = json.loads(SEM_OUT.decode("utf-8"))
EXPORT_TEXT = EXPORT_PRED.decode("ascii")


def _operand(op, name):
    return next(o for o in SEM["instructions"][op]["operands"] if o["name"] == name)


assert "def test_e16_p_ready_destinations_reads_and_accumulators" in t
assert "def test_e16_closes_ts1_and_od3_and_marks_representation_limits" in t
# changed S1-c assertion (test_tile_state_effects_are_separate_from_data_effects)
vc = SEM["instructions"]["VCVT"]["operands"][0]
assert vc["state"]["p_ready"]["cases"][0] == {"when": [{"field": "inplace", "eq": True}], "status": "unresolved",
                                              "open": ["XP-5", "OQ-2"]}
assert next(c for c in SEM["instructions"]["VCVT"]["constraints"] if c["id"] == "inplace-p-ready")["status"] == "established"
mma = SEM["instructions"]["MMA"]["operands"]
assert mma[0]["effect"]["cases"][0]["effect"] == "read-write" and mma[0]["slots"]["cases"][0]["slots"] == 4
assert mma[1]["requires"][0]["attribute"] == "p-ready"
assert SEM["instructions"]["VNEG"]["operands"][0]["state"]["valid_region"]["default"] == {"rule": "preserve"}
# test_e16_p_ready_destinations_reads_and_accumulators
DEST = [("LOAD.IDX", "dst"), ("VSUB", "src"), ("VMUL", "src"), ("VADD", "src"), ("VMAX", "src"), ("VNEG", "src"),
        ("VSCALE_ACC", "acc"), ("VGATE", "acc"), ("VCOPY", "dst"), ("VMASK", "acc"), ("VEXP2", "t"), ("VEXP2.SUM", "t"),
        ("VRCP", "t"), ("VLOG2", "t"), ("VSIGMOID", "t"), ("VSEL", "dst")]
READ = [("STORE.2D", "src"), ("STORE.IDX", "src"), ("MMA", "a"), ("MMA.T", "a"), ("MMA.MASKED", "a"), ("MMA.MASKED", "mask"),
        ("VROWMAX", "src"), ("VROWSUM", "src"), ("VGATE", "vec"), ("VCOPY", "src"), ("VTOPK", "src"), ("VSEL", "a"),
        ("VSEL", "b"), ("VSEL", "mask"), ("SEND", "src"), ("VCVT", "src")]
ACCS = [("MMA", "acc"), ("MMA.T", "acc"), ("MMA.MASKED", "acc")]
acc = [{"operand_in": ["ACC"]}]
for op, name in DEST:
    assert _operand(op, name)["state"]["p_ready"] == {"status": "established", "basis": ["§6.3", "E16"],
                                                      "default": "clear", "applies_when": acc}, (op, name)
assert _operand("VCVT", "dst")["state"]["p_ready"]["cases"] == [
    {"when": [{"field": "inplace", "eq": True}], "status": "unresolved", "open": ["XP-5", "OQ-2"]},
    {"when": [{"operand": "dst", "in": ["ACC"]}], "default": "clear", "status": "established", "basis": ["§6.3", "E16"]}]
for group, item in ((READ, "XP-3"), (ACCS, "XP-4")):
    for op, name in group:
        f = _operand(op, name)["state"]["p_ready"]
        assert f["status"] == "unresolved" and f["open"] == [item] and f["applies_when"] == acc, (op, name)
        assert "default" not in f and all("default" not in c for c in f.get("cases", [])), (op, name)
        assert f["note"].startswith(f"Representation limit ({item}), not an open question") and \
            "This fact asserts nothing: not set, clear, unchanged or not-applicable, and no permission." in f["note"]
assert _operand("VCVT", "src")["state"]["p_ready"]["cases"] == [
    {"when": [{"field": "inplace", "eq": True}], "status": "unresolved", "open": ["OQ-2", "XP-3"]}]
every = [(op, o["name"]) for op, r in SEM["instructions"].items() for o in r["operands"]
         if set(o["state"]["p_ready"].get("open", [])) & {"XP-3", "XP-4"}]
assert sorted(every) == sorted(READ + ACCS)
for op in ("MMA", "MMA.T", "MMA.MASKED"):
    c = next(c for c in SEM["instructions"][op]["constraints"] if c["id"] == "acc-p-ready")
    assert (c["kind"], c["checkable"], c["fault"], c["status"], c["basis"]) == (
        "described", False, None, "established", ["§5.4", "§6.3", "E11", "E16"]), op
    assert "except where the paragraph 'MMA with no output columns'" in c["statement"] and "XP-4" in c["statement"]
    assert "XP-4" in SEM["instructions"][op]["open"] and "TS-1" not in SEM["instructions"][op]["open"]
# test_e16_closes_ts1_and_od3_and_marks_representation_limits
oi = SEM["open_items"]
assert "TS-1" not in oi and "OD-3" not in oi
assert "TS-1" not in EXPORT_TEXT and "OD-3" not in json.dumps(SEM["instructions"])
for k in ("XP-3", "XP-4", "XP-5"):
    assert oi[k]["title"].startswith("Not expressible: ") and "E16" in oi[k]["clauses"], k
    assert LIMIT in oi[k]["note"], k
    assert "docs/isa-s1/e16/consumer-applicability.md" in oi[k]["note"], k
assert "(4) an open item titled 'Not expressible' (XP-n) is a limit of this schema" in SEM["description"]
gr = {g["id"]: g for g in SEM["general_rules"]}
assert all(gr[k]["status"] == "established" and "E16" in gr[k]["basis"] for k in ("GR-11", "GR-12", "GR-13"))
assert "names a tile only as a source does not change its P-ready" in gr["GR-11"]["statement"]
assert "rule 1 or rule 2 governs it; this makes no such form legal" in gr["GR-11"]["statement"]
assert "after reset, §10.3 (c) applies" in gr["GR-12"]["statement"]
assert "an MMA with N = 0 under E11 does not clear it" in gr["GR-13"]["statement"]
e2s = _operand("VEXP2.SUM", "dst")
assert e2s["domain"] == {"status": "established", "basis": ["§6.6", "E16"], "scratchpads": ["VEC"]}
assert e2s["state"]["p_ready"] == {"status": "not-applicable"}
for op in ("VROWMAX", "VROWSUM", "VEXP2.SUM"):
    assert _operand(op, "dst")["requires"] == [{"attribute": "kind-2d", "fault": None, "status": "established",
                                                "basis": ["§6.6", "E16"]}], op
    assert _operand(op, "dst")["state"]["valid_region"]["status"] == "unresolved", op
every_con = [(op, c) for op, r in SEM["instructions"].items() for c in r["constraints"]]
assert sorted((op, c["id"], c["status"]) for op, c in every_con if "basis" not in c) == [
    ("LOOP", "static-count-zero", "unresolved"), ("LOOP", "step-zero", "unresolved"),
    ("SETBASE", "immediate-width", "contradictory"), ("VCVT", "inplace-same-tile", "unresolved")]
assert all(c.get("basis") for op, c in every_con if c["status"] == "established")
cons = {(op, c["id"]): c for op, c in every_con if "E16" in c.get("basis", [])}
assert all(c["kind"] == "described" and c["checkable"] is False and c["fault"] is None and c["status"] == "established"
           for c in cons.values())
assert sorted(cons) == sorted(
    [(op, "full-tile-closure") for op in ("VSUB", "VMUL", "VADD", "VMAX", "VEXP2", "VEXP2.SUM", "VRCP", "VLOG2",
                                          "VSIGMOID", "VSCALE_ACC", "MMA", "MMA.T")] +
    [("VCVT", "inplace-full-tile-closure"), ("VCVT", "inplace-p-ready"), ("VCOPY", "copy-valid-region"),
     ("MMA.T", "transposed-index"), ("VEXP2.SUM", "dst-distinct")] +
    [(op, "per-row-result") for op in ("VROWMAX", "VROWSUM", "VEXP2.SUM")] +
    [(op, "vec-per-row") for op in ("VSUB", "VMUL", "VADD", "VMAX", "VSCALE_ACC", "VEXP2")] +
    [(op, "acc-p-ready") for op in ("MMA", "MMA.T", "MMA.MASKED")])
# no established set anywhere; no XP node holds a value
txt = json.dumps(SEM)
assert '"default": "set"' not in txt


def walk(n):
    yield n
    if isinstance(n, dict):
        for v in n.values():
            yield from walk(v)
    elif isinstance(n, list):
        for v in n:
            yield from walk(v)


for n in walk(SEM):
    if isinstance(n, dict) and set(n.get("open", []) if isinstance(n.get("open"), list) else []) & {"XP-3", "XP-4", "XP-5"}:
        assert "default" not in n, n
    if isinstance(n, dict) and n.get("status") == "established":
        assert n.get("basis"), n
for term in ("mlir", "dialect", "tiling", "bufferiz", "schedul", "pipelin", "allocat", "tilelang", "tvm"):
    assert term not in EXPORT_TEXT.lower(), term

for path, out in ((mp, SEM_OUT), (tp, TEST_OUT)):
    open(path, "wb").write(out)
    print(f"{path}: blob {git_blob(out)} sha256 {hashlib.sha256(out).hexdigest()} bytes {len(out)}")
print(f"predicted EV-1R export: sha256 {hashlib.sha256(EXPORT_PRED).hexdigest()} bytes {len(EXPORT_PRED)}")
