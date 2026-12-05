---
title: "When the Pipeline Runs: Triggers, Schedules, Matrix, Concurrency and Timeouts"
description: "Control when and where GitHub Actions runs your tests: push and pull_request with branch and path filters, a nightly schedule, a Run workflow button, a matrix for two Python versions, concurrency that cancels outdated runs, and a time limit. Each one shown with a real run."
level: Intermediate
tags:
  - CI/CD
nav_title: "When and where it runs"
order: 90
summary: "Triggers, a nightly run, two Python versions, cancelling old runs, time limits."
updated: "2026-12-05"
---

# When and where it runs

A pipeline that runs too little lets bugs in. One that runs too much makes people wait, and they start to ignore it. This page tunes the test workflow: when it starts, on which versions, and when it gives up.

Think of it as a timetable. Some trains leave on every change. Some leave once a night. Some wait for someone to press a button. And when a newer train is ready, the old one is cancelled.

The first complaint about a pipeline is usually "it's slow" or "it ran twice". Both are fixed in this part of the file. A tester who can tune it earns the team's trust quickly.

!!! note "Before you start"
    Read [Reading workflow YAML](reading-workflow-yaml.md) and [Tests on pull requests](tests-on-pull-requests.md).

## Tune the test workflow

This is the practice repository's test workflow after this page. The steps below go through the new parts:

```yaml
--8<-- "modules/infrastructure/ci_cd/templates/practice/tests.yml"
```

1. **Run on pushes to `main` only, and on every pull request.**

    ```yaml
    on:
      push:
        branches: [main]
      pull_request:
    ```

    Before this, `push:` ran on every branch. A push to a branch with an open pull request then started the tests twice: once for the push and once for the pull request. You saw that in [Tests on pull requests](tests-on-pull-requests.md), where `playwright` was listed twice. Now branches are tested through their pull request, and `main` after each merge.

2. **Skip changes that can't break the tests.**

    ```yaml
        paths-ignore: ["**.md"]
    ```

    A change to `README.md` was pushed to `main` after this. The **Hello** and **UI tests** workflows ran, and **Tests** didn't start at all. Careful: if a **required** check never starts, the pull request waits for it forever. Use `paths-ignore` only on workflows that aren't required, or keep the list very short.

3. **Run every night.**

    ```yaml
      schedule:
        - cron: "30 2 * * *"
    ```

    The five fields are minute, hour, day of month, month and day of week. `30 2 * * *` means 02:30 every day, in **UTC**. Nightly runs are for the slow tests nobody wants to wait for, and for catching things that change without a commit: a new package version, an expired certificate, test data that ran out. Somebody must **own** the nightly result and read it each morning, or it's useless. Scheduled runs use the default branch, and can start some minutes late when GitHub is busy.

4. **Keep the button.** `workflow_dispatch:` adds **Run workflow** on the Actions tab. From the command line:

    ```bash
    gh workflow run tests.yml
    ```

    Use it to run the tests again after the test environment was fixed, without pushing anything.

5. **Run on two Python versions.** A **matrix** makes one copy of the job per value:

    ```yaml
        strategy:
          fail-fast: false
          matrix:
            python-version: ["3.12", "3.13"]
    ```

    ![The matrix run: Run the tests on two Python versions, nightly and on demand. Box 1 is the two jobs pytest (3.12) and pytest (3.13), both green. Box 2 is the two artifacts, test-reports-python-3.12 and test-reports-python-3.13](../../assets/images/ci-cd/matrix-run.png){ loading=lazy }

    The two jobs run side by side, so the run takes about as long as one. `${{ matrix.python-version }}` puts the value into each copy. The artifact name has it too, or the two uploads would clash. `fail-fast: false` lets both finish when one fails, so you see every failure, not just the first.

6. **Cancel runs nobody needs.**

    ```yaml
    concurrency:
      group: tests-${{ github.ref }}
      cancel-in-progress: true
    ```

    Runs in the same **group** don't run at the same time. Here the group is the branch. The workflow was started twice on `main`, 6 seconds apart. The first run was cancelled, with this annotation:

    ```text
    Canceling since a higher priority waiting request for tests-refs/heads/main exists
    ```

    ![The Actions tab: box 1 is the second run, Tests #14, green. Box 2 is the first run, Tests #13, with the grey cancelled mark](../../assets/images/ci-cd/actions-list.png){ loading=lazy }

    Only the newest change matters, so you don't wait for old runs. On `main` some teams prefer `cancel-in-progress: false`, so every merge is tested in full.

7. **Set a time limit.** `timeout-minutes: 15` stops a job after 15 minutes. Without it, GitHub's limit is **6 hours**. One test that hangs on a dialog would hold the runner, and the people waiting, all that time.

## When it goes wrong

- **The nightly run didn't happen.** Schedules only run from the default branch. In public repositories, GitHub also turns schedules off after 60 days with no activity in the repository. The Actions tab then shows a message, and a button to turn it back on.
- **The time looks wrong.** Cron in GitHub Actions is UTC. 02:30 UTC is 08:00 in New Delhi, and 21:30 the day before in New York in winter.
- **A matrix job is called `pytest (3.13)`, and the ruleset waits for `pytest`.** Required checks use the full name, with the matrix value. See [Tests on pull requests](tests-on-pull-requests.md#when-it-goes-wrong).
- **The pipeline didn't run for a change to the tests.** `paths` or `paths-ignore` match more than you thought. `"**.md"` is safe. A rule like `docs/**` may also match test files kept in `docs/`.
- **Runs keep getting cancelled.** Someone pushes every minute. That's concurrency doing its job. Ask for fewer, bigger pushes, or use a draft pull request.

## Try it yourself

Your team wants the UI tests to run on every pull request, but only for changes in `web/` or `tests_ui/`. They should also run every Monday at 06:00 UTC. Write the `on:` part.

??? success "Solution"
    ```yaml
    on:
      pull_request:
        paths:
          - "web/**"
          - "tests_ui/**"
      schedule:
        - cron: "0 6 * * 1"
      workflow_dispatch:
    ```

    `paths` lists what **must** change for the run to start. `1` in the last cron field is Monday (0 is Sunday). If the UI tests are a required check, don't filter them by path: see step 2.

## References

- [GitHub Docs: Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [GitHub Docs: Running variations of jobs (matrix)](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)
- [GitHub Docs: Control the concurrency of workflows and jobs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
- [crontab guru](https://crontab.guru/)

Written for GitHub Actions. Outputs captured December 2026. Links checked: December 2026.
