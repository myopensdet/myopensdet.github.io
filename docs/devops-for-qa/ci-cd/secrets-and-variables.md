---
title: "Secrets and Variables in GitHub Actions for Test Pipelines"
description: "Give the pipeline a test environment address and an API token without writing them in the repository: add a repository variable and a secret, read them in a workflow, see GitHub hide the secret in the log, and see what happens when the secret is missing or the pull request comes from a fork."
level: Beginner
tags:
  - CI/CD
  - Security
nav_title: "Secrets and variables"
order: 70
summary: "Give the pipeline a URL and a token without writing them in the code."
updated: "2026-12-05"
---

# Secrets and variables

Your tests need to know which server to test, and often a login token. Neither belongs in the repository: the address changes between environments, and a token in a file is readable by everyone who can read the code, forever. GitHub keeps both in the repository's settings.

A **variable** is a note on the fridge: anyone in the house can read it. A **secret** is a key in a locked box: the pipeline can use it, but nobody can read it back, and GitHub covers it with `***` if it ever shows up in a log.

Leaked tokens are one of the most common security problems in test code. Testers often hold tokens for test accounts. Putting them in the right place is part of the job.

!!! note "Before you start"
    Read [Reading workflow YAML](reading-workflow-yaml.md). To add secrets you need the **admin** or **write** role on the repository. Use a token for a **test** account. Never use your own login or a production key.

## Add them, use them, check them

1. **Decide what is a secret.**

    | Put in a variable | Put in a secret |
    | --- | --- |
    | The test site's address: `https://shop.example.test` | API tokens, passwords |
    | Which browser to use | Keys for paid services |
    | A feature flag for the tests | Anything you wouldn't post in a public chat |

2. **Open the settings.** In the repository: **Settings**, then **Secrets and variables** (1) and **Actions** (2) on the left. The **Secrets** tab (3) is open. Click **New repository secret** (4).

    ![Drawing of the settings page. Box 1 is Secrets and variables in the sidebar, under Security. Box 2 is Actions under it. Box 3 is the Secrets tab. Box 4 is the New repository secret button](../../assets/images/ci-cd/drawing-secrets-page.png){ loading=lazy }

3. **Add the secret.** Type a **Name** (1) in capitals with underscores, like `API_TOKEN`. Paste the value into **Secret** (2). Click **Add secret** (3). You can never see the value again, only replace it.

    ![Drawing of the new secret form. Box 1: Name, API_TOKEN. Box 2: Secret, the value. Box 3: Add secret button](../../assets/images/ci-cd/drawing-new-secret-form.png){ loading=lazy }

    Then open the **Variables** tab, click **New repository variable**, and add `SHOP_URL` the same way. The same can be done from the command line:

    ```bash
    gh secret set API_TOKEN               # asks for the value, so it's not in your shell history
    gh variable set SHOP_URL --body "https://shop.example.test"
    ```

4. **Read them in the workflow.** Put them in `env:`, so every step gets them as normal environment variables:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/settings.yml"
    ```

    `vars.` reads variables, `secrets.` reads secrets. Your tests read them like any environment variable, for example `os.environ["SHOP_URL"]` in Python.

5. **Run it and read the log.** The real log from the practice repository, with the repeated lines taken out:

    ```text
    Run echo "Testing against $SHOP_URL"
    env:
      SHOP_URL: https://shop.example.test
      API_TOKEN: ***
    Testing against https://shop.example.test

    Run echo "The token is $API_TOKEN"
    The token is ***

    Run if [ -z "$API_TOKEN" ]; then
    API_TOKEN is set (28 characters)
    ```

    The variable is printed as it is. The secret is `***` everywhere, even where the step tried to print it. Checking the length is a safe way to see the secret arrived.

6. **See what happens when it's missing.** The secret was deleted and the workflow run again:

    ```text
    env:
      SHOP_URL: https://shop.example.test
      API_TOKEN:
    API_TOKEN is empty. Add it under Settings > Secrets and variables > Actions.
    ##[error]Process completed with exit code 1.
    ```

    A missing secret is not an error to GitHub: it's an empty text. Without the check step, the tests would run without a token and fail with a confusing `401 Unauthorized`. Check early and say what to do.

## When it goes wrong

- **The secret is empty in pull requests from forks.** On purpose. Someone could open a pull request that prints your secrets in a way that dodges the `***`. So GitHub doesn't give secrets to workflows started by pull requests from forks. Tests that need a login should skip there, or run only after the merge.
- **The secret shows up in the log anyway.** The hiding only works on the exact text. If a test prints it changed, like base64-encoded or cut in half, it shows. Never print secrets, even "for debugging". If one leaks, **change it at once** where it was made. Deleting the log isn't enough.
- **`${{ secrets.API_TOKEN }}` inside `run:` directly.** It works, but the value is pasted into the script before it runs. Pass it through `env:` as in step 4. That's safer, and the script is easier to read.
- **A real person's password is used.** When the person leaves, the pipeline breaks. Their account could also do things your tests shouldn't. Ask for a test account with only the rights the tests need.
- **Different values for test and staging.** Use **environments** (Settings, then Environments). Each has its own secrets and variables, and a job picks one with `environment: staging`.

## Try it yourself

A colleague's workflow has this line. What's wrong, and how do you fix it?

```yaml
- run: curl -H "Authorization: Bearer <the-real-token-written-here>" https://api.example.test/health
```

??? success "Solution"
    The token is written in the file. Everyone who can read the repository has it, and it stays in the git history even after you delete the line. First, ask for the token to be **revoked** and a new one made. Then store the new one as a secret and pass it in:

    ```yaml
    - run: curl -H "Authorization: Bearer $API_TOKEN" https://api.example.test/health
      env:
        API_TOKEN: ${{ secrets.API_TOKEN }}
    ```

## References

- [GitHub Docs: Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)
- [GitHub Docs: Store information in variables](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables)
- [GitHub Docs: Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub CLI: gh secret set](https://cli.github.com/manual/gh_secret_set)

Written for GitHub Actions and GitHub CLI. Outputs captured December 2026. Links checked: December 2026.
