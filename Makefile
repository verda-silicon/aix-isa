PYTHON ?= python3
export PYTHONPATH := python

.PHONY: test gen check-gen lint

test:
	$(PYTHON) -m pytest -q

gen:
	$(PYTHON) -m aix_isa gen generated

# fails if generated/ is stale relative to the Python tables (CI runs this)
check-gen:
	$(PYTHON) -c "import aix_isa.generate as g, sys; \
	  sv = open('generated/aix_isa_pkg.sv').read() == g.sv_package(); \
	  c = open('generated/aix_isa.h').read() == g.c_header(); \
	  sys.exit(0 if sv and c else 'generated/ is stale: run make gen')"

lint:
	$(PYTHON) -m pyflakes python tests || true
