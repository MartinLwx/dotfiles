# Health Check

Run on every page created or modified in a session. `references/audit.py`
carries the text-level rules; the rules themselves are defined in the
skill's `SCHEMA.md` (`YAML Frontmatter`, `Coverage Indicator`, `Conventions`).
This file is the procedure, not the spec.

**Expect failures on first pass.** Fix → re-check until all pages pass.

```bash
python3 <skill>/references/audit.py <page.md> [more.md ...]
```

## What the script checks

- Per-section `N` equals the number of *unique* source documents cited in
  that section (footnote references collapse to sources; anchors
  `[[doc#a]]` / `[[doc#b]]` are one source).
- Coverage level matches the band: `high` N ≥ 5, `medium` 2 ≤ N ≤ 4,
  `low` 0 ≤ N ≤ 1. A footnote-free section must read `low -- 0 sources`.
- `source_cnt` equals the number of unique `[[Source]]` definitions.
- Every inline `[^N]` has a definition and every definition is cited —
  checked in both directions, so neither orphan nor phantom notes pass.
- Leaf-section shape: citations inline, coverage indicator on the heading,
  no `[^N]` on heading lines.
- Nested list indentation is a multiple of 4.

Common mis-computation, for when a section is flagged but looks right:

- Counting footnote *references* instead of unique sources — `[^1]`, `[^2]`,
  `[^3]` all pointing at one document is N=1.
- Marking a table- or list-only section with N>0 while the lead-in sentence
  carries no footnote.
- Trusting a guessed N. Count unique footnote→source mappings.

## What the script cannot see

Check these by hand for every page you touched:

- No footer sections (`## 相关页面` / `## See also`)
- Aliases are self-identifying and duplicate-free across the wiki
- Claims are cited in the rigjt place: source-derived content carries
  `[^N]`, background knowledge does not.
- The page type's mandatory sections are present.

## Orphan source documents

```bash
obsidian orphans | rg "^sources/.*"
```

Delete with `obsidian delete path=path/to/file` AFTER user confirmation.

## CLI link-graph checks (after any write)

```bash
obsidian unresolved                      # every [[wikilink]] must resolve
obsidian deadends                        # 0 outbound links → dead end
obsidian backlinks counts file=<page>    # confirm the inbound side landed
obsidian property:read name=source_cnt path=<page>
```

`unresolved` also surfaces dead links introduced by renaming or deleting
wiki pages — after moving a page out of the vault, grep for its wikilinks.

## Recompute procedure

When a new source enriches an existing page:

1. Add the inline `[^N]`, the page-bottom definition, and bump `source_cnt`.
2. Recompute coverage on every affected section — a child `###` gaining a
   citation also raises the N accumulated on its parent `##`.
3. Re-run the script after all fixes; do not stop at the first green run if
   more pages were touched afterwards.
