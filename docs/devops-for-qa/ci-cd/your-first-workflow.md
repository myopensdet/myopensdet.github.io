---
title: "Your First GitHub Actions Workflow, Made in the Browser"
description: "Make your first GitHub Actions workflow without installing anything: create .github/workflows/hello.yml in the browser, commit it, and watch it run. Click by click, with the real run it made."
level: Beginner
tags:
  - CI/CD
nav_title: "Your first workflow"
order: 20
summary: "Create a workflow file in the browser and watch it run."
updated: "2026-12-05"
---

# Your first workflow

You will make a pipeline that says hello. It does nothing useful, and that's the point: you see every part of a run without tests getting in the way. All of it happens in the browser.

A workflow is a recipe that GitHub follows by itself. You write the recipe in a file, in a folder GitHub knows to look in. From then on, every time the code changes, GitHub cooks it.

Most teams already have pipelines when you join. But one day you will be asked to add a test job, and the first question is always "where does the file go and how do I know it ran?" This page answers both.

!!! note "Before you start"
    You need a GitHub account and a repository where you can push. Your own new repository is best: on GitHub, click **New**, give it a name and tick **Add a README file**. Read [What a pipeline is](what-a-pipeline-is.md) first.

## Make the file, commit it, watch it run

The screens that need you to be signed in are shown as simple drawings, with the same labels as GitHub. Your screen may look a little different.

1. **Open "Create new file".** On your repository's **Code** tab, click **Add file** (1), then **Create new file** (2).

    ![Drawing of the repository's Code tab. Box 1 is the Add file button. Box 2 is Create new file in the menu that opens](../../assets/images/ci-cd/drawing-add-file-menu.png){ loading=lazy }

2. **Name the file, with its folders.** In the name box (1), type exactly:

    ```text
    .github/workflows/hello.yml
    ```

    When you type a `/`, GitHub turns the text before it into a folder. The dot at the start of `.github` matters. GitHub only runs workflow files that are in `.github/workflows/` and end in `.yml` or `.yaml`.

    ![Drawing of the new file page. Box 1 is the file name .github/workflows/hello.yml. Box 2 is the editor with the workflow text. Box 3 is the Commit changes button](../../assets/images/ci-cd/drawing-new-file-editor.png){ loading=lazy }

3. **Paste the workflow.** In the editor (2), paste this. Spaces matter in YAML, so copy it rather than typing:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/hello.yml"
    ```

    [Reading workflow YAML](reading-workflow-yaml.md) explains every line. For now: it runs on every `push`, and on a button (`workflow_dispatch`). It has one job, `say-hello`, with two steps.

4. **Commit it.** Click **Commit changes...** (3). A window opens.

    ![Drawing of the Commit changes window. Box 1 is the commit message. Box 2 is the green Commit changes button. Commit directly to the main branch is selected](../../assets/images/ci-cd/drawing-commit-dialog.png){ loading=lazy }

    Write a short message (1), like `Add a first workflow that says hello`. Leave **Commit directly to the main branch** selected, and click **Commit changes** (2). In a team repository you would pick the other option and open a pull request. [Tests on pull requests](tests-on-pull-requests.md) does that.

5. **Watch it run.** Click the **Actions** tab. Your run is at the top, named after your commit message. A yellow dot means it's still running. After a few seconds it turns into a green tick.

    ![The Actions tab with one run: Add a first workflow that says hello, Hello #1, on main, finished in 8 seconds, with a green tick. Box 1 is the run](../../assets/images/ci-cd/first-run.png){ loading=lazy }

6. **Open the run, then the job.** Click the run, then `say-hello` on the left. You see your two steps between **Set up job** and **Complete job**, which GitHub adds to every job.

    ![The say-hello job: succeeded in 4 seconds. Box 1 is the list of steps: Set up job, Say hello, Show the machine, Complete job, each with a tick](../../assets/images/ci-cd/job-steps.png){ loading=lazy }

    Click **Show the machine** to open its log:

    ```text
    Operating system: Linux
    Python 3.14.4
    ```

    The runner is a Linux computer that already has a Python. But it's not the version you chose, and it can change when GitHub updates the runner. That's why the test pipeline in [Run pytest in the pipeline](run-pytest-in-the-pipeline.md) sets the Python version itself.

7. **Run it again with the button.** On the Actions tab, click **Hello** on the left. Because the workflow has `workflow_dispatch`, a **Run workflow** button appears on the right. Click it, then the green **Run workflow** in the menu. A new run starts, marked "Manually run by" you.

## When it goes wrong

- **Nothing appears on the Actions tab.** The file is in the wrong place. Open the **Code** tab and check the path is `.github/workflows/hello.yml`, with the dot and with `workflows` (plural).
- **The run fails at once with "Invalid workflow file".** The YAML has a mistake, often a space too many or too few. The message names the line. [When the pipeline fails](when-the-pipeline-fails.md#a-mistake-in-the-yaml-file) shows this error.
- **There's no Run workflow button.** The workflow doesn't have `workflow_dispatch:` under `on:`, or the file isn't on the default branch yet.
- **Actions is turned off.** In company repositories an admin may have turned Actions off. The Actions tab then says so. Ask them.

## Try it yourself

Add a third step to `hello.yml` that prints today's date with the `date` command. Edit the file in the browser (the pencil icon), commit, and find the date in the new run's log.

??? success "Solution"
    Add this under the other steps, with the same indent as `- name: Show the machine`:

    ```yaml
          - name: Show the date
            run: date
    ```

    The new run has a **Show the date** step. Its log shows the date and time on the runner. Runners use UTC time, so it may be hours off from your clock.

## References

- [GitHub Docs: Creating new files](https://docs.github.com/en/repositories/working-with-files/managing-files/creating-new-files)
- [GitHub Docs: Quickstart for GitHub Actions](https://docs.github.com/en/actions/get-started/quickstart)
- [GitHub Docs: Manually running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)

Written for GitHub Actions. Screens and outputs captured December 2026. Links checked: December 2026.
