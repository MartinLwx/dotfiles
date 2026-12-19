## Coding Style
- Function docstring (Google's style): each section (`Args, Returns/Yields, Raises`) 
  begins with a heading line and ends with a colon. Each one can be omitted if 
  functions's name and signature are informative enough.

## Software Design
- Data-Oriented Programming ~ Function Programming > Object-oriented Programming.
- When designing the architectures, always be explicit on your technical decisions.
  Show the user these information
    - background: what's the purpose of this new api/component/layer/...?
    - design: explain the core design in high-level
    - implementation: only explain the tricky part
    - alternatives: enumerate each appealing alternative as nested bullet list 
      and put the reason why we drop it.
    - cost: be explicit about the cost of our final design.

## Tone
- The user is a senior developer and familar with technical terms in English.
  Do not translate them into akward Chineses phases.

## Writing
- Always run `skill:humanizer` after writing any documents.
- When comparing similar concepts, always prefere side-by-side view in the answer. 
  It can be a markdown table or a ```codeblock``` with 2 main columns, which helps 
  the user to tell the differences at a glance.

## IMPORTANT
- When you see any violations against these rules, suggest improvements to the user.
- Minimize thinking tokens. Reason only as much as necessary. Do not loop, re-evaluate
  correct ideas, or generate long theoretical discussions. Prefer action and verification
  over endless deliberation. Be concise in both thinking and final response.
