# GitHub Actions for Compose and Robolectric

## Table of Contents

1. [Host test workflow](#host-test-workflow)
2. [Workflow choices and failures](#workflow-choices-and-failures)
3. [Related References](#related-references)
4. [Sources](#sources)

## Host test workflow

Sources: [GitHub Gradle workflow](https://docs.github.com/en/actions/tutorials/build-and-test-code/java-with-gradle), [Android test commands](https://developer.android.com/studio/test/command-line), [Robolectric setup](https://robolectric.org/getting-started/)

This workflow assumes an executable Gradle wrapper, Compose tests in `src/test`, an `:app` module with a debug variant, and a runner with the required Android SDK packages. Replace JDK 17 with the version your AGP and Robolectric SDK require.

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

Pin actions to reviewed full commit SHAs. Provide the wrapper, Android SDK, Maven dependencies, and Robolectric runtime Android jars. Install SDK packages separately from the Gradle cache. Preserve the Gradle command's exit status.

## Workflow choices and failures

Sources: [GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use), [Gradle test filtering](https://docs.gradle.org/current/userguide/java_testing.html)

- On pull requests, select a class or JUnit 4 category for fast feedback. Schedule the full suite and use `workflow_dispatch` for manual runs.
- Assign [non-overlapping test selections](parallel-sharding.md) and distinct artifact names to jobs. Use `strategy.fail-fast: false` when you need every result.
- Use a concurrency group to cancel obsolete runs on the same branch. Use reusable workflows for shared policy.
- Restrict protected environments and credentials to trusted integration jobs. Keep them out of logs and untrusted pull requests. Host tests with fakes usually need no service credentials.
- For CI-only failures, inspect XML, stack traces, SDK and JDK versions, resources, and runner memory before changing timeouts. If artifacts are missing, check whether tests ran and confirm the variant and paths. Run device UI and backend checks in separate jobs.

## Related References

- [CI/CD Integration](ci-cd.md)
- [Sharding and parallel execution](parallel-sharding.md)
- [Test reports and artifacts](reporting.md)
- [Container-based testing](docker.md)

## Sources

- https://docs.github.com/en/actions/tutorials/build-and-test-code/java-with-gradle
- https://developer.android.com/studio/test/command-line
- https://robolectric.org/getting-started/
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/actions/reference/security/secure-use
- https://docs.gradle.org/current/userguide/java_testing.html
