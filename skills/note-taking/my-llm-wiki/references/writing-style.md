## RULE 001. Synthesize, Don't Translate

Do NOT 1:1 translate the source into wiki pages. The source is
raw material — the wiki page is a curated synthesis. Try to gather 
critical information from source and rewrite wiki page from scratch.

- ❌️ Meta-commentary about the source  -> Write about the **subject**, 
  never about a source's flaws or how to read it. Flag source errors/staleness 
  in the chat reply, not inside an evergreen wiki page.
- ❌️ Unsolicited detours or padding to inflate coverage -> The wiki page
  should ONLY cover what serves the user's questions and core mental model
  (don't slip in "顺带补充" historical eras or unrelated sibling concepts).
  Extra details stay in `sources/`.
- ❌️ Copy the code example directly -> always try to create a simpler 
  example demonstrate the same idea.
- ❌️ Translate into user's main language -> There is no value if you're 
  just do translating. It never means re-shelling the same sentence in 
  fancier words.
- ❌ First-person opinion markers — that is blog voice, not note voice.
  This is a sign that you're doing translating.
- ❌️ Gather all infromation to fool the coverage indicator -> The wiki page
  should ONLY reflects what the users are concerned about. The details
  can be found in the source page.

## RULE 002. Be Concise and Informative

A page's job is to build a correct mental model in 30 seconds — what
it does, how it works, where it wins.

- ✅️ Use callout for **subject** gotchas only: put domain traps/tldr right
  under the section title (before the main body — never after it, and never
  as a reading caveat about an outdated source).
- ✅️ Short sentences with simple example: example explains ideas more than 
  lengthy prose.
- ✅️ Keep pages scannable — readable in 30 seconds. Split pages over ~200 lines
- ❌️ Use metaphors -> Many things can be explained in plain language. Metaphors 
  just make more troubles.

## RULE 003. Natural Wikilink Placement

Wikilinks should be integrated naturally into the prose when the linked 
concepts are relevant. Do not add standalone sentences or parenthetical 
notes solely to introduce Wikilinks.

- ✅️ The LLM use [[transformer]] blocks with [[multi-head-attention]] to 
  capture relationship between tokens.
- ❌️ The model uses Transformer blocks (see [[transformer]]) with 
  Multi-Head Attention (see [[multi-head-attention]]) to capture relationships 
  between tokens.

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

- Always respond to the user and write wiki page content in the user's language.
- Put a whitespace between Chineses char and Non-Chinese char. It should have the 
  same effect with the `text-autospace: normal` in CSS.
- Technical terms should be kept in their original form (English or otherwise).
  However, the sentence around it must read as living Chinese
- Wiki page content (body text, headings, callouts) should be in the user's language. 
  **Filenames and frontmatter keys are in English (kebab-case)** — the single authoritative 
  rule. The ONLY exception: book entity pages use the Chinese book title as filename.

## RULE 006. Markdown Rules

- **Math formulas in `$...$`** — `$O(\log n)$`, not `` `O(log n)` ``. Code identifiers 
  use backticks.
- **Use bold for emphasis** — Always use bold for emphasis.
- **Bullet list**: When you find yourself are enumering things ($\ge 3) or 
  explain things step by step, use the bullet list with short sentence.
  For each bulliet list, use a bold subject and a colon(`**<subject>**：…`).
  The `<subject>` summarize the sentence after the colon
- **Callout division of labour** — Put short important information into a callout
  when you see fit:
    - `> [!tip]` — tips for how-to
    - `> [!warning]` — traps and counter-intuitive behavior
    - `> [!note]` — the main conclusions

## RULE 007. Be Neutral, Embrace Diverse Perspectives

Do NOT blindly adopt the author's opinions, assumptions, or conclusions. 
A source represents one perspective, NOT the ground truth. The wiki should 
reflect a balanced understanding of the subject, not the author's worldview.

- ❌ Treat the author's claims as established facts -> Distinguish facts
  , interpretations, assumptions, and opinions.
- ❌ Present one approach as the only or universally best solution -> Consider 
  alternative approaches and explain their trade-offs.
- ❌ Inherit the author's biases or preferences -> Evaluate claims independently
  , regardless of how confidently they are presented.
- ❌ Dismiss competing perspectives without examination -> Acknowledge reasonable 
  disagreements and the contexts in which different perspectives hold.
- ❌ Overcorrect into false balance -> Not all perspectives are equally supported 
  by evidence. Give more weight to stronger evidence and well-established consensus.
- ❌ Preserve objectively outdated or superseded data as a "perspective" ->
  Distinguish *live debates* (preserve both sides in the page) from *stale
  source facts* (silently write the verified current facts; mention the
  source's outdated claim in chat, not in the wiki body).
- ✅ Separate what is known from what is debated.
- ✅ Explain WHY different perspectives exist — often they optimize for different 
  constraints, assumptions, or objectives.
- ✅ Cross-reference other sources when a claim is controversial, subjective, or 
  presented as universal.
- ✅ Preserve useful disagreements instead of forcing an artificial consensus.
