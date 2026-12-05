---
title: "When the CI Pipeline Fails: Read the Log, Re-run, Flaky or Real"
description: "A routine for any red GitHub Actions run: find the first failed step, sort the failure into pipeline, environment, flaky or real bug, and act. With five failures reproduced on purpose: a YAML mistake, a missing package, a wrong action version, a timeout and a test that fails only sometimes."
level: Intermediate
tags:
  - CI/CD
  - Debugging
nav_title: "When the pipeline fails"
order: 110
summary: "Sort a red run in minutes: pipeline, environment, flaky or a real bug."
updated: "2026-12-05"
---

# When the pipeline fails

Most red runs are not new bugs in the product. Some are mistakes in the pipeline file, some are the environment, some are flaky tests, and some are real bugs. Each needs something different. This page gives you a routine to tell them apart, and five failures made on purpose, so you know each one when you see it.

A red run is a smoke alarm. First find which room the smoke is in. Then decide: real fire, burnt toast, or a dead battery. Pulling the battery out because it rang once is how fires get missed.

When the pipeline is red, the team can't merge. Everyone looks at whoever is "the test person". Being fast and calm here, and right about what kind of failure it is, matters more than almost anything else on this topic.

!!! note "Before you start"
    Read [What a pipeline is](what-a-pipeline-is.md) and [Run pytest in the pipeline](run-pytest-in-the-pipeline.md). The failures below are from the branch [practice-failures](https://github.com/myopensdet/ci-practice/tree/practice-failures) of the practice repository. You can open every run.

## Sort a red run

1. **Find the first red step.** Open the run, the red job, and the first step with a red cross. Later failures are often caused by the first one.

2. **Read Annotations first.** The run's summary page lists one line per error. For the run with four failing jobs, that was:

    ![The run Add pipelines that fail on purpose: four jobs, missing-package, wrong-action-version, too-slow and sometimes-fails, all failed or cancelled. Box 1 is the Annotations list with five errors](../../assets/images/ci-cd/failures.png){ loading=lazy }

3. **Sort it into one of four kinds.**

    | Kind | Signs | Who fixes it |
    | --- | --- | --- |
    | **The pipeline itself** | "Invalid workflow file", "Unable to resolve action", fails in "Set up job" | Whoever changed the workflow file. Often you |
    | **The environment** | Install failed, can't reach a server, timeout, "disk full" | You, or the platform team |
    | **A flaky test** | Fails, then passes on re-run with no change. Error mentions time, waiting or order | You (the test), then the team |
    | **A real bug** | A test fails with a clear wrong value, again on re-run, and on your computer | The developer who made the change. You report it |

4. **Re-run once, never more.** **Re-run failed jobs** runs only the red jobs again, on the same code. If it passes, you have a flaky test: note it and fix it this week. If it fails the same way, it's real. Re-running five times until green hides bugs.

5. **Write down what you found.** One line, where the team sees it: "Tests red on #123: real bug, `test_total_with_coupon` gets 4997 instead of 4998, from the discount change. @developer". Or: "flaky, `test_order_appears` timed out, passed on re-run, ticket TEST-42".

## The usual failures, made on purpose

### A mistake in the YAML file

One line was indented two spaces less than the line above it. Nothing ran: the run failed in 0 seconds.

![The run for .github/workflows/broken.yml: Failure, no jobs, This workflow graph cannot be shown. Box 1 is the annotation: Invalid workflow file, .github/workflows/broken.yml#L11, You have an error in your yaml syntax on line 11](../../assets/images/ci-cd/invalid-workflow.png){ loading=lazy }

**Kind:** the pipeline. **Fix:** look at the line in the message and the one above it. Check the file with actionlint before you push, as in [Reading workflow YAML](reading-workflow-yaml.md#when-it-goes-wrong).

### A package is missing

The job installed only pytest, then ran the database tests:

```text
collected 0 items / 1 error
ImportError while importing test module '/home/runner/work/ci-practice/ci-practice/tests_db/test_orders.py'.
E   ModuleNotFoundError: No module named 'psycopg'
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.10s ===============================
##[error]Process completed with exit code 2.
```

**Kind:** the environment. Exit code `2` (not `1`) means pytest stopped before running any test. **Fix:** add the package, pinned, to the requirements file the job installs. On your computer it worked because you had installed it by hand.

### A wrong action version

```yaml
- uses: actions/checkout@v99
```

```text
Unable to resolve action `actions/checkout@v99`, unable to find version `v99`
```

**Kind:** the pipeline. The job fails in **Set up job**, before any step. **Fix:** use a version that exists. Copy the full commit id from the action's releases page, with the version in a comment.

### The job ran out of time

A step that never finished, with `timeout-minutes: 1` on the job:

```text
The job has exceeded the maximum execution time of 1m0s
The operation was canceled.
```

**Kind:** usually the environment or a stuck test. The job shows as **cancelled**, not failed. **Fix:** find the last line printed before the stop. That's where it hung. Common causes: a test waiting for a server that isn't there, a dialog in a UI test, a command waiting for keyboard input.

### A test that fails only sometimes

A test that depends on luck, like a real test that depends on timing:

```text
Rolled 0
Timed out waiting for the order to appear
##[error]Process completed with exit code 1.
```

Re-run failed jobs, with no change to the code. The second try failed the same way. The third try passed:

```text
Rolled 1
Order appeared
```

**Kind:** flaky. GitHub keeps all three attempts, and `gh run view <run-id> --attempt 1` shows the first. **Fix:** a test that passes on some tries and fails on others tells you nothing. Find what changes between tries: time, order, shared data. See [fix a flaky test](../../automation-testing/flaky-tests/index.md). Until it's fixed, mark it, and tell the team it's known, so nobody "fixes" it by re-running.

## When it goes wrong

- **Everything is red after a change nobody made.** A new release of a package, an action or the runner image. Pinned versions (`==` and commit ids) prevent most of this. Check what changed in the **Set up job** log: it names the runner image version.
- **It's red only on the pull request from a fork.** Secrets are missing there on purpose. See [Secrets and variables](secrets-and-variables.md).
- **Re-running "fixed" it, and you moved on.** The test will fail again, at a worse time. Write it down the first time.
- **The log is thousands of lines.** Search the page for `FAILED`, `Error` or `##[error]`. Or download it: `gh run view <run-id> --log-failed` prints only the failed steps.
- **You think it's a real bug, but it passes on your computer.** Compare versions (Python, packages, browser) and data. Run the exact command from the log, in a fresh clone.

## Try it yourself

A run is red. The **Run the tests** step shows `FAILED tests/test_login.py::test_login_ok - TimeoutError: page.goto: Timeout 30000ms exceeded.` You click **Re-run failed jobs**, and it passes. What kind is it, and what do you do next?

??? success "Solution"
    It looks **flaky**, or it's the **environment**: the test server was slow or down for a moment. One pass after a re-run doesn't make it fine. Note it where the team tracks test problems, with the run link and the error. Then look at how often it happens: if `test_login_ok` timed out before, it's flaky and needs fixing. If many tests timed out at the same time, ask whether the test server had a problem.

## References

- [GitHub Docs: Re-running workflows and jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)
- [GitHub Docs: Using workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)
- [pytest: exit codes](https://docs.pytest.org/en/stable/reference/exit-codes.html)
- [GitHub CLI: gh run rerun](https://cli.github.com/manual/gh_run_rerun)

Written for GitHub Actions and pytest 9.2. Outputs captured December 2026. Links checked: December 2026.
