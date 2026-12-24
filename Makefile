LESSONS := $(sort $(wildcard build/lessons/*.html))
SRC := $(LESSONS) build/style.css build/merge.py build/split.py
SINGLE := jp-cn-elementary.html
DIST := dist/index.html

.DEFAULT_GOAL := all
.PHONY: all single split clean

all: single split

single: $(SINGLE)
$(SINGLE): $(SRC)
	python3 build/merge.py

split: $(DIST)
$(DIST): $(SRC)
	python3 build/split.py

clean:
	rm -rf dist $(SINGLE)
