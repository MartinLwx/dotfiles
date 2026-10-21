---
name: my-llm-wiki
description: "Provides access to the user's personal wiki, including notes, research, project documentation, decisions, and archived knowledge. Use this skill whenever the user wants to: ingest a new source into the wiki, find answers from the existing wiki, perform a health check of the wiki, or apply recurring workflow patterns (book digest planning, base file population, re-digest, taxonomy promotion, survey digests)."
metadata:
  requires_tools: [read, bash, edit, write]
compatibility: |
  Primary interface: the `obsidian` CLI against the wiki's vault
  (requires Obsidian running). Optional CLIs: `defuddle` (web
  capture), `python3` (health-check audit script). When Obsidian
  is not running, vault operations degrade to file tools
  (read/write/edit) with identical semantics.
---

## Wiki Location

Set via `WIKI_PATH` environment variable. Defaults to current
directory. Raise warning if current'directory is not satisfied.

The wiki lives inside an Obsidian vault (plain markdown files — no
database). All vault operations go through the `obsidian` CLI; the
file tools (`read`/`write`/`edit`) are the FALLBACK, not the
default.

## Obsidian CLI — Primary Interface (CRITICAL)

Full command syntax: the `obsidian-cli` skill. Session-specific
rules:

### Session startup — resolve vault + path prefix (once, before Orientation)

1. **Probe**: `obsidian vault`. Not installed / no app running →
   CLI unavailable this session: use file tools for everything
   and say so once. Do not re-probe per command.
2. **Resolve the vault**: `WIKI_PATH` set → match against
   `obsidian vaults` paths; the vault whose root contains
   `WIKI_PATH` wins, and REL = `WIKI_PATH` relative to that root
   (usually empty — the vault root is normally the wiki repo).
   `WIKI_PATH` unset → the focused vault (`obsidian vault`) is
   the wiki vault and REL is empty (its root contains `wiki/` and
   `sources/`); warn if the cwd doesn't look like a wiki.
3. **Pin it**: pass `vault="<name>"` on EVERY command — the
   default "most recently focused vault" changes under you.
4. **Paths are vault-root-relative**: `path=wiki/entity/foo.md`;
   prepend REL when non-empty.

### Operation → command mapping

| Operation | Command |
|:----------|:--------|
| Read page / index / log | `read path=...` |
| Create a page | `create path=... content=... silent` |
| Body edit (whole-file rewrite) | `read` → transform → `create ... overwrite silent` |
| Frontmatter fields | `property:set` / `property:read` / `property:remove` |
| log.md entry (newest-first) | `prepend path=wiki/log.md content=...` |
| Tail append | `append` |
| Dedupe / locate content | `search` / `search:context` |
| Link-graph checks | `links` / `backlinks` / `orphans` / `deadends` / `unresolved` |
| Rename / move | `rename` / `move` — auto-update inbound wikilinks |
| Delete | `delete` — user confirmation first |
| Query a `.base` board | `base:query` |

### Body-edit discipline

The CLI has no surgical mid-file edit — body changes are always
`read` → transform → `create overwrite`. Therefore:

- **`read` immediately before every `overwrite`** (keep the
  pre-image in context for diff review + recovery) and re-read
  after to verify the landed content.
- **Single-quote `content` values**: newlines as literal `\n`,
  tabs as `\t` (CLI-interpreted), embedded `'` as `'\''`.
  Frontmatter via `property:set` avoids most escaping exposure.
- **Fallback to the `edit` tool** when the page exceeds ~300
  lines or a whole-file rewrite is risky; `write` is for
  capturing new `sources/` files only.

### Guardrails

- **`sources/` is CLI-read-only** — `read` / `search` / `files`
  only; never `create` / `append` / `delete` / `move` / `rename`
  with a `sources/...` target. Exception: the one-time capture of
  a NEW source file (defuddle output, douban metadata) as part of
  ingest.
- **`silent` on every non-interactive `create`** — don't yank the
  user's Obsidian focus.
- **`delete` needs prior user confirmation**; `permanent` only
  for files created within the same session (cleanup).

## Architecture

```
.
├── sources/              # Do not modify. Immutable raw materials.
│   ├── assets/           # Images, diagrams
│   ├── books/            # Book clippings
│   ├── blogs/            # Web articles, clippings
│   ├── documents/        # Official tool documentation
│   ├── papers/           # Academic papers
│   └── products/         # Product information
└── wiki/
    ├── base/             # Obsidian Kanban/Canvas .base files
    ├── entity/           # Specific instances: person, book, project...
    ├── concept/          # Abstract ideas: idea, phenomenon, framework
    ├── synthesis/        # Comparative analyses of ≥2 entities
    ├── index.md          # Sectioned content catalog
    ├── tags.md           # The tag vocabulary file
    ├── log.md            # ACTIVE log for the current quarter (newest-first)
    └── logs/             # Archived quarterly logs (log-YYYY-qN.md)
```

## Orientation — Every Session (CRITICAL)

Always orient yourself before any operation:

0. **Locate the wiki** — resolve `WIKI_PATH`; if unset, default to
   current directory. If it's unsatisfieid, ask the user for 
   the path before anything else — never guess or operate on 
   an empty directory.
1. **Read `SCHEMA.md`** (this skill's root, not the vault) — the page
   format contract: frontmatter, tags, aliases, coverage, structure.
   It is always present; do not infer conventions when it answers 
   the question.
2. **Read `./wiki/tag.md`** - know the tags taxonomy.
3. **Read `./wiki/index.md`** — what pages exist and their
   summaries.
4. **Scan recent `./wiki/log.md`** — last 20–30 entries for
   recent activity. (Historical quarters: `./wiki/logs/`.)

Only after orientation should you ingest, query, or lint. This
prevents duplicate pages, missing cross-references, schema
contradictions, and repeated work.

## Workflow Router — Load What You Need

This skill is split for progressive disclosure. SKILL.md is the
router; load the matching reference for your task. Most sessions
need 1–2 references, not the whole skill.

| Task | Load |
|:-----|:-----|
| Page format contract: frontmatter / tags / aliases / coverage / structure / typography | `SCHEMA.md` |
| Ingest a source / re-digest / query / paper notes | `references/operations.md` |
| 开始 digest 一本书 (book clippings) | `references/book-digest.md` |
| Health check after any write | `references/health-check.md` |
| Plan page structure / page anatomy | `references/page-patterns.md` |
| Split a page over ~200 lines | `references/splitting-pages.md` |
| Write body text / Chinese style | `references/writing-style.md` |
| Debug a patch or tooling failure | `references/pitfalls.md` |
| Create / edit an Obsidian `.base` file | `obsidian-bases` skill (external) |
| Obsidian CLI command syntax / flags | `obsidian-cli` skill (external) |

**After any page write: run the health check** (load
`references/health-check.md`) — don't wait to be asked. Expect
failures on first pass; fix → re-check until all pages pass.

## Non-Negotiable Rules

- **Never modify files in `sources/`** — immutable raw material;
  corrections go in wiki pages.
- **Always update index.md and log.md** — the navigational
  backbone. Log entries are newest-first (top of body, after
  frontmatter) and strictly ONE line each:
  `- YYYY-MM-DD | 基于 [[source]] 创建 [[page]]、[[page]]` — date,
  source(s), page names; never expand page contents (see
  `references/operations.md` log.md conventions). New index
  entries are inserted at the end of their section.
- **Every page satisfies `SCHEMA.md`** — frontmatter fields, exactly 2
  tags, self-identifying aliases, coverage indicators, inline footnotes,
  no footer sections. `audit.py` enforces the citation half.
- **Outline approval before any page write** — creating a new
  page or rewriting/restructuring an existing one requires
  presenting the page outline first (frontmatter fields; complete
  section skeleton with planned coverage tags and the
  source→footnote mapping; planned cross-links) and **waiting for
  explicit user approval**. No write until approved. Small
  additive edits still need a one-line plan before writing —
  never write unannounced.
- **Ask before mass-updating** — confirm scope if an ingest would
  touch 10+ existing pages.
- Spot any violations when touching exist wiki pages. Suggest improvements
  with rationale.

## References

Supporting files, loaded on demand:

| File | Purpose |
|:-----|:--------|
| `SCHEMA.md` | **Format contract** — frontmatter, aliases, tags + vocabulary, coverage/citation semantics, structure invariants, typography, table conventions |
| `operations.md` | Ingest / re-digest / query / paper notes + log.md conventions |
| `book-digest.md` | Full book-digest workflow (plan-first, naming, hierarchy, douban, vendor-viewpoint) |
| `health-check.md` | Audit script usage, CLI link-graph checks, false positives, coverage recompute |
| `page-patterns.md` | Page anatomy per type + outline gate |
| `splitting-pages.md` | Hub + sub-page split workflow |
| `writing-style.md` | Synthesize-don't-translate, translation-ese, annotation, examples |
| `pitfalls.md` | Canonical tooling/discipline checklist |
| `book-entity-template.md` | Book entity page template |
| `research-page-template.md` | Research synthesis page anatomy |
