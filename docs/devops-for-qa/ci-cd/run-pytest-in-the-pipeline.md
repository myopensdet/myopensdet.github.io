---
title: "Run pytest in GitHub Actions: Checkout, Python, Install, Test"
description: "Build the pipeline every Python test suite needs: get the code, set up Python 3.13 with a pip cache, install pinned packages, run pytest. Then break the code on purpose, read the red run, fix it and see it go green. Real runs from a practice repository."
level: Beginner
tags:
  - CI/CD
  - pytest
nav_title: "Run pytest in the pipeline"
order: 40
summary: "Get the code, set up Python, install, run pytest: red, then green."
updated: "2026-12-05"
---

# Run pytest in the pipeline

This is the pipeline you will see most at work. Four steps: get the code, set up Python, install the test tools, run the tests. You will build it, watch a change break it, and fix it.

The runner is a new computer that has never seen your project. So the pipeline does what a new teammate does on their first day: copy the code, install Python, install the packages, run the tests. If a step is missing, the runner can't guess it.

Here is where tests start protecting the team. Before this, tests run when someone remembers. After this, they run on every change, and a bug shows up minutes after it was pushed, not days later.

!!! note "Before you start"
    Read [Reading workflow YAML](reading-workflow-yaml.md). You need a repository with Python code and pytest tests in it, like the [practice repository](https://github.com/myopensdet/ci-practice). Its `shop/cart.py` works out a cart's total. `tests/test_cart.py` has 7 tests for it.

## From a green run to a red one and back

1. **Run the tests on your own computer first.** A pipeline only runs the commands you give it. If they don't pass on your computer, they won't pass on the runner:

    ```bash
    python3.13 -m venv .venv
    source .venv/bin/activate         # Windows: .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    pytest
    ```

    ```text
    collected 7 items

    tests/test_cart.py .......                                               [100%]

    ============================== 7 passed in 0.01s ===============================
    ```

    Write down the exact commands that worked. They go in the workflow.

2. **Pin your packages.** `requirements.txt` should name exact versions, so the runner installs what you tested with:

    ```text
    pytest==9.2.0
    ```

    Without `==9.2.0`, the runner takes the newest pytest on the day it runs. A new release could then break your pipeline when nothing in your code changed.

3. **Add the workflow.** Create `.github/workflows/tests.yml` the way [Your first workflow](your-first-workflow.md) did, with this:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/tests-first.yml"
    ```

    | Step | Does |
    | --- | --- |
    | Get the code | Copies your repository onto the runner. Without it, the runner is empty |
    | Set up Python | Installs Python 3.13. `cache: pip` keeps the downloaded packages for the next run |
    | Install the test tools | The same `pip install` you ran in step 1 |
    | Run the tests | `pytest`. If any test fails, pytest ends with exit code 1, and the step turns red |

4. **Read the green run.** Commit, open the Actions tab, open the run and the `pytest` job. The log of each step, shortened:

    ```text
    Set up Python          Successfully set up CPython (3.13.18)
    Install the test tools Successfully installed iniconfig-2.3.1 packaging-26.4 pluggy-1.7.0 pygments-2.21.0 pytest-9.2.0
    Run the tests          collected 7 items
                           tests/test_cart.py .......                                               [100%]
                           ============================== 7 passed in 0.02s ===============================
    Post Set up Python     Cache saved with the key: setup-python-Linux-x64-26.04-Ubuntu-python-3.13.18-pip-5339f5d8...
    ```

    The whole job took 10 seconds. The next run says `Cache restored successfully`, and the install is faster.

5. **Watch a change break it.** In the practice repository, this one-line change was pushed with the message "Tidy the shipping check":

    ```diff
    -    return 0 if amount >= FREE_SHIPPING_FROM else SHIPPING
    +    return 0 if amount > FREE_SHIPPING_FROM else SHIPPING
    ```

    It looks harmless. The run went red in 13 seconds:

    ![The failed run Tidy the shipping check. Box 1 is Annotations, 1 error. Box 2 is the red step Run the tests](../../assets/images/ci-cd/red-job.png){ loading=lazy }

6. **Read the red step's log.**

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

    `>` changed what happens at exactly 50.00. The [boundary value](../../manual-testing/test-design/boundary-values.md) test with `5000` caught it. `4999` and `5001` still passed, so a test without the exact edge would have missed it.

7. **Run the failing test on your computer.** Copy the test id from the `FAILED` line:

    ```bash
    pytest "tests/test_cart.py::test_shipping_is_free_from_fifty[5000-0]"
    ```

    You get the same failure. Now you can fix it, or tell the developer with the log line. Here the fix was to put `>=` back. The next run was green again.

## When it goes wrong

- **`ModuleNotFoundError: No module named '...'`.** A package is missing from `requirements.txt`. It works on your computer because you installed it there by hand. See [When the pipeline fails](when-the-pipeline-fails.md#a-package-is-missing).
- **`collected 0 items` and `no tests ran`, then `exit code 5`.** pytest found no tests. The checkout step is missing, or the tests are in another folder. Check that **Get the code** is the first step, and set `testpaths = tests` in `pytest.ini`.
- **`ERROR: No matching distribution found for pytest==9.9.9`.** That version doesn't exist, or doesn't support the runner's Python. Check the version on [PyPI](https://pypi.org/project/pytest/).
- **Passes on your computer, fails in the pipeline.** Something only your computer has: a file that isn't committed, a setting, a VPN. Run step 1 in a fresh clone of the repository to find it.
- **Tests that call a test server can't reach it.** GitHub's runners are on the internet, not in your company network. Ask your platform team for a runner inside the network (a **self-hosted runner**).

## Try it yourself

In your own copy, change the `HALF` coupon in `shop/cart.py` from `50` to `40` and push. Which test fails, if any? What does that tell you about the tests?

??? success "Solution"
    No test fails: the pipeline stays green. No test checks the `HALF` coupon, so the change gets through. A green pipeline only means the tests you have passed. Add one:

    ```python
    def test_half_coupon_takes_half_off():
        assert discount(3000, "HALF") == 1500
    ```

    Push again, and the run goes red until the coupon is back at `50`.

## References

- [GitHub Docs: Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [actions/setup-python: caching packages](https://github.com/actions/setup-python#caching-packages-dependencies)
- [pytest: exit codes](https://docs.pytest.org/en/stable/reference/exit-codes.html)

Written for GitHub Actions, Python 3.13 and pytest 9.2. Outputs captured December 2026. Links checked: December 2026.
