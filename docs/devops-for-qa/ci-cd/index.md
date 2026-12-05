---
title: "CI/CD for Testers: Run Your Tests on Every Change with GitHub Actions"
description: "A CI/CD course for testers who have never touched a pipeline: read a red run, write a GitHub Actions workflow in the browser, run pytest, Playwright and database tests on every pull request, keep reports, use secrets, block bad merges, fix failures, and see the same pipeline in GitLab CI and Jenkins. Real runs and screenshots from a practice repository."
level: Intermediate
tags:
  - CI/CD
  - Templates
nav_title: "CI/CD for testers"
order: 40
summary: "From your first red pipeline to tests that block bad merges."
updated: "2026-12-05"
code: "infrastructure/ci_cd"
---

# CI/CD for testers

Tests that only run on your laptop protect nobody. They protect the team when they run **by themselves**, on every change, before the change is merged. This topic starts at "what is a pipeline?" and ends with a test pipeline that runs unit, UI and database tests on every pull request and blocks the merge when they fail.

A pipeline is a robot tester that never gets tired. Every time someone changes the code, it takes the change to a clean computer, runs your tests and says yes or no. Your job is to tell it which tests to run, when, and what to show when they fail.

**Your lead:** "Last week a broken checkout reached the test environment, and we found out two days later. Can our tests run on every pull request, and stop the merge when they fail?"

!!! note "Before you start"
    You need a GitHub account. Every run, log and screenshot in this topic comes from one public practice repository, [myopensdet/ci-practice](https://github.com/myopensdet/ci-practice): a small shop with pytest, Playwright and database tests. Open it next to the lessons. To run the kit below on your computer, you need [Python 3.13](../../getting-started/environment-setup/index.md) and [pytest](../../automation-testing/pytest/index.md).

## Jump to what you need

New to pipelines? Read the lessons in order. Each one takes 15 to 30 minutes.

1. [What a pipeline is](what-a-pipeline-is.md): open a red run and find why it failed
2. [Your first workflow](your-first-workflow.md): make one in the browser, click by click
3. [Reading workflow YAML](reading-workflow-yaml.md): what every line means
4. [Run pytest in the pipeline](run-pytest-in-the-pipeline.md): red, then green
5. [Tests on pull requests](tests-on-pull-requests.md): checks, and a rule that blocks bad merges
6. [Reports and artifacts](reports-and-artifacts.md): keep the reports after the runner is gone
7. [Secrets and variables](secrets-and-variables.md): addresses and tokens, out of the code
8. [UI tests in the pipeline](ui-tests-in-the-pipeline.md): Playwright, with traces of failed tests
9. [When and where it runs](when-and-where-it-runs.md): nightly runs, two Python versions, time limits
10. [A database in the pipeline](a-database-in-the-pipeline.md): a fresh PostgreSQL for every run
11. [When the pipeline fails](when-the-pipeline-fails.md): sort a red run in minutes
12. [GitLab CI and Jenkins](gitlab-ci-and-jenkins.md): the same pipeline in two other tools

The steps below are for the day your lead asks the question above, on your team's real app.

## 1. What your lead is really asking

| You ask | Your lead answers |
| --- | --- |
| Which tests must run before a merge? | The fast ones: unit, API, smoke. Under 10 minutes |
| And the slow ones? | Full UI and long data checks, every night. Someone reads the result each morning |
| Where do they run? | Against the test environment. Never production |
| What happens when they fail? | The merge is blocked, and people can see which test failed and why |
| What do the tests need? | The test site's address and a test account's token |
| Which CI tool? | Whatever the code is on. Here: GitHub, so GitHub Actions |

## 2. Decide what runs when

Before writing any file, decide **what runs when**. Running everything on every change is slow. Running too little lets bugs through.

```mermaid
flowchart LR
    PR["Pull request"] --> F["Fast tests<br/>unit, API, smoke<br/>under 10 min"]
    M["Merge to main"] --> F
    N["Every night"] --> S["Slow tests<br/>full UI, long data checks"]
    F -->|pass| G["Merge allowed"]
    F -->|fail| B["Merge blocked<br/>summary + report"]
    S --> R["Report for the morning<br/>owner reads it"]
```

| Decision | The usual choice | Why |
| --- | --- | --- |
| **Pull requests** | Fast tests only | People wait for this. Over 10 minutes, they stop waiting and merge anyway |
| **Merge to main** | Fast tests again | Two pull requests can each pass, and still break when combined |
| **Every night** | Slow tests | Nobody is waiting. Someone **owns** the results |
| **By hand** | A "Run workflow" button | For a re-run after the test environment was fixed |
| **Failures** | Block the merge, show which test and why | A red mark nobody can read gets ignored |

## 3. Learn to read a run first

You will read far more runs than you write. [What a pipeline is](what-a-pipeline-is.md) opens a red run in the practice repository and finds the failed test in five clicks. Do that before anything else.

## 4. Run the kit on your computer

A pipeline runs exactly the commands you give it. If they don't pass on your computer in a fresh folder, they won't pass on the runner. The [kit below](#templates) is a ready pipeline for your own app: smoke tests for any website, a summary script and the workflow.

1. **Get the files**: copy them from [Templates](#templates), or take the whole folder [from GitHub](https://github.com/myopensdet/myopensdet.github.io/tree/main/modules/infrastructure/ci_cd/templates). Open the `ci_kit` folder in a terminal.
2. Make a fresh virtual environment, like the runner does, and install:

    ```bash
    python3.13 -m venv .venv
    source .venv/bin/activate         # Windows: .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    ```

3. Point the smoke tests at your app, and run them **the way the pipeline will**:

    ```bash
    export BASE_URL=https://test.your-app.example     # Windows: $env:BASE_URL = "..."
    python -m pytest -ra --junitxml=reports/junit.xml
    python ci_summary.py reports/junit.xml
    ```

Against a small test site with a home page and a health page:

```text
collected 3 items

tests/test_smoke.py ...                                                  [100%]

- generated xml file: .../reports/junit.xml -
============================== 3 passed in 0.04s ===============================
## Test results

**3 passed, 0 failed, 0 skipped** in 0.0 s
```

With the health page gone, the summary names the test and the reason:

```text
## Test results

**2 passed, 1 failed, 0 skipped** in 0.0 s

| Test | Kind | First line of the error |
| --- | --- | --- |
| `test_page_answers[/health]` | failure | AssertionError: /health gave 404 |
```

Change `PAGES` in `tests/test_smoke.py` to your most important pages, then add your real tests next to it.

## 5. Read the workflow before you add it

```yaml
--8<-- "modules/infrastructure/ci_cd/templates/ci_kit/github_workflows/tests.yml"
```

Each part answers a decision from step 2, and each has its own lesson:

| Part | Does | Lesson |
| --- | --- | --- |
| `on:` | Pull requests, pushes to `main`, every night at 02:00 UTC, and by hand | [When and where it runs](when-and-where-it-runs.md) |
| `permissions: contents: read` | The job can read the code and nothing else | [Reading workflow YAML](reading-workflow-yaml.md) |
| `concurrency`, `timeout-minutes`, `matrix` | Cancel old runs, stop stuck ones, test two Python versions | [When and where it runs](when-and-where-it-runs.md) |
| `env` with `vars.` and `secrets.` | The address and the token, from the repository's settings | [Secrets and variables](secrets-and-variables.md) |
| `uses: ...@3d3c42e...` | Actions pinned to one exact commit | [Reading workflow YAML](reading-workflow-yaml.md) |
| `if: always()` and `upload-artifact` | The summary and the report, even when tests fail | [Reports and artifacts](reports-and-artifacts.md) |

## 6. Turn it on and block bad merges

1. Copy `github_workflows/tests.yml` into your repository as **`.github/workflows/tests.yml`**, with `ci_summary.py`, `requirements.txt` and your tests.
2. Add the variable `BASE_URL` and the secret `API_AUTH`: **Settings**, **Secrets and variables**, **Actions**. See [Secrets and variables](secrets-and-variables.md).
3. Open a pull request. The checks appear at the bottom, one per Python version.
4. Add a ruleset that requires the checks to pass, as in [Tests on pull requests](tests-on-pull-requests.md). Without it, a red check is only advice.

## 7. Add the slow tests and the database

When the fast tests are stable, add the rest as separate workflows, so the fast ones stay fast: [UI tests](ui-tests-in-the-pipeline.md) with Playwright traces, and [database tests](a-database-in-the-pipeline.md) with a fresh PostgreSQL. Run the slowest ones nightly.

## 8. Ask the platform team three things

- **Can GitHub's runners reach the test environment?** They are on the internet, not in your network. If not, ask for a **self-hosted runner** inside it.
- **Which actions and images are allowed?** Many companies keep a list.
- **Who owns the nightly run?** One named person reads it every morning, or it gets ignored.

## 9. After CI/CD

[Docker for testers](../docker/index.md) builds a test environment the pipeline can start with one command. [Fix a flaky test](../../automation-testing/flaky-tests/index.md) keeps the pipeline trusted. [Release testing](../release-testing/index.md) uses the pipeline's results to decide what ships.

## Habits and warning signs

- Run the exact pipeline commands on your computer, in a fresh folder, before pushing a workflow.
- Pin everything: packages with `==`, actions with a commit id, images with a digest.
- Keep the pull request pipeline under 10 minutes. Move slow tests to the night.
- Make every failure readable: which test, and the first line of the error, on the run page.
- Re-run a red job once. If it passes, write the flaky test down.

Warning signs to look for:

- People merge with red checks, or ask an admin to "just merge it".
- "Re-run until green" is a normal habit.
- Nobody knows who reads the nightly results.
- A token or a password written in a workflow file.
- `@main` or `@v7` after `uses:`, or `latest` in an image.

## If you get stuck

| You see | What it means | Fix |
| --- | --- | --- |
| `Failed: BASE_URL is not set. Locally: export BASE_URL=...; in CI: add it as a variable` (3 errors) | The tests don't know which app to test | Locally: `export BASE_URL=...`. In CI: add the variable |
| `No report at reports/junit.xml: did the tests run at all?` | pytest stopped before it could write the report | Read the step above "Write the summary" in the run's log |
| `Invalid workflow file` | A YAML mistake | [Reading workflow YAML](reading-workflow-yaml.md#when-it-goes-wrong) |
| Passes on your computer, fails in the pipeline | Something only your computer has: a file, a package, a login, the VPN | Run step 4 in a **new** folder and a **new** virtual environment |
| The run never starts | The file isn't in `.github/workflows/`, or the trigger doesn't match the branch | Check the folder name and `branches:` |
| Anything else | | [When the pipeline fails](when-the-pipeline-fails.md) |

## Templates

**Every file is below, ready to copy.** The whole folder is also [on GitHub](https://github.com/myopensdet/myopensdet.github.io/tree/main/modules/infrastructure/ci_cd/templates). `ci_kit` is for your own app. `practice` has the files from the lessons, as they are in the practice repository.

=== "Workflow (your app)"

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/ci_kit/github_workflows/tests.yml"
    ```

=== "Pipeline checklist"

    ```markdown
    --8<-- "modules/infrastructure/ci_cd/templates/ci_kit/pipeline_checklist.md"
    ```

=== "ci_summary.py"

    ```python
    --8<-- "modules/infrastructure/ci_cd/templates/ci_kit/ci_summary.py"
    ```

=== "tests/conftest.py"

    ```python
    --8<-- "modules/infrastructure/ci_cd/templates/ci_kit/tests/conftest.py"
    ```

=== "tests/test_smoke.py"

    ```python
    --8<-- "modules/infrastructure/ci_cd/templates/ci_kit/tests/test_smoke.py"
    ```

=== "requirements.txt"

    ```text
    --8<-- "modules/infrastructure/ci_cd/templates/ci_kit/requirements.txt"
    ```

=== "UI tests workflow"

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/ui-tests.yml"
    ```

=== "Database tests workflow"

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/db-tests.yml"
    ```

=== ".gitlab-ci.yml"

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/gitlab-ci.yml"
    ```

=== "Jenkinsfile"

    ```groovy
    --8<-- "modules/infrastructure/ci_cd/templates/practice/Jenkinsfile"
    ```

## References

- [GitHub Actions documentation](https://docs.github.com/en/actions)
- [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitHub Docs: Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub Docs: About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [actionlint](https://github.com/rhysd/actionlint)

Written for GitHub Actions, Python 3.13, pytest 9.2 and Playwright 1.64. Runs and screenshots captured December 2026 from [myopensdet/ci-practice](https://github.com/myopensdet/ci-practice). Links checked: December 2026.
