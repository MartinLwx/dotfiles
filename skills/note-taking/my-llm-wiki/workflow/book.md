## Book Digest Workflow

The book entity wiki page is located in `./wiki/entity/<title>.md`.

Book entity pages should wikilink the concepts they cover.
Each concept page cites back to the clippings source 
with `[[<book-title>]]`. This forms a bidirectional graph.

Book entity pages feed the `books.base` board (filter:
`file.hasTag("书籍")`, hierarchical tag matching
The authoritative property list lives in `wiki/base/books.base`: 
read the actual file before creating a book page, and backfill 
every declared property as frontmatter

## Book Entity Page Template

For book entity wiki page, you should add these following frontmatter

```yaml
---
title: <书名>
tags: [...]
aliases: []
author: <作者名>
pages: <页数>
price: <定价数字>
publisher: <出版社>
published_at: <YYYY-MM>
read_at: <阅读日期 YYYY-MM-DD>
source_cnt: <N>
summary: <一句话总结>
created_at: <YYYY-MM-DD>
modified_at: <YYYY-MM-DD>
---
```

Ask user if these information are not provided.

The custom fields (`author`, `pages`, `price`, `publisher`,
`published_at`, `read_at`) are picked up by the `books.base`
board for column display.

The standard sections:

```
## 定义 [coverage: low/medium -- N sources]
## 核心思想 [coverage: low/medium -- N sources]
## 章节结构 [coverage: low/medium -- N sources]
## 阅读信息 [coverage: low -- 1 source]
```


## Conventions

- Book entity page: Chinese-title filename (the only exception to
  the English-kebab-case filename rule)
