---
name: my-llm-wiki
description: "Provides access to the user's personal wiki, including notes, research, project documentation, decisions, and archived knowledge. Use this skill whenever the user wants to: ingest a new source into the wiki, find answers from the existing wiki, perform a health check of the wiki"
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
    ├── tag.md            # The tag vocabulary file
    ├── log.md            # ACTIVE log for the current quarter (newest-first)
    └── logs/             # Archived quarterly logs (log-YYYY-qN.md)
```

## Workflow — Every Session (CRITICAL)

### Orientation

Always orient yourself before any operation:

0. **Locate the wiki** — resolve `WIKI_PATH`; if unset, default to
   current directory. If it's unsatisfieid, ask the user for 
   the path before anything else — never guess or operate on 
   an empty directory.
1. **Read `SCHEMA.md`** (this skill's root, not the vault) — the page
   format contract: frontmatter, tags, aliases, coverage, structure.
   It is always present; do not infer conventions when it answers 
   the question.
2. **Read `references/writing-style.md`** (this skill's root, not the vault)
   — in full, every session. It is the *acceptance checklist* for any page
   you write.
3. **Read `./wiki/tag.md`** - know the tags taxonomy.
4. **Read `./wiki/index.md`** — what pages exist and their
   summaries.
5. **Scan recent `./wiki/log.md`** — last 20–30 entries for
   recent activity. (Historical quarters: `./wiki/logs/`.)
   Insert a new record at the TOP of the body, immediately after 
   the frontmatter closing `---`, adjacent to other same-day 
   entries — never append at the file end. Read the existing entry 
   order before picking the insertion point.

### Present your ideas and thoughts

Before creating a new page or rewriting/restructuring an existing
one, present the outline and **wait for the user's explicit
approval** — no body text, no source capture, no index/log entry
before the user says go.

Present exactly these three parts, in this order:

1. **The source's own section arrangement.** Its headings in its own
   words, one clause each on what that section delivers. The user
   compares your outline against this; without it, a page that merely
   re-shells the source's order looks identical to a synthesis.
2. **The proposed structure.** Headings as a nested tree, each with the
   question that section answers. For each heading, use a bullet list
   to tell the user what you're gonna to write.
3. **The mapping and the chain.** Which source sections feed which page
   section, what got merged, split, or dropped, and why. Prove to the user
   that why your proposal is better and logically coherent.

### Writing and Polishing

Write the body only after approval. Afterwards, use the `humanizer` skill to
remove AI slops, then re-read the page once against
`references/writing-style.md`.

## Workflow Router — Load What You Need

This skill is split for progressive disclosure. SKILL.md is the
router; load the matching reference for your task.

| Task | Load |
|:-----|:-----|
| Digest a paper | `workflow/paper.md` |
| Digest a book | `workflow/book.md` |
| Ingest / Query | `references/operations.md` |
| Wiki-wide link audit | `python3 references/audit.py --vault <vault>`  |

**After any page write: run the health check** (load
`references/health-check.md`) — don't wait to be asked. Expect
failures on first pass; fix → re-check until all pages pass.

## Non-Negotiable Rules

- **Never modify files in `sources/`** — immutable raw material. When a
  source contains outdated or inaccurate facts, write the **verified facts**
  into the wiki page directly — do NOT add meta-commentary critiquing the
  source inside the wiki body (flag source flaws in the chat reply instead).
- **Always update index.md and log.md** — the navigational
  backbone. Log entries are newest-first (top of body, after
  frontmatter)
- **Every page satisfies `SCHEMA.md`** — frontmatter fields, 
  self-identifying aliases, coverage indicators, inline footnotes,
  no footer sections. `audit.py` enforces the citation half.
- Spot any violations when touching exist wiki pages. Suggest improvements
  with rationale.

## Pitfalls
- **`create overwrite` is destructive and whole-file** — always
  `read` immediately before (keep the pre-image in context) and
  re-read after. `obsidian history` / `history:restore` is the
  backup of last resort.
- **Single-quote `content` values** — double quotes expose `$`,
  backticks, and history expansion; newlines go in as literal
  `\n` (CLI-interpreted), embedded `'` as `'\''`.
- **CLI `content=` interprets `\t`/`\n` escape sequences — LaTeX
  gets corrupted** — verified 2026-09-19: `r_{\text{KL}}` landed
  as `r_{<TAB>ext{KL}}` (`\t` → TAB); `\theta` → `<TAB>heta`.
  Only `\n` and `\t` are interpreted (table pipe `\|` survives
  literally), but any content containing backslash sequences —
  LaTeX like `\text`, `\theta`, `\nabla`, `\neq` — is unsafe.
  Use the file-tool fallback (`write` for new pages, `edit` for
  surgical changes) whenever body content contains backslashes;
  reserve CLI `content=` for frontmatter-only or backslash-free
  text (log.md one-liners).
- **Prefer `path=` over `file=`** — `file=` resolves like a
  wikilink and is ambiguous with duplicate basenames; `path=` is
  exact, vault-root-relative (prepend the session REL prefix from
  SKILL.md vault resolution).
- **`property:set` appends NEW keys at the end of frontmatter**
  (existing keys update in place) — order-sensitive fields
  (`tags`, `aliases`, book-template ordering) must be written in
  the `create` content, not patched in afterwards. Lists come out
  as block YAML, numbers stay scalars.
- **`prepend` lands directly after the frontmatter closing `---`**
  — verified; in log.md this is ABOVE the `> 历史日志` nav line
  (accepted)
- **CLI needs Obsidian running** — probe `obsidian vault` at
  session start; on failure switch to file tools for the whole
  session (no per-command retrying).
- **Pass `vault="<name>"` explicitly on every command** — the
  default "most recently focused vault" changes under you; pin
  the wiki vault resolved at session start.
