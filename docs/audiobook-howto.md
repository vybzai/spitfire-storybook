# Audiobook How-To

spitfire-storybook doesn't just write your book — it reads it to you. The `narrate`
CLI turns any text, Markdown, or EPUB-derived chapters into a chaptered `.m4b`
audiobook you can import straight into Apple Books, in the warm "Heart" voice
(`af_heart`) from the local [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M)
model.

**Everything runs on your own hardware. Nothing is uploaded. There is no cloud,
no API key, and no cost.** The narration tool talks only to a Kokoro server
running on `localhost`.

---

## How it works

The pipeline is deliberately simple and dependency-light — system `python3` plus
`ffmpeg` (and optionally `PIL` for auto-generated covers). Audio decode, concat,
and encode are all done through `ffmpeg`, so there's no `numpy`/`soundfile` to
install.

For each chapter (or for a single file), `narrate`:

1. **Cleans the text** for speech (see [Markdown to spoken](#markdown-to-spoken-cleaning)).
2. **Chunks at sentence boundaries.** Text is split on blank-line paragraph
   breaks, then packed into chunks of up to ~1500 characters. Paragraphs longer
   than that are split on sentence boundaries (`.`, `!`, `?`); a single
   over-long sentence is hard-split as a last resort. This keeps each request to
   Kokoro a sensible size and keeps prosody natural.
3. **Synthesizes each chunk** via the local Kokoro server (`POST /tts` with
   `{"text", "voice"}`), returning audio that `ffmpeg` normalizes to 24 kHz mono
   PCM. A short silence (default 0.3 s) is inserted between chunks.
4. **Concatenates** the chunk WAVs with `ffmpeg`'s concat demuxer into one WAV
   per chapter.
5. **Builds the `.m4b`.** All chapter WAVs are concatenated and encoded to AAC,
   with an `ffmetadata` file that carries `genre=Audiobook`, `media_type=2`
   (so players treat it as an audiobook, not music), per-chapter `[CHAPTER]`
   markers with millisecond timestamps and titles, and an attached cover image
   (`mjpeg`, `attached_pic`). `+faststart` is set so it streams/seeks cleanly.

The three modes:

```bash
# Speak a string  ->  narration.mp3
narrate say "Welcome to the first chapter."

# Narrate a single file  ->  notes.mp3
narrate file notes.md

# Build a chaptered audiobook  ->  My-Book.m4b
narrate book ./book_dir
```

`narrate book` accepts either a **directory** of `.md`/`.txt` files (sorted by
path; each file becomes a chapter, its title taken from the first `# H1` or the
filename) **or** a `manifest.json` (see [High-fidelity cleaning](#optional-high-fidelity-cleaning)).

---

## Common flags

| Flag | Meaning |
| --- | --- |
| `-o, --out PATH` | Output file (`.mp3` / `.wav` / `.m4a` / `.m4b`). Sensible default per mode. |
| `--voice NAME` | Kokoro voice (default `af_heart`, "Heart"). |
| `--clean MODE` | Markdown cleaning: `md` (default) · `plain` · `none`. |
| `--gap SECONDS` | Pause between chunks (default `0.3`). |
| `--play` | Play the result when done (macOS `afplay`). |
| `--server URL` | Override the Kokoro endpoint (else auto-detect / `$KOKORO_URL`). |

**Book-only flags:** `--title`, `--subtitle`, `--author`, `--narrator`
(default `Heart · Kokoro TTS`), `--year`, `--cover auto|none|PATH` (default
`auto`), `--bitrate` (default `96k`).

---

## Markdown to spoken cleaning

Markdown reads badly when spoken literally — asterisks, backticks, and URLs all
become noise. With `--clean md` (the default), `narrate` rewrites the text into
something a voice can read naturally. It:

- **Strips** YAML frontmatter, fenced code blocks, inline code backticks, raw
  HTML tags, images, and bare URLs.
- **Converts links** `[text](url)` to just their visible `text`.
- **Linearizes tables** — each row's cells are joined with ". " so the row is
  read as a short sentence; separator rows are dropped.
- **Turns headings** into a spoken line ending in a period (so the voice pauses).
- **Flattens lists and blockquotes** — `-`, `*`, `+`, numbered markers, and `>`
  prefixes are removed, leaving sentence-like lines.
- **Removes emphasis markup** (`**bold**`, `_italics_`, horizontal rules).
- **Expands symbols Kokoro would mispronounce**, for example:
  - `50%` → "50 percent"
  - `$10k` → "ten thousand dollars" (and `$250` → "250 dollars")
  - `3x` → "3 times"
  - ` & ` → " and ", `->` / `→` → " leads to ", `24/7` → "twenty-four seven"
  - `e.g.` → "for example", `i.e.` → "that is", `etc.` → "and so on",
    `vs.` → "versus", `approx.` → "approximately", `w/` → "with".

Blank lines (paragraph breaks) are preserved because they drive the natural
pauses between chunks.

Other modes:

- `--clean plain` — just collapse whitespace; leave the text otherwise as-is.
  (`.txt` chapters in a book are always treated as `plain`, since they're assumed
  to already be spoken-ready.)
- `--clean none` — feed the text verbatim to Kokoro.

---

## Voices

The bundled Kokoro server ships these voices:

| Voice ID | Name |
| --- | --- |
| `af_heart` | Heart (default) |
| `af_bella` | Bella |
| `af_nicole` | Nicole |
| `af_sarah` | Sarah |
| `af_sky` | Sky |
| `am_adam` | Adam |
| `am_michael` | Michael |
| `bf_emma` | Emma (British) |
| `bf_isabella` | Isabella (British) |
| `bm_george` | George (British) |
| `bm_lewis` | Lewis (British) |

### Choosing a voice

Try a one-line sample before committing to a whole book:

```bash
narrate say "Here's how this narrator sounds." --voice bf_emma --play
```

The `af_` voices are American English, the `bf_`/`bm_` voices are British. "Heart"
(`af_heart`) is the warm default tuned for long-form listening. Set a voice for a
whole build with `--voice`, or change your personal default by exporting
`KOKORO_VOICE`.

---

## Resumability

Long books take a while to synthesize, so `narrate book` is **resumable**. It
writes intermediate chapter WAVs into a `.narrate_build/` directory next to your
output file. Before synthesizing a chapter it checks whether `chNNN.wav` already
exists (and is non-empty); if so it prints `= chNNN exists, skip` and moves on.

This means you can safely interrupt a build (Ctrl-C, a crash, closing the lid)
and re-run the **exact same command** — it picks up where it left off and only
synthesizes the chapters it hasn't finished. To force a clean rebuild, delete the
`.narrate_build/` directory.

---

## Importing into Apple Books

The output `.m4b` is tagged as an audiobook (`genre=Audiobook`, `media_type=2`)
with chapter markers and a cover, so Apple Books treats it correctly.

1. Open the **Books** app on your Mac.
2. **File → Add to Library…** and select your `.m4b` (or drag the file onto the
   Books window).
3. It appears under **Audiobooks**, with working chapter navigation and the cover
   art.
4. If iCloud is enabled for Books, it syncs automatically to your iPhone and iPad
   — open Books on your phone and it's there, with your listening position kept in
   sync.

---

## Troubleshooting

**"no Kokoro server reachable"** — `narrate` couldn't find a running Kokoro
server. Start the bundled one:

```bash
cd cli/kokoro
./start.sh          # or: python3 server.py
curl http://localhost:8081/health   # should report {"status":"ok"}
```

The CLI auto-detects `http://localhost:8081` and `http://127.0.0.1:8081`. If your
server runs elsewhere, point the CLI at it:

```bash
export KOKORO_URL=http://localhost:9000
# or per-run:
narrate book ./book_dir --server http://localhost:9000
```

The first server start downloads the model (~330 MB) and caches it locally;
give it a moment before the health check passes.

**`ffmpeg failed` / `ffmpeg: command not found`** — the pipeline needs `ffmpeg`
(and `ffprobe`) on your `PATH`:

```bash
brew install ffmpeg
```

**No cover art** — auto covers need Pillow. If you see
`(PIL not available; skipping cover)`, install it (`pip install pillow`) or pass
`--cover PATH` to use your own image, or `--cover none` to skip.

**A chapter sounds wrong / was cut off** — delete that chapter's
`.narrate_build/chNNN.wav` and re-run; only that chapter will be regenerated.

---

## Optional: high-fidelity cleaning

The built-in `--clean md` pass is good for most material, but for a premium,
studio-grade audiobook you may want each chapter rewritten into truly faithful
spoken prose — expanding abbreviations in context, rephrasing tables and code
into narration, smoothing headings into spoken transitions, and so on. That's a
language task, not a regex task.

The recommended approach is to **pre-clean each chapter with an AI agent — one
agent per chapter** — converting Markdown into faithful spoken text saved as a
`.txt` file. Then hand `narrate book` a `manifest.json` pointing at those cleaned
files:

```json
[
  { "title": "Chapter One: The Setup",  "text": "clean/ch01.txt" },
  { "title": "Chapter Two: The Reckoning", "text": "clean/ch02.txt" },
  { "title": "Chapter Three: The Turn",  "text": "clean/ch03.txt" }
]
```

```bash
narrate book manifest.json --title "Field Notes from a Fictional Life" \
  --author "A. N. Author" --year 2026
```

Each manifest entry supports:

- `title` — the chapter title (used for the `[CHAPTER]` marker).
- `text` — path to a `.txt` file. Files referenced via `text` are treated as
  already-spoken (`plain` cleaning), so your agent's output is sent to Kokoro
  verbatim — no second pass mangles it.
- `src` — an alternative path key (subject to the normal cleaning mode).
- `text_inline` — the spoken text inline in the JSON, instead of a file path.

Because builds are resumable, you can iterate: tweak one chapter's cleaned
`.txt`, delete its `.narrate_build/chNNN.wav`, and re-run to re-synthesize just
that chapter.
