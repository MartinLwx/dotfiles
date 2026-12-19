# Health Check

`references/audit.py` owns every mechanical rule: each check is a function
whose docstring states the invariant and carries a passing and a failing
example (`python3 audit.py --selftest` runs them). What follows is what the
code cannot see.

```bash
python3 <skill>/references/audit.py <page.md> [more.md ...]   # pages you touched
python3 <skill>/references/audit.py --vault .                 # whole vault
```

Both exit non-zero while anything is flagged. Expect failures on the first
pass — fix, re-run.

## Only a reader can verify

- **Citation placement** — source-derived sentences carry `[^N]`,
  background knowledge stays uncited. The script counts numbers, not sense.
- **Table mode** — selection (👑 per row + winner summary) vs distinction
  (relationship verdict, no 👑); and whether the emoji are honest.
- **Structure** — one question per section, `##` grouping, whether the
  page should split.
- **Mandatory sections per page type** — entity / concept / synthesis
  shapes are prose in SCHEMA.
- **Subject-only voice (no source meta-talk)** — scan every callout and
  paragraph for commentary about the source itself ("读旧文献时…", "某论文
  沿用旧数据…") or unsolicited "顺带补充" detours; delete them or move
  source critiques to the chat reply. Verify `[!warning]` callouts sit
  immediately under headings and describe traps in the *subject*, not the
  *source*.

## Orphan sweep

`--vault` ends with the files nothing links to. Ask the user file by file
before `obsidian delete`; never delete a source on your own judgement — a
clipping may be waiting for a digest.

## Adding a citation

Add the inline `[^N]` and the page-bottom definition, bump `source_cnt`,
then re-run: every declared N the script reports needs a new number,
including the parents the counts roll up into.
