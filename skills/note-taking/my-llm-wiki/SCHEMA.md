# INDEX.md template

Place each wiki page in its corresponding section using the following format:

```
- [[wiki-page]] - one-line description
```

Each entry is one line, ≤ 50 characters total (including the
`- [[page]] - ` prefix).

# Log.md template

**One line per entry**: format `- YYYY-MM-DD | 基于 [[source]] 创建 [[a]]、[[b]]`.
Record ONLY the date, the source(s), and the page names created or updated 
(as wikilinks; multiple sources/pages stay on the same line, separated by 、).
NEVER expand what each page contains

Rotate the log **by quarter**: `./wiki/log.md` is the ACTIVE log for the current 
quarter; archived quarters live in `./wiki/logs/log-YYYY-qN.md` (e.g., `log-2026-q2.md`).

**Trigger (calendar)**: when writing the FIRST entry dated in a new quarter, archive 
first — move the current `log.md` body into `wiki/logs/log-YYYY-qN.md` (frontmatter: 
`title: LOG YYYY QN`, `created_at` = that quarter's first entry date, `modified_at` =
archive day), reset `log.md` to frontmatter + nav line, then write the new entry.

# SCHEMA — Page Format Contract
## YAML Frontmatter

Every page MUST carry frontmatter with at least the following fields:

```
---
title: Human-readable title
tags: []
aliases: []
source_cnt: the count of the quoted source in ./sources in this page
summary: one-line summary of this wiki page
created_at: YYYY-MM-DD
modified_at: YYYY-MM-DD
---
```

| Field | Type | Constraint |
|:--|:--|:--|
| `title` | string | Human-readable; the user's language is fine |
| `tags` | list | See `Tag Taxonomy`; no spaces inside a tag |
| `aliases` | list | See `Aliases`; `[]` when empty |
| `source_cnt` | int | **= count of unique sources across the page-bottom `[^N]: [[Source]]` definitions**, not the number of references |
| `summary` | string | ≤ 20 characters (spaces excluded); details belong in the body |
| `created_at` / `modified_at` | date | `YYYY-MM-DD` |


STRICT constraints:

- `source_cnt` MUST equal the number of *unique sources (i.e., unique
  footnote entries)* used across the entire page.
- If two footnotes reference the same [[Note Title]], they MUST be counted
  once.
- `source_cnt` MUST be *derived from actual citations*, NOT estimated.
- If `source_cnt` does not match the actual citations → the page is INVALID.

Write fields with `obsidian property:set` (existing keys update in place) or
include them in the `create` content. `property:set` appends NEW keys at the
end — order-sensitive fields go in `create`.

### Aliases

An alias should be specific enough that the user can type some keywords
and find ONLY related pages.

For example, We have a page describing the unique `ASOF JOIN` in DuckDB

- ✅ `DuckDB ASOF Join` (specific and descriptive)
- ❌ `ASOF JOIN` (too general, what if other DBMS has asof join too?)
- ❌ `JOIN` (too general, JOIN is the superset of ASOF JOIN)
- ❌ `SQL Clause` (too general, JOIN is one kind of the sql clauases)
- ❌ `cat` (totally irreverent)

Also:

- **Special characters must be fully double-quoted** — YAML plain scalars
  cannot start with reserved indicators (`@`, backtick), so wrap such
  aliases entirely: `aliases: [Typer callback, "@app.callback"]`. An
  unquoted `@app.callback` in a flow sequence is invalid YAML and breaks
  alias parsing in Obsidian.
- **No case-duplicate aliases** — `"Rust Closures"` and `"rust closures"`
  on one page produce duplicate Quick Search hits. Keep one spelling (the
  canonical one: proper noun > Title Case > lowercase).
- **No cross-page duplicates** — the same alias string may not appear on
  two pages; that *is* ambiguity.

### Tag Taxonomy

Every page carries **exactly 2 type of tags**, no more:

1. **Base-filter tag** — powers Obsidian `.base` file `file.hasTag()`
   filters. Examples: `rust-crate`, `rust-trait`, `python-feature`.
   This may be empty if the page won't be related to a `.base` file.
2. **Functional category tag** — nested `domain/subcategory` format.

**Forbidden**: broad standalone tags like `rust`, `python`, `sql`, `logging`,
`security` — too wide, create noise.

Tags must come from the `tag.md` file.

When a sub-category under an existing domain outgrows its parent and
warrants its own top-level domain:

1. Add the new domain row to the vocabulary table.
2. Remove the sub-category from the old domain's row.
3. Migrate all affected pages' functional category tags.
4. Check if any entity pages need new frontmatter fields for the new
   domain's base file.

## Coverage Indicator

Coverage tags indicate the reliability of each section.

- [coverage: high -- N sources] ($N \ge 5$)
- [coverage: medium -- N sources] ($2 \le N \le 4$)
- [coverage: low -- N sources] ($0 \le N \le 1$)

A source is defined as a *unique source document* referenced in a section.
Multiple footnote references to the same source document (e.g., [^1] and
[^2] both pointing to [[same-doc]]) MUST be counted once. Different
sections/anchors of the same document (e.g., [[doc#section-a]] and
[[doc#section-b]]) count as the SAME source.

`1 source` and `1 sources` are both accepted spellings; the number, not the
plural, is checked.

### Coverage–Citation Consistency (STRICT)

For every section:

- The N in [coverage: ... -- N sources] MUST equal the number of *unique
  source documents* referenced in that section.
- A section with **no footnotes MUST use**: `[coverage: low -- 0 sources]`
- It is STRICTLY FORBIDDEN to:
    - Write a coverage tag without any footnotes
    - Report an incorrect N
    - Use footnotes without defining them

Any violation makes the page *INVALID*.

### Mandatory Citation Rule

- Any section containing *factual statements, definitions, or claims* MUST
  include **at least one footnote**.
- **Citation scope** — `[^N]` only on source-derived or reasonably inferred
  content. Do NOT attach `[^N]` to background knowledge the source never
  mentions. Background knowledge is welcome — just don't pretend the source
  provided it.
- **One footnote number per unique source** — a single-source page uses
  `[^1]` throughout, never `[^2]` pointing at the same document.

### Section Structure Constraints (MANDATORY)

> [!NOTE]
> A leaf section is a section that has no child subsections.
> In other words, if a heading does not contain any lower-level headings beneath it, it is a leaf section.

Each leaf section MUST follow this structure:

```
### Section Name [coverage: ... -- N sources]

Content with inline citations (single sources).[^1]
Content with inline citations (multiple sources).[^2][^3]
```

- All citations MUST use inline footnotes (e.g., [^1], [^2]) within the
  content.
- Footnotes MUST NOT be omitted.
- Coverage N MUST equal the number of *unique source documents referenced in
  this section*.
- **Standalone `[^N]` lines are FORBIDDEN** — footnotes go at the end of a
  sentence or paragraph, never floating alone between elements.
- **`[^N]` on heading lines is FORBIDDEN** — the coverage indicator belongs
  on the heading; footnote refs do not.
- **`[^N]` inside table cells is FORBIDDEN** — Markdown cannot render them
  there. Put one on the lead-in sentence right above the table, or on the
  first list item.
- **Every inline `[^N]` needs a definition; every definition must be cited
  inline** — check both directions independently.
- Parent sections must also carry a coverage indicator, whose N is the 
  union of unique sources across the entire subtree.

### Generation Order Constraint (MANDATORY)

When writing each section, you MUST follow this order:

1. Select the set of sources used in this section
2. Assign footnote identifiers (e.g., [^1], [^2])
3. Write content with inline citations
4. Compute the number of unique source documents
5. Set N in [coverage: ... -- N sources] accordingly

Do NOT guess N.

## Wikilink
- **Every page links out at least once**
- **No alias if it is in tables** — bare `[[page]]` only;
  `[[page|display]]` breaks table layout. Aliased links are fine elsewhere.
- **No wikilinks inside code blocks** — they don't render.

## Footer
- **No footer sections** — never `## 相关页面` / `## 相关概念` / `## See
  also`. Links go inline at the point of mention.

## Comparison Tables

The comparison tables come in two modes. Pick by the relationship
between the compared items:

1. **Selection comparison (competing alternatives)** — items are
   interchangeable options (tools, techniques, routes); a per-dimension
   winner is meaningful. Include a **winner summary**
   (`#### 👑 各维度最优`) below the table.
2. **Concept distinction (non-competing)** — items are NOT interchangeable 
   (e.g. MLOps vs AIOps: complementary disciplines, not options); a per-row 
   winner is meaningless. NO 👑 and no winner summary — end with a 
   relationship/verdict section (layered architecture, division of labor
   , how they compose) instead.

**Table Structure** (both modes):

- Each row = a comparison dimension, prefixed with a topical emoji
- Each column = an approach/solution (selection) or a concept being
  distinguished (distinction); combined columns center-aligned (`:---:`)

**Emoji Convention** (👑 is selection-mode only):

| Role | Emoji |
|------|------|
| Best per row (exactly one per row) | 👑 |
| Present / Capable | ✅ |
| Absent / Incapable | ❌ |
| Partial / Emerging | 🟡 |
| Inherited from components | — |

**Footnote Rules for Tables**:

- NEVER put `[^N]` inside table cells or rows — Markdown tables cannot carry
  footnotes; put the footnote on a lead-in sentence right above the table.
- Facts in the table trace to the lead-in footnote; content added from
  background knowledge stays uncited
- Prefer a single shared footnote when all facts come from one source

# Page Structure

- **Sibling content groups under a parent section**: when ≥3
  sibling `##` sections exist and they have something in common
  , layer them as one `##` parent + `###` children. Child headings 
  use colon + subtitle — they highlight the point better than 
  a bare strategy name
- **Logic chain over source order**: organize by progression
  (e.g., 现象→手段→后果→误区→根源)

# Conventions

- **filename**: kebab-case. Body text, headings, and callouts are written in
  the user's language; filenames and frontmatter keys stay English.
- **formula/equation**: LaTeX only — `$...$` inline, `$$...$$` block. Never
  Unicode math characters (∑, √, ≤, α); use LaTeX commands.
- **emphasis**: bold only — `**...**`. CJK prose has no italics; `*...*`
  reads as translation-ese.
- **nested list indentation**: 4 spaces per level, ordered and unordered
  alike.
- **quotation**: prefer callouts (`[!INFO]`, `[!NOTE]`, `[!WARNING]`,
  `[!ERROR]`, `[!QUOTE]`) over a bare `>`. Put the content on the line after
  the callout marker, and place gotcha callouts right under the section
  heading.
- **Keep pages scannable** — readable in 30 seconds; split over ~200 lines.
- The template markdown file can be found in `references/*-template.md`.
  Pick one if it fits.
