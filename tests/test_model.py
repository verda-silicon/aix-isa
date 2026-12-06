"""The data model agrees with the ISA text: queue table, token graph, descriptors."""
from aix_isa import DEVICE_CONFIG_C, DEVICE_V1, EDGES, QUEUE_OF, SP, VEC_OPS, Q, DeviceConfig
from aix_isa.encoding import FIELD_SPECS, OPCODES


def test_every_opcode_has_a_queue_and_a_field_spec():
    for op in OPCODES:
        assert op in FIELD_SPECS
        if op not in ("PUSH", "POP"):
            assert op in QUEUE_OF, op
    for op in VEC_OPS:
        assert QUEUE_OF[op] == Q.VEC


def test_token_graph_is_the_isa_8_1_table():
    assert len(EDGES) == 17
    for a, b in EDGES:
        assert a != b and Q.FE not in (a, b)
    assert (Q.VEC, Q.LOAD) in EDGES          # D6: index tiles
    assert (Q.LOAD, Q.STORE) in EDGES and (Q.STORE, Q.LOAD) in EDGES
    assert (Q.STORE, Q.COMM) not in EDGES


def test_device_descriptors():
    assert DEVICE_V1.acc_mode == "fixed48" and DEVICE_V1.fifo_depth == 8
    assert DEVICE_V1.slots[SP.INP] == 2 and DEVICE_V1.slots[SP.WGT] == 4 and DEVICE_V1.slots[SP.ACC] == 6
    assert DEVICE_CONFIG_C.slots[SP.WGT] == 32 and DEVICE_CONFIG_C.acc_mode == "f32"
    d = DeviceConfig()
    assert (d.T_M, d.T_K, d.T_N, d.T_V, d.T_VR, d.T_S) == (64, 128, 128, 64, 512, 128)
