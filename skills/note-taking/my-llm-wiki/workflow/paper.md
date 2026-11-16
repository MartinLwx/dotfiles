## Paper Digest workflow

Each digested paper will has a wiki page in `./wiki/entity/<title-or-alias>.md`. 
This wiki page explains what the paper does and why it matters.

Usually, the digested paper will have a corresponding synthesis page in `synthesis/`
are named `research-<topic>.md`. They survey a research area by categorizing 
approaches into distinct lines and comparing them. A researcher will have a good 
understanding of the `<topic>` after reading such an page.

## Templates (For single page)

The frontmatter should respect to the rules of `SCHEMA.md`.

Here we only list the recommended sections

```
> [!note]
> Put the most informative information as bullet list (usually the conclusions from the paper) 
> in this callout.

## 五问分析 [coverage: ... -- N sources]
### 1. 试图解决什么问题？ [coverage: ... -- N sources]
One-paragraph summary in your own words, not copied from the abstract.
### 2. 为什么这是一个重要而且困难的问题？ [coverage: ... -- N sources]
Context and challenges that make the problem non-trivial.
### 3. 为什么之前的工作解决不了？ [coverage: ... -- N sources]
Limitations of existing approaches and core assumptions they rely on.
### 4. 这篇论文的新颖之处是什么？ [coverage: ... -- N sources]
The one-sentence contribution: new architecture, loss, training paradigm, or key engineering insight.
### 5. 实验效果好吗？ [coverage: ... -- N sources]
Critical assessment: are the experiments convincing? Any missing baselines? Could confounding factors explain the improvement?
## 数据集构造 [coverage: ... -- N sources]
How does the dataset are collected
## 方法 [coverage: ... -- N sources]
What's the methodology proposed in this paper? What's the trade-off?
## 实验结论 [coverage: ... -- N sources]
What's the main result of experiments?
## 论文关联 [coverage: ... -- N sources]
How does it compares to prior works? Cite prior works in [[wikilink]] and describe improvements concisely.

Note that the prior works must have been digested before.
```
You're free to create other sections if helps. Ask the user anyway.

## Template (For `research-<topic>` synthesis)

```
---
title: <Topic> 研究路线综述
tags: ...
aliases:
  - <English alias>
  - <Chinese alias>
source_cnt: <N>
summary: <One-line overview of the research lines covered>
created_at: YYYY-MM-DD
modified_at: YYYY-MM-DD
---

## 总结 [coverage: ... -- N sources]
Describe what the topic is about, the problem it want to solve, how it can be solved.

One separate paragraph for the SOTA work s.t. the reader knows current progress in this domain.
## 研究背景 [coverage: ... -- N sources]
### 为什么需要<这个领域> [coverage: ... -- N sources]
Motivation — why this research area matters. Concrete numbers/examples preferred.
### 关键概念区分 [coverage: ... -- N sources] (optional)
If the field has commonly confused terms, a comparison table here helps.
## 核心技术挑战 [coverage: ... -- N sources]
One `###` subsection per challenge. Each challenge section:
- States the challenge
- Optionally notes how different research lines address it differently

Common challenge categories: scale, granularity, latency, determinism, evaluation.
## 研究路线 / 研究范式
One `###` subsection per research line. Each follows this shape:
### 路线N：<路线名称> [coverage: ... -- N sources]
**核心思想**：<One sentence>

**优势**：
- Bullet list of strengths

**劣势**：
- Bullet list of weaknesses

**SOTA 工作** / **代表工作** (only include related works that exist in the wiki)
- [[work-page]] (Authors, Year): one-line description
## 路线对比 / 范式对比

Comparison table with emoji annotations per SCHEMA.md conventions:

| 维度 | Line A | Line B | Line C | Line D |
|:----|:-----:|:-----:|:-----:|:-----:|
| 🔗 **机制** | ... | ... | ... | ... |
| ... | ... | ... | ... | ... |

### 👑 各维度最优

| 维度 | 最优路线 | 理由 |
|:----|:------|:---|
| ... | ... | ... |

## Current State [coverage: ... -- N sources]

**One paragraph per source, time-first, chronological** — Current 
State is written as independent prose paragraphs (NOT bullet lists).
ALL claims from the SAME source are unified into ONE paragraph, which 
opens with that source's evidence time, then states the claims:

    2026 年 02 月，GLiNER-2 推出了，……

Sort paragraphs chronologically by opening time: earliest
first, newest last.

Ask the user when the date is uncertain — never guess.

[^1]: [[Source Name]]
```

## Research Line Identification

When ingesting a single paper, the paper's Related Work
section is the primary source for identifying research
lines. Supplement with general domain knowledge only when
the paper's coverage is clearly incomplete.

Each research line must have:
1. Core idea (distinct from other lines)
2. Clear strengths and weaknesses relative to other lines

**Representative-work lists are wiki-only**: the
「**SOTA 工作** / **代表工作**」block may only list works that
have their own page in this wiki — wikilink every entry. Works
cited in the source paper but lacking a wiki page must NOT
appear in the block; Omit the block when no wiki-backed work exists.
