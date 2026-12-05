# CI: CircleCI, Azure DevOps, and Jenkins

## Table of Contents

1. [Provider mapping](#provider-mapping)
2. [CircleCI and Jenkins examples](#circleci-and-jenkins-examples)
3. [Publishing and troubleshooting](#publishing-and-troubleshooting)
4. [Related References](#related-references)
5. [Sources](#sources)

## Provider mapping

Sources: [CircleCI test data](https://circleci.com/docs/collect-test-data/), [Azure PublishTestResults](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2), [Jenkins JUnit step](https://www.jenkins.io/doc/pipeline/steps/junit/), [Android test commands](https://developer.android.com/studio/test/command-line)

Every provider needs a compatible JDK, Android SDK, wrapper and access to Robolectric runtime artifacts. In the checked-out Android project run `./gradlew :app:testDebugUnitTest`; substitute your actual module and variant. Publish `app/build/test-results/testDebugUnitTest/TEST-*.xml` plus the complete HTML directory `app/build/reports/tests/testDebugUnitTest/`.

| Provider | Results | Parallelization |
| --- | --- | --- |
| CircleCI | `store_test_results` for XML; `store_artifacts` for HTML | `parallelism` starts separate executors; supply a real split of test classes. |
| Azure DevOps | `PublishTestResults@2` with JUnit; publish HTML as a pipeline artifact | Matrix jobs require explicit non-overlapping selections. |
| Jenkins | `junit` in an `always` post block; `archiveArtifacts` for HTML | Parallel stages require isolated workspaces and explicit selections. |

CircleCI's node index starts at zero; do not feed it into a one-based partitioner without conversion. Use unique artifact names and retain failures without hiding the original test exit code. Bind credentials only to trusted jobs, and set job timeouts appropriate to measured execution.

## CircleCI and Jenkins examples

Sources: [CircleCI test data](https://circleci.com/docs/collect-test-data/), [Jenkins Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/#post), [Jenkins JUnit step](https://www.jenkins.io/doc/pipeline/steps/junit/)

Use these steps in a CircleCI job with a configured Android executor. Gradle writes XML under the module and task, so no additional formatter is required.

```yaml
steps:
  - checkout
  - run: ./gradlew :app:testDebugUnitTest
  - store_test_results:
      path: app/build/test-results/testDebugUnitTest
  - store_artifacts:
      path: app/build/reports/tests/testDebugUnitTest
```

This Jenkins pipeline assumes a configured agent label and the JUnit plugin. Set the workspace and `ANDROID_HOME` through agent configuration.

```groovy
pipeline {
    agent { label 'android-jvm' }
    stages {
        stage('Compose host tests') {
            steps {
                sh './gradlew :app:testDebugUnitTest'
            }
            post {
                always {
                    junit 'app/build/test-results/testDebugUnitTest/TEST-*.xml'
                }
            }
        }
    }
}
```

When splitting work, assign non-overlapping class sets to separate executors or stages. Keep each stage's XML in a separate workspace or artifact directory.

## Publishing and troubleshooting

Sources: [Gradle test reporting](https://docs.gradle.org/current/userguide/java_testing.html), [Azure PublishTestResults](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2)

For Azure, append this to an existing pipeline after the test step; it assumes the default Gradle XML path above:

```yaml
- task: PublishTestResults@2
  condition: always()
  inputs:
    testResultsFormat: JUnit
    testResultsFiles: 'app/build/test-results/testDebugUnitTest/TEST-*.xml'
```

If no tests appear, check the actual task output, glob and job working directory, then inspect whether setup failed before test execution. Empty reports or missing jobs are not passes. Limit forks when memory-constrained and verify JDK/SDK compatibility rather than introducing browser installation steps. Provider integration and actual Android behavior still need their own test layers.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [Sharding and Parallel Execution](parallel-sharding.md)
- [Test Reports and Artifacts](reporting.md)

## Sources

- https://circleci.com/docs/collect-test-data/
- https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2
- https://www.jenkins.io/doc/pipeline/steps/junit/
- https://www.jenkins.io/doc/book/pipeline/syntax/#post
- https://developer.android.com/studio/test/command-line
- https://docs.gradle.org/current/userguide/java_testing.html
