---
title: "How to Use This Site: Paths, Pages, Downloads and Help"
description: "How myOpenSDET works: pick a learning path or jump to today's task, how topic pages and lessons are built, how to read the boxes and tabs, where to download each topic's files, how to track your progress, and where to get help."
level: Beginner
tags:
  - Getting started
nav_title: "How to use this site"
order: 10
summary: "Pick a path, read a page, copy the files, track your progress, ask for help."
updated: "2026-12-05"
---

# How to use this site

This site teaches the work of an SDET (a tester who writes code) through real tasks: "test this API", "check the order was saved", "set up BDD for the team". Every page shows exactly what to type and what you should see. Every topic comes with files you can download and use at work. This page shows how it all fits together, so you never wonder where to go next.

The site is like a driving school with a good map. A learning path is the route from your first lesson to the motorway. The topic pages are the stops on the way. At each stop, someone sits next to you and says exactly what to do, and what you should see when you've done it.

At work nobody hands you a course. You get a task, a deadline and a codebase you've never seen. The topic pages here are written the same way: they start from a manager's request and walk through how an experienced tester thinks it through, step by step. Learning this way also teaches you how to learn a new area fast, which you'll do for your whole career.

!!! note "Before you start"
    Nothing. Read this page first, then [set up your computer](../environment-setup/index.md).

## Find your way around

### 1. Pick where to start

Pick the one that fits you today:

| If you... | Start with |
| --- | --- |
| Have never written code | The [Manual tester to automation](../../learning-path.md#manual-tester-to-automation) path |
| Can write some Python and want to build a test suite | The [Build a whole test suite](../../learning-path.md#build-a-whole-test-suite) path |
| Already automate tests and plan testing for a team | The [Design how a team tests](../../learning-path.md#design-how-a-team-tests) path |
| Have an interview coming up | The [Interview prep in 4 weeks](../../learning-path.md#interview-prep-in-4-weeks) path |
| Have a task at work right now | The "I need to…" list on the [home page](../../index.md), then that topic |
| Aren't sure what you know | The [Skills Matrix](../skills-matrix.md): tick what you can do; the first empty box is your next lesson |

You don't have to go in order. Every page has a **Before you start** box that says what to read first.

### 2. Read a topic page

A **topic** is one area of the work, like [API testing](../../api-testing/index.md). Its first page walks through one real task:

1. **The request**: the idea in one everyday sentence, and what your manager asks for.
2. **Before you start**: what to read or install first.
3. **Jump to what you need**: the topic's lessons, each one skill.
4. **Nine numbered sections**, the way an experienced tester handles any new task. They follow the [9-step playbook](../../working-as-a-qa/learning-a-new-area/index.md), and each one is named for that topic's task.
5. **Habits and warning signs**, and **If you get stuck**: how experienced testers work here, and the first things to try when it doesn't work.
6. **Templates**: the files to use at work, ready to copy, with a link to the whole folder on GitHub.
7. **Official resources**: where to read more.

### 3. Read a lesson

A **lesson** teaches one skill, like [writing step definitions](../../automation-testing/bdd/step-definitions.md). It opens with the idea in a few plain sentences. Then you build it, one numbered step at a time, under a heading named for what you're doing, like "Call the API, then read the row".

Near the end, most lessons have the same parts, so you know where to look:

| Part | What it gives you |
| --- | --- |
| When it goes wrong | Real error messages, the usual mistakes, and how to fix each one |
| Try it yourself, or Your task | An exercise, with the answer folded away |
| References | The official documentation |

When you finish a lesson, click **Mark this lesson as done** at the end.

### 4. Know the boxes

| Box | Means |
| --- | --- |
| **Before you start** | Read or install this first |
| A note with an orange line | A warning: something that can break, or leak a secret |
| **Solution** or **Answer**, folded | Click it to open. Try first, then look |

Code is in two kinds of boxes. The first is what you type. The box under it, with plain text, is what you should see. Tabs (like **macOS and Linux** and **Windows**, or **behave** and **pytest-bdd**) show the same step in different ways: pick yours.

Every output on this site comes from a real run. Yours will match, except:

- **Times.** `in 0.48s` may be `in 0.61s` on your computer.
- **Paths.** `...` stands for the start of a long folder path, which is different on every computer.
- **Versions.** The last line of each page says which versions it was written for. Use those, and what you see will match.

### 5. Copy the files and run them

Each topic's **Templates** section has every file in its own tab, with a **copy** button. The whole folder is also on GitHub. Each file starts with a line saying where it came from: keep it. The code is free to use at work, under the [MIT license](../../about.md#free-to-use-with-credit).

[Environment setup](../environment-setup/index.md) shows how to install Python and Docker, then run a topic's files, step by step.

### 6. Track your progress

- **Mark this lesson as done** at the end of a lesson.
- Tick what you can do in the [Skills Matrix](../skills-matrix.md).

Both are saved only in your own browser, on this computer. Nothing is sent anywhere, and you don't need an account.

### 7. Look up words, search, get help

- **A word you don't know?** The [Glossary](../../glossary.md) explains every testing word in plain English. Short forms like API and BDD have a dotted underline: point at one (or tap it on a phone) to see what it means.
- **Looking for something?** Use the search box at the top of every page, or browse pages by [tag](../../tags.md).
- **Stuck?** First the page's **When it goes wrong** section, then the topic's **If you get stuck** section.
- **Something on a page is wrong or unclear?** Answer **No** under "Was this page helpful?" at the end of the page, and tell us what was unclear. Or use the "Edit this page" button at the top of the page.

## When it goes wrong

- **Your output doesn't match the box.** Check the versions in the last line of the page against yours (`python --version`, `python -m pip list`). Then check you're in the right folder, with the virtual environment on. Different times and paths are fine.
- **A page says "Coming soon".** That topic is still being written. The [Learning Path](../../learning-path.md) shows what's ready, and the [Changelog](../../changelog.md) shows what's new.
- **Your ticks and "done" marks are gone.** They're saved in the browser, so a private window, another browser, or clearing the site's data starts again from empty.
- **A command fails before the tests even start.** It's almost always the setup. Go back to [Environment setup](../environment-setup/index.md#when-it-goes-wrong).

- **Reading without running.** You learn by typing the commands and seeing the result yourself. Run every step.
- **Opening the solution first.** Try for ten minutes. Getting stuck, then finding the way out, is the real lesson.
- **Skipping "Before you start".** Most confusion comes from a missing earlier step.
- **Trying to learn everything before starting.** Pick one task and finish it. Then the next.

**`ModuleNotFoundError: No module named 'pytest'`**, in the first lesson you try.
The virtual environment isn't on, or it was never made. Do steps 6 and 7 of [Environment setup](../environment-setup/index.md#7-run-your-first-tests), then try again.

## Try it yourself

Find the lesson that explains what to do when pytest-bdd says `Step definition is not found`. Use the search, not the menu.

??? success "Solution"
    Search for `Step definition is not found`. It's in [Step definitions](../../automation-testing/bdd/step-definitions.md#when-it-goes-wrong), under "When it goes wrong": a step's text doesn't match any pattern, often because of a typo.

## References

- [Learning Path](../../learning-path.md): every path, step by step
- [Skills Matrix](../skills-matrix.md): what you can already do
- [Glossary](../../glossary.md): every testing word in plain English
- [About](../../about.md): who writes this site, the licenses, and your privacy

Written for everyone starting out. Links checked: November 2026.
