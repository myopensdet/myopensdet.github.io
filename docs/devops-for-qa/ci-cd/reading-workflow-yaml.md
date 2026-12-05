---
title: "Reading GitHub Actions Workflow YAML, Line by Line"
description: "Read any GitHub Actions workflow file: YAML basics for testers, then name, on, permissions, jobs, runs-on, steps, uses, with and run, explained line by line. With the real errors GitHub and actionlint give for the usual YAML mistakes."
level: Beginner
tags:
  - CI/CD
nav_title: "Reading workflow YAML"
order: 30
summary: "What each line of a workflow file does, and the mistakes to look for."
updated: "2026-12-05"
---

# Reading workflow YAML

Every pipeline in GitHub Actions is a YAML file. Once you can read one, you can read all of them: they use the same few words. This page reads the test workflow from the practice repository, line by line.

YAML is a shopping list with indents. A word followed by `:` is a heading. Everything indented under it belongs to it. A `-` starts one item in a list. That's most of it.

You will read workflow files far more often than you write them. When a run does something strange, like running twice or not at all, the answer is in this file.

!!! note "Before you start"
    Read [Your first workflow](your-first-workflow.md). You need no tools for this page. To check files on your own computer, step 3 uses Docker.

## Read the test workflow

1. **Learn the three YAML shapes.**

    ```yaml
    name: Tests                 # a key and a value
    on:                         # a key whose value is the indented block under it
      push:
    steps:                      # a list: each item starts with "- "
      - name: Get the code
      - name: Run the tests
    ```

    Indent with **spaces**, never tabs. Two spaces per level is usual. Things at the same level must line up exactly. `#` starts a comment that GitHub ignores.

2. **Read the file from the top.** This is the workflow from [Run pytest in the pipeline](run-pytest-in-the-pipeline.md):

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/tests-first.yml"
    ```

    | Line | Means |
    | --- | --- |
    | `name: Tests` | The name on the Actions tab and on pull requests |
    | `on:` | **When** it runs. Here: on every `push`, every `pull_request`, and by the **Run workflow** button (`workflow_dispatch`) |
    | `permissions: contents: read` | What the run may do to your repository. Read only: it can't change code, even if a tool in it is hacked |
    | `jobs:` | The list of jobs. Each job runs on its own fresh runner |
    | `pytest:` | The job's id, chosen by you. It's the name you see on the run page |
    | `runs-on: ubuntu-latest` | Which kind of runner. Linux is the usual and the cheapest |
    | `steps:` | What to do, in order. If one step fails, the steps after it are skipped |
    | `- name:` | The step's name in the log. Write it as plain words |
    | `uses: actions/checkout@3d3c...` | Run a ready-made **action**: someone else's code. Here, the one that copies your repository onto the runner |
    | `with:` | Settings for that action, like `python-version: "3.13"` |
    | `run:` | A shell command, typed as you would in a terminal |

3. **Read the `uses:` lines carefully.** `actions/checkout` means the repository `checkout` of the user `actions` on GitHub. After `@` comes the version. This file uses the full commit id, with the version in a comment:

    ```yaml
    uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    ```

    A version tag like `@v7` can be moved by the owner to point at new code. A commit id can't change. So the code that runs in your pipeline is the code you checked. Most security guides ask for this, and most companies do it.

4. **See what `run: |` does.** A `|` after a key means "the lines below are one block of text". With `run:`, each line is a command:

    ```yaml
    - name: Show the machine
      run: |
        echo "Operating system: $RUNNER_OS"
        python3 --version
    ```

5. **Find the words that start with `${{`.** These are filled in by GitHub before the step runs:

    | You see | Means |
    | --- | --- |
    | `${{ matrix.python-version }}` | The value for this copy of the job. See [When and where it runs](when-and-where-it-runs.md) |
    | `${{ vars.SHOP_URL }}` | A variable set in the repository's settings |
    | `${{ secrets.API_TOKEN }}` | A secret set in the repository's settings. See [Secrets and variables](secrets-and-variables.md) |
    | `${{ github.ref }}` | Facts about this run, like the branch |

## When it goes wrong

- **A step is indented one space less than the others.** GitHub can't read the file and doesn't run anything. This file in the practice repository has `run:` two spaces too far left:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/broken.yml"
    ```

    The run fails in 0 seconds with one annotation:

    ```text
    Invalid workflow file: .github/workflows/broken.yml#L11
    You have an error in your yaml syntax on line 11
    ```

- **A key has a typo, like `runs_on` instead of `runs-on`.** The YAML is fine, but GitHub doesn't know the word. **actionlint** finds this before you push. It runs in Docker:

    ```bash
    docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -no-color
    ```

    ```text
    .github/workflows/broken.yml:23:3: "runs-on" section is missing in job "tests" [syntax-check]
       |
    23 |   tests:
       |   ^~~~~~
    .github/workflows/broken.yml:24:5: unexpected key "runs_on" for "job" section. expected one of "concurrency", "container", "continue-on-error", "defaults", "env", "environment", "if", "name", "needs", "outputs", "permissions", "runs-on", "secrets", "services", "snapshot", "steps", "strategy", "timeout-minutes", "uses", "with" [syntax-check]
    ```

    No output means no problems found.

- **`on: push` runs on every branch.** Without `branches:`, a push to any branch starts it. That's fine for small repositories. [When and where it runs](when-and-where-it-runs.md) limits it.
- **Tabs.** YAML doesn't allow tabs for indents. Set your editor to put spaces when you press Tab.
- **`yes`, `no`, `on` and `off` as values.** Some YAML readers turn them into true or false. Put text values in quotes: `"3.13"`, not `3.13` (which could be read as the number 3.13).

## Try it yourself

In the workflow from step 2, what would change if you deleted the line `workflow_dispatch:`? And what if you deleted `persist-credentials: false` from [the reports version](reports-and-artifacts.md)?

??? success "Solution"
    Without `workflow_dispatch:`, the **Run workflow** button disappears. Pushes and pull requests still start it.

    Without `persist-credentials: false`, `actions/checkout` leaves the run's GitHub token in the copied repository's git settings. Later steps, including test tools you installed, could read it. With `false`, the token is removed after the code is copied.

## References

- [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitHub Docs: Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [YAML in Y minutes](https://learnxinyminutes.com/yaml/)
- [actionlint](https://github.com/rhysd/actionlint)

Written for GitHub Actions and actionlint 1.7.12. Outputs captured November and December 2026. Links checked: December 2026.
