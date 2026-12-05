---
title: "The Same Test Pipeline in GitLab CI and Jenkins"
description: "Your next company may use GitLab CI or Jenkins instead of GitHub Actions. The same pytest pipeline, with triggers, a time limit, a cache, JUnit results and kept reports, written as .gitlab-ci.yml and as a Jenkinsfile, side by side with the GitHub Actions version."
level: Intermediate
tags:
  - CI/CD
nav_title: "GitLab CI and Jenkins"
order: 120
summary: "The same test pipeline as a .gitlab-ci.yml and a Jenkinsfile."
updated: "2026-12-05"
---

# GitLab CI and Jenkins

GitHub Actions is one of several CI tools. Many companies use **GitLab CI**, and many older ones use **Jenkins**. The ideas are the same: a trigger, a clean machine, steps, a time limit, results, kept files. Only the file changes. This page writes the test pipeline from this topic in both.

Moving between CI tools is like moving between cars from different makers. The pedals are where you expect. The radio buttons move around. Learn the pedals once.

You may join a team on Jenkins after learning on GitHub. If you can say "this `when: always` is the same as `if: always()`", you are useful on day one instead of week three.

!!! note "Before you start"
    Read [Run pytest in the pipeline](run-pytest-in-the-pipeline.md), [Reports and artifacts](reports-and-artifacts.md) and [When and where it runs](when-and-where-it-runs.md).

    **What was run for this page:** the commands inside both files were run in the same pinned `python:3.13.18-slim-bookworm` image, and passed (output below). The files themselves were **not** run on a GitLab or Jenkins server. Check them against your company's setup before you rely on them.

## Translate the pipeline

1. **Start from what the pipeline must do.** Whatever the tool:

    | Need | GitHub Actions | GitLab CI | Jenkins |
    | --- | --- | --- | --- |
    | The file | `.github/workflows/tests.yml` | `.gitlab-ci.yml` | `Jenkinsfile` |
    | When it runs | `on:` | `rules:` (or `workflow:`) | Branch and pull request jobs, set up in Jenkins; `triggers` |
    | The machine | `runs-on:` + `setup-python` | `image:` (a Docker image) | `agent` (a node, or a Docker image) |
    | The steps | `steps:` with `run:` | `script:` | `stages` with `sh` |
    | Time limit | `timeout-minutes:` | `timeout:` | `options { timeout(...) }` |
    | Test results | a summary step | `artifacts: reports: junit:` | `junit` |
    | Keep files | `actions/upload-artifact` | `artifacts: paths:` | `archiveArtifacts` |
    | Even on failure | `if: always()` | `when: always` | `post { always { ... } }` |
    | Secrets | Settings, then Secrets | Settings, CI/CD, Variables (**Masked**) | Credentials, with `withCredentials` |

2. **GitLab CI.** One file in the root of the repository, `.gitlab-ci.yml`:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/gitlab-ci.yml"
    ```

    | Part | Means |
    | --- | --- |
    | `stages:` | The order of groups of jobs. Jobs in one stage run side by side |
    | `image:` | Every job runs in a container. Python comes from the image, so there's no setup step |
    | `rules:` | Run for merge requests (GitLab's pull requests), the default branch, schedules, and the **Run pipeline** button (`web`) |
    | `cache:` | Keeps pip's downloads between pipelines |
    | `artifacts: reports: junit:` | GitLab reads the JUnit file and shows the failed tests on the merge request |
    | `when: always` | Keep the reports even when the tests failed |

    Nightly runs are set up in the project, under **Build**, then **Pipeline schedules**, not in the file. To block merges on red, turn on **Pipelines must succeed** in the project's merge request settings.

3. **Jenkins.** One file in the root of the repository, `Jenkinsfile`:

    ```groovy
    --8<-- "modules/infrastructure/ci_cd/templates/practice/Jenkinsfile"
    ```

    | Part | Means |
    | --- | --- |
    | `agent { docker { image ... } }` | Run the stages in this container. Needs the **Docker Pipeline** plugin and Docker on the Jenkins machine |
    | `options { timeout(...) }` | Stop after 15 minutes |
    | `triggers { cron('H 2 * * *') }` | Every night around 02:00. `H` lets Jenkins spread jobs over the hour, so they don't all start at once |
    | `sh '...'` | A shell command, like `run:` |
    | `post { always { ... } }` | Runs after the stages, pass or fail |
    | `junit '...'` | Reads the JUnit file and shows test results and trends on the job page. Needs the **JUnit** plugin |
    | `archiveArtifacts` | Keeps the reports with the build |

    In Jenkins, pull requests and branches are usually picked up by a **Multibranch Pipeline** job that someone sets up once in the Jenkins web page. The `Jenkinsfile` only says what to do.

4. **Check the commands in the same image.** Both files run the same commands. They were run in the same image, on a copy of the practice repository:

    ```bash
    docker run --rm -v "$PWD:/src:ro" python:3.13.18-slim-bookworm@sha256:a5a7017efc5969e00ae2b91c8eb0631049a569652aa4ffc4501769049ae45c72 \
      sh -c 'cp -r /src /work && cd /work && python -m venv .venv && .venv/bin/pip install -q -r requirements.txt && .venv/bin/pytest --junitxml=reports/junit.xml --html=reports/report.html --self-contained-html'
    ```

    ```text
    tests/test_cart.py .......                                               [100%]

    ----------------- generated xml file: /work/reports/junit.xml ------------------
    ----------- Generated html report: file:///work/reports/report.html ------------
    ============================== 7 passed in 0.01s ===============================
    ```

    This is the useful habit for any CI tool: if the commands pass in the pipeline's image on your computer, the file around them is the only thing left to get right.

## When it goes wrong

These weren't reproduced for this page, so the exact wording on your server may differ.

- **GitLab says the configuration is invalid.** A YAML or key mistake. In GitLab, open **Build**, then **Pipeline editor**: it checks the file as you type.
- **GitLab: the job never starts and says it's stuck.** No runner is available for the project. Ask whoever runs GitLab which runners and tags to use.
- **Jenkins doesn't know the `docker` agent.** The Docker Pipeline plugin isn't installed. Ask the Jenkins admin, or use the agent the team already uses.
- **Jenkins finds no test report.** The tests never wrote the file, often because an earlier stage failed. Read the stage above.
- **The same file "worked at my last company".** Every Jenkins and every self-managed GitLab is set up differently: plugins, runners, images allowed. Start from the team's existing pipeline, and change one thing at a time.

## Try it yourself

In the GitLab file, how would you make the job run only for merge requests, and never for pushes to the default branch?

??? success "Solution"
    Keep only the merge request rule:

    ```yaml
      rules:
        - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    ```

    Think twice before you do it. Two merge requests can each pass alone and still break `main` together. Most teams test the default branch after each merge too, as the GitHub version does with `push: branches: [main]`.

## References

- [GitLab Docs: CI/CD YAML syntax reference](https://docs.gitlab.com/ci/yaml/)
- [GitLab Docs: Unit test reports](https://docs.gitlab.com/ci/testing/unit_test_reports/)
- [Jenkins: Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Jenkins: Using Docker with Pipeline](https://www.jenkins.io/doc/book/pipeline/docker/)
- [JUnit plugin for Jenkins](https://plugins.jenkins.io/junit/)

Written for GitHub Actions, GitLab CI and Jenkins Pipeline. The commands were run in December 2026. The GitLab and Jenkins files were not run on a server. Links checked: December 2026.
