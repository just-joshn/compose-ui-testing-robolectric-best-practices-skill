# Changelog

## 2.1.0

This release records the [Currents workflow port to Compose and Robolectric](https://github.com/just-joshn/compose-ui-testing-robolectric-best-practices-skill/pull/16). The npm publish workflow uses `2.1.0` as its version floor and adds its run number minus one to the patch.

### Added

- The activity guide and decision tree link to references by task. The validation loop covers running, diagnosing, and repeating tests.
- New recipes cover authentication, API clients, offline data, accessibility, file transfers, and Android platform APIs. The references explain when to use Robolectric, a device, or an integration test.
- The [parity audit](PARITY.md) maps the port to the upstream skill. The standalone skill includes its license notices.

### Fixed

- Corrected the Compose dependencies for host tests and the JUnit 4 category filter for Android variants. The Gradle smoke test verifies method filtering, category filtering, and forced reruns.
- Made the standalone JUnit 4 examples runnable and showed how to capture merged and unmerged semantics trees in Gradle test reports.
- Replaced stale Navigation Compose and AGP test suite links.
- Fixed YAML frontmatter validation and added retries for truncated npm registry responses during release.
