# Container-Based Testing

## Table of Contents

1. [Host test containers](#host-test-containers)
2. [Services and troubleshooting](#services-and-troubleshooting)
3. [Related References](#related-references)
4. [Sources](#sources)

## Host test containers

Sources: [Docker build best practices](https://docs.docker.com/build/building/best-practices/), [Robolectric setup](https://robolectric.org/getting-started/), [Android command-line tools](https://developer.android.com/tools)

Use a maintained, pinned image prepared by your team with a compatible JDK, Android command-line tools, accepted SDK licenses and the project's required SDK/platform/build-tools. There is no Playwright browser image requirement for Robolectric. Record image digest and architecture; check native graphics and SQLite support for the selected Robolectric version. A container standardizes the host JVM, not a real Android device.

For a project-specific image with those prerequisites, this Dockerfile runs the wrapper; image name is a placeholder you must replace:

```dockerfile
FROM registry.example.com/android-jdk-sdk@sha256:REPLACE_WITH_VERIFIED_DIGEST
WORKDIR /workspace
COPY . .
CMD ["./gradlew", ":app:testDebugUnitTest"]
```

Build with `docker build -t compose-host-tests .`; run with `docker run --name compose-host-tests-run compose-host-tests`. Retrieve reports with `docker cp compose-host-tests-run:/workspace/app/build/reports/tests ./reports` even on failure, then remove that named container when no longer needed. Avoid copying local build outputs and secrets into the image: use a suitable `.dockerignore`. CI container jobs and development containers can use the same pinned environment, but ensure a writable home and Gradle cache.

## Services and troubleshooting

Sources: [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/), [Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), [Robolectric configuration](https://robolectric.org/configuring/)

For genuine integration tests, use a separately provisioned service and readiness healthcheck; `depends_on` alone only waits for startup, not readiness. Use the service DNS name rather than `localhost` from another container. Keep this separate from deterministic UI tests with fakes; the latter do not validate service behavior.

If reports cannot be written, inspect mount ownership and permissions rather than defaulting to root. If runtime Android jars cannot download, configure the approved mirror or complete offline dependencies. For slow host mounts, compare copying source into the image; do not share incompatible host build outputs. Preserve logs and exit codes when diagnosing failures.

## Related References

- [CI/CD Integration](ci-cd.md)
- [GitHub Actions for Compose and Robolectric](github-actions.md)
- [GitLab CI/CD Configuration](gitlab.md)

## Sources

- https://docs.docker.com/build/building/best-practices/
- https://robolectric.org/getting-started/
- https://developer.android.com/tools
- https://docs.docker.com/compose/how-tos/startup-order/
- https://docs.docker.com/engine/storage/bind-mounts/
- https://robolectric.org/configuring/
