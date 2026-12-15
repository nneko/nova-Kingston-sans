STYLES := Regular SemiBold Bold Italic Monospace
PYTHON ?= python3
OTF := $(STYLES:%=build/opentype/NovaKingstonSans-%.otf)
.PHONY: all test
all: $(OTF)
	$(PYTHON) -B aux/webfonts.py

build/opentype/NovaKingstonSans-%.otf: source/%/spacing.fea source/%/approved.cff source/%/metadata.ttx aux/build.py
	$(PYTHON) -B aux/build.py $*

test: all
	$(PYTHON) -B tests/unit/test_manifest.py
	$(PYTHON) -B tests/integration/test_tables.py
	$(PYTHON) -B tests/integration/identity.py
	$(PYTHON) -B tests/integration/regression.py
	$(PYTHON) -B tests/integration/spacing.py
	$(PYTHON) -B tests/integration/clearance.py
	$(PYTHON) -B tests/integration/test_family.py
