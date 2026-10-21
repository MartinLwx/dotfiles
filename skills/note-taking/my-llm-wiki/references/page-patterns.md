# Page Patterns

## Outline Approval Gate (MANDATORY)

Before creating a new page or rewriting/restructuring an existing
one, present the page outline and **wait for the user's explicit
approval** before writing any content:

- **Frontmatter**: title, tags, aliases, planned `source_cnt`
  , summary.
- **Section skeleton**: every `##`/`###` heading in order, each
  with its planned `[coverage: level -- N]` tag and the
  footnote(s) it will cite; state N as planned unique sources.
- **Source→footnote mapping**: which source gets which `[^N]`
  number, so one-number-per-source holds from the start.
- **Cross-links**: planned `[[wikilinks]]`

The approved outline is the contract — deviations discovered
while writing (e.g. a section needs an extra source) must be
re-confirmed with the user before proceeding.

## Entity Pages

One page per persistent entity: books, projects, products,
people, platforms.

Include:
- Overview / what it is
- Key facts and dates
- Relationships to other entities ([[wikilinks]])

**Single blog posts / web articles do NOT need entity pages.**
The source file in `sources/blogs/` is the reference; wiki pages
cite it via `[^1]: [[source-filename]]`. Entity pages are for
durable entities only.

## Concept Pages

One page per concept or topic. Include:
- Definition / explanation
- Current knowledge state
- Open questions or debates
- Related concepts ([[wikilinks]])

### Multi-Language Implementations: Hub + Per-Language Pages

When a design pattern or concept has distinct implementations
across multiple languages, split into:

1. **Language-agnostic hub** (e.g., `visitor-pattern`) — the
   concept definition, core motivation, pattern structure, and a
   paradigm comparison table (e.g., OOP vs Rust). Links to each
   language-specific page.
2. **Per-language implementation pages** (e.g.,
   `rust-visitor-pattern`, `python-visitor-pattern`) — code
   examples, API details, language-specific caveats.

**When to split**: the user says implementations differ enough
to warrant separate pages, OR the hub would exceed ~200 lines.

**Migration**: when an existing language-specific page should
become language-agnostic, move the code to a new
`<lang>-<concept>` page and rewrite the original as the hub.

**Cross-linking**: hub links to each implementation; each
implementation links back to the hub AND to its source entity.
The hub is the primary wikilink target from other pages.

### Embedded Paradigm-Comparison Tables

When a concept differs fundamentally between paradigms (OOP vs
FP, language A vs language B), include a comparison table
**within the concept page** — this is one concept, not ≥2 being
compared.

Table structure: rows = comparison dimensions, columns = the
paradigms, followed by a root-cause explanation subsection.

This is distinct from synthesis comparison tables (which compare
different concepts).

## Synthesis Pages

Comparative analyses of ≥2 entities/concepts. Create in
`wiki/synthesis/` when the primary mode is relational, not
definitional.

Include:
- What is being compared and why
- Comparison dimensions (table format preferred)
- Verdict or synthesis
- Sources

**Two comparison modes** — pick by whether "which one should I
use?" is a meaningful question for the compared items:

1. **选型对比** (competing alternatives — tools, techniques,
   research routes): a per-dimension winner is meaningful; use
   the SCHEMA 👑 winner-summary convention.
2. **概念辨析** (non-competing distinction, e.g. MLOps vs
   AIOps): the items are complementary or orthogonal, not
   options, so a per-row winner is meaningless — NO 👑 and no
   winner summary; the verdict section states the relationship
   instead (layered architecture, division of labor). Table
   structure (emoji-prefixed dimension rows) is shared with
   选型对比; see SCHEMA.md "Synthesis Comparison Tables".

**Self-test**: if you removed the comparison tables, would the
page still coherently explain a single concept? If NO → it's
synthesis, not concept.

**Current State: one paragraph per source, time-first,
chronological (2026-09-10, user rule)** — in a synthesis page's
`## Current State`, unify ALL claims from the SAME source into
ONE prose paragraph (NOT bullets) that opens with that source's
evidence time: 「2026 年 02 月，GLiNER-2 推出了，……」; sort
paragraphs chronologically — earliest first, newest last. No
展望/未来方向 padding. Papers → publication time;
blogs/industry reports → publish time. Ask the user when a date
is uncertain. See `research-page-template.md` for the full rule.

### Tutorial-Digest Synthesis Pages

When a single tutorial covers multiple distinct techniques,
create one synthesis overview + one concept page per technique:

1. **Synthesis page** (`<topic>-techniques`) — comparison table
   of all techniques using SCHEMA emoji conventions (👑/✅/❌/🟡),
   each row a dimension, each column a technique.
2. **Concept pages** — one per technique, with annotated code.
3. Cross-link all pages via inline wikilinks.

### Cookbook-Style Synthesis Pages

For CLI tools, libraries, and frameworks:

1. **Code + shell output pairing is mandatory** — every code
   example must be immediately followed by the corresponding
   `--help` or runtime shell output.
2. **Error demonstrations** — include shell output for invalid
   input (the `❌ error:` lines).
3. **Behavioral details in callouts** for non-obvious behaviors.
4. **Keep it scannable** — every section findable by scanning
   headers.
5. **Conciseness over tutorial prose** — the source file has the
   narrative; the cookbook page is for lookup.

### Research Synthesis Pages

For paper surveys, create `research-<topic>.md` synthesis pages.
Load `references/research-page-template.md` for the full anatomy.
Key rules: 3–5 research lines with distinct core ideas and
representative works; comparison table uses SCHEMA emoji
conventions.

**Explicit timeliness note** — a survey's search window bounds
the validity of every stat it reports. On each affected page:

1. State the coverage window up front (e.g. "检索窗口 2018.1–
   2024.3，58 篇主研究").
2. Label survey statistics as historical baseline, NOT current
   SOTA — especially LLM usage distributions and accuracy numbers.
3. Bridge to newer wiki content: if existing pages cite work that
   postdates the survey, say so — the newer work realizes the
   survey's under-explored directions.

Use a `> [!NOTE]` callout at the top of the survey-derived
section and a dedicated `## 时效性说明` section on single-source
pages.

**Never copy the paper's reference numbers** — survey citations
like "Yang et al. [114]" are dangling noise in the wiki (the
paper's bibliography is usually absent from the markdown
conversion) and collide visually with `[^N]` wiki footnotes.
Strip `[N]` / `[N, M]` tokens entirely; keep author names where
they add identity ("Du et al. 提出三阶段知识级 RAG"). After a
regex strip, remove leftover spaces before Chinese punctuation
(`\s+([，。；：、！？）])`) and between two CJK chars, skipping
table rows to preserve alignment padding.

### Obsidian Kanban / Canvas Base Files

Base files (`.base` extension) in `wiki/base/` are read-only
views aggregating pages by tag. For `.base` file syntax
(filters, properties, views, formulas), load the
`obsidian-bases` skill — this section only records
wiki-specific conventions. Read board results with
`obsidian base:query file=<base>` — never edit the `.base` file
itself.

Create a dedicated grouping tag and add it to every page in the
board. Reference existing boards before creating new ones.

**Creation is two-step** — the `.base` file alone silently shows
empty columns with no warning:

1. Create the `.base` file with `filters`, `properties`, and
   `views`.
2. Populate entity pages — every `property` key declared in the
   `.base` file's `properties` block MUST be added as a
   frontmatter field on every page carrying the base-filter tag.

Example: `courses.base` declares `institution`, `instructor`,
`semester` → each course entity page gets:

```yaml
institution: CMU
instructor: Zhihao Jia
semester: 2025 Fall
```

**Pitfall**: creating only the `.base` file without backfilling
entity page frontmatter. Always verify by checking at least one
tagged page has all declared properties.

**Pitfall: base-filter tags are page-type tags** — a `.base`
board's filter tag must appear ONLY on pages of the matching
type (entity for `Python软件包`/`rust-crate`; concept for
`algorithm`/`python-feature`). Concept pages dissecting a
library's internals (e.g. `altair-chart`, `altair-encoding`)
must carry ONLY the functional tag (`软件包/可视化`) — adding the
entity-type base-filter tag (`Python软件包`) silently pollutes
the board. Before tagging a new page, ask:"would the board that filters on this tag want this page?" — if
not, drop the tag.
