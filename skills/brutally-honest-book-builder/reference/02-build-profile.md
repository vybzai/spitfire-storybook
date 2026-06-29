# Step 2 — Diagnose: Building the Private Profile

The collection step gave you a pile of de-identified behavioral patterns. This step turns
that pile into a single working document: a private, evidence-based **profile** of how the
user actually operates. The profile is the engine of the whole book. Every chapter is
personalized from it. Get this right and the book reads like it was written by someone who
knows the user better than they know themselves; get it wrong and you produce generic
advice with the user's name stapled on.

This reference covers what the profile contains, how to synthesize each section from
evidence, the privacy rules that govern it, and how it then seeds every chapter.

## What the profile is — and is not

The profile is a candid internal diagnosis, written for the writing process, not for the
user to read as-is. It is:

- **Evidence-based.** Every claim traces back to an observed, paraphrased pattern from the
  collection step. No claim should rest on a hunch or a personality stereotype.
- **Private.** It lives in a single file (e.g. `profile.md`) that is git-ignored and never
  included in the compiled book. It contains the sharpest, least flattering observations,
  so it must never ship.
- **Specific but tasteful.** It names real patterns bluntly, but it paraphrases evidence
  and stays away from sensitive territory (see the privacy section below).

It is **not** a transcript, not a place to paste raw private content, and not a public
artifact. Think of it as a coach's private notes, not the book.

## The four sections

Synthesize the profile into four parts: strengths, critical shortcomings, recurring
patterns, and a prescription. Work from the aggregated evidence, prioritizing patterns
that repeat across multiple sources over any single incident.

**Top strengths.** Identify the three to six things the user genuinely does well, with
evidence. Strengths matter because the book is harsh-but-constructive: it must build on
real foundations, not just attack. Be honest here too. A strength is something the evidence
supports ("consistently unblocks teammates within the hour"), not something flattering you
assume.

**Top 5–9 critical shortcomings.** This is the heart of the diagnosis. Pick the five to
nine shortcomings that most limit the user, ranked roughly by impact. For each, state the
shortcoming plainly, attach the paraphrased evidence, and note the cost it imposes. Resist
the urge to list twenty minor flaws; depth on the few that matter beats breadth. These
shortcomings will map closely to the book's chapters, so choose ones that are real,
recurring, and addressable.

**Recurring patterns.** Above individual strengths and flaws sit the deeper loops — the
two or three meta-patterns that generate many of the surface behaviors. For example, a
pattern of over-committing in writing and under-delivering may show up as dropped email
threads, slipped due dates, and stalled tasks all at once. Naming the loop lets the book
treat the root cause rather than each symptom separately.

**Prescription.** Close with a forward-looking synthesis: the few highest-leverage changes,
in priority order, and what the user's trajectory looks like if nothing changes versus if
they act. This becomes the spine of the book's arc and its closing chapters.

## A generic profile skeleton

Use a structure like the one below. The fields are placeholders — fill them from the user's
own evidence, never from the example text.

```markdown
# Private Profile — DO NOT SHIP (git-ignored)

> Internal diagnostic. Excluded from the compiled book. Evidence paraphrased; no raw content.

## Snapshot
- Role / context (neutral): <one line, no employer or client names>
- Sources used: <e.g. task tracker, calendar, chat — mark any "no data">
- Overall read: <2–3 sentences on how this person operates>

## Top Strengths
1. <Strength> — Evidence: <paraphrased pattern>. Why it matters: <leverage>.
2. <Strength> — Evidence: <paraphrased pattern>. Why it matters: <leverage>.
3. <Strength> — Evidence: <paraphrased pattern>. Why it matters: <leverage>.

## Top Critical Shortcomings (ranked by impact)
1. <Shortcoming> — Evidence: <paraphrased pattern>. Cost: <what it costs them>.
2. <Shortcoming> — Evidence: <paraphrased pattern>. Cost: <...>.
3. <Shortcoming> — Evidence: <paraphrased pattern>. Cost: <...>.
4. <Shortcoming> — Evidence: <paraphrased pattern>. Cost: <...>.
5. <Shortcoming> — Evidence: <paraphrased pattern>. Cost: <...>.
<!-- 6–9 as warranted; stop when the list stops being high-impact -->

## Recurring Patterns (root-cause loops)
- <Loop name>: <how it works> → surfaces as <symptom A>, <symptom B>, <symptom C>.
- <Loop name>: <how it works> → surfaces as <...>.

## Prescription (highest-leverage changes, in order)
1. <Change> — addresses <which shortcomings/loops>.
2. <Change> — addresses <...>.
3. <Change> — addresses <...>.

## Trajectory
- If nothing changes: <honest projection>.
- If they act: <realistic upside>.
```

## Privacy and taste

The profile holds the most candid material in the project, so the privacy bar is highest
here.

- **Paraphrase all evidence.** Describe the pattern ("misses roughly half of self-imposed
  written deadlines"); never paste the underlying messages, tasks, or events.
- **Stay de-identified.** No names of people, employers, clients, or projects; no
  addresses, financial figures, or codenames. Reduce specifics to neutral descriptions.
- **Exclude sensitive personal and family matters.** Health, relationships, family
  situations, beliefs, and similar private domains do not belong in a development profile
  even if the data touches them. Keep the diagnosis to how the user works and acts in the
  domains they opted to share.
- **Harsh on behavior, never cruel about the person.** The user opted into bluntness about
  what they do. That is not license for contempt about who they are.

## Store it as a private file

Write the profile to a file such as `profile.md` and make sure it is git-ignored (add it to
`.gitignore`) and explicitly excluded from the pandoc build inputs, so it can never leak
into the PDF or EPUB. Confirm the exclusion before any build. The build step also verifies
that the profile file is absent from the compiled artifact as a final safety check.

## How the profile seeds every chapter

In the generation step, each chapter is written by its own writer agent working from a
shared, strict template. That template is **seeded with the profile**: the agent receives
the relevant strengths, shortcomings, recurring patterns, and prescription so it can ground
the chapter in the user's actual behavior. A chapter on follow-through, for instance, draws
its hard truth, worked example, "Harsh Mirror" self-assessment, and weekly commitment from
the specific evidence the profile records for that user — not from generic platitudes.

This is what makes the book feel personal: the same template, fed a different profile,
produces a different book every time. Map the profile's shortcomings and loops to the
chapter plan so coverage is deliberate, then pass each agent only the slice of the profile
its chapter needs. The profile drives the specificity; the template enforces the depth.

With a complete, private, evidence-based profile in hand, you are ready for Step 3:
generating the chapters.
