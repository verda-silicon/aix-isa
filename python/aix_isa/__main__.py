"""Command line: python -m aix_isa <command>

    gen-sv [path]      write the SystemVerilog package (default generated/aix_isa_pkg.sv)
    gen-c  [path]      write the C header (default generated/aix_isa.h)
    gen    [dir]       both, into a directory (default generated/)
    dump   <stream>    list the instructions of an encoded stream
    opcodes            print the opcode table
    export-metadata [path]     write the DRAFT metadata export (default generated/draft/aix_isa_metadata.json)
    validate-metadata <path>   validate a metadata export (format, version policy, schema)
"""
from __future__ import annotations

import os
import sys

from . import generate
from .encoding import OPCODES, FIELD_SPECS, decode


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    cmd, args = argv[0], argv[1:]
    if cmd == "gen-sv":
        path = args[0] if args else os.path.join("generated", "aix_isa_pkg.sv")
        generate.write(path, generate.sv_package())
    elif cmd == "gen-c":
        path = args[0] if args else os.path.join("generated", "aix_isa.h")
        generate.write(path, generate.c_header())
    elif cmd == "gen":
        d = args[0] if args else "generated"
        generate.write(os.path.join(d, "aix_isa_pkg.sv"), generate.sv_package())
        generate.write(os.path.join(d, "aix_isa.h"), generate.c_header())
    elif cmd == "dump":
        with open(args[0], "rb") as fh:
            for ins in decode(fh.read()):
                inc = f"  incr={ins.incr}" if ins.incr else ""
                print(f"{ins.pc:5d} {ins.queue.value:5s} {ins!r}{inc}")
    elif cmd == "opcodes":
        for i, op in enumerate(OPCODES):
            print(f"{i:3d} {op:12s} " + ", ".join(f.name for f in FIELD_SPECS[op]))
    elif cmd == "export-metadata":
        from . import semantics
        path = args[0] if args else os.path.join("generated", "draft", "aix_isa_metadata.json")
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        generate.write(path, semantics.export_text())
    elif cmd == "validate-metadata":
        from . import semantics
        with open(args[0], encoding="utf-8") as fh:
            try:
                semantics.read_export(fh.read())
            except semantics.MetadataError as e:
                print(f"invalid: {e}", file=sys.stderr)
                return 1
        print("valid")
    else:
        print(f"unknown command {cmd!r}", file=sys.stderr)
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
