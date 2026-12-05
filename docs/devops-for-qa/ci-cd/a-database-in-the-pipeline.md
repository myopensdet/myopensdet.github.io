---
title: "A PostgreSQL Database in GitHub Actions: Service Containers and Health Checks"
description: "Give the pipeline its own throwaway PostgreSQL database with a GitHub Actions service container: a pinned image, a health check so tests wait until it's ready, and the right host name. With the real 'failed to resolve host' error and its fix."
level: Intermediate
tags:
  - CI/CD
  - Database
  - Docker
nav_title: "A database in the pipeline"
order: 100
summary: "A throwaway PostgreSQL for each run, ready before the tests start."
updated: "2026-12-05"
---

# A database in the pipeline

Some tests need a real database: they save an order and read it back. The pipeline can start one just for the run, in a container, and throw it away at the end. Every run gets an empty, known database, and no test can break the shared test server.

A **service container** is a helper that sits next to the job. GitHub starts it before the first step, waits until it says it's ready, and removes it after the last step. Your tests talk to it like to any database.

Database tests that run against a shared server fail when someone else changed the data. A fresh database per run removes that whole class of "it was red this morning, now it's green" problems.

!!! note "Before you start"
    Read [Run pytest in the pipeline](run-pytest-in-the-pipeline.md). It helps to know [Docker images and containers](../docker/images-and-containers.md) and [connecting to a database from Python](../../database-testing/connecting-from-python.md).

## Start the database, wait for it, connect

1. **Look at the code under test.** In the practice repository, `shop/orders.py` saves an order with its total:

    ```python
    --8<-- "modules/infrastructure/ci_cd/templates/practice/orders.py"
    ```

    The tests make the table, save an order and read it back. They read the address from `DATABASE_URL`, and undo their changes after each test:

    ```python
    --8<-- "modules/infrastructure/ci_cd/templates/practice/test_orders.py"
    ```

2. **Add the service to the job.** Save as `.github/workflows/db-tests.yml`, with `psycopg[binary]==3.3.9` in `requirements-db.txt`:

    ```yaml
    --8<-- "modules/infrastructure/ci_cd/templates/practice/db-tests.yml"
    ```

    | Part | Does |
    | --- | --- |
    | `services: db:` | Starts a container named `db` next to the job |
    | `image: postgres:17.12@sha256:...` | The PostgreSQL version, pinned by digest, like in [Docker images and containers](../docker/images-and-containers.md) |
    | `POSTGRES_PASSWORD` | The image needs a password. This database lives for one run and can't be reached from outside, so a plain value is fine here. Never reuse a real one |
    | `ports: 5432:5432` | Port 5432 on the runner leads to the database |
    | `--health-cmd "pg_isready ..."` | How GitHub knows the database is ready. The steps start only after it says yes |

3. **Read how the service started.** At the start of the job, in **Initialize containers**:

    ```text
    5432/tcp -> 0.0.0.0:5432
    Waiting for all services to be ready
    db service is starting, waiting 2 seconds before checking again.
    db service is starting, waiting 4 seconds before checking again.
    healthy
    db service is healthy.
    ```

    PostgreSQL needed about 6 seconds. Without the health check, the tests would start at once and fail with "connection refused", **sometimes**: a flaky failure that's hard to explain.

4. **Use the right host name.** The first version of this workflow had `@db:5432` in `DATABASE_URL`, after the service's name. The run failed:

    ```text
    tests_db/test_orders.py EE                                               [100%]
    E           psycopg.OperationalError: failed to resolve host 'db': [Errno -3] Temporary failure in name resolution
    ERROR tests_db/test_orders.py::test_order_is_saved_with_its_total - psycopg.OperationalError: failed to resolve host 'db': [Errno -3] Temporary failure in name resolution
    ============================== 2 errors in 0.59s ===============================
    ```

    The job runs **on the runner itself**, not in a container. From the runner, the service is at `localhost`, through the port in `ports:`. The name `db` only works when the job also runs in a container (with `container:` on the job). The fix was one word: `@localhost:5432`.

    | The job runs | Reach the service at | Needs `ports:` |
    | --- | --- | --- |
    | On the runner (no `container:`) | `localhost:5432` | Yes |
    | In a container (`container: python:3.13`) | `db:5432` (the service name) | No |

5. **See it pass.**

    ```text
    tests_db/test_orders.py ..                                               [100%]
    ============================== 2 passed in 0.25s ===============================
    ```

    The second test checks that the database itself refuses a negative total. That's a rule in the table, not in Python, and only a real database can test it.

## When it goes wrong

- **`failed to resolve host 'db'`.** The job isn't in a container. Use `localhost`, as in step 4.
- **`connection refused` now and then.** No health check, or one that passes too early. Add `--health-cmd` with `pg_isready`.
- **`Database is uninitialized and superuser password is not specified.`** The `POSTGRES_PASSWORD` setting is missing from `env:` of the service.
- **Tests pass alone and fail together.** One test left rows that another test counts. Undo each test's changes, like the `rollback()` in the fixture. See [Transactions and cleanup](../../database-testing/transactions-and-cleanup.md).
- **Service containers don't start at all.** They need a Linux runner. On `windows-latest` and `macos-latest` they're not available.
- **You need the real schema.** Run your migrations as a step before the tests, with the same tool the developers use. Don't copy the schema into the tests by hand.

## Try it yourself

Change the workflow so the job runs inside a `python:3.13` container. What else has to change?

??? success "Solution"
    Add `container:` to the job, and use the service name as the host:

    ```yaml
    jobs:
      postgres:
        runs-on: ubuntu-latest
        container: python:3.13-slim
        services:
          db:
            image: postgres:17.12@sha256:0d938e975177bef9f1f61f3f9dbcf2e0aa0a139568f66d3415ed8892eb97f6ac
            # env and options as before; ports: is not needed now
        env:
          DATABASE_URL: postgresql://postgres:ci_only_password@db:5432/postgres
    ```

    The job and the service are now on the same container network, where names work. `actions/setup-python` isn't needed: the image has Python. Pin the `python` image by digest too, as in [the Docker lesson](../docker/images-and-containers.md).

## References

- [GitHub Docs: About service containers](https://docs.github.com/en/actions/tutorials/use-containerized-services/use-docker-service-containers)
- [GitHub Docs: Creating PostgreSQL service containers](https://docs.github.com/en/actions/tutorials/use-containerized-services/create-postgresql-service-containers)
- [PostgreSQL image on Docker Hub](https://hub.docker.com/_/postgres)
- [psycopg 3 documentation](https://www.psycopg.org/psycopg3/docs/)

Written for GitHub Actions, PostgreSQL 17.12 and psycopg 3.3. Outputs captured December 2026. Links checked: December 2026.
