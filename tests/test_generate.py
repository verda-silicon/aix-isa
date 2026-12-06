"""The generated SystemVerilog package and C header carry the encoder's tables, and generated/ is current."""
import os
import re

from aix_isa import generate
from aix_isa.encoding import DTYPES, EXT, FLAG, INCR_FIELDS, OPCODES, QUAL_TABLES
from aix_isa.model import EDGES
from aix_isa.encoding import QUEUES

ROOT = os.path.join(os.path.dirname(__file__), "..")


def test_sv_package_has_every_constant():
    sv = generate.sv_package()
    assert sv.startswith("// Generated") and "package aix_isa_pkg;" in sv and sv.rstrip().endswith("endpackage")
    for i, op in enumerate(OPCODES):
        assert f"localparam logic [5:0] OP_{op.replace('.', '_')} = 6'd{i};" in sv
    assert f"OP_EXT = 6'd{EXT};" in sv
    for name, bit in FLAG.items():
        assert f"FL_{name.upper()} = {bit};" in sv
    for t, vals in QUAL_TABLES.items():
        for v in vals:
            assert f"QUAL_{t.upper()}_{v.upper()}" in sv
    for d in DTYPES:
        assert f"DT_{d.replace('.', '_').upper()}" in sv
    for f in INCR_FIELDS:
        assert f"IF_{f.replace('.', '_').upper()}" in sv
    # EDGE_VALID: bit producer*8 + consumer
    m = re.search(r"EDGE_VALID = \{(.*)\};", sv)
    bits = [b.strip() for b in m.group(1).split(",")]
    assert len(bits) == 64
    ones = {63 - i for i, b in enumerate(bits) if b == "1'b1"}
    assert ones == {QUEUES.index(a) * 8 + QUEUES.index(b) for a, b in EDGES}


def test_c_header_is_consistent_with_sv():
    c = generate.c_header()
    assert "#ifndef AIX_ISA_H" in c and c.rstrip().endswith("#endif /* AIX_ISA_H */")
    for i, op in enumerate(OPCODES):
        assert f"AIX_OP_{op.replace('.', '_')} = {i}" in c
    val = int(re.search(r"AIX_EDGE_VALID 0x([0-9A-F]+)ull", c).group(1), 16)
    assert val == sum(1 << (QUEUES.index(a) * 8 + QUEUES.index(b)) for a, b in EDGES)
    assert "AIX_ISA_MAGIC        0x00584941u" in c       # "AIX\0" little-endian


def test_generated_directory_is_current():
    with open(os.path.join(ROOT, "generated", "aix_isa_pkg.sv")) as fh:
        assert fh.read() == generate.sv_package(), "run `make gen`"
    with open(os.path.join(ROOT, "generated", "aix_isa.h")) as fh:
        assert fh.read() == generate.c_header(), "run `make gen`"


def test_write_is_idempotent(tmp_path):
    p = tmp_path / "x.sv"
    assert generate.write(str(p), "a\n") is True
    assert generate.write(str(p), "a\n") is False
    assert generate.write(str(p), "b\n") is True
