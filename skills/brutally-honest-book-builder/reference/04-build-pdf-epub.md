# Step 4 — Build: Compiling the Manuscript to PDF and EPUB

By this point you have a folder of Markdown chapters and the private profile that seeded
them. This step compiles the chapters into two shippable artifacts — a PDF and an EPUB —
using [pandoc](https://pandoc.org/) and the bundled assets in `../assets`
(`metadata.yml`, `Makefile`, `epub.css`). The Makefile already wires everything together;
your job is to install the toolchain, validate the diagrams, run one command, and verify
the output.

## What the assets do

- **`metadata.yml`** — pandoc metadata: title, author, page geometry (6x9in book),
  fonts, table of contents settings. Edit the title/author/date or let the skill fill
  them in.
- **`Makefile`** — the build driver. It globs chapters in a stable sort order
  (`00-front-matter/*.md`, then `part-*/*.md`, then `appendices/*.md`), filters out any
  private files, and shells out to pandoc.
- **`epub.css`** — styling applied only to the EPUB.

## Installing the toolchain

You always need pandoc. PDF additionally needs a LaTeX engine; the Makefile uses
`xelatex`, which gives you proper Unicode and system fonts.

**Debian / Ubuntu:**

```bash
sudo apt-get update
sudo apt-get install -y pandoc texlive-xetex texlive-fonts-recommended fonts-dejavu
```

**macOS (Homebrew):**

```bash
brew install pandoc
brew install --cask basictex     # provides xelatex; or install full MacTeX
```

The default `metadata.yml` selects the DejaVu font family, which is why
`fonts-dejavu` is in the list above. If you change `mainfont`/`sansfont`/`monofont`,
install the corresponding fonts or the PDF build will fail to find them.

**EPUB needs only pandoc** — no LaTeX engine. If you only want the EPUB, you can skip the
`texlive-*` packages entirely.

## Optional: rendered Mermaid diagrams

Chapters use ` ```mermaid ` fenced blocks. GitHub renders these natively, and the build
**succeeds without any extra tooling** — diagrams just appear as code blocks. To render
them to images in the PDF/EPUB instead, install
[`mermaid-filter`](https://github.com/raghur/mermaid-filter):

```bash
npm install -g mermaid-filter
```

The Makefile auto-detects it: if `mermaid-filter` is on your `PATH`, pandoc is invoked
with `--filter mermaid-filter`; otherwise the flag is omitted. No Makefile edits needed.

`mermaid-filter` drives a headless Chromium through puppeteer to rasterize diagrams. Two
things commonly trip this up:

1. **Sandbox errors.** On servers and CI, Chromium often cannot start its sandbox. Drop a
   `.puppeteer.json` in the directory you run `make` from:

   ```json
   {
     "args": ["--no-sandbox", "--disable-setuid-sandbox"],
     "executablePath": "/usr/bin/chromium-browser"
   }
   ```

   Set `executablePath` to your actual Chromium/Chrome binary (`which chromium` or
   `which google-chrome`). Omit the key to let puppeteer use its bundled Chromium.

2. **One bad diagram aborts the whole build.** `mermaid-filter` is strict: a single
   invalid Mermaid block fails the entire pandoc run. **Validate every diagram before you
   build.** Paste each block into the [Mermaid Live Editor](https://mermaid.live/), or
   lint them programmatically with the Mermaid CLI
   (`npm i -g @mermaid-js/mermaid-cli`, then `mmdc -i chapter.md`). If a build fails,
   check `mermaid-filter.err` (written to the working directory) for the offending block.

If diagram rendering becomes a headache, simply uninstall or unset `mermaid-filter` and
build with code-block diagrams — the artifact is still complete.

## Build commands

Run these from the `assets` directory (or point `BOOK_DIR` at your manuscript):

```bash
make pdf      # -> dist/book.pdf
make epub     # -> dist/book.epub
make all      # both
make wordcount
make check    # list exactly which files will be compiled, in order
make clean    # remove dist/ and mermaid-filter.err
```

Override paths inline as needed:

```bash
make all BOOK_DIR=../manuscript OUT_DIR=dist
```

## Excluding the private profile

The private profile (the dossier from Step 2) must **never** ship inside the book. The
Makefile already guards against this via the `EXCLUDE` variable:

```make
EXCLUDE ?= profile.md private-profile.md
```

Any source file whose name matches an `EXCLUDE` entry is filtered out of the build, even
if it sits inside a scanned chapter folder. If your private file uses a different name,
override it:

```bash
make all EXCLUDE="profile.md my-private-notes.md"
```

Defense in depth: keep the profile git-ignored and ideally store it **outside** the
globbed folders entirely. Then run `make check` and confirm the profile filename does not
appear in the printed list before you build.

## Verifying the output

Do not trust a clean exit; verify the artifact.

- **Page / word count.** Use `pdfinfo` (from `poppler-utils`) to confirm the PDF is the
  expected length:

  ```bash
  pdfinfo dist/book.pdf | grep Pages
  make wordcount        # total words across the manuscript
  ```

  A 120k-word book typically lands in the few-hundred-page range at 6x9in. A drastically
  short count usually means chapters were silently dropped — re-run `make check`.

- **Diagrams rendered.** If you used `mermaid-filter`, open `dist/book.pdf` and confirm
  diagrams appear as images, not raw `graph TD` text. Spot-check that
  `mermaid-filter.err` is empty or absent.

- **No private profile.** Confirm the profile is absent from the artifact:

  ```bash
  pdftotext dist/book.pdf - | grep -i "harsh mirror profile" || echo "clean"
  ```

  Search for a phrase unique to your profile file. Zero hits is what you want.

- **EPUB opens.** Validate structure with `epubcheck dist/book.epub` if installed, or open
  it in any reader and confirm the table of contents and chapter breaks look right.

Once page count, word count, diagrams, and the privacy check all pass, the build is done
and the artifacts in `dist/` are ready to ship.
