---
title: "What a CI Pipeline Is: Read a GitHub Actions Run You Didn't Write"
description: "Your first day: someone says the pipeline is red. Learn what a pipeline, workflow, run, job, step and runner are, then open a real GitHub Actions run, find the failed step and read the log line that matters."
level: Beginner
tags:
  - CI/CD
nav_title: "What a pipeline is"
order: 10
summary: "Open a run, find the red step, read the line that matters."
updated: "2026-12-05"
---

# What a pipeline is

On your first week someone will write: "The pipeline is red, can you take a look?" This page is for that moment. You will learn the six words people use, then open a real run and find the reason it failed.

A pipeline is a robot that does what a careful tester would do after every change. It takes the new code, puts it on a clean computer, installs what it needs, runs the tests and says yes or no. It never gets tired and never skips a step.

Teams don't run every test by hand before every merge. They let the pipeline do it, and look only when it turns red. Reading a red run fast is one of the first things a new tester is asked to do.

!!! note "Before you start"
    You need a web browser. No account is needed to look at runs in a public repository. All the runs on this page are from the practice repository [myopensdet/ci-practice](https://github.com/myopensdet/ci-practice).

## The six words

| Word | Means | In the practice repository |
| --- | --- | --- |
| **Workflow** | A file that says what to do and when. GitHub's name for a pipeline | `.github/workflows/tests.yml` |
| **Run** | One time the workflow ran, for one change | "Tidy the shipping check #2" |
| **Job** | A group of steps that runs on one computer | `pytest` |
| **Step** | One command or one ready-made action | "Run the tests" |
| **Runner** | The fresh computer that runs a job. It starts empty and is thrown away after | `ubuntu-latest` |
| **Log** | Everything the steps printed | The output of `pytest` |

**CI** means continuous integration: every change is tested as soon as it's pushed. **CD** means continuous delivery: changes that pass are made ready to release. As a tester you live in the CI part.

## Find why a run is red

1. **Open the Actions tab.** In the repository, click **Actions**. You see every run, newest first. A green tick means it passed. A red cross means it failed. A grey circle with a line means it was cancelled.

    ![The Actions tab of the practice repository: a list of runs, each with a green tick, a red cross or a grey cancelled mark, the workflow name, the branch and how long it took. Box 1 is a passed run. Box 2 is a cancelled run](../../assets/images/ci-cd/actions-list.png){ loading=lazy }

    The bold line is the commit message, so you know which change it was. The small line below says which workflow ran and why: "Commit ... pushed by", or "Manually run by".

2. **Open the red run.** Click its title. You land on the run's **Summary**. On the left is the list of jobs. In the middle is a map of the jobs.

3. **Open the red job.** Click the job with the red cross. Now you see its steps, in order.

    ![A failed run called Tidy the shipping check. Box 1 is Annotations, 1 error. Box 2 is the step Run the tests, the only step with a red cross. The steps before it have ticks](../../assets/images/ci-cd/red-job.png){ loading=lazy }

    The step with the red cross is where it stopped. The steps before it passed, so the code was fetched and the tools installed. **Annotations** (box 1) gives the error in one line.

4. **Read the log of the red step.** Click the red step to open its log. You need to be signed in to GitHub to see logs in the browser. Here is that log from the run in the screenshot:

    ```text
    tests/test_cart.py ....F..                                               [100%]

    =================================== FAILURES ===================================
    ___________________ test_shipping_is_free_from_fifty[5000-0] ___________________

    amount = 5000, fee = 0

        @pytest.mark.parametrize(("amount", "fee"), [(4999, 499), (5000, 0), (5001, 0)])
        def test_shipping_is_free_from_fifty(amount, fee):
    >       assert shipping(amount) == fee
    E       assert 499 == 0
    E        +  where 499 = shipping(5000)

    tests/test_cart.py:25: AssertionError
    =========================== short test summary info ============================
    FAILED tests/test_cart.py::test_shipping_is_free_from_fifty[5000-0] - assert 499 == 0
    ========================= 1 failed, 6 passed in 0.03s ==========================
    ##[error]Process completed with exit code 1.
    ```

    Read it from the bottom up. The last line says the step ended with **exit code 1**: something failed. Above it, `1 failed, 6 passed`. Above that, **which test** and **why**: an order of exactly 50.00 (`5000` cents) was charged 4.99 shipping (`499`), but the test expected free shipping.

5. **Say what you found.** Now you can answer the person who asked:

    > The Tests run on "Tidy the shipping check" fails in `test_shipping_is_free_from_fifty`. An order of exactly 50.00 is charged 4.99 shipping. It should ship free. It looks like the change made 50.00 the wrong side of the limit.

    That's the whole skill: which run, which job, which step, which test, and what the test saw.

## When it goes wrong

- **You can't see the log.** GitHub shows "Sign in to view logs" when you aren't signed in. Sign in. In a private company repository, ask for read access.
- **The run is red, but every test passed.** Look at which step is red. If it's "Install..." or "Set up...", the tests never ran. Read that step's log instead.
- **There's no red step, only a grey mark.** The run was cancelled: someone stopped it, a newer push replaced it, or it ran out of time. See [When the pipeline fails](when-the-pipeline-fails.md).
- **You read only the last line.** `exit code 1` says that something failed, not what. Scroll up to the `FAILED` line.

## Try it yourself

Open the failed run [Add pipelines that fail on purpose](https://github.com/myopensdet/ci-practice/actions/runs/47517150952) in the practice repository. How many jobs does it have? Which one was cancelled, and what does its annotation say?

??? success "Solution"
    Four jobs: `missing-package`, `wrong-action-version`, `too-slow` and `sometimes-fails`. `too-slow` was cancelled. Its annotation says `The job has exceeded the maximum execution time of 1m0s`. [When the pipeline fails](when-the-pipeline-fails.md) explains each of the four.

## References

- [GitHub Docs: Understanding GitHub Actions](https://docs.github.com/en/actions/get-started/understand-github-actions)
- [GitHub Docs: Using workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)

Written for GitHub Actions. Screens and outputs captured December 2026. Links checked: December 2026.
