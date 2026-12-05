# GitLab CI/CD Configuration

## Table of Contents

1. [Host test job](#host-test-job)
2. [Pipeline choices and troubleshooting](#pipeline-choices-and-troubleshooting)
3. [Related References](#related-references)
4. [Sources](#sources)

## Host test job

Sources: [GitLab unit test reports](https://docs.gitlab.com/ci/testing/unit_test_reports/), [Android test commands](https://developer.android.com/studio/test/command-line)

Example `.gitlab-ci.yml`; assumes the runner supplies a compatible JDK, Android SDK and network/mirror access, plus an `:app` debug host test task. Select an appropriate runner or a pinned project image.

```yaml
host-tests:
  script:
    - ./gradlew :app:testDebugUnitTest
  artifacts:
    when: always
    expire_in: 14 days
    paths:
      - app/build/reports/tests/
      - app/build/test-results/
    reports:
      junit: app/build/test-results/testDebugUnitTest/TEST-*.xml
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_PIPELINE_SOURCE == "schedule"
```

GitLab parses JUnit reports but does not use them to set job status: keep the Gradle command's nonzero exit status. A report glob must match XML files, not merely a directory. Set up the schedule in GitLab when full regression should run outside merge requests.

## Pipeline choices and troubleshooting

Sources: [GitLab CI YAML](https://docs.gitlab.com/ci/yaml/), [GitLab variables](https://docs.gitlab.com/ci/variables/), [Gradle test filtering](https://docs.gradle.org/current/userguide/java_testing.html)

`parallel` creates jobs but does not partition tests. Map `CI_NODE_INDEX` to a verified disjoint class list and preserve each job's reports. Matrix SDK values represent simulated Robolectric SDK configurations, not device coverage. Use separate device jobs for platform-dependent behavior.

Cache compatible Gradle dependencies based on wrapper and dependency versions, not reports or credentials. Protected variables should only reach trusted jobs; do not assume protected secrets are available in every merge request pipeline. For real integration jobs, configure service aliases and readiness explicitly.

If the report is empty, verify the task/variant, file glob, test count and artifact expiry; duplicate test names can be collapsed in GitLab. For hangs or memory pressure compare a single fork before adjusting resource limits. Missing Android runtime jars require network or an explicitly provisioned offline repository.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [Sharding and Parallel Execution](parallel-sharding.md)
- [Test Reports and Artifacts](reporting.md)

## Sources

- https://docs.gitlab.com/ci/testing/unit_test_reports/
- https://developer.android.com/studio/test/command-line
- https://docs.gitlab.com/ci/yaml/
- https://docs.gitlab.com/ci/variables/
- https://docs.gradle.org/current/userguide/java_testing.html
