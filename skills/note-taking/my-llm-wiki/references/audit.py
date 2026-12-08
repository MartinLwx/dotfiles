"""Deterministic checks for LLMWiki pages and the vault link graph.

    python3 audit.py <page.md> [more.md ...]        # page checks on given pages
    python3 audit.py --vault [root] [--all] [--no-base]
    python3 audit.py --selftest                     # run the docstring tests

Shape of the program, in the order it runs:

1. **Parse** (`parse_page`, `build_vault`) turns markdown into immutable
   `Page` / `Vault` values. Parsing is pure: it takes lines, never paths.
2. **Check** — every rule is one function `(Ctx) -> list[Issue]` whose
   docstring states the invariant and carries doctests for a passing and a
   failing input. `PAGE_CHECKS` encode SCHEMA and run on `wiki/` pages only;
   `VAULT_CHECKS` read the whole graph and run once. Nothing mutates state,
   nothing writes.
3. **Report** (`render_*`) is the only place that knows about layout.

`Ctx` carries both the page under inspection and the vault it lives in, so
a check that needs neighbours (does `[[target]]` resolve?) reads `ctx.vault`
instead of touching the filesystem. `run` / `run_vault` build a Ctx from
literal lines, which is what the doctests use.

Vault parsing needs no Obsidian. `.base` membership is the one thing we
cannot compute offline, so `load_vault` shells out to the `obsidian` CLI and
records the outcome in `Vault.base_status` for `base_members_available`.
"""

import doctest
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Sequence

# --------------------------------------------------------------------------
# Patterns
# --------------------------------------------------------------------------

FENCE = re.compile(r"^\s*(```|~~~)")
COVERAGE = re.compile(r"\[coverage:\s*(high|medium|low)\s*--\s*(\d+)\s*sources?\]")
FOOTNOTE_DEF = re.compile(r"^\[\^(\d+)\]:\s*\[\[(.+?)\]\]")
INLINE_REF = re.compile(r"\[\^(\d+)\]")
LIST_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+")
HEADING = re.compile(r"^(#{2,3})\s+(.*)")
WIKILINK = re.compile(r"(!?)\[\[([^\]]+)\]\]")
MD_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
INLINE_CODE = re.compile(r"`[^`\n]*`")
REMOTE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)
FOOTER_HEADING = re.compile(r"^#{2,3}\s+(相关页面|相关概念|See also)\b.*$", re.I)
FM_KEY = re.compile(r"^([A-Za-z_][\w]*):\s*(.*)$")
FM_ITEM = re.compile(r"^\s+-\s*")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")

REQUIRED_FM = (
    "title",
    "tags",
    "aliases",
    "source_cnt",
    "summary",
    "created_at",
    "modified_at",
)
ASSET_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
SKIP_DIRS = {".git", ".obsidian", ".trash", ".agents", "__pycache__", ".mypy_cache"}
DEFAULT_SCOPE = ("wiki/", "sources/")
#: Consumed by this skill through an absolute path, never through a wikilink.
ORPHAN_WHITELIST = frozenset({"wiki/tag.md"})
#: Append-only history: a dead link there records a rename, it is not a bug.
LOG_PREFIXES = ("wiki/log.md", "wiki/logs/")


# --------------------------------------------------------------------------
# Values
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Issue:
    """One violated rule. `line == 0` means the whole file is the subject."""

    message: str
    path: str = ""
    line: int = 0

    def __str__(self) -> str:
        if self.path and self.line:
            return f"{self.path}:{self.line}  {self.message}"
        if self.path:
            return f"{self.path}  {self.message}".strip()
        if self.line:
            return f"line {self.line}: {self.message}"
        return self.message


@dataclass(frozen=True)
class Section:
    """A `##`/`###` heading and the citations that count towards it."""

    level: int
    line: int
    title: str
    coverage: tuple[str, int] | None
    refs: frozenset[str]
    clipped: bool = False


@dataclass(frozen=True)
class Page:
    """A markdown file, parsed."""

    path: str
    lines: tuple[str, ...]
    fm: dict[str, list[str]]
    fm_end: int
    defs: dict[str, str]
    def_lines: frozenset[int]
    refs: tuple[tuple[int, str], ...]
    sections: tuple[Section, ...]

    @property
    def is_wiki(self) -> bool:
        return "wiki" in Path(self.path).parts

    @property
    def text(self) -> str:
        return "\n".join(self.lines)


Link = tuple[int, str, str, bool]  # line, target, kind ("wiki"/"md"), is_footnote_def


@dataclass(frozen=True)
class Vault:
    """Every file we can resolve links against, plus the graph they form."""

    root: Path | None
    pages: dict[str, Page]
    paths: tuple[str, ...]
    by_path: dict[str, str]
    by_name: dict[str, tuple[str, ...]]
    links: dict[str, tuple[Link, ...]]
    inbound: dict[str, int]
    outbound: dict[str, int]
    base_members: frozenset[str] = frozenset()
    base_status: str = "skipped"  # ok | unavailable | skipped
    scope: tuple[str, ...] = DEFAULT_SCOPE


@dataclass(frozen=True)
class Ctx:
    """What a check reads: the page under inspection and the vault."""

    page: Page | None
    vault: Vault


# --------------------------------------------------------------------------
# Parse layer — pure functions over lines
# --------------------------------------------------------------------------


def split_frontmatter(lines: Sequence[str]) -> tuple[dict[str, list[str]], int]:
    """Collect frontmatter as key -> [inline value, block items...].

    Args:
        lines: The file, already split.

    Returns:
        The parsed mapping and the index of the first body line (0 when the
        file has no frontmatter).

    >>> split_frontmatter(["---", "title: T", "tags:", "  - a", "---", "body"])
    ({'title': ['T'], 'tags': ['', 'a']}, 5)
    >>> split_frontmatter(["no frontmatter here"])
    ({}, 0)
    """
    fm: dict[str, list[str]] = {}
    if not lines or lines[0].strip() != "---":
        return fm, 0
    end = 0
    for j in range(1, len(lines)):
        if lines[j].strip() == "---":
            end = j + 1
            break
    key = None
    for line in lines[1:end]:
        m = FM_KEY.match(line)
        if m:
            key = m.group(1)
            fm[key] = [m.group(2)]
        elif key and FM_ITEM.match(line):
            fm[key].append(line.strip()[1:].strip())
    return fm, end


def fm_list(fm: dict[str, list[str]], key: str) -> list[str]:
    """Read a frontmatter list written either flow-style or block-style.

    >>> fm_list({"aliases": ["[a, b]"]}, "aliases")
    ['a', 'b']
    >>> fm_list({"aliases": ["", "- a", "- b"]}, "aliases")
    ['a', 'b']
    >>> fm_list({}, "aliases")
    []
    """
    raw = fm.get(key, [])
    if not raw:
        return []
    if raw[0].startswith("["):
        body = " ".join(raw).strip().lstrip("[").rstrip("]")
        items = [x.strip() for x in body.split(",")]
    else:
        items = raw[1:]
    cleaned = []
    for item in items:
        item = item.strip()
        if item.startswith("-"):
            item = item[1:].strip()
        item = item.strip('"').strip("'")
        if item:
            cleaned.append(item)
    return cleaned


def strip_code(lines: Sequence[str]) -> Iterable[tuple[int, str, bool]]:
    """Yield (line index, text, in_fence) for body content.

    Frontmatter and fence delimiters are dropped: they carry no prose.

    >>> list(strip_code(["---", "a: 1", "---", "x", "```", "y", "```"]))
    [(3, 'x', False), (5, 'y', True)]
    """
    _, fm_end = split_frontmatter(lines)
    in_code = False
    for i in range(fm_end, len(lines)):
        line = lines[i]
        if FENCE.match(line):
            in_code = not in_code
            continue
        yield i, line, in_code


def _blocks(lines: Sequence[str], start: int, end: int) -> list[tuple[int, int]]:
    """Blank-line-separated blocks within lines[start:end]."""
    out: list[tuple[int, int]] = []
    begin = None
    for i in range(start, end):
        if lines[i].strip():
            if begin is None:
                begin = i
        elif begin is not None:
            out.append((begin, i))
            begin = None
    if begin is not None:
        out.append((begin, end))
    return out


def derive_sections(
    lines: Sequence[str], def_lines: frozenset[int], refs: tuple[tuple[int, str], ...]
) -> tuple[Section, ...]:
    """Attach each heading the unique sources cited under it.

    Two rules shape a section's span:

    - A section ends at the next heading of the same or higher level.
    - When a `##` has `###` children and its last child ends with two or more
      blocks whose final block carries citations, that final block belongs to
      the parent — otherwise a parent's closing paragraph inflates the last
      child's N.

    Here `B` ends with a table plus a cited paragraph, so that paragraph is
    charged to `P`; the parent still sees both citations.

    >>> lines = [
    ...     "## P [coverage: medium -- 1 sources]", "",
    ...     "### A [coverage: low -- 1 sources]", "", "a[^1]", "",
    ...     "### B [coverage: low -- 0 sources]", "", "| t |", "", "b[^1]", "",
    ...     "[^1]: [[doc]]",
    ... ]
    >>> defs, refs = frozenset({12}), ((4, "1"), (10, "1"))
    >>> [(s.title, sorted(s.refs), s.clipped) for s in derive_sections(lines, defs, refs)]
    [('P', ['doc'], False), ('A', ['doc'], False), ('B', [], True)]
    """
    headings: list[tuple[int, int, str]] = []
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if m:
            headings.append((i, len(m.group(1)), m.group(2)))
    if not headings:
        return ()

    def boundary(k: int) -> int:
        level = headings[k][1]
        for j in range(k + 1, len(headings)):
            if headings[j][1] <= level:
                return headings[j][0]
        return len(lines)

    ends = [boundary(k) for k in range(len(headings))]
    defs_start = min(def_lines) if def_lines else len(lines)

    clipped: dict[int, int] = {}
    for k, (start, level, _) in enumerate(headings):
        if level != 2:
            continue
        children = [h[0] for h in headings if h[1] == 3 and start < h[0] < ends[k]]
        if not children:
            continue
        last = children[-1]
        region = (last + 1, min(ends[k], defs_start))
        if region[0] >= region[1]:
            continue
        blocks = _blocks(lines, *region)
        if len(blocks) < 2:
            continue
        tail_start, tail_end = blocks[-1]
        if any(
            INLINE_REF.search(lines[i])
            for i in range(tail_start, tail_end)
            if i not in def_lines
        ):
            clipped[last] = tail_start

    by_number: dict[str, str] = {}
    for line in lines:
        m = FOOTNOTE_DEF.match(line)
        if m:
            by_number[m.group(1)] = m.group(2).split("#")[0].strip()

    def refs_in(start: int, end: int) -> frozenset[str]:
        return frozenset(
            by_number[num]
            for line, num in refs
            if start <= line < end and num in by_number
        )

    out: list[Section] = []
    for k, (start, level, heading_text) in enumerate(headings):
        end = clipped.get(start, ends[k])
        cov = COVERAGE.search(heading_text)
        out.append(
            Section(
                level=level,
                line=start + 1,
                title=heading_text.split("[coverage:")[0].strip(),
                coverage=(cov.group(1), int(cov.group(2))) if cov else None,
                refs=refs_in(start, end),
                clipped=start in clipped,
            )
        )
    return tuple(out)


def link_targets(lines: Sequence[str]) -> tuple[Link, ...]:
    """Every link in the body, outside fences and inline code.

    >>> link_targets(["see [[a|b]] and [x](y.md)", "```", "[[z]]", "```"])
    ((1, 'a', 'wiki', False), (1, 'y.md', 'md', False))
    """
    out: list[Link] = []
    for i, line, in_code in strip_code(lines):
        if in_code:
            continue
        is_def = bool(FOOTNOTE_DEF.match(line))
        text = INLINE_CODE.sub("", line)
        for m in WIKILINK.finditer(text):
            # `[[page\|alias]]` in a table arrives with an escaped pipe.
            target = m.group(2).split("|")[0].strip().rstrip("\\").strip()
            if target:
                out.append((i + 1, target, "wiki", is_def))
        for m in MD_LINK.finditer(text):
            target = m.group(1).strip()
            if target and not REMOTE.match(target):
                out.append((i + 1, target, "md", is_def))
    return tuple(out)


def parse_page(path: str, lines: Sequence[str]) -> Page:
    """Parse one file. Pure: the caller owns the I/O."""
    lines = tuple(lines)
    fm, fm_end = split_frontmatter(lines)
    defs: dict[str, str] = {}
    def_lines: set[int] = set()
    for i, line in enumerate(lines):
        m = FOOTNOTE_DEF.match(line)
        if m:
            defs[m.group(1)] = m.group(2).split("#")[0].strip()
            def_lines.add(i)
    frozen_defs = frozenset(def_lines)
    refs: list[tuple[int, str]] = []
    for i in range(len(lines)):
        if i in frozen_defs:
            continue
        for m in INLINE_REF.finditer(lines[i]):
            refs.append((i, m.group(1)))
    return Page(
        path=path,
        lines=lines,
        fm=fm,
        fm_end=fm_end,
        defs=defs,
        def_lines=frozen_defs,
        refs=tuple(refs),
        sections=derive_sections(lines, frozen_defs, tuple(refs)),
    )


# --------------------------------------------------------------------------
# Link resolution
# --------------------------------------------------------------------------


def pick(hits: Sequence[str]) -> str:
    """Obsidian sends a duplicate name to the shortest path; so do we.

    >>> pick(["sources/papers/foo.md", "wiki/entity/foo.md"])
    'wiki/entity/foo.md'
    """
    return min(hits, key=lambda h: (len(h), h))


def resolve(
    link: Link,
    source: str,
    by_path: dict[str, str],
    by_name: dict[str, tuple[str, ...]],
) -> str | None:
    """Where a link points, or None. Path first, then basename."""
    _, target, kind, _ = link
    key = target.split("#")[0].strip()
    if not key:
        # `[[#heading]]` resolves into the page that wrote it.
        return source if kind == "wiki" else None
    if kind == "md":
        from posixpath import dirname, normpath

        key = key.split("?")[0].strip()
        for candidate in (normpath(dirname(source) + "/" + key), normpath(key), key):
            candidate = candidate.lstrip("./") or candidate
            if candidate in by_path:
                return by_path[candidate]
            if candidate in by_name:
                return pick(by_name[candidate])
        return None
    if key.endswith(".md"):
        key = key[:-3]
    if "/" in key:
        if key in by_path:
            return by_path[key]
        hits = [v for k, v in by_path.items() if k.endswith("/" + key)]
        return pick(hits) if hits else None
    hits = by_name.get(key.lower(), ())
    return pick(hits) if hits else None


def _name_of(path: str) -> str:
    stem = path.rsplit("/", 1)[-1]
    return (stem[:-3] if stem.endswith(".md") else stem).lower()


def build_vault(
    pages: dict[str, Sequence[str]],
    *,
    root: Path | None = None,
    extra_paths: Sequence[str] = (),
    base_members: frozenset[str] = frozenset(),
    base_status: str = "skipped",
    scope: tuple[str, ...] = DEFAULT_SCOPE,
) -> Vault:
    """Assemble a Vault from `{path: lines}` plus paths that carry no text.

    Args:
        pages: Markdown files to parse.
        root: Vault root, for reporting only.
        extra_paths: Assets and other non-markdown files that links may hit.
        base_members: Files returned by the `.base` queries.
        base_status: Outcome of those queries.
        scope: Path prefixes the orphan check owns.
    """
    parsed = {path: parse_page(path, lines) for path, lines in pages.items()}
    paths = tuple(sorted([*parsed, *extra_paths]))
    by_path = {p[:-3] if p.endswith(".md") else p: p for p in paths}
    names: dict[str, list[str]] = {}
    for p in paths:
        names.setdefault(_name_of(p), []).append(p)
    by_name = {k: tuple(sorted(v)) for k, v in names.items()}

    inbound = {p: 0 for p in paths}
    outbound = {p: 0 for p in paths}
    links: dict[str, tuple[Link, ...]] = {}
    for path, page in parsed.items():
        found = link_targets(page.lines)
        links[path] = found
        for link in found:
            hit = resolve(link, path, by_path, by_name)
            if hit is None:
                continue
            inbound[hit] = inbound.get(hit, 0) + 1
            outbound[path] = outbound.get(path, 0) + 1
    return Vault(
        root=root,
        pages=parsed,
        paths=paths,
        by_path=by_path,
        by_name=by_name,
        links=links,
        inbound=inbound,
        outbound=outbound,
        base_members=base_members,
        base_status=base_status,
        scope=scope,
    )


def _walk(root: Path) -> list[Path]:
    out: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(p in SKIP_DIRS or p.startswith(".") for p in path.parts):
            continue
        out.append(path)
    return sorted(out)


def base_members(root: Path) -> tuple[frozenset[str], str]:
    """Ask Obsidian for the union of every `.base` query result.

    Returns:
        The member paths and one of `ok` / `unavailable` / `skipped`. The
        query is the only part of the audit that cannot run offline.
    """
    cli = shutil.which("obsidian")
    if not cli:
        return frozenset(), "unavailable"
    members: set[str] = set()
    ok = True
    for base in sorted(root.rglob("*.base")):
        if any(p in SKIP_DIRS for p in base.parts):
            continue
        rel = base.relative_to(root).as_posix()
        try:
            proc = subprocess.run(
                [cli, "base:query", f"path={rel}", "format=paths"],
                capture_output=True,
                text=True,
                timeout=120,
            )
        except (subprocess.SubprocessError, OSError):
            ok = False
            continue
        if proc.returncode != 0:
            ok = False
            continue
        members.update(
            line.strip() for line in proc.stdout.splitlines() if line.strip()
        )
    return frozenset(members), "ok" if ok else "unavailable"


def load_vault(
    root: Path, *, use_base: bool = True, scope: tuple[str, ...] = DEFAULT_SCOPE
) -> Vault:
    """Read the vault off disk. The single impure entry point."""
    markdown: dict[str, Sequence[str]] = {}
    others: list[str] = []
    for path in _walk(root):
        rel = path.relative_to(root).as_posix()
        if path.suffix == ".md":
            markdown[rel] = path.read_text(errors="ignore").split("\n")
        else:
            others.append(rel)
    members, status = base_members(root) if use_base else (frozenset(), "skipped")
    return build_vault(
        markdown,
        root=root,
        extra_paths=others,
        base_members=members,
        base_status=status,
        scope=scope,
    )


# --------------------------------------------------------------------------
# Test helpers — build a Ctx from literal lines
# --------------------------------------------------------------------------


def run(
    check: Callable[[Ctx], list[Issue]],
    lines: Sequence[str],
    *,
    path: str = "wiki/concept/page.md",
    extra: dict[str, Sequence[str]] | None = None,
) -> list[str]:
    """Apply `check` to one synthetic page and stringify the issues.

    >>> run(source_cnt_matches_defs, ["---", "source_cnt: 1", "---", "x[^1]", "", "[^1]: [[a]]"])
    []
    """
    pages = {path: lines, **(extra or {})}
    vault = build_vault(pages)
    return [str(i) for i in check(Ctx(page=vault.pages[path], vault=vault))]


def run_vault(
    check: Callable[[Ctx], list[Issue]],
    pages: dict[str, Sequence[str]],
    *,
    extra_paths: Sequence[str] = (),
    bases: Sequence[str] = (),
) -> list[str]:
    """Apply a vault-level `check` to synthetic files.

    Args:
        check: One entry of `VAULT_CHECKS`.
        pages: `{path: lines}` for the files that have text.
        extra_paths: Assets and other files links may point at.
        bases: Files a `.base` query returned.
    """
    vault = build_vault(
        pages,
        extra_paths=extra_paths,
        base_members=frozenset(bases),
        base_status="ok",
    )
    return [str(i) for i in check(Ctx(page=None, vault=vault))]


# --------------------------------------------------------------------------
# Check: frontmatter
# --------------------------------------------------------------------------


def frontmatter_complete(ctx: Ctx) -> list[Issue]:
    """Every page carries the SCHEMA frontmatter fields, with valid dates.

    >>> run(frontmatter_complete, ["---", "title: T", "tags: []", "aliases: []",
    ...                            "source_cnt: 0", "summary: s", "created_at: 2026-01-01",
    ...                            "modified_at: 2026-01-02", "---"])
    []
    >>> run(frontmatter_complete, ["---", "title: T", "tags: []", "aliases: []",
    ...                            "source_cnt: 0", "summary: s", "created_at: 2026-01-01",
    ...                            "modified_at: 01/02/2026", "---"])
    ['frontmatter: modified_at=01/02/2026 is not YYYY-MM-DD']
    >>> run(frontmatter_complete, ["no frontmatter"])
    ['frontmatter: missing (SCHEMA YAML Frontmatter)']
    """
    page = ctx.page
    assert page is not None
    if page.fm_end == 0:
        return [Issue("frontmatter: missing (SCHEMA YAML Frontmatter)")]
    issues = [
        Issue(f"frontmatter: missing {key}")
        for key in REQUIRED_FM
        if key not in page.fm
    ]
    if not page.fm.get("summary", [""])[0].strip().strip('"'):
        issues.append(Issue("frontmatter: summary is empty"))
    for key in ("created_at", "modified_at"):
        value = page.fm.get(key, [""])[0].strip().strip('"')
        if value and not DATE.fullmatch(value):
            issues.append(Issue(f"frontmatter: {key}={value} is not YYYY-MM-DD"))
    return issues


def aliases_are_case_distinct(ctx: Ctx) -> list[Issue]:
    """Two aliases on one page must not differ only by case or spacing.

    >>> run(aliases_are_case_distinct, ["---", "aliases: [Voyager, VOYAGER]", "---"])
    ["alias 'Voyager' and 'VOYAGER' collide (case/spacing)"]
    >>> run(aliases_are_case_distinct, ["---", "aliases: [Voyager, Voyager paper]", "---"])
    []
    """
    page = ctx.page
    assert page is not None
    seen: dict[str, str] = {}
    issues: list[Issue] = []
    for alias in fm_list(page.fm, "aliases"):
        key = alias.lower().replace(" ", "")
        if key in seen:
            issues.append(
                Issue(f"alias '{seen[key]}' and '{alias}' collide (case/spacing)")
            )
        seen[key] = alias
    return issues


# --------------------------------------------------------------------------
# Checks: footnotes and coverage
# --------------------------------------------------------------------------


def source_cnt_matches_defs(ctx: Ctx) -> list[Issue]:
    """`source_cnt` equals the number of distinct sources defined at the bottom.

    >>> run(source_cnt_matches_defs, ["---", "source_cnt: 1", "---",
    ...                              "x[^1] y[^2]", "", "[^1]: [[a]]", "[^2]: [[a]]"])
    []
    >>> run(source_cnt_matches_defs, ["---", "source_cnt: 2", "---",
    ...                              "x[^1]", "", "[^1]: [[a]]"])
    ['source_cnt: declared=2, actual 1']
    """
    page = ctx.page
    assert page is not None
    if "source_cnt" not in page.fm:
        return []
    declared = int(re.sub(r"\D", "", page.fm["source_cnt"][0]) or 0)
    actual = len(set(page.defs.values()))
    if declared == actual:
        return []
    return [Issue(f"source_cnt: declared={declared}, actual {actual}")]


def one_footnote_per_source(ctx: Ctx) -> list[Issue]:
    """A document cited twice must keep a single footnote number.

    >>> run(one_footnote_per_source, ["a[^1] b[^2]", "", "[^1]: [[doc]]", "[^2]: [[doc]]"])
    ['source [[doc]] carries both [^1] and [^2] — one number per source']
    >>> run(one_footnote_per_source, ["a[^1] b[^2]", "", "[^1]: [[doc]]", "[^2]: [[other]]"])
    []
    """
    page = ctx.page
    assert page is not None
    numbers: dict[str, list[str]] = {}
    for num, source in page.defs.items():
        numbers.setdefault(source, []).append(num)
    return [
        Issue(
            f"source [[{source}]] carries both "
            + " and ".join(f"[^{n}]" for n in sorted(nums))
            + " — one number per source"
        )
        for source, nums in numbers.items()
        if len(nums) > 1
    ]


def inline_refs_are_defined(ctx: Ctx) -> list[Issue]:
    """Every inline `[^N]` has a page-bottom definition.

    >>> run(inline_refs_are_defined, ["claim[^1]", "", "[^1]: [[doc]]"])
    []
    >>> run(inline_refs_are_defined, ["claim[^2]", "", "[^1]: [[doc]]"])
    ['line 1: [^2] has no page-bottom definition']
    """
    page = ctx.page
    assert page is not None
    return [
        Issue(f"[^{num}] has no page-bottom definition", line=n + 1)
        for n, num in page.refs
        if num not in page.defs
    ]


def definitions_are_cited(ctx: Ctx) -> list[Issue]:
    """Every page-bottom definition is cited inline.

    >>> run(definitions_are_cited, ["claim[^1]", "", "[^1]: [[a]]", "[^2]: [[b]]"])
    ['line 4: [^2] is never cited inline']
    >>> run(definitions_are_cited, ["claim[^1]", "", "[^1]: [[a]]"])
    []
    """
    page = ctx.page
    assert page is not None
    cited = {num for _, num in page.refs}
    issues: list[Issue] = []
    for i in sorted(page.def_lines):
        m = FOOTNOTE_DEF.match(page.lines[i])
        if m and m.group(1) not in cited:
            issues.append(Issue(f"[^{m.group(1)}] is never cited inline", line=i + 1))
    return issues


def no_standalone_footnote_lines(ctx: Ctx) -> list[Issue]:
    """A footnote reference sits at the end of a sentence, never alone on a line.

    >>> run(no_standalone_footnote_lines, ["paragraph", "", "[^1]", "", "[^1]: [[a]]"])
    ['line 3: standalone footnote reference — move it to the end of a sentence']
    >>> run(no_standalone_footnote_lines, ["paragraph[^1]", "", "[^1]: [[a]]"])
    []
    """
    page = ctx.page
    assert page is not None
    return [
        Issue(
            "standalone footnote reference — move it to the end of a sentence",
            line=i + 1,
        )
        for i, line in enumerate(page.lines)
        if i not in page.def_lines and re.fullmatch(r"(?:\[\^\d+\]\s*)+", line.strip())
    ]


def no_refs_on_headings(ctx: Ctx) -> list[Issue]:
    """A heading carries the coverage tag only — never a `[^N]`.

    >>> run(no_refs_on_headings, ["## 定义 [coverage: low -- 1 sources] [^1]"])
    ['line 1: footnote reference on a heading — use the coverage tag instead']
    >>> run(no_refs_on_headings, ["## 定义 [coverage: low -- 1 sources]"])
    []
    """
    page = ctx.page
    assert page is not None
    return [
        Issue(
            "footnote reference on a heading — use the coverage tag instead", line=i + 1
        )
        for i, line in enumerate(page.lines)
        if re.match(r"^#{1,6}\s", line) and INLINE_REF.search(line)
    ]


def coverage_matches_refs(ctx: Ctx) -> list[Issue]:
    """Each declared `[coverage: level -- N sources]` matches its subtree.

    N counts unique sources under the heading; a parent accumulates its
    children. A section cited twice from one document is still N=1.

    >>> ok = ["## P [coverage: medium -- 2 sources]", "",
    ...       "### A [coverage: low -- 1 sources]", "", "a[^1]", "",
    ...       "### B [coverage: low -- 1 sources]", "", "b[^2]", "",
    ...       "[^1]: [[x]]", "[^2]: [[y]]"]
    >>> run(coverage_matches_refs, ok)
    []
    >>> run(coverage_matches_refs, ["## A [coverage: low -- 1 sources]", "", "a[^1]", "",
    ...                            "[^1]: [[x]]", "[^2]: [[y]]"])
    []
    >>> run(coverage_matches_refs, ["## A [coverage: high -- 2 sources]", "", "a[^1]", "",
    ...                            "[^1]: [[x]]"])
    ['line 1: A: declared N=2, actual 1', 'line 1: A: level=high should be low (N=1)']
    """
    page = ctx.page
    assert page is not None
    issues: list[Issue] = []
    for section in page.sections:
        if section.coverage is None:
            continue
        declared_level, declared_n = section.coverage
        actual = len(section.refs)
        if declared_n != actual:
            hint = (
                " — the cited closing paragraph was counted for the parent;"
                " move that [^N] into a lead-in above the table"
                if section.clipped
                else ""
            )
            issues.append(
                Issue(
                    f"{section.title}: declared N={declared_n}, actual {actual}{hint}",
                    line=section.line,
                )
            )
        expected = "high" if actual >= 5 else "medium" if actual >= 2 else "low"
        if declared_level != expected:
            issues.append(
                Issue(
                    f"{section.title}: level={declared_level} should be "
                    f"{expected} (N={actual})",
                    line=section.line,
                )
            )
    return issues


# --------------------------------------------------------------------------
# Checks: page shape
# --------------------------------------------------------------------------


def nested_lists_indent_by_four(ctx: Ctx) -> list[Issue]:
    """Nested list items indent by multiples of four spaces.

    >>> run(nested_lists_indent_by_four, ["- a", "    - b"])
    []
    >>> run(nested_lists_indent_by_four, ["- a", "  - b"])
    ['line 2: nested item indented 2 spaces (4 per level)']
    """
    page = ctx.page
    assert page is not None
    issues: list[Issue] = []
    for i, line, in_code in strip_code(page.lines):
        if in_code or i in page.def_lines:
            continue
        m = LIST_ITEM.match(line)
        if not m:
            continue
        indent = len(m.group(1))
        if indent and indent % 4:
            issues.append(
                Issue(f"nested item indented {indent} spaces (4 per level)", line=i + 1)
            )
    return issues


def no_footer_sections(ctx: Ctx) -> list[Issue]:
    """No `## 相关页面` / `## 相关概念` / `## See also` — links go inline.

    >>> run(no_footer_sections, ["## 定义", "", "text"])
    []
    >>> run(no_footer_sections, ["## 相关页面", "", "- [[a]]"])
    ["line 1: footer section '## 相关页面' — link at the point of mention"]
    """
    page = ctx.page
    assert page is not None
    return [
        Issue(
            f"footer section '{line.strip()}' — link at the point of mention",
            line=i + 1,
        )
        for i, line in enumerate(page.lines)
        if FOOTER_HEADING.match(line)
    ]


def no_links_inside_code_fences(ctx: Ctx) -> list[Issue]:
    """A fence renders `[[...]]` literally, so a resolvable link there is dead.

    Only links that resolve count — `[[tool.importlinter.contracts]]` in a
    TOML block is table syntax, not a link.

    >>> run(no_links_inside_code_fences,
    ...     ["```", "[[target]]", "```"],
    ...     extra={"wiki/concept/target.md": ["# target"]})
    ['line 2: [[target]] inside a code block — it does not render']
    >>> run(no_links_inside_code_fences, ["```", "[[tool.importlinter.contracts]]"])
    []
    """
    page = ctx.page
    assert page is not None
    issues: list[Issue] = []
    for i, line, in_code in strip_code(page.lines):
        if not in_code:
            continue
        for m in WIKILINK.finditer(line):
            target = m.group(2).split("|")[0].split("#")[0].strip()
            stem = target.rsplit("/", 1)[-1].removesuffix(".md").lower()
            if stem in ctx.vault.by_name:
                issues.append(
                    Issue(
                        f"{m.group(0)} inside a code block — it does not render",
                        line=i + 1,
                    )
                )
    return issues


def no_bare_alias_pipe_in_tables(ctx: Ctx) -> list[Issue]:
    """A table cell needs `[[page|alias]]` escaped as `[[page\\|alias]]`.

    >>> run(no_bare_alias_pipe_in_tables, ["| a |", "|:--|", "| [[x|y]] |"])
    ['line 3: unescaped alias pipe in [[x|y]] — escape the pipe or drop the alias']
    >>> run(no_bare_alias_pipe_in_tables, ["| a |", "|:--|", "| [[x\\\\|y]] |"])
    []
    """
    page = ctx.page
    assert page is not None
    issues: list[Issue] = []
    for i, line in enumerate(page.lines):
        if not line.lstrip().startswith("|"):
            continue
        for m in WIKILINK.finditer(line):
            if "|" in m.group(2).replace("\\|", ""):
                issues.append(
                    Issue(
                        f"unescaped alias pipe in {m.group(0)} — "
                        "escape the pipe or drop the alias",
                        line=i + 1,
                    )
                )
    return issues


# --------------------------------------------------------------------------
# Checks: vault link graph
# --------------------------------------------------------------------------


def unresolved_links(ctx: Ctx) -> list[Issue]:
    """Every link in `wiki/` resolves. Logs are history and exempt.

    >>> run_vault(unresolved_links, {"wiki/a.md": ["[[missing]]"]})
    ['wiki/a.md:1  [missing] does not resolve']
    >>> run_vault(unresolved_links, {"wiki/a.md": ["[[b]]"], "wiki/b.md": ["x"]})
    []
    >>> run_vault(unresolved_links, {"wiki/log.md": ["[[old-name]]"]})
    []
    """
    issues: list[Issue] = []
    for path, links in ctx.vault.links.items():
        if not path.startswith("wiki/") or path.startswith(LOG_PREFIXES):
            continue
        for link in links:
            if resolve(link, path, ctx.vault.by_path, ctx.vault.by_name) is None:
                issues.append(
                    Issue(f"[{link[1]}] does not resolve", path=path, line=link[0])
                )
    return issues


def ambiguous_footnote_defs(ctx: Ctx) -> list[Issue]:
    """Two files sharing a basename force footnote definitions to carry a path.

    `[[foo]]` reaches only one of them, so a bare definition silently cites
    whichever path Obsidian prefers. Prose mentions may stay short; the
    definition must say `[[sources/papers/foo|foo]]`.

    >>> run_vault(ambiguous_footnote_defs, {
    ...     "wiki/entity/foo.md": ["x[^1]", "", "[^1]: [[foo]]"],
    ...     "sources/papers/foo.md": ["raw"],
    ... })
    ['wiki/entity/foo.md:3  [[foo]] is ambiguous — cite [[sources/papers/foo|foo]]']
    >>> run_vault(ambiguous_footnote_defs, {
    ...     "wiki/entity/foo.md": ["x[^1]", "", "[^1]: [[sources/papers/foo|foo]]"],
    ...     "sources/papers/foo.md": ["raw"],
    ... })
    []
    """
    vault = ctx.vault
    issues: list[Issue] = []
    for path, links in vault.links.items():
        for line, target, kind, is_def in links:
            if not is_def or kind != "wiki":
                continue
            if "/" in target.split("#")[0]:
                continue
            hits = vault.by_name.get(target.split("#")[0].strip().lower(), ())
            if len(hits) > 1:
                twin = next((h for h in hits if not h.startswith("wiki/")), hits[0])
                issues.append(
                    Issue(
                        f"[[{target}]] is ambiguous — cite "
                        f"[[{twin.removesuffix('.md')}|{target}]]",
                        path=path,
                        line=line,
                    )
                )
    return issues


def dead_end_pages(ctx: Ctx) -> list[Issue]:
    """A wiki page links out at least once.

    >>> run_vault(dead_end_pages, {"wiki/a.md": ["no links"], "wiki/b.md": ["[[a]]"]})
    ['wiki/a.md  links out to nothing']
    """
    return [
        Issue("links out to nothing", path=path)
        for path in sorted(ctx.vault.pages)
        if path.startswith("wiki/")
        and path not in ORPHAN_WHITELIST
        and ctx.vault.outbound.get(path, 0) == 0
    ]


def orphan_files(ctx: Ctx) -> list[Issue]:
    """Files nothing links to, after removing the reasons a file has no link.

    Removed before reporting: `.base` files and drawings (they *are* the
    association mechanism), non-pages (a bare `notes` file, a script),
    members of a `.base` query, the tag vocabulary, and everything outside
    `Vault.scope` (`个人笔记/` is not the wiki's job). An orphaned asset
    means the clipping that embedded it is gone.

    >>> run_vault(orphan_files, {"wiki/a.md": ["[[b]]"], "wiki/b.md": ["x"]})
    ['wiki/a.md  nothing links here']
    >>> run_vault(orphan_files, {"wiki/a.md": ["[[b]]"], "wiki/b.md": ["[[a]]"]})
    []
    >>> run_vault(orphan_files, {"sources/s.md": ["raw"]},
    ...           extra_paths=["sources/pic.png"])
    ['sources/pic.png  nothing links here (asset: its clipping is gone)', 'sources/s.md  nothing links here']
    >>> run_vault(orphan_files, {"sources/s.md": ["raw"]}, bases=["sources/s.md"])
    []
    >>> run_vault(orphan_files, {"个人笔记/x.md": ["x"]})
    []
    """
    vault = ctx.vault
    issues: list[Issue] = []
    for path in vault.paths:
        if vault.inbound.get(path, 0) or path in ORPHAN_WHITELIST:
            continue
        if path in vault.base_members:
            continue
        if not any(path.startswith(prefix) for prefix in vault.scope):
            continue
        if path.endswith(".base") or path.endswith(".excalidraw.md"):
            continue
        if path.endswith(ASSET_SUFFIXES):
            issues.append(
                Issue("nothing links here (asset: its clipping is gone)", path=path)
            )
        elif path.endswith(".md"):
            issues.append(Issue("nothing links here", path=path))
    return issues


def base_members_available(ctx: Ctx) -> list[Issue]:
    """The `.base` subtraction actually ran; without it orphans are overcounted.

    >>> run_vault(base_members_available, {"wiki/a.md": ["x"]})
    []
    """
    if ctx.vault.base_status != "unavailable":
        return []
    return [
        Issue("base query unavailable — open Obsidian and re-run, or use --no-base")
    ]


# --------------------------------------------------------------------------
# The programs
# --------------------------------------------------------------------------

PAGE_CHECKS: tuple[Callable[[Ctx], list[Issue]], ...] = (
    frontmatter_complete,
    aliases_are_case_distinct,
    source_cnt_matches_defs,
    one_footnote_per_source,
    inline_refs_are_defined,
    definitions_are_cited,
    no_standalone_footnote_lines,
    no_refs_on_headings,
    coverage_matches_refs,
    nested_lists_indent_by_four,
    no_footer_sections,
    no_links_inside_code_fences,
    no_bare_alias_pipe_in_tables,
)

VAULT_CHECKS: tuple[Callable[[Ctx], list[Issue]], ...] = (
    base_members_available,
    unresolved_links,
    ambiguous_footnote_defs,
    dead_end_pages,
    orphan_files,
)


def check_page(page: Page, vault: Vault) -> list[Issue]:
    """Apply every page check to one page, in `PAGE_CHECKS` order.

    Page checks encode SCHEMA, so they only run on `wiki/` pages; a clipping
    in `sources/` is raw material and returns nothing.

    >>> v = build_vault({"wiki/a.md": [
    ...     "---", "title: T", "tags: []", "aliases: [t, T]", "source_cnt: 0",
    ...     "summary: s", "created_at: 2026-01-01", "modified_at: 2026-01-02",
    ...     "---", "", "## 定义 [coverage: low -- 0 sources]", "", "text"]})
    >>> [i.message for i in check_page(v.pages["wiki/a.md"], v)]
    ["alias 't' and 'T' collide (case/spacing)"]
    """
    if not page.is_wiki:
        return []
    ctx = Ctx(page=page, vault=vault)
    return [issue for check in PAGE_CHECKS for issue in check(ctx)]


def check_vault(
    vault: Vault,
) -> tuple[dict[str, list[Issue]], dict[str, list[Issue]]]:
    """Apply every page check to every page, then every vault check once.

    Returns:
        Issues per page path, and issues per vault-check name.

    >>> v = build_vault({"wiki/a.md": ["x"], "sources/s.md": ["raw"]})
    >>> per_page, sections = check_vault(v)
    >>> {name: [i.message for i in issues] for name, issues in sections.items() if issues}
    {'dead_end_pages': ['links out to nothing'], 'orphan_files': ['nothing links here', 'nothing links here']}
    """
    per_page = {path: check_page(page, vault) for path, page in vault.pages.items()}
    ctx = Ctx(page=None, vault=vault)
    sections = {check.__name__: check(ctx) for check in VAULT_CHECKS}
    return per_page, sections


# --------------------------------------------------------------------------
# Report layer
# --------------------------------------------------------------------------


def render_pages(vault: Vault, paths: Sequence[str]) -> tuple[list[str], int]:
    """`✓ name` / `✗ name` plus indented issues, one block per page."""
    out: list[str] = []
    failed = 0
    for path in paths:
        page = vault.pages.get(path)
        if page is None:
            out.append(f"✗ {path}: not found")
            failed += 1
            continue
        issues = check_page(page, vault)
        if not issues:
            out.append(f"✓ {Path(path).name}")
            continue
        failed += 1
        out.append(f"✗ {Path(path).name}")
        out.extend(f"  {issue}" for issue in issues)
    return out, failed


def render_vault(vault: Vault) -> tuple[list[str], int]:
    """Page-check failures first, then one section per vault check."""
    per_page, sections = check_vault(vault)
    flagged = [(path, per_page[path]) for path in sorted(per_page) if per_page[path]]
    out = [f"Vault: {vault.root}"]
    out.append(f"== page checks: {len(flagged)} of {len(per_page)} pages flagged")
    for path, issues in flagged:
        out.append(f"✗ {Path(path).name}  ({path})")
        out.extend(f"  {issue}" for issue in issues)
    for name, issues in sections.items():
        out.append(f"== {name} ({len(issues)})")
        out.extend(f"  {issue}" for issue in issues)
    bad = sum(len(issues) for _, issues in flagged) + sum(
        len(issues) for issues in sections.values()
    )
    return out, bad


def find_vault_root(start: Path) -> Path | None:
    """Nearest ancestor holding both `wiki/` and `sources/`.

    >>> find_vault_root(Path("/nonexistent/vault/wiki")) is None
    True
    """
    for path in (start, *start.parents):
        if (path / "wiki").is_dir() and (path / "sources").is_dir():
            return path
    return None


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if args else 1)

    if "--selftest" in args:
        result = doctest.testmod(sys.modules[__name__], verbose=False)
        sys.exit(0 if result.failed == 0 else 1)

    if "--vault" in args:
        flags = [a for a in args if a.startswith("-")]
        positional = [a for a in args if not a.startswith("-")]
        if len(positional) > 1:
            sys.exit("--vault takes at most one root path")
        root = (Path(positional[0]) if positional else Path(".")).resolve()
        root = find_vault_root(root) or root
        scope = ("",) if "--all" in flags else DEFAULT_SCOPE
        vault = load_vault(root, use_base="--no-base" not in flags, scope=scope)
        lines, bad = render_vault(vault)
        print("\n".join(lines))
        sys.exit(1 if bad else 0)

    if any(a.startswith("-") for a in args):
        print(__doc__)
        sys.exit(2)
    first = Path(args[0]).resolve()
    root = find_vault_root(Path.cwd()) or find_vault_root(first) or Path.cwd()
    vault = load_vault(root, use_base=False)
    wanted = []
    for arg in args:
        path = Path(arg).resolve()
        try:
            wanted.append(path.relative_to(root).as_posix())
        except ValueError:
            wanted.append(arg)
    lines, failed = render_pages(vault, wanted)
    print("\n".join(lines))
    print(
        "\nAll pages clean ✓"
        if not failed
        else "\nIssues found — fix before updating INDEX/LOG"
    )
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
