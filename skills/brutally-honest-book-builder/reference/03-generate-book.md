# Step 3 — Generate: Writing the Book with a Multi-Agent Workflow

By this point you hold a private diagnostic profile: the user's strengths, critical
shortcomings, and recurring behavioral patterns, all evidence-based and de-identified.
This step turns that profile into a full book — roughly 36 chapters, ~120k words or
more — without losing specificity or collapsing into generic advice. The mechanism is a
multi-agent fan-out: one writer agent per chapter, every agent working from the same
strict template and seeded with the same profile. This reference covers the workflow
pattern, a recommended book structure, the exact per-chapter template, length targets,
Mermaid cautions, and how to seed and name everything.

## The multi-agent pattern

Writing a 120k-word book in a single pass produces drift: tone wanders, chapters repeat
each other, and quality decays as context fills. Instead, treat each chapter as an
independent unit of work.

- **Plan once.** Lock the table of contents (parts and chapter titles) before any
  writing begins, so every agent knows where its chapter sits and what it must *not*
  cover.
- **Fan out.** Spawn one writer agent per chapter. Each receives: the chapter's title
  and one-line thesis, the shared template, the relevant slice of the private profile,
  the full table of contents (for context and de-duplication), and the global tone
  guide. Agents write in parallel; they do not read each other's drafts.
- **Editorial pass (optional but recommended).** After drafts land, run a second, lighter
  pass — either one editor agent per chapter or one for the whole book — that checks
  template compliance, trims repetition across chapters, verifies Mermaid blocks, and
  enforces tone and length. The editor revises; it does not rewrite from scratch.

Keep agents stateless and idempotent: each writes exactly one file, named so it sorts
into place (see naming below). If an agent fails, you re-run only that chapter.

## Recommended structure: 6 parts, ~36 chapters

This is a sound default arc for a self-development / leadership / entrepreneurship book.
All titles are generic examples — adapt them to the user's profile, leaning hardest into
the parts that target their diagnosed shortcomings.

- **Part I — Self-Awareness (Ch. 1-6).** The honest baseline. Examples: "The Story You
  Tell Yourself," "The Gap Between Intention and Action," "Your Default Operating Mode,"
  "What Your Calendar Confesses," "Strengths You Overuse," "The Blind Spot Inventory."
- **Part II — Discipline & Systems (Ch. 7-12).** Turning intent into reliable behavior.
  Examples: "Why Willpower Fails You," "Designing a Default-On Routine," "Follow-Through
  as a System," "Killing the Open Loop," "Energy Before Time," "The Cost of Half-Done."
- **Part III — Communication & Influence (Ch. 13-18).** Examples: "Saying the Hard
  Thing," "Listening as Leverage," "Writing That Moves People," "Conflict Without
  Collapse," "Asking for What You Need," "Persuasion Built on Evidence."
- **Part IV — Leadership & People (Ch. 19-24).** Examples: "From Doer to Multiplier,"
  "Delegation You Actually Trust," "Hard Feedback, Given Well," "Hiring for the Gap,"
  "Becoming Unblockable," "The Culture You Model."
- **Part V — Strategy & Execution (Ch. 25-30).** Examples: "Choosing the Right Battle,"
  "Saying No to Good Ideas," "Bets, Not Guarantees," "Shipping Over Polishing,"
  "Measuring What Moves," "The Long Game vs. The Loud Game."
- **Part VI — Resilience & Mastery (Ch. 31-36).** Examples: "Failing Without Folding,"
  "Recovering From the Slump," "Identity Beyond Output," "The Discipline of Rest,"
  "Compounding Yourself," "The Person You're Becoming."

Six parts of six chapters is a clean default; adjust counts so total length lands at
120k+ words.

## The per-chapter template

Every chapter follows the same skeleton, in this order. The agent must hit every section.
Seeded with the profile, each section should reference the user's *actual* patterns, not
hypotheticals.

1. **Cold open** — A short, concrete scene or provocation that pulls the reader in. No
   throat-clearing, no "in this chapter we will."
2. **The hard truth** — The chapter's central, uncomfortable claim, stated plainly. This
   is where the brutal honesty lives; it should land on one of the user's diagnosed
   shortcomings.
3. **Teaching** — The core idea, explained with depth. Must include **at least two
   Mermaid diagrams** (e.g. a process flow and a quadrant or decision tree) and **at
   least one table** (a comparison, a framework, or a checklist). Diagrams and tables
   carry structure the prose cannot.
4. **Worked example** — A step-by-step walk-through applying the idea to a realistic,
   generic situation. Show the mechanics, not just the conclusion.
5. **Real case study** — A named, real, public figure or company illustrating the
   principle (drawn from public knowledge, not the user's private data). Keep it factual
   and attributed in plain terms.
6. **The Harsh Mirror** — A direct self-assessment aimed at the reader, tied to the
   chapter's hard truth, ending in a **1-5 scorecard** on 4-6 dimensions. Be specific
   enough that the score stings or reassures honestly.
7. **Drills** — 3-5 concrete exercises the reader does this week. Action, not reflection.
8. **Common mistakes** — The predictable ways people get this wrong, and the tell for
   each.
9. **Key takeaways** — A tight bulleted recap, 4-6 points.
10. **Weekly commitment** — One single, measurable thing the reader commits to before the
    next chapter.

A small scorecard rendered as a table keeps the Harsh Mirror scannable:

| Dimension | 1 (Denial) | 3 (Aware) | 5 (Mastered) |
| --- | --- | --- | --- |
| ... | ... | ... | ... |

## Length targets

- **Per chapter:** ~3,200-4,500 words. Below ~3,000 the chapter is thin; above ~4,500 it
  sprawls. Tell each agent its target explicitly.
- **Total:** ~120,000 words or more across the full book. With 36 chapters at the midpoint
  of the range (~3,500 words) you clear 120k comfortably.
- Count words after the editorial pass and reseed any chapter that comes up short rather
  than padding it.

## Mermaid syntax cautions

Diagrams ship in the compiled artifact (Step 4), so they must be valid or the build
breaks. Give every writer agent these rules:

- Use only well-supported diagram types: `flowchart` (`graph TD` / `LR`),
  `quadrantChart`, `sequenceDiagram`, and simple `mindmap`. Avoid exotic or
  recently-added types that the build's renderer may not support.
- In `quadrantChart`, every data point needs **both coordinates as `[x, y]`** in the
  0-1 range, e.g. `Follow-through: [0.3, 0.8]`. A point without `[x, y]` fails to render.
- Quote node labels that contain spaces, parentheses, or punctuation: `A["Hard truth"]`.
- Avoid characters that break parsing inside labels (unescaped `(`, `)`, `:`, `;`); keep
  labels short and put detail in the prose.
- One diagram per fenced ```` ```mermaid ```` block. Do not nest fences.
- Have the editorial pass validate every block before the build, so failures surface in
  Step 3, not Step 4.

## Seeding each writer with the private profile

The profile is what makes the book *this person's* book. Pass it into every agent — but
pass the right slice and never let it leak into output.

- Give each agent the full profile, or at minimum the strengths and shortcomings most
  relevant to its chapter, plus the global patterns. Instruct it to ground the hard
  truth, worked example, and Harsh Mirror in those specifics.
- The profile feeds *tone and aim*, not verbatim content. Agents paraphrase patterns
  ("you commit in writing and follow through on roughly half"); they never quote raw
  source material or reproduce identifying details.
- The profile file is git-ignored and **excluded from the compiled book**. Writer agents
  read it; they never copy it into a chapter file. Step 4 verifies the profile is absent
  from the final artifact.

## File and folder naming

Chapters must sort in reading order on the filesystem so the build can concatenate them
directly. The bundled `assets/Makefile` globs a **nested** layout (front matter, then
`part-*` folders, then appendices), so lay the manuscript out like this:

```
manuscript/                         # = BOOK_DIR in assets/Makefile (default ../manuscript)
  00-front-matter/
    00-title.md
    01-preface.md
  part-1-<theme>/
    01-the-story-you-tell-yourself.md
    02-the-gap-between-intention-and-action.md
  part-2-<theme>/
    ...
  part-6-<theme>/
    36-the-person-youre-becoming.md
  appendices/
    A-90-day-plan.md
    B-scorecards.md
```

Zero-pad chapter prefixes to two digits so `02` sorts before `10`. One chapter per file.
Keep the private profile **outside** `manuscript/` (e.g. `profile/profile.md`) and listed in
`.gitignore` so it is never concatenated into the book. (If you prefer a flat layout, point
`BOOK_DIR` at it and adjust the `SOURCES` globs in the Makefile accordingly.)

## Fan-out sketch

The orchestration is a simple parallel map over the locked table of contents:

```
toc        = load_table_of_contents()     # parts + chapter titles + theses
profile    = load_private_profile()       # git-ignored, never shipped
template   = load_chapter_template()
tone_guide = load_tone_guide()

# Fan out: one writer agent per chapter, in parallel
for chapter in toc.chapters:
    spawn_agent(
        role        = "chapter-writer",
        inputs      = {
            chapter,                 # title, thesis, part
            full_toc    = toc,       # for context + de-duplication
            profile_slice = relevant_slice(profile, chapter),
            template,
            tone_guide,
            word_target = (3200, 4500),
        },
        output_file = f"book/{chapter.index:02d}-{slug(chapter.title)}.md",
    )

wait_for_all_agents()

# Optional editorial pass: template compliance, dedup, Mermaid, length
for file in sorted(glob("book/*.md")):
    spawn_agent(role="editor", inputs={file, template, toc, tone_guide})

wait_for_all_agents()
```

When this step completes you have ~36 sorted chapter files totaling 120k+ words, every
chapter template-compliant with valid diagrams, and the private profile still sitting
outside the book directory — ready for Step 4 to compile into PDF and EPUB.
