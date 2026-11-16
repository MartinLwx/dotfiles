> [!tip]
> Call the `humanizer` skill before saving a page

## Failure tiers

Two failure tiers — pick the fix by tier, not by how small it looks:

- **Language-level** (RULE 001, 004, 005): wording, examples, terminology.
  Violation → rework those sentences.
- **Structure-level** (RULE 002, 003, 006): section skeleton, link placement,
  callout form. Violation → rework that structure; **never patch it with a
  transition sentence or a closing summary**.

## RULE 001. Synthesize, Don't Translate

Do NOT 1:1 translate the source into wiki pages. The source is
raw material — the wiki page is a curated synthesis. Try to gather 
critical information from source and rewrite wiki page from scratch.

- ❌️ Copy the code example directly -> always try to create a simpler 
  example demonstrate the same idea.
- ❌️ Translate into user's main language -> There is no value if you're 
  just do translating. It never means re-shelling the same sentence in 
  fancier words.
- ❌ First-person opinion markers — that is blog voice, not note voice.
  This is a sign that you're doing translating
- ❌️ Gather all infromation to fool the coverage indicator -> Only ingest 
  relvent information match the wiki page's topic, or it fits user's need.
- ✅ Let the reader's needs order the page. Before writing any block ask:
  **why does this exist, and what does it constrain?** If you cannot answer,
  the block earns a clause, not a `###`.
- ❌ Mirroring the source's section order: the spec has N sections / M
  directories / K fields, so the page gets N `##` and M `###`, each one
  paraphrasing its counterpart -> That is a table of contents translated into
  another language, not a wiki page.

## RULE 002. Be Concise and Informative

A page's job is to build a correct mental model in 30 seconds — what
it does, how it works, where it wins. Run a deletion pass before
finishing: for every sentence ask "删掉这句，理解受损吗？" — if not,
cut it. [coverage: low] is a permission to stay skeletal, not pressure
to fill; details live in the source.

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

0. Scope: code examples teach real, verifiable interfaces (open-source
   APIs, documented protocols, measured behavior). Never fabricate
   pseudo-code for closed-source products — invented internals look
   like knowledge but are fiction. State the mechanism in prose instead.
1. 1–2 sentence lead-in before each code block explaining what
   it does and what to focus on.
2. The code example should be simple enough that it just demonstrates the idea
   and nothing more based on the section it lives.
3. Prefer putting code comments in *separate* lines than inlining them.
4. Don't assume framework familiarity. Explain the key API involved.
5. Sort the code examples from easy to hard.
6. **Markers live inside code comments only.** A prose paragraph never opens
   with 💡 — explain a mechanism with a callout (RULE 006), do not borrow the
   code-annotation emoji.

## RULE 005. Language Policy

- Always respond to the user and write wiki page content in the
  user's language.
- Bold only, no italics — Chinese typography does not use italics
  for emphasis; italics read as foreign/translation-ese. Use `**加粗**`
  for emphasis; never `*斜体*` / `_斜体_` for labels, emphasis
  , or terminology.
- Put a whitespace between Chineses char and Non-Chinese char. It should
  have the same effect with the `text-autospace: normal` in CSS.
- Technical terms should be kept in their original form (English or
  otherwise).
- Technical terms stay in English, but the sentence around it must
  read as living Chinese
- Wiki page content (body text, headings, callouts) should be in
  the user's language. **Filenames and frontmatter keys are in
  English (kebab-case)** — the single authoritative rule. The ONLY
  exception: book entity pages use the Chinese book title as
  filename.
- **Verb-Driven Chinese*: use plain and direct phases, not literary.

## RULE 006. Markdown Rules

- **Math formulas in `$...$`** — `$O(\log n)$`, not `` `O(log n)` ``.
  Code identifiers use backticks.
- **Scannable distributions: bullets, not prose** — enumerable
  data (percentage distributions, rankings, granularity/usage
  breakdowns) must be bullet lists or tables.
- **Callout division of labour** — anything in the body explaining *why* goes
  into a callout, never into a bare paragraph:
    - `> [!tip]` — mechanism and rationale: why it is designed this way
    - `> [!warning]` — traps and counter-intuitive behavior
    - `> [!note]` — supplementary facts; TL;DR only when it meets the top
      callout condition in RULE 002
