## RULE 001. Synthesize, Don't Translate

Do NOT 1:1 translate the source into wiki pages. The source is
raw material — the wiki page is a curated synthesis. Try to gather 
critical information from source and rewrite wiki page from scratch.

- ❌️ Copy the code example directly -> always try to create a simpler 
  example demonstrate the same idea.
- ❌️ Translate into user's main language -> There is no value if you're 
  just do translating.

## RULE 002. Be Concise and Informative

Explain the core idea in 2–3 sentences first. State what it does, why 
it exists , and the key constraint or trade-off.

- ✅️ Use callout for gotchas: put caveats/tldr following the section title 
  (before the main body).
- ✅️ Short sentences with simple example: example explains ideas more than 
  lengthy words.
- ❌️ Use metaphors -> Many things can be explained in plain language. Metaphors 
  just make more troubles.
- ✅️ Keep pages scannable — readable in 30 seconds. Split pages over ~200 lines

## RULE 003. Natural Wikilink Placement

Wikilinks should be integrated naturally into the prose when 
the linked concepts are relevant. Do not add standalone sentences
or parenthetical notes solely to introduce Wikilinks.

- ✅️ Good: The LLM use [[transformer]] blocks with [[multi-head-attention]]
  to capture relationship between tokens.
- ❌️ Bad: The model uses Transformer blocks (see [[transformer]]) with 
  Multi-Head Attention (see [[multi-head-attention]]) to capture 
  relationships between tokens.

## RULE 004. Code Example Guide

Annotate code with emoji markers:

| Emoji | Meaning | Use |
|:---|:---|:---|
| 🔑 | Key API / entry point | The most critical framework call — read this line if nothing else |
| ⚠️ | Pitfall / gotcha | Easy mistakes: numerical instability, silent failures, non-intuitive behavior |
| 💡 | Principle / technique | Underlying mechanism or useful trick worth understanding |

**Rules**:

1. 1–2 sentence lead-in before each code block explaining what
   it does and what to focus on.
2. The code example should be simple enough that it just demonstrates the idea
   and nothing more based on the section it lives.
3. Prefer putting code comments in *separate* lines than inlining them
4. Don't assume framework familiarity. Explain the key API involved.
5. Sort the code examples from easy to hard.

## RULE 005. Language Policy

- Always respond to the user and write wiki page content in the
  user's language.
- Bold only, no italics — Chinese typography does not use italics 
  for emphasis; italics read as foreign/translation-ese. Use `**加粗**`
  for emphasis; never `*斜体*` / `_斜体_` for labels, emphasis
  , or terminology.
- Technical terms should be kept in their original form (English or
  otherwise).
- Wiki page content (body text, headings, callouts) should be in
  the user's language. **Filenames and frontmatter keys are in
  English (kebab-case)** — the single authoritative rule. The ONLY
  exception: book entity pages use the Chinese book title as
  filename.

## RULE 006. Markdown Rules

- **Math formulas in `$...$`** — `$O(\log n)$`, not `` `O(log n)` ``.
  Code identifiers use backticks.
- **Scannable distributions: bullets, not prose** — enumerable
  data (percentage distributions, rankings, granularity/usage
  breakdowns) must be bullet lists or tables.
