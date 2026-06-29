# ─────────────────────────────────────────────────────────────────────────────
# Generic book build — compile a folder of Markdown chapters into PDF + EPUB.
#
#   make pdf        -> dist/book.pdf
#   make epub       -> dist/book.epub
#   make all        -> both
#   make wordcount
#   make clean
#
# Layout this expects (override BOOK_DIR / SOURCES to taste):
#   <BOOK_DIR>/00-front-matter/*.md
#   <BOOK_DIR>/part-*/*.md          (chapters, NN- prefixed so they sort)
#   <BOOK_DIR>/appendices/*.md
#
# Diagrams: chapters may use ```mermaid fenced blocks. GitHub renders them
# natively. For PDF/EPUB, if `mermaid-filter` is installed it renders them to
# images; otherwise the build still succeeds (mermaid shown as code).
# ─────────────────────────────────────────────────────────────────────────────

BOOK_DIR  ?= ../manuscript
OUT_DIR   ?= dist
META      ?= metadata.yml
CSS       ?= epub.css

# Exclude any private working files (e.g. a profile dossier) from the build.
EXCLUDE   ?= profile.md private-profile.md

SOURCES := \
  $(sort $(wildcard $(BOOK_DIR)/00-front-matter/*.md)) \
  $(sort $(wildcard $(BOOK_DIR)/part-*/*.md)) \
  $(sort $(wildcard $(BOOK_DIR)/appendices/*.md))
SOURCES := $(filter-out $(foreach e,$(EXCLUDE),%/$(e)),$(SOURCES))

MERMAID_FILTER := $(shell command -v mermaid-filter 2>/dev/null)
ifneq ($(MERMAID_FILTER),)
  FILTER_ARGS := --filter mermaid-filter
else
  FILTER_ARGS :=
endif

PANDOC ?= pandoc

.PHONY: all pdf epub wordcount clean check
all: pdf epub

$(OUT_DIR):
	mkdir -p $(OUT_DIR)

pdf: | $(OUT_DIR)
	@echo ">> PDF (mermaid-filter: $(if $(MERMAID_FILTER),yes,no))"
	$(PANDOC) $(META) $(SOURCES) $(FILTER_ARGS) \
	  --toc --toc-depth=2 --pdf-engine=xelatex \
	  --top-level-division=chapter -V book \
	  -o $(OUT_DIR)/book.pdf
	@echo ">> Wrote $(OUT_DIR)/book.pdf"

epub: | $(OUT_DIR)
	@echo ">> EPUB (mermaid-filter: $(if $(MERMAID_FILTER),yes,no))"
	$(PANDOC) $(META) $(SOURCES) $(FILTER_ARGS) \
	  --toc --toc-depth=2 --top-level-division=chapter \
	  $(if $(wildcard $(CSS)),--css=$(CSS),) \
	  -o $(OUT_DIR)/book.epub
	@echo ">> Wrote $(OUT_DIR)/book.epub"

wordcount:
	@find $(BOOK_DIR) -name '*.md' -print0 | xargs -0 wc -w | tail -n1

check:
	@for f in $(SOURCES); do echo "  $$f"; done

clean:
	rm -rf $(OUT_DIR) mermaid-filter.err
