# spitfire-storybook

> Turn your own data into a brutally honest, deeply personal development book — then have it read aloud to you. Local, private, open-source.

spitfire-storybook is two halves of one product:

1. **Generate** — an Agent Skill (`brutally-honest-book-builder`) that, with your explicit consent, reads your **own** connected data on **your** machine and writes a full-length, evidence-based, brutally honest development book — compiled to **PDF + EPUB**.
2. **Narrate** — a tiny CLI (`narrate`) plus a bundled local **Kokoro** TTS server that turns any book, EPUB, Markdown, or text into a chaptered **.m4b audiobook** (Apple Books–ready) in the **"Heart"** voice.

The headline differentiator: it doesn't just *write* your book — it *reads it to you*. Everything runs on your own hardware. There is **no hosted / cloud / SaaS version**, and nothing is ever uploaded.

---

## Why this exists

Generic self-help is written for an average person who doesn't exist. It can't know how you actually spend your hours, where you reliably follow through, or the same three failure loops you keep re-running.

spitfire-storybook is the opposite. It is:

- **Evidence-based and about you** — the specificity comes from patterns in your real working life, not platitudes.
- **Brutally honest** — written in the voice of a no-bullshit mentor: harsh and direct on the surface, genuinely on your side underneath. You opt into the tone.
- **Yours, on your machine** — it runs locally, reads only what you approve, and nothing leaves your computer.

---

## What it does

Two halves, one pipeline:

```mermaid
flowchart LR
    A[Collect<br/>your approved sources] --> B[Diagnose<br/>private evidence profile]
    B --> C[Generate<br/>~30-40 chapters]
    C --> D[Build<br/>PDF + EPUB]
    D --> E[Narrate<br/>.m4b audiobook]
```

**Generate → PDF / EPUB.** With source-by-source consent, the skill surveys how you actually operate, distills a private diagnostic profile, plans ~30–40 chapters mapped to that profile, writes each one (~3,000–4,500 words, ~120k+ words total) from a strict shared template — cold open, hard truth, teaching with diagrams and tables, worked example, case study, a "Harsh Mirror" self-assessment with a 1–5 scorecard, drills, common mistakes, key takeaways, and a weekly commitment — then compiles to PDF (via pandoc + xelatex) and EPUB.

**Narrate → .m4b audiobook.** Point the `narrate` CLI at your finished book (or any folder of Markdown/text, or a single file) and it produces a chaptered `.m4b` you can drop into Apple Books or Podcasts, narrated locally in the "Heart" voice.

See [`examples/sample-outline.md`](examples/sample-outline.md) for a fully fictional preview of the kind of output the generator produces.

---

## Privacy & local-only

This tool reads your private life. That is treated as a responsibility, not a convenience.

- **Consent-first.** The skill names exactly which sources it intends to read (email, chat, tasks, calendar, meeting notes, memory, etc.) and waits for a clear yes. Unapproved sources are never read.
- **Read-only.** It observes; it never sends, posts, edits, deletes, or creates anything in your connected sources.
- **Patterns, not raw content.** It captures paraphrased patterns — never copies raw private content (full messages, third-party names, financial figures) into any file, and never into the book.
- **The diagnostic profile never ships.** The private profile lives outside the book sources, is **git-ignored**, and is verified absent from the compiled PDF/EPUB.
- **Narration is local too.** The `narrate` CLI talks only to a **local Kokoro server** on your machine. Audio and text are synthesized on-device.
- **Nothing is ever uploaded. There is no cloud version.** Period.

---

## Install & use

There are three ways in, depending on which half you want.

### (a) As Agent Skills (generation) — works across agents

The generator is written **once** as a portable Agent Skill (`skills/`) plus a root **`AGENTS.md`** (the [open, cross-agent standard](https://agents.md/)). You don't fork it per tool — you just drop it where your agent looks:

| Agent | How to install | Discovery |
|---|---|---|
| **Claude Code** (Claude) | `cp -r skills/* ~/.claude/skills/` | `SKILL.md` |
| **OpenAI Codex** (GPT) | `cp -r skills/* ~/.codex/skills/` | `SKILL.md` + `AGENTS.md` |
| **Cursor / Composer 2** | clone the repo into your workspace | root `AGENTS.md` + `.cursor/rules/spitfire-storybook.mdc` |
| **Grok CLI** (Grok) | clone the repo into your workspace | root `AGENTS.md` |
| *Gemini CLI, Windsurf, Zed, Copilot, Factory, Aider, …* | clone the repo | root `AGENTS.md` |

Then ask your agent something like *"build me a personalized, brutally honest development book from my data."* It runs the consent-gated **Collect → Diagnose → Generate → Build** pipeline.

> The narration CLI in (b) needs **no agent at all** — it's a plain Python script any human or any agent can run identically.

### (b) The standalone `narrate` CLI (narration)

Build a chaptered audiobook from a folder of chapters:

```bash
python cli/narrate.py book ./chapters --title "Your Book Title" -o book.m4b
```

Three subcommands:

| Command | What it does |
|---|---|
| `narrate say "some text"` | Speak a string to audio |
| `narrate file notes.md` | Narrate a single `.txt` / `.md` file (default → `.mp3`) |
| `narrate book ./dir` | Build a chaptered `.m4b` from a folder of sorted `.md`/`.txt` files, or a `manifest.json` |

Common flags: `-o/--out` (`.mp3`/`.wav`/`.m4a`/`.m4b`), `--voice` (default `af_heart` = "Heart"), `--clean` (`md`/`plain`/`none`), `--gap SECONDS` (pause between chunks, default `0.3`), `--play`, `--server URL`.

Book-only flags: `--title`, `--subtitle`, `--author`, `--narrator`, `--year`, `--cover` (`auto`/`none`/`PATH`), `--bitrate`. The `book` mode is resumable — already-synthesized chapters are skipped on re-run.

Environment: `KOKORO_URL` overrides the server endpoint; `KOKORO_VOICE` overrides the default voice.

### (c) The bundled local Kokoro server

`narrate` needs a local Kokoro server to synthesize speech. Start it once:

```bash
cli/kokoro/start.sh
```

First run downloads the Kokoro-82M model (~330 MB) and caches it locally. Check it's up with `curl http://localhost:8081/health`. Configure with `KOKORO_PORT` (default `8081`) and `KOKORO_LANG` (default `a` = American English). See [`cli/kokoro/README.md`](cli/kokoro/README.md) for details.

---

## Repository layout

```
spitfire-storybook/
├── README.md
├── AGENTS.md                   # cross-agent instructions (Cursor, Codex, Grok, Gemini, …)
├── LICENSE
├── .cursor/
│   └── rules/
│       └── spitfire-storybook.mdc   # Cursor-native discovery shim
├── skills/
│   ├── brutally-honest-book-builder/
│   │   ├── SKILL.md            # the generation pipeline (Collect → Diagnose → Generate → Build)
│   │   ├── reference/          # step-by-step instructions, loaded per step
│   │   └── assets/             # metadata.yml, Makefile, epub.css
│   └── narrate/
│       └── SKILL.md            # the narration skill (wraps cli/narrate.py)
├── cli/
│   ├── narrate.py              # local TTS CLI (say / file / book)
│   └── kokoro/
│       ├── start.sh            # start the local Kokoro server
│       ├── server.py
│       ├── requirements.txt
│       └── README.md
├── examples/
│   ├── sample-outline.md       # fictional preview of generated output
│   └── sample-story.md         # fictional chapter, for demoing narration
└── docs/
    └── audiobook-howto.md      # narration pipeline + Apple Books import
```

---

## Requirements

**For generation:**
- `pandoc` and a LaTeX engine (`xelatex`) to compile PDF + EPUB.
- An AI coding agent that supports Agent Skills — **Claude Code** or **OpenAI Codex**.

**For narration:**
- `python3` and `ffmpeg` (the CLI is otherwise dependency-light; `PIL` is optional, for auto-generated covers).
- The bundled **local Kokoro server** (see install step (c)).

---

## License

MIT. See [`LICENSE`](LICENSE).

## Contributing

Contributions are warmly welcome — open an issue or a PR. Whether you're improving the chapter template, sharpening the narration pipeline, or adding a voice, we'd love your help. One golden rule above all: **never commit real personal data.** Keep examples generic or clearly fictional, and keep every diagnostic profile out of git.
