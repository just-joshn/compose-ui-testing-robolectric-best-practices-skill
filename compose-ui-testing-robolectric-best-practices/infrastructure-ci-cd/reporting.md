# Test Reports and Artifacts

## Table of Contents

1. [Reports and diagnostics](#reports-and-diagnostics)
2. [CI publication and troubleshooting](#ci-publication-and-troubleshooting)
3. [Related References](#related-references)
4. [Sources](#sources)

## Reports and diagnostics

Sources: [Gradle test reporting](https://docs.gradle.org/current/userguide/java_testing.html), [Android test commands](https://developer.android.com/studio/test/command-line), [Compose testing](https://developer.android.com/develop/ui/compose/testing)

For an Android project with `:app` debug local tests, run `./gradlew :app:testDebugUnitTest`. Gradle normally generates HTML in `app/build/reports/tests/testDebugUnitTest/` and JUnit XML in `app/build/test-results/testDebugUnitTest/`, with one XML file per class. Paths can be configured; use the actual task output. HTML provides drill-down; XML feeds CI test dashboards; console output and stack traces help with startup failures.

Collect semantics-tree output or screenshots only when explicitly configured by the test or screenshot tool. Robolectric does not automatically produce browser traces, videos, or Playwright-style retry attachments. Screenshots are host-rendered evidence, not proof of device GPU output. For device-specific behavior collect instrumentation/device diagnostics in the device job.

## CI publication and troubleshooting

Sources: [GitHub artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data), [GitLab test reports](https://docs.gitlab.com/ci/testing/unit_test_reports/), [Gradle test reporting](https://docs.gradle.org/current/userguide/java_testing.html)

Upload complete HTML directories and XML even after a test failure, with short, appropriate retention and access controls. Screenshots, logs and XML can include sensitive data; minimize and sanitize what tests emit. Use unique per-job artifact names and avoid flattening files with the same name. Publish each shard's XML to the CI viewer or explicitly aggregate compatible Gradle binary results; do not use a browser blob merger.

If HTML or XML is missing, verify tests actually ran, the module/variant and paths, and whether the job failed before testing. If dashboard counts differ, check duplicate test identifiers and provider parsing limitations. A custom notification or dashboard may consume test results after execution, but must preserve failure status and avoid leaking logs or secrets. A retry is not a fix: check how the CI viewer represents flaky retries before relying on merged results.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [GitHub Actions for Compose and Robolectric](github-actions.md)
- [GitLab CI/CD Configuration](gitlab.md)

## Sources

- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/studio/test/command-line
- https://developer.android.com/develop/ui/compose/testing
- https://docs.github.com/en/actions/tutorials/store-and-share-data
- https://docs.gitlab.com/ci/testing/unit_test_reports/
