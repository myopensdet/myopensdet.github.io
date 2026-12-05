---
title: "Tests on Pull Requests: Checks and a Ruleset That Blocks Bad Merges"
description: "Make the test pipeline guard the main branch: run it on every pull request, read the checks on the pull request page, then add a GitHub ruleset that requires the checks to pass, so a red pull request can't be merged. With the real refusal GitHub gave."
level: Beginner
tags:
  - CI/CD
  - Git
nav_title: "Tests on pull requests"
order: 50
summary: "Run the tests on every pull request, and block the merge when they fail."
updated: "2026-12-05"
---

# Tests on pull requests

So far the tests ran after the code was already on `main`. Too late: the bug is in. This page moves the tests to the **pull request**, before the merge, and then makes GitHub refuse to merge while they are red.

A pull request is a change waiting at the door. The pipeline checks it at the door. A **ruleset** is the lock: without it, anyone can walk past a red check and merge anyway.

"Can our tests stop bad merges?" is one of the first questions a lead asks a new tester. The answer is these two steps. Most teams have both, and you will see the checks on every pull request you review.

!!! note "Before you start"
    Read [Run pytest in the pipeline](run-pytest-in-the-pipeline.md). Your workflow must have `pull_request:` under `on:`. To add a ruleset you need the **admin** role on the repository. In a company, the lead or the platform team usually does that part.

## Open a pull request, then lock the door

1. **Make the change on a branch.** In the practice repository, a developer added a coupon on a new branch, `coupon-change`. In the same branch they "simplified" the discount:

    ```diff
    -COUPONS = {"SAVE10": 10, "HALF": 50}  # code -> percent off
    +COUPONS = {"SAVE10": 10, "HALF": 50, "WELCOME": 15}  # code -> percent off
    ...
    -    return amount - amount * COUPONS[code] // 100
    +    return amount * (100 - COUPONS[code]) // 100
    ```

    Then they opened the pull request [Add the WELCOME coupon](https://github.com/myopensdet/ci-practice/pull/1). In the browser: after committing to a new branch, GitHub shows **Compare & pull request**. On the command line: `gh pr create`.

2. **Find the checks on the pull request.** Each job of each workflow is one **check**. At the bottom of the **Conversation** tab, GitHub shows them:

    ![Drawing of the checks box at the bottom of a pull request. Box 1: Some checks were not successful, with two failing Tests checks and one passing Hello check. Box 2: the Details link of a failed check. Below it, a green Merge pull request button](../../assets/images/ci-cd/drawing-pr-checks-failed.png){ loading=lazy }

    The same list from the command line:

    ```bash
    gh pr checks 1
    ```

    ```text
    pytest (3.12)   fail    11s     https://github.com/myopensdet/ci-practice/actions/runs/47517354753/job/145665773800
    pytest (3.13)   fail    12s     https://github.com/myopensdet/ci-practice/actions/runs/47517354753/job/145665773541
    playwright      pass    33s     https://github.com/myopensdet/ci-practice/actions/runs/47517349330/job/145665758289
    playwright      pass    28s     https://github.com/myopensdet/ci-practice/actions/runs/47517354981/job/145665774905
    postgres        pass    24s     https://github.com/myopensdet/ci-practice/actions/runs/47517354838/job/145665773740
    say-hello       pass    3s      https://github.com/myopensdet/ci-practice/actions/runs/47517349332/job/145665758229
    ```

    By then the repository had more workflows, from the later lessons. `playwright` is listed twice because the UI tests ran for the push to the branch and again for the pull request. [When and where it runs](when-and-where-it-runs.md) shows how to stop that.

3. **Read why it failed.** Click **Details** next to a red check. It opens the job's log:

    ```text
    _____________________ test_total_with_coupon_and_shipping ______________________

        def test_total_with_coupon_and_shipping():
            # 2 books = 49.98, minus 10% = 44.98 (rounded down to the cent), plus 4.99 shipping
    >       assert total([{**BOOK, "qty": 2}], "SAVE10") == 4499 + 499
    E       AssertionError: assert 4997 == (4499 + 499)
    E        +  where 4997 = total([{'sku': 'SNS-0042', 'price': 2499, 'qty': 2}], 'SAVE10')
    ```

    The new formula rounds the other way: the customer pays 1 cent less. Small, but it's a money bug, and the test caught it before the merge. The comment in the test had its sums wrong too (the right total is 44.99). The same pull request fixed it later.

4. **See that red doesn't stop anyone yet.** Without a rule, the green **Merge pull request** button is still there. A busy person clicks it. The checks are only advice.

5. **Open the rulesets page.** In the repository: **Settings**, then **Rules** and **Rulesets** on the left (1, 2). Click **New ruleset** (3), then **New branch ruleset** (4).

    ![Drawing of Settings. Box 1 is Rules in the sidebar, box 2 is Rulesets under it. Box 3 is the New ruleset button, box 4 is New branch ruleset in its menu](../../assets/images/ci-cd/drawing-ruleset-start.png){ loading=lazy }

6. **Fill in the ruleset.**

    ![Drawing of the ruleset form. Box 1: Ruleset name, Tests must pass. Box 2: Enforcement status, Active. Box 3: Add target, then Include default branch. Box 4: Require status checks before merging, with the checks added. Box 5: the Create button](../../assets/images/ci-cd/drawing-ruleset-form.png){ loading=lazy }

    | Field | Set it to | Why |
    | --- | --- | --- |
    | **Ruleset name** (1) | `Tests must pass` | So people know what blocked them |
    | **Enforcement status** (2) | `Active` | The default is `Disabled`: the rule exists but does nothing |
    | **Target branches** (3) | **Add target**, **Include default branch** | Protects `main` |
    | **Restrict deletions**, **Block force pushes** | ticked | Nobody can delete `main` or rewrite its history |
    | **Require a pull request before merging** | ticked | Changes reach `main` only through a pull request, where the checks run |
    | **Require status checks before merging** (4) | ticked, then add each check | Type the check's name exactly as `gh pr checks` shows it, like `pytest (3.13)`, and click **+** |

    Click **Create** (5). It works at once.

7. **Try to merge the red pull request.** The **Merge pull request** button is now greyed out, and GitHub says merging is blocked. From the command line, the real answer:

    ```bash
    gh pr merge 1 --merge
    ```

    ```text
    X Pull request myopensdet/ci-practice#1 is not mergeable: the base branch policy prohibits the merge.
    To have the pull request merged after all the requirements have been met, add the `--auto` flag.
    To use administrator privileges to immediately merge the pull request, add the `--admin` flag.
    ```

    The door is locked.

8. **Fix it on the same branch.** Push the fix to `coupon-change`. The pull request runs the checks again by itself. When all required checks are green, the merge button comes back:

    ![The Checks tab of the pull request Add the WELCOME coupon, after the fix: a green tick next to the latest commit, Fix the sums in a test comment. Box 1 is the commit and its result. Box 2 is the list of workflows that ran: Hello, UI tests, Tests, Database tests](../../assets/images/ci-cd/pr-checks.png){ loading=lazy }

## When it goes wrong

- **The required check stays "Expected — Waiting for status to be reported".** The name in the ruleset doesn't match any job. A matrix job is named with its value, like `pytest (3.13)`, not `pytest`. Copy the names from `gh pr checks`.
- **No checks appear on the pull request.** The workflow has no `pull_request:` trigger, or `paths-ignore` skipped it. See [When and where it runs](when-and-where-it-runs.md).
- **A required check is skipped, and the merge is allowed.** GitHub counts a skipped job as passed. Don't put `if:` conditions on a required job.
- **Admins merge anyway.** People in the ruleset's **Bypass list** can still merge. Keep that list short.
- **The PR from a fork fails on secrets.** Pull requests from forks don't get your secrets. See [Secrets and variables](secrets-and-variables.md).

## Try it yourself

Your team's `main` already has a ruleset with **Require status checks before merging**, and the check `tests`. You rename the job in the workflow from `tests` to `pytest`. What happens to the next pull request?

??? success "Solution"
    It can never be merged. The ruleset waits for a check called `tests`, and no job reports one, so it stays on "Waiting for status to be reported". Update the ruleset to the new name in the same change, or right after merging it with an admin's help.

## References

- [GitHub Docs: About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub Docs: Creating rulesets for a repository](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)
- [GitHub Docs: About status checks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/about-status-checks)
- [GitHub CLI: gh pr checks](https://cli.github.com/manual/gh_pr_checks)

Written for GitHub Actions, GitHub rulesets and GitHub CLI. Outputs captured December 2026. Links checked: December 2026.
