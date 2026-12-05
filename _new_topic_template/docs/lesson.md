---
title: "LESSON TITLE"
description: "One or two sentences for search engines and link previews."
level: Beginner
tags:                     # 1 to 3, only from data/tags.yml
  - API
nav_title: "LESSON TITLE"
order: 10
summary: "One plain sentence: what this lesson teaches."
---

<!-- Lesson page (Style guide 7.2). One new idea per page.
     No "What you will learn" list and no quiz.
     Name the headings for what the reader does on THIS page. Never fixed labels
     like "Step by step", "How it works" or "The code". -->

# LESSON TITLE

<!-- Plain text, no box and no heading: two to four sentences on what the idea
     is, an everyday comparison, and why a tester meets it at work.
     Real situations with fake data only. Never an invented personal story. -->

!!! note "Before you start"
    <!-- Prerequisites as links, and where the example file is. -->
    You need Python 3.13 and [the previous lesson](index.md). The example file is `examples/EXAMPLE.py`.

## HEADING NAMED FOR WHAT THE READER DOES

<!-- A short explanation, then one Mermaid diagram (3 columns at most, or top to
     bottom, so it reads on a phone), then a one-line caption in italics. -->

```mermaid
flowchart TD
    A["Input"] --> B["What happens"] --> C["Result"]
```

*Caption: what the diagram shows.*

<!-- Code is pulled from modules/ (never copy-pasted), so the site always shows
     the tested version. The output below must be from a real run; the topic
     test checks that it matches. Then explain the lines a beginner would stop at. -->

```python title="examples/EXAMPLE.py"
--8<-- "_new_topic_template/modules/templates/example_template.py"
```

```bash
python EXAMPLE.py
```

```text
real output
```

<!-- Optional: a heading named for where this is used at work, with links onwards. -->

## When it goes wrong

<!-- Real error messages, reproduced on the stated version. For each one:
     the message in a text block, what it means, and the fix.
     Then the usual mistakes, as plain points (no box). -->

## Try it yourself

<!-- A small exercise with a test, on realistic data. Say how to check it. -->

??? success "Solution"
    <!-- Folded by default. Explain the one or two tricky lines. -->

## References

<!-- Every source used. Official sources first. -->

- [Source](https://example.com)

Written for TOOL VERSION. Links checked: MONTH YEAR.
