# Step 1 — Collect: Reading Your Own Signals

The book you are about to build is only as honest as the evidence behind it. Generic
advice is worthless; the whole point of this skill is to ground every chapter in how
*you* actually operate. That means reading across the data you already generate every
day and turning it into patterns. This reference covers how to do that responsibly:
getting consent, choosing sources, extracting signal, staying read-only, summarizing
without copying, and degrading gracefully when sources are missing.

## Consent comes first

Do not read anything until the user has explicitly opted in. Before touching any
connected source:

- State plainly what you intend to read (e.g. "your email, calendar, task tracker, and
  chat history"), that access will be **read-only**, and that the goal is to find
  behavioral patterns, not to store or republish private content.
- Confirm the output: a private diagnostic profile that stays on the user's machine and
  is excluded from the compiled book.
- Let the user scope it down. They may want to include some sources and exclude others
  (for example, allow the task tracker but skip personal email). Honor that exactly.
- Offer the fallback: if they prefer not to connect anything, the skill can still work
  from a guided self-interview (see the end of this document).

Record the user's choices and read only what was approved. If you are unsure whether a
source is in scope, ask before reading it.

## Sources are tool-agnostic

The *kinds* of sources below are stable, but the connectors that expose them vary by
environment. In an MCP-based setup, each source typically appears as its own server
(an email server, a calendar server, a chat server, and so on). In other setups they
may be files, exports, or APIs. Treat the names below as categories, not specific
products. Discover which connectors are actually available before assuming a source
exists.

## What to read, and what signal to pull from each

For every source, you are looking for **behavioral evidence**, not content for its own
sake. The recurring questions are: What does this person actually do (versus say)? What
do they follow through on? Where does their time and attention go? What stalls, and why?

- **Email** — Communication patterns and follow-through. Look at response latency,
  which threads get answered versus dropped, length and tone of replies, how often the
  user initiates versus reacts, and commitments made ("I'll send this by Friday") versus
  commitments kept. Dropped threads are a strong signal of where attention leaks.

- **Team chat** — Real-time working style and collaboration. Look at responsiveness,
  whether the user unblocks others or becomes a bottleneck, how they handle conflict or
  disagreement, tone under pressure, and the ratio of coordinating talk to actual
  decisions. Watch for repeated "I'll get to it" without resolution.

- **Task / issue tracker** — Follow-through and prioritization, the highest-signal
  source for most people. Look at completion rate, how long items sit open, how often
  due dates slip, what gets reopened, what is started but never finished, and whether
  estimates match reality. The gap between created and completed reveals over-commitment.

- **Calendar** — Time allocation, the ground truth of priorities. Look at how hours are
  actually spent: meetings versus focused work, recurring commitments, fragmentation of
  the day, time of day for deep work, and whether stated priorities get any calendar
  space at all. People say what matters; the calendar shows it.

- **Meeting transcripts / notes** — Behavior in groups. Look at talk-versus-listen
  ratio, whether the user drives decisions or defers, follow-through on action items
  assigned to them, clarity of communication, and recurring topics that never resolve.

- **Notes / wiki** — Thinking and planning habits. Look at how ideas are captured,
  whether plans are revisited or abandoned, recurring themes and goals, and the distance
  between documented intentions and observed action.

- **Assistant long-term memory** — Any durable memory the assistant already holds about
  the user. This is often the richest synthesis: prior goals, stated values, recurring
  frustrations, past commitments, and patterns the user has already named themselves.
  Cross-reference it against the harder behavioral sources above.

Across all sources, prioritize **patterns that repeat** over isolated incidents, and
always favor evidence of behavior over evidence of intention.

## Read-only discipline

Collection is strictly observational. Use only read, search, list, and fetch operations.
Never create, update, delete, send, label, reply, or otherwise mutate anything in a
connected source. Drafting a reply, marking a task done, or adding a calendar event are
all out of bounds during this step, even if it seems helpful. If a connector only offers
write-capable tools for something you want, skip it rather than guess.

## Summarize patterns, never copy raw content

The output of this step is a set of distilled observations, not a transcript dump. As
you read:

- Extract the **pattern**, then paraphrase the evidence. Write "frequently commits to
  deadlines in writing and misses roughly half of them" rather than pasting the emails.
- Strip identifying details from any evidence you keep: drop names, addresses, company
  references, financial figures, and project codenames. Reduce specifics to neutral
  descriptions ("a recurring weekly sync," "a long-running open task").
- Aggregate. Counts, ratios, and frequencies ("responds within an hour to peers but
  takes days on upward communication") carry the insight without exposing content.
- Never exfiltrate raw private content into the book or into any output that leaves the
  user's machine. The compiled book describes the person; it does not quote their inbox.

Everything you gather feeds the private profile produced in the next step, which is
git-ignored and never shipped in the compiled artifact.

## Handling missing or empty sources

Sources will be uneven. Some users connect everything; many connect almost nothing.
Degrade gracefully:

- If a source is unavailable or returns nothing, note it as "no data" and move on.
  Never invent evidence to fill a gap, and never weaken a privacy rule to reach for more.
- Lean harder on the sources you do have. A rich task tracker plus a calendar can carry
  a strong profile on their own.
- If few or no sources are available, fall back to a **guided self-interview**. Ask a
  focused set of questions that recover the same signals: recent commitments made and
  kept, where time actually goes in a typical week, what consistently stalls, how the
  user communicates under pressure, and the strengths and shortcomings they would name
  themselves. Treat their answers as the evidence base, while gently probing for the gap
  between intention and behavior.

When collection is complete, you should have a paraphrased, de-identified set of
behavioral patterns ready to be synthesized into the diagnostic profile in Step 2.
