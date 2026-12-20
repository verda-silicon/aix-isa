"""E16 candidate revision 2, on the revision-1 outputs (isa-s1/e16-candidate a660469). Run once from the repository root,
with `python3 -I`. Fails closed on any input hash or replaced-text count. Imports nothing from aix_isa. The spec is not changed.

R2-1 (owner, 2026-12-20, item 2): the EV-2 test defect. `c["basis"]` -> `c.get("basis", [])` for the E16 constraint
     selection, plus a new assertion that pins exactly which constraints have no basis (the four pre-existing
     unresolved/contradictory ones, with their statuses) and that every established constraint has a non-empty basis.
R2-2 (owner, item 3; ERV16-1): the VCVT dst case `inplace = true` -> `set` is moved to the CP-3 route, because the
     metadata could otherwise be read as "the inplace flag alone establishes set" (consumer rule (1) lets a consumer rely
     on any established fact). The case becomes unresolved [XP-5, OQ-2] with no value; a new open item XP-5 ("Not
     expressible"); a described constraint `inplace-p-ready` states rule 1 for dst = src only; a note on the fact.
     The two tests that pinned the old case are updated to pin the new one exactly.
"""
import hashlib
import json
import re

BASE = {
    "spec/aix-isa-v0.1.md": "43f139fdb079c9c7fc4e2f3ebd03e17192f58dbc88c6b0bac80335f5945ce445",
    "python/aix_isa/data/isa_semantics.json": "286504739c0a8b77b35c28614cb0b8864dc612d9b3a2ecd1ec6295c91d9ad4be",
    "tests/test_s1c_semantics.py": "8e846cecc9116e1b5459137ab116afba3507e82e0fdd65ae959335fcc4fbfb5d",
    "tests/test_s1c_spec_consistency.py": "5f66845a640f6a4d3efb67950da106d0ad2c4780e876fe599cc1c57c6854721d",
    "python/aix_isa/data/metadata.schema.json": "b8b841a5b8f964e2a3741a22e898a03e83139ec2458223046ae5bf9ae1163942",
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


for p in ("spec/aix-isa-v0.1.md", "tests/test_s1c_spec_consistency.py"):
    raw(p)                                                       # unchanged inputs, asserted

# ------------------------------------------------------------------ metadata (R2-2)
mp = "python/aix_isa/data/isa_semantics.json"
mraw = raw(mp).decode("utf-8")
d = json.loads(mraw)
assert json.dumps(d, indent=1, ensure_ascii=False) + "\n" == mraw
I, OI = d["instructions"], d["open_items"]
vcvt = I["VCVT"]
pr = vcvt["operands"][0]["state"]["p_ready"]
assert vcvt["operands"][0]["name"] == "dst"
OLD_CASE = {"when": [{"field": "inplace", "eq": True}], "default": "set", "status": "established", "basis": ["§6.3"]}
NEW_CASE = {"when": [{"field": "inplace", "eq": True}], "status": "unresolved", "open": ["XP-5", "OQ-2"]}
assert pr["cases"][0] == OLD_CASE and "note" not in pr
pr["cases"][0] = NEW_CASE
pr["note"] = ("The case inplace = true is a representation limit (XP-5), not an open question of the specification for "
              "dst = src: §6.3 rule 1 (E16; constraint inplace-p-ready) sets P-ready only for VCVT t, t, bf16.inplace. "
              "The inplace field alone does not establish it: whether dst = src is not an atom, and the form with "
              "dst ≠ src is open (OQ-2). The case asserts nothing: not set, clear, unchanged or not-applicable, and no "
              "permission.")
assert "XP-5" not in OI
OI["XP-5"] = {"kind": "unresolved",
              "title": "Not expressible: the P-ready effect of VCVT with the in-place qualifier (set only when dst = src)",
              "clauses": ["§6.3", "E16"],
              "note": "§6.3 rule 1 (E16) sets P-ready only for VCVT t, t, bf16.inplace, at its completion; it is recorded "
                      "as the described constraint inplace-p-ready. No atom states whether dst = src (SC-10), and the "
                      "form with the in-place qualifier and dst ≠ src is open (OQ-2; no legality is stated for it), so "
                      "the case inplace = true of VCVT dst fails closed. Representation limit of schema 0.2.0, not an open "
                      "question of the specification for dst = src. A fact that cites this item fails closed: it asserts "
                      "nothing (not set, clear, unchanged or not-applicable) and is no permission to keep, drop or "
                      "reorder any instruction. Consumer applicability: docs/isa-s1/e16/consumer-applicability.md."}
assert vcvt["open"] == ["XP-3", "TS-2", "OQ-4", "OQ-2", "OQ-6", "XP-2"]
vcvt["open"] = ["XP-3", "XP-5", "TS-2", "OQ-4", "OQ-2", "OQ-6", "XP-2"]
assert "inplace-p-ready" not in [c["id"] for c in vcvt["constraints"]]
vcvt["constraints"].append(
    {"id": "inplace-p-ready", "kind": "described", "checkable": False,
     "statement": "Where dst = src, VCVT t, t, bf16.inplace sets the P-ready attribute of t at its completion, and not "
                  "earlier (§6.3 rule 1, E16; GR-4). An instruction that faults sets nothing (GR-12). Nothing is stated "
                  "for the in-place qualifier with dst ≠ src (OQ-2). Tile identity is not an atom, so the operand fact's "
                  "case inplace = true cites XP-5 and holds no value.",
     "fault": None, "status": "established", "basis": ["§6.3", "E16"]})

# structural checks (independent of aix_isa): schema subset, statuses, declared items, no value on any XP node
SCHEMA = json.loads(raw("python/aix_isa/data/metadata.schema.json").decode("utf-8"))


def validate(v, sch, path="$"):
    if "$ref" in sch:
        return validate(v, SCHEMA["$defs"][sch["$ref"].split("/")[-1]], path)
    if "anyOf" in sch:
        for alt in sch["anyOf"]:
            try:
                validate(v, alt, path)
                break
            except AssertionError:
                pass
        else:
            raise AssertionError(f"{path}: no alternative")
    if "type" in sch:
        ts = sch["type"] if isinstance(sch["type"], list) else [sch["type"]]
        ok = {"object": lambda x: isinstance(x, dict), "array": lambda x: isinstance(x, list),
              "string": lambda x: isinstance(x, str), "boolean": lambda x: isinstance(x, bool),
              "null": lambda x: x is None, "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
              "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)}
        assert any(ok[t](v) for t in ts), f"{path}: type"
    if "const" in sch:
        assert v == sch["const"], path
    if "enum" in sch:
        assert any(v == e and type(v) is type(e) for e in sch["enum"]), f"{path}: enum {v!r}"
    if "pattern" in sch and isinstance(v, str):
        assert re.search(sch["pattern"], v), f"{path}: pattern"
    if isinstance(v, list):
        assert len(v) >= sch.get("minItems", 0), path
        for i, x in enumerate(v):
            if "items" in sch:
                validate(x, sch["items"], f"{path}[{i}]")
    if isinstance(v, dict):
        for k in sch.get("required", []):
            assert k in v, f"{path}: missing {k}"
        props, addl = sch.get("properties", {}), sch.get("additionalProperties", True)
        for k, x in v.items():
            if k in props:
                validate(x, props[k], f"{path}.{k}")
            elif addl is False:
                raise AssertionError(f"{path}: unknown {k}")
            elif isinstance(addl, dict):
                validate(x, addl, f"{path}.{k}")


validate(d, SCHEMA["$defs"]["semantics"], "$semantics")


def nodes(n):
    yield n
    if isinstance(n, dict):
        for v in n.values():
            yield from nodes(v)
    elif isinstance(n, list):
        for v in n:
            yield from nodes(v)


for n in nodes(d):
    if isinstance(n, dict) and "status" in n:
        assert n["status"] != "established" or n.get("basis"), n
        assert n["status"] not in ("unresolved", "contradictory") or n.get("open"), n
        if set(n.get("open", [])) & {"XP-3", "XP-4", "XP-5"}:
            assert "default" not in n, n
    if isinstance(n, dict) and isinstance(n.get("open"), list):
        assert all(o in OI for o in n["open"]), n
for op, rec in I.items():
    ref = {o for n in nodes({k: v for k, v in rec.items() if k != "open"}) if isinstance(n, dict)
           and isinstance(n.get("open"), list) for o in n["open"]}
    assert ref <= set(rec["open"]), op
# the four constraints without a basis are exactly the pre-existing ones, statuses unchanged (R2-1 premise)
NOB = sorted((op, c["id"], c["status"]) for op, r in I.items() for c in r["constraints"] if "basis" not in c)
assert NOB == [("LOOP", "static-count-zero", "unresolved"), ("LOOP", "step-zero", "unresolved"),
               ("SETBASE", "immediate-width", "contradictory"), ("VCVT", "inplace-same-tile", "unresolved")], NOB
SEM_OUT = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode("utf-8")

# ------------------------------------------------------------------ tests (R2-1, R2-2)
tp = "tests/test_s1c_semantics.py"
t = raw(tp).decode("utf-8")
t = rep(t, '''    assert vcvt["state"]["p_ready"]["cases"][0] == {"when": [{"field": "inplace", "eq": True}], "default": "set",
                                                    "status": "established", "basis": ["§6.3"]}
''', '''    assert vcvt["state"]["p_ready"]["cases"][0] == {"when": [{"field": "inplace", "eq": True}], "status": "unresolved",
                                                    "open": ["XP-5", "OQ-2"]}     # E16 R2-2: CP-3 (was set, §6.3)
    assert next(c for c in SEM["instructions"]["VCVT"]["constraints"] if c["id"] == "inplace-p-ready")["status"] == \\
        "established"                                                              # rule 1 is carried as text
''', "existing VCVT case assertion")
t = rep(t, '''    assert vcvt["cases"] == [{"when": [{"field": "inplace", "eq": True}], "default": "set", "status": "established",
                              "basis": ["§6.3"]},
''', '''    assert vcvt["cases"] == [{"when": [{"field": "inplace", "eq": True}], "status": "unresolved",
                              "open": ["XP-5", "OQ-2"]},                           # R2-2: no value (ERV16-1)
''', "E16 VCVT cases")
t = rep(t, '''    for k in ("XP-3", "XP-4"):
        assert oi[k]["title"].startswith("Not expressible: ") and "E16" in oi[k]["clauses"]''',
        '''    for k in ("XP-3", "XP-4", "XP-5"):
        assert oi[k]["title"].startswith("Not expressible: ") and "E16" in oi[k]["clauses"]''', "XP loop")
t = rep(t, '''    cons = {(op, c["id"]): c for op, r in SEM["instructions"].items() for c in r["constraints"] if "E16" in c["basis"]}
''', '''    every_con = [(op, c) for op, r in SEM["instructions"].items() for c in r["constraints"]]
    assert sorted((op, c["id"], c["status"]) for op, c in every_con if "basis" not in c) == [
        ("LOOP", "static-count-zero", "unresolved"), ("LOOP", "step-zero", "unresolved"),
        ("SETBASE", "immediate-width", "contradictory"), ("VCVT", "inplace-same-tile", "unresolved")]   # R2-1
    assert all(c["basis"] for op, c in every_con if c["status"] == "established")
    cons = {(op, c["id"]): c for op, c in every_con if "E16" in c.get("basis", [])}
''', "R2-1 basis")
t = rep(t, '''        [("VCVT", "inplace-full-tile-closure"), ("VCOPY", "copy-valid-region"), ("MMA.T", "transposed-index"),''',
        '''        [("VCVT", "inplace-full-tile-closure"), ("VCVT", "inplace-p-ready"), ("VCOPY", "copy-valid-region"),
         ("MMA.T", "transposed-index"),''', "constraint list")
TEST_OUT = t.encode("utf-8")


# ------------------------------------------------------------------ predicted EV-1R export
def predict_export():
    ex = json.loads(raw("generated/draft/aix_isa_metadata.json").decode("utf-8"))
    ex["semantics"] = json.loads(SEM_OUT.decode("utf-8"))
    (src,) = [x for x in ex["sources"] if x["name"] == "isa_semantics.json"]
    src["sha256"] = hashlib.sha256(SEM_OUT).hexdigest()
    return (json.dumps(ex, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


EXPORT_PRED = predict_export()   # derived.access_summary: no domain or effect fact changes in R2

for path, out in ((mp, SEM_OUT), (tp, TEST_OUT)):
    open(path, "wb").write(out)
    print(f"{path}: blob {git_blob(out)} sha256 {hashlib.sha256(out).hexdigest()} bytes {len(out)}")
print(f"predicted EV-1R export: sha256 {hashlib.sha256(EXPORT_PRED).hexdigest()} bytes {len(EXPORT_PRED)}")
