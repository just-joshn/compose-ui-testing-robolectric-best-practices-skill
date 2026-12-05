# Container-based testing

## Table of Contents

1. [Host test containers](#host-test-containers)
2. [Services and troubleshooting](#services-and-troubleshooting)
3. [Related References](#related-references)
4. [Sources](#sources)

## Host test containers

Sources: [Docker build best practices](https://docs.docker.com/build/building/best-practices/), [Robolectric setup](https://robolectric.org/getting-started/), [Android command-line tools](https://developer.android.com/tools)

Pin an image with the required JDK, Android command-line tools, SDK platforms, build tools, and accepted SDK licenses. Record its digest and architecture. Check that the selected Robolectric version supports native graphics and SQLite on that host. Run hardware-dependent tests on a device.

Replace the image name and digest with your project's image.

```dockerfile
FROM registry.example.com/android-jdk-sdk@sha256:REPLACE_WITH_VERIFIED_DIGEST
WORKDIR /workspace
COPY . .
CMD ["./gradlew", ":app:testDebugUnitTest"]
```

Build with `docker build -t compose-host-tests .` and run with `docker run --name compose-host-tests-run compose-host-tests`. Copy reports with `docker cp compose-host-tests-run:/workspace/app/build/reports/tests ./reports` even on failure. Then remove the named container. Exclude local build outputs and secrets with `.dockerignore`. Use the same image in CI and development, with a writable home and Gradle cache.

## Services and troubleshooting

Sources: [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/), [Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), [Robolectric configuration](https://robolectric.org/configuring/)

For integration tests, provision the service separately and wait for its health check. `depends_on` alone orders startup. From another container, connect to the service DNS name instead of `localhost`.

If reports cannot be written, inspect mount ownership and permissions rather than defaulting to root. If runtime Android jars cannot download, configure the approved mirror or complete offline dependencies. For slow host mounts, compare copying source into the image; do not share incompatible host build outputs. Preserve logs and exit codes when diagnosing failures.

## Related References

- [CI/CD Integration](ci-cd.md)
- [GitHub Actions for Compose and Robolectric](github-actions.md)
- [GitLab CI/CD configuration](gitlab.md)

## Sources

- https://docs.docker.com/build/building/best-practices/
- https://robolectric.org/getting-started/
- https://developer.android.com/tools
- https://docs.docker.com/compose/how-tos/startup-order/
- https://docs.docker.com/engine/storage/bind-mounts/
- https://robolectric.org/configuring/
