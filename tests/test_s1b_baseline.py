"""ISA-S1 S1-b: the tables, the encoded bytes and the generated views equal the pre-migration baseline.

The baseline files were written by the unchanged codec before the declarative migration (see their
"produced_at"). These tests must pass both before and after the migration; they are never relaxed.
"""
import hashlib
import json
import os

import pytest

import s1b_corpus as C
from aix_isa import encoding as E
from aix_isa import model as M
from aix_isa.encoding import EncodeError, decode, encode
from aix_isa.model import SP, Q


def _load(path):
    with open(path) as fh:
        return json.load(fh)


TABLES = _load(C.TABLES)
CORPUS = _load(C.CORPUS)
NEGATIVE = _load(C.NEGATIVE)


def test_every_table_equals_the_snapshot():
    now = C.table_snapshot()
    then = TABLES["tables"]
    assert set(now) == set(then)
    for k in then:
        assert now[k] == then[k], k


def test_table_types_are_unchanged():
    assert isinstance(E.OPCODES, list) and isinstance(E.FIELD_SPECS, dict) and isinstance(M.QUEUE_OF, dict)
    assert isinstance(M.VEC_OPS, set) and isinstance(M.EDGES, set)
    assert all(isinstance(a, Q) and isinstance(b, Q) and isinstance((a, b), tuple) for a, b in M.EDGES)
    assert all(isinstance(q, Q) for q in M.QUEUE_OF.values()) and all(isinstance(q, Q) for q in E.QUEUES)
    assert all(isinstance(s, SP) for s in E.SPS)
    assert all(type(f) is E.F for fs in E.FIELD_SPECS.values() for f in fs)
    assert isinstance(E.MAGIC, bytes) and isinstance(E.QUAL_TABLES["op"], list)
    # QUEUE_OF key order is hash-seed dependent in the original code (plan §7, D-1); compared as a mapping above


@pytest.mark.parametrize("case", CORPUS["cases"], ids=lambda c: c["name"])
def test_corpus_encodes_to_the_baseline_bytes(case):
    built = dict(C.CASES)[case["name"]]()
    assert encode(built).hex() == case["bytes"]
    assert encode([C.denorm_instr(d) for d in case["instrs"]]).hex() == case["bytes"]   # from the stored form alone


@pytest.mark.parametrize("case", CORPUS["cases"], ids=lambda c: c["name"])
def test_corpus_decodes_to_the_baseline_fields(case):
    got = [C.norm_instr(i) for i in decode(bytes.fromhex(case["bytes"]))]
    assert got == case["decoded"]
    assert case["decoded"] == case["instrs"]                                           # normalized round trip


@pytest.mark.parametrize("neg", NEGATIVE["encode"], ids=lambda n: n["name"])
def test_negative_encode_inputs_are_rejected(neg):
    with pytest.raises(EncodeError):
        encode([C.denorm_instr(d) for d in neg["instrs"]])


@pytest.mark.parametrize("neg", NEGATIVE["decode"], ids=lambda n: n["name"])
def test_decoder_behaviour_on_malformed_streams_is_unchanged(neg):
    try:
        decode(bytes.fromhex(neg["bytes"]))
        got = "accepted"
    except EncodeError:
        got = "EncodeError"
    except Exception as e:  # noqa: BLE001
        got = "other:" + type(e).__name__
    assert got == neg["expected"]


def test_generated_views_are_byte_identical_to_the_baseline():
    for f, sha in TABLES["generated_sha256"].items():
        with open(os.path.join(C.ROOT, "generated", f), "rb") as fh:
            assert hashlib.sha256(fh.read()).hexdigest() == sha, f
