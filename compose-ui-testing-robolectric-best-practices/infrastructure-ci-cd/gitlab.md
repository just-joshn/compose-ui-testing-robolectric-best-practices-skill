# GitLab CI/CD configuration

## Table of Contents

1. [Host test job](#host-test-job)
2. [Pipeline choices and troubleshooting](#pipeline-choices-and-troubleshooting)
3. [Related References](#related-references)
4. [Sources](#sources)

## Host test job

Sources: [GitLab unit test reports](https://docs.gitlab.com/ci/testing/unit_test_reports/), [Android test commands](https://developer.android.com/studio/test/command-line)

This `.gitlab-ci.yml` example runs the `:app` debug host tests. Choose a runner or pinned image with a compatible JDK and Android SDK, and provide access to dependencies or a mirror.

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

GitLab reads JUnit XML for reports and uses the command's exit status for the job result. Preserve the Gradle exit status. Match XML files in the artifact glob. Schedule the full suite in GitLab if it runs separately from merge requests.

## Pipeline choices and troubleshooting

Sources: [GitLab CI YAML](https://docs.gitlab.com/ci/yaml/), [GitLab variables](https://docs.gitlab.com/ci/variables/), [Gradle test filtering](https://docs.gradle.org/current/userguide/java_testing.html)

`parallel` creates jobs but does not partition tests. Map `CI_NODE_INDEX` to a verified disjoint class list and preserve each job's reports. Matrix SDK values represent simulated Robolectric SDK configurations, not device coverage. Use separate device jobs for platform-dependent behavior.

Cache Gradle dependencies using wrapper and dependency versions as keys. Keep reports and credentials out of the cache. Restrict protected variables to trusted jobs. For tests that call an integration service, configure its alias and wait until it is ready.

If the report is empty, verify the task/variant, file glob, test count and artifact expiry; duplicate test names can be collapsed in GitLab. For hangs or memory pressure compare a single fork before adjusting resource limits. Missing Android runtime jars require network or an explicitly provisioned offline repository.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [Sharding and parallel execution](parallel-sharding.md)
- [Test reports and artifacts](reporting.md)

## Sources

- https://docs.gitlab.com/ci/testing/unit_test_reports/
- https://developer.android.com/studio/test/command-line
- https://docs.gitlab.com/ci/yaml/
- https://docs.gitlab.com/ci/variables/
- https://docs.gradle.org/current/userguide/java_testing.html
