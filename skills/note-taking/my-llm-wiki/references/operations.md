## Ingest

When the user provides a source (URL, file, paste):

0. **Check if source already captured** — before fetching:
   `obsidian files folder=sources/<subdir>` + name match, and
   `obsidian search query=<topic> path=sources` for full text.
   Broad patterns (`*topic*`), not exact filenames.
1. **Capture the source** to the appropriate `sources/`
   subdirectory — this one-time write uses file tools (see the
   SKILL.md guardrail: `sources/` is otherwise CLI-read-only).
   - URL → `defuddle parse <url> --md`.
   - PDF → `defuddle parse <url> --md`
   - Pasted text → save directly.
   - Name descriptively: `sources/blogs/author-topic-year.md`.
2. **Discuss takeaways** with the user.
3. **Present the modification plan before any write** — for
   every **new page or full rewrite/restructure**, present the
   page **outline** (frontmatter fields; complete section
   skeleton with planned coverage tags and the source→footnote
   mapping; planned cross-links) and **WAIT for explicit user
   approval** before writing. Enrichment of existing pages: list
   the pages to touch and their intended changes; single small
   edits need only a one-line plan. Never write unannounced.
4. **Check what already exists** in the wiki — `obsidian search`
   for keyword hits, `obsidian read` the candidates.
5. **Write or update wiki pages** — one source can trigger
   updates across 5–15 pages. New pages: `create`; body updates:
   `read` → `overwrite` (whole-file, SKILL.md body-edit
   discipline); frontmatter: `property:set`.
6. **Run health check** on all created/modified pages (don't wait
   to be asked) — load `health-check.md`.
7. **Update index.md and log.md** — log entries via
   `obsidian prepend path=wiki/log.md`; index entries go at
   section end (mid-file) → `read` → `create overwrite`.
8. **Report what changed**.

## Query

When the user asks a question about the wiki's domain:

1. Read `./wiki/index.md` and identify the 1–3 most relevant
   pages.
2. Read the relevant pages.
3. Synthesize an answer with proper citations.
4. File substantial answers back to `./wiki/synthesis/`.
5. Update `./wiki/log.md` and `./wiki/index.md` if filed.

Use coverage indicators effectively:

- `[coverage: high]` — trust this section, skip raw sources.
- `[coverage: medium]` — good overview, check raw sources for
  granular questions.
- `[coverage: low]` — read the raw sources directly.
