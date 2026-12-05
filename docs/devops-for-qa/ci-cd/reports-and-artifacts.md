---
title: "Test Reports in GitHub Actions: JUnit XML, HTML Reports, Job Summary and Artifacts"
description: "Keep the test results after the runner is gone: write JUnit XML and a pytest-html report, put a short summary on the run page, and upload the reports as an artifact, even when tests fail. Then download the artifact from the run page or with gh run download."
level: Beginner
tags:
  - CI/CD
  - Reporting
nav_title: "Reports and artifacts"
order: 60
summary: "Keep the reports after the runner is gone, and put a summary on the run page."
updated: "2026-12-05"
---

# Reports and artifacts

The runner is thrown away when the job ends, with every file on it. If your tests wrote a report, it's gone too, unless the pipeline keeps it. This page keeps two reports, and puts a short summary where people look first.

An **artifact** is a box of files the pipeline keeps after the runner is gone. You choose what goes in the box. GitHub keeps it for a number of days, and anyone who can see the run can download it.

When a test fails, the developer asks you "what failed, and how?". With the report kept, you send a link instead of running everything again. When the tests pass, the report is the proof they ran.

!!! note "Before you start"
    Read [Run pytest in the pipeline](run-pytest-in-the-pipeline.md). The reports come from [JUnit XML for pipelines](../../automation-testing/reports-and-logs/junit-xml-for-pipelines.md) and [HTML reports with pytest-html](../../automation-testing/reports-and-logs/html-reports-with-pytest-html.md). Add `pytest-html==4.2.0` to `requirements.txt`.

## Write the reports, keep them, read them

1. **Make pytest write the reports.** Change the test command:

    ```bash
    pytest --junitxml=reports/junit.xml --html=reports/report.html --self-contained-html
    ```

    `junit.xml` is for tools: GitHub, Jenkins and GitLab can all read it. `report.html` is for people. `--self-contained-html` puts everything in one file, so it opens after download.

2. **Add the summary script.** Copy `ci_summary.py` from the [templates of this topic](index.md#templates) into your repository. It reads `junit.xml` and writes the totals and every failure in a short table. In GitHub Actions it also writes to the file named in `GITHUB_STEP_SUMMARY`, and whatever is in that file appears on the run's page.

3. **Add two steps after the tests.** This is the whole workflow now:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/tests-reports.yml"
    ```

    The two new steps have `if: always()`. Normally, after a failed step, the steps after it are skipped. But a failed run is exactly when you need the report. `always()` runs them anyway.

    | Setting | Means |
    | --- | --- |
    | `name: test-reports` | The artifact's name on the run page |
    | `path: reports/` | What goes in the box: the whole folder |
    | `retention-days: 14` | GitHub deletes it after 14 days. The default is 90. Shorter keeps your storage small |

4. **Read the run's log.** Each step reports what it did:

    ```text
    Run the tests      - generated xml file: /home/runner/work/ci-practice/ci-practice/reports/junit.xml -
                       - Generated html report: file:///home/runner/work/ci-practice/ci-practice/reports/report.html -
                       ============================== 7 passed in 0.02s ===============================
    Write the summary  ## Test results

                       **7 passed, 0 failed, 0 skipped** in 0.0 s
    Keep the reports   With the provided path, there will be 2 files uploaded
                       Artifact test-reports has been successfully uploaded! Final size is 8772 bytes. Artifact ID is 15931022269
    ```

5. **Find the artifact on the run page.** Open the run. The number under **Artifacts** (1) says how many there are. Scroll down to the **Artifacts** list (2) and click the name to download a zip.

    ![The run Keep the test reports and write a summary: Success in 18 seconds. Box 1 is Artifacts: 1. Box 2 is the artifact test-reports, 8.57 KB, in the Artifacts list](../../assets/images/ci-cd/artifacts.png){ loading=lazy }

    Signed in, the summary table from step 2 is also on this page, under the job map.

6. **Or download it from the command line.** With the [GitHub CLI](https://cli.github.com/):

    ```bash
    gh run download 47516575423 -R myopensdet/ci-practice -n test-reports -D reports-from-ci
    ls reports-from-ci
    ```

    ```text
    junit.xml   report.html
    ```

    Open `report.html` in your browser:

    ![The pytest-html report from the pipeline: Python 3.13.18 on Linux, CI true, 7 passed, 0 failed, and the list of the 7 tests, each Passed](../../assets/images/ci-cd/report-from-artifact.png){ loading=lazy }

    The **Environment** table shows `CI: true` and a Linux platform: this report came from the runner, not from your computer.

## When it goes wrong

- **The artifact is missing after a failed run.** The upload step has no `if: always()`, so it was skipped. Add it.
- **`No files were found with the provided path: reports/. No artifacts will be uploaded.`** The tests never got to write the reports: the install step failed, or pytest crashed. The upload step only warns. Read the steps above it.
- **The summary step says `No report at reports/junit.xml: did the tests run at all?`.** Same cause. The script says so on purpose, so it doesn't look like "0 tests failed".
- **The HTML report opens without colours or with broken parts.** It was made without `--self-contained-html`, so its CSS file wasn't in the zip.
- **A report has secrets or real customer data in it.** Anyone who can see the run can download the artifact. In a public repository, that's everyone. Don't log tokens, and use [fake test data](../../automation-testing/data-driven/fake-data-with-faker.md).
- **Artifacts fill the storage.** Each plan has a storage limit. Keep `retention-days` short, and upload only what you read.

## Try it yourself

Change the upload step so it runs **only when the tests fail**, to save space. Which word replaces `always()`? What do you lose?

??? success "Solution"
    `if: failure()`. The step now runs only when an earlier step failed. You lose the proof on green runs: if someone asks "did the tests run on the release build?", there is no report to show. The [UI tests lesson](ui-tests-in-the-pipeline.md) uses `failure()` for Playwright traces, which are large and only useful when something broke.

## References

- [GitHub Docs: Storing and sharing data from a workflow](https://docs.github.com/en/actions/tutorials/store-and-share-data)
- [GitHub Docs: Adding a job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary)
- [actions/upload-artifact](https://github.com/actions/upload-artifact)
- [GitHub CLI: gh run download](https://cli.github.com/manual/gh_run_download)

Written for GitHub Actions, pytest 9.2 and pytest-html 4.2. Outputs captured December 2026. Links checked: December 2026.
