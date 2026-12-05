# GitHub Actions for Compose and Robolectric

## Table of Contents

1. [Host test workflow](#host-test-workflow)
2. [Workflow choices and failures](#workflow-choices-and-failures)
3. [Related References](#related-references)
4. [Sources](#sources)

## Host test workflow

Sources: [GitHub Gradle workflow](https://docs.github.com/en/actions/tutorials/build-and-test-code/java-with-gradle), [Android test commands](https://developer.android.com/studio/test/command-line), [Robolectric setup](https://robolectric.org/getting-started/)

Example `.github/workflows/host-tests.yml`: assumes an Android project with an executable Gradle wrapper, `:app` debug variant, Compose/Robolectric tests configured in `src/test`, and a runner with the required Android SDK packages. JDK 17 is illustrative; use the JDK required by the project's AGP and selected Robolectric SDK.

```yaml
name: Host tests
on: [push, pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
      - uses: gradle/actions/setup-gradle@017a9effdb900e5b5b2fddfb590a105619dca3c3 # v4.4.2
      - run: ./gradlew :app:testDebugUnitTest
      - uses: actions/upload-artifact@v4
        if: ${{ !cancelled() }}
        with:
          name: host-test-results
          path: |
            app/build/reports/tests/
            app/build/test-results/
          retention-days: 14
```

Pin actions to reviewed full commit SHAs in production. The wrapper, Android SDK, Maven dependencies and Robolectric's runtime Android jars must all be available; a Gradle cache hit does not install missing system packages. Preserve the failing Gradle exit status.

## Workflow choices and failures

Sources: [GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use), [Gradle test filtering](https://docs.gradle.org/current/userguide/java_testing.html)

- For quick PR feedback select a documented class or JUnit 4 category; schedule the full suite and provide `workflow_dispatch` for manual runs. A skipped category is not coverage.
- For multiple jobs use `strategy.fail-fast: false` when all results matter, distinct artifact names, and explicit non-overlapping test selections; a matrix alone does not shard Gradle tests. See [Sharding and Parallel Execution](parallel-sharding.md).
- Concurrency cancellation can avoid obsolete PR runs; choose a group that does not cancel unrelated branches. Use reusable workflows for shared policy, not arbitrary untrusted shell commands.
- Use protected environments and secrets only in trusted integration jobs, never print credentials or expose them to untrusted PR code. Faked host tests normally need no service credentials.
- On CI-only failure inspect XML, stack traces, SDK/JDK versions, resources and runner memory before increasing timeouts. Missing artifacts may mean setup failed before tests or the paths/variant are wrong. Device UI and real backend checks require separate jobs.

## Related References

- [CI/CD Integration](ci-cd.md)
- [Sharding and Parallel Execution](parallel-sharding.md)
- [Test Reports and Artifacts](reporting.md)
- [Container-Based Testing](docker.md)

## Sources

- https://docs.github.com/en/actions/tutorials/build-and-test-code/java-with-gradle
- https://developer.android.com/studio/test/command-line
- https://robolectric.org/getting-started/
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/actions/reference/security/secure-use
- https://docs.gradle.org/current/userguide/java_testing.html
