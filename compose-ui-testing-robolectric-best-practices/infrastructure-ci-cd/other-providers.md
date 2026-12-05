# CI: CircleCI, Azure DevOps, and Jenkins

## Table of Contents

1. [Provider mapping](#provider-mapping)
2. [CircleCI and Jenkins examples](#circleci-and-jenkins-examples)
3. [Publishing and troubleshooting](#publishing-and-troubleshooting)
4. [Related References](#related-references)
5. [Sources](#sources)

## Provider mapping

Sources: [CircleCI test data](https://circleci.com/docs/collect-test-data/), [Azure PublishTestResults](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2), [Jenkins JUnit step](https://www.jenkins.io/doc/pipeline/steps/junit/), [Android test commands](https://developer.android.com/studio/test/command-line)

Give the runner a compatible JDK, Android SDK, wrapper, and access to Robolectric runtime artifacts. Run `./gradlew :app:testDebugUnitTest` with your module and variant. For `:app` debug, publish `app/build/test-results/testDebugUnitTest/TEST-*.xml` and the whole `app/build/reports/tests/testDebugUnitTest/` directory.

| Provider | Results | Parallelization |
| --- | --- | --- |
| CircleCI | `store_test_results` for XML; `store_artifacts` for HTML | `parallelism` starts separate executors; supply a real split of test classes. |
| Azure DevOps | `PublishTestResults@2` with JUnit; publish HTML as a pipeline artifact | Matrix jobs require explicit non-overlapping selections. |
| Jenkins | `junit` in an `always` post block; `archiveArtifacts` for HTML | Parallel stages require isolated workspaces and explicit selections. |

CircleCI's node index starts at zero. Convert it if your partitioner starts at one. Use unique artifact names and preserve the test exit code. Provide credentials only to trusted jobs. Set timeouts based on observed job durations.

## CircleCI and Jenkins examples

Sources: [CircleCI test data](https://circleci.com/docs/collect-test-data/), [Jenkins Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/#post), [Jenkins JUnit step](https://www.jenkins.io/doc/pipeline/steps/junit/)

Use these steps in a CircleCI job with an Android executor. The job uploads the XML that Gradle writes for the module and task.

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

In Azure, append this step after the test command. Adjust the XML path if the module or variant differs.

```yaml
- task: PublishTestResults@2
  condition: always()
  inputs:
    testResultsFormat: JUnit
    testResultsFiles: 'app/build/test-results/testDebugUnitTest/TEST-*.xml'
```

If no tests appear, check the task output, glob, and working directory. Find out whether setup failed before any tests ran. Report missing jobs and empty results as unverified. Reduce forks if the runner runs out of memory and check JDK and SDK compatibility. Test provider and device behavior in separate jobs.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [Sharding and parallel execution](parallel-sharding.md)
- [Test reports and artifacts](reporting.md)

## Sources

- https://circleci.com/docs/collect-test-data/
- https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2
- https://www.jenkins.io/doc/pipeline/steps/junit/
- https://www.jenkins.io/doc/book/pipeline/syntax/#post
- https://developer.android.com/studio/test/command-line
- https://docs.gradle.org/current/userguide/java_testing.html
