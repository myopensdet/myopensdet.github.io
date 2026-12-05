---
title: "Playwright UI Tests in GitHub Actions, with Traces of Failed Tests"
description: "Run Playwright browser tests in GitHub Actions: install the browser with its system libraries, run headless, keep a trace of every failed test as an artifact, and open it in the trace viewer to see what the browser saw. Real red and green runs from a practice repository."
level: Intermediate
tags:
  - CI/CD
  - Playwright
nav_title: "UI tests in the pipeline"
order: 80
summary: "Run Playwright in the pipeline and keep a trace of every failed test."
updated: "2026-12-05"
---

# UI tests in the pipeline

UI tests need a real browser. The runner has none, and it has no screen. This page installs the browser in the pipeline, runs the Playwright tests without a screen, and keeps a **trace** of each failed test, so you can see what the browser saw.

A trace is a flight recorder for one test. It saves every click, every page, the network calls and the console. When a UI test fails on a computer you can't touch, the trace lets you replay it on yours.

"It passes on my computer" is said most often about UI tests. The runner has another screen size, other fonts and a slower CPU. Without the trace, you guess. With it, you look.

!!! note "Before you start"
    Read [Run pytest in the pipeline](run-pytest-in-the-pipeline.md) and [Reports and artifacts](reports-and-artifacts.md). You should know [Playwright with pytest](../../automation-testing/playwright/index.md) and [screenshots and traces](../../automation-testing/playwright/screenshots-and-traces.md).

## Install the browser, run the tests, read the trace

1. **Look at what's tested.** The practice repository has a small page, `web/index.html`, with an **Add to cart** button and a cart count. `tests_ui/test_shop_page.py` has two tests. One clicks the button twice and checks the text:

    ```python
    --8<-- "modules/infrastructure/ci_cd/templates/practice/test_shop_page.py"
    ```

    The test opens the page as a file, so no server is needed. For your own app you would use its test address from a [variable](secrets-and-variables.md).

2. **Pin the UI packages.** They go in their own file, `requirements-ui.txt`, so the fast unit tests don't wait for them:

    ```text
    pytest==9.2.0
    playwright==1.64.1
    pytest-playwright==0.10.0
    ```

3. **Add the workflow.** Save as `.github/workflows/ui-tests.yml`:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/ui-tests.yml"
    ```

    | Step | Why |
    | --- | --- |
    | `playwright install --with-deps chromium` | Downloads the browser that matches your Playwright version. `--with-deps` also installs the Linux libraries a browser needs. Only `chromium`: each browser takes time |
    | `--browser chromium` | Runs the tests in Chromium. Playwright runs headless (no window) by default, which is what a runner needs |
    | `--tracing retain-on-failure` | Records a trace for each test, and keeps it only if the test failed |
    | `if: failure()` | Uploads the traces only when a step failed. Passing runs leave no artifact |
    | `timeout-minutes: 15` | A stuck browser can't hold the runner for hours |

4. **See where the time goes.** In the green run, each step took:

    | Step | Seconds |
    | --- | --- |
    | Get the code, Set up Python, Install the test tools | 12 |
    | Install the browser | 36 |
    | Run the UI tests | 4 |

    Installing the browser takes most of the time. That's normal. It's one more reason to keep UI tests in their own workflow, next to the fast tests rather than in front of them.

5. **Watch a UI bug turn it red.** The first version of the page said "items" for every count. The run failed:

    ```text
    tests_ui/test_shop_page.py .F                                            [100%]

    =================================== FAILURES ===================================
    ___________________ test_add_to_cart_counts_items[chromium] ____________________

        def test_add_to_cart_counts_items(page: Page):
            page.goto(PAGE)
            page.get_by_role("button", name="Add to cart").click()
    >       expect(page.locator("#cart")).to_have_text("Cart: 1 item")
    E       AssertionError: Locator expected to have text 'Cart: 1 item'
    E       Actual value: Cart: 1 items
    E       Call log:
    E         - Expect "to_have_text" locator("#cart") with timeout 5000ms
    E         - waiting for locator("#cart")
    E           14 × locator resolved to <p id="cart">Cart: 1 items</p>
    E              - unexpected value "Cart: 1 items"
    ```

    `14 ×` means Playwright checked 14 times in 5 seconds before giving up. It waits for you, so you don't need `sleep`.

6. **Download the trace and open it.** The run has an artifact, `playwright-traces`, with one folder per failed test:

    ```bash
    gh run download <run-id> -n playwright-traces -D traces
    python -m playwright show-trace traces/tests-ui-test-shop-page-py-test-add-to-cart-counts-items-chromium/trace.zip
    ```

    The trace viewer opens:

    ![The Playwright trace viewer showing the failed test. Box 1 is the red action Expect to_have_text on locator #cart, which took 5 seconds. Box 2 is the page as the browser saw it, with the cart text Cart: 1 items highlighted](../../assets/images/ci-cd/trace-viewer.png){ loading=lazy }

    On the left, each action, with the failed one in red (1). In the middle, the page at that moment (2): the runner's browser really showed "Cart: 1 items". The **Errors**, **Console** and **Network** tabs below show the rest. No guessing about what happened on the runner.

7. **Fix and push.** The fix makes "item" singular for 1. The next run is green, and has no artifact.

## When it goes wrong

- **`BrowserType.launch: Executable doesn't exist at .../ms-playwright/...`.** The browser wasn't installed, or for another Playwright version. Run `python -m playwright install` after installing the packages, in the same job.
- **Playwright says the host is missing libraries to run browsers.** `--with-deps` is missing. The browser is there, but the Linux libraries it needs aren't. The message lists them, and the command that installs them.
- **The test passes locally and times out in the pipeline.** The runner is slower than your computer, and the page is shown at 1280 × 720 unless you set a size. Look at the trace: often an element is off screen, or a page is still loading. Don't raise all the timeouts. Find the slow thing.
- **`PytestRemovedIn10Warning: Session-scoped fixtures defined as instance methods are deprecated` in the log.** It comes from a plugin that `pytest-playwright` uses, not from your tests. It's only a warning, and the run stays green.
- **The artifact is huge.** Traces with screenshots of every step add up. Keep `retain-on-failure`, not `on`, and a short `retention-days`.

## Try it yourself

The pipeline has to run the UI tests in Firefox too. What do you change in the workflow?

??? success "Solution"
    Install both browsers, and run both:

    ```yaml
    - name: Install the browsers
      run: python -m playwright install --with-deps chromium firefox

    - name: Run the UI tests
      run: pytest tests_ui --browser chromium --browser firefox --tracing retain-on-failure
    ```

    Each test now runs twice, with `[chromium]` or `[firefox]` in its name. The install takes longer. A [matrix](when-and-where-it-runs.md) with one job per browser runs them side by side instead.

## References

- [Playwright for Python: Continuous integration](https://playwright.dev/python/docs/ci)
- [Playwright for Python: Trace viewer](https://playwright.dev/python/docs/trace-viewer)
- [Playwright for Python: pytest plugin](https://playwright.dev/python/docs/test-runners)

Written for Playwright 1.64, pytest-playwright 0.10 and GitHub Actions. Outputs captured December 2026. Links checked: December 2026.
