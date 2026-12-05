# Test reports and artifacts

## Table of Contents

1. [Reports and diagnostics](#reports-and-diagnostics)
2. [CI publication and troubleshooting](#ci-publication-and-troubleshooting)
3. [Related References](#related-references)
4. [Sources](#sources)

## Reports and diagnostics

Sources: [Gradle test reporting](https://docs.gradle.org/current/userguide/java_testing.html), [Android test commands](https://developer.android.com/studio/test/command-line), [Compose testing](https://developer.android.com/develop/ui/compose/testing)

Run `./gradlew :app:testDebugUnitTest` for local debug tests in `:app`. By default, Gradle writes HTML to `app/build/reports/tests/testDebugUnitTest/` and one JUnit XML file per class to `app/build/test-results/testDebugUnitTest/`. Use the paths in the task output if the project sets different destinations. Read HTML for individual failures, publish XML to CI, and read console output and stack traces for startup failures.

Collect semantics-tree output or screenshots only when explicitly configured by the test or screenshot tool. Robolectric does not automatically produce browser traces, videos, or Playwright-style retry attachments. Screenshots are host-rendered evidence, not proof of device GPU output. For device-specific behavior collect instrumentation/device diagnostics in the device job.

## CI publication and troubleshooting

Sources: [GitHub artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data), [GitLab test reports](https://docs.gitlab.com/ci/testing/unit_test_reports/), [Gradle test reporting](https://docs.gradle.org/current/userguide/java_testing.html)

Upload complete HTML directories and XML even after a test failure, with short, appropriate retention and access controls. Screenshots, logs and XML can include sensitive data; minimize and sanitize what tests emit. Use unique per-job artifact names and avoid flattening files with the same name. Publish each shard's XML to the CI viewer or explicitly aggregate compatible Gradle binary results; do not use a browser blob merger.

If HTML or XML is missing, check the module, variant, and report paths. Confirm that the job reached the test task. If dashboard counts differ, look for duplicate test identifiers and check what the CI parser accepts. Preserve failure status and keep secrets out of custom notifications. Check how the viewer reports failed attempts before relying on combined results.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [GitHub Actions for Compose and Robolectric](github-actions.md)
- [GitLab CI/CD configuration](gitlab.md)

## Sources

- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/studio/test/command-line
- https://developer.android.com/develop/ui/compose/testing
- https://docs.github.com/en/actions/tutorials/store-and-share-data
- https://docs.gitlab.com/ci/testing/unit_test_reports/
