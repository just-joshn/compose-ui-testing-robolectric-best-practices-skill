# Best practices for Compose UI testing with Robolectric

A skill that gives the AI specialized guidance for writing, debugging, and maintaining **Jetpack Compose UI tests** in **Kotlin** with **Robolectric**. Use it in Android repositories to get focused guidance on UI behavior, component tests, accessibility, screenshot testing, and when to run tests on a device.

## Installation

```bash
npx skills add https://github.com/just-joshn/compose-ui-testing-robolectric-best-practices-skill
```

The skill selects a [Compose operating procedure](compose-ui-testing-robolectric-best-practices/operations/procedures.md) by the result you need. It uses the Compose references to carry it out and checks the result against the original acceptance criterion. The procedures and their tools ship with the skill.

To install from a checkout, run `npx skills add /path/to/checkout`. Select a client with `-a opencode` or `-a claude-code`. See the [supported clients and install paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

## When the skill runs

The skill triggers when the AI infers you need help with things like:

- Writing Compose UI, component, accessibility, or screenshot tests
- Testing touch gestures, scrolling, keyboard input, or focus
- Testing adaptive layouts, locale and RTL changes, or state restoration
- Testing Navigation Compose, Hilt, Glance, or mixed Compose and View screens
- Testing login, recovery, role changes, offline data, live updates, and third-party handoffs
- Testing file selection and transfer, intents, permissions, WebView boundaries, and custom drawing
- Choosing lower-level API, security, and performance tests where Compose cannot verify the behavior
- Fixing flaky tests, missing semantics nodes, and timeout or coroutine failures
- Reviewing existing tests or migrating from Compose testing v1 to v2
- Setting up Robolectric dependencies, Android resources, SDKs, JDKs, or CI
- Running a subset of tests and reading test reports or code coverage

You don't have to mention the skill. Describe the task, for example, "This Compose test passes on an emulator. Move it to Robolectric and verify it still runs" or "Fix this flaky assertion after migrating to Compose testing v2."

## Reference categories

[SKILL.md](compose-ui-testing-robolectric-best-practices/SKILL.md) points to the operating policy, maps activities to references, and explains how to verify test execution in Gradle.

| Category | Use for |
| --- | --- |
| [Core](compose-ui-testing-robolectric-best-practices/core) | Test setup, rules, fixtures, test data, screen helpers, annotations, tags, semantics, actions, and synchronization |
| [Debugging](compose-ui-testing-robolectric-best-practices/debugging) | Missing nodes, flaky tests, error states, logs, and failure diagnostics |
| [Testing patterns](compose-ui-testing-robolectric-best-practices/testing-patterns) | Components, forms, gestures, files, REST and GraphQL, localization, accessibility, visual checks, security, and app performance |
| [Advanced](compose-ui-testing-robolectric-best-practices/advanced) | Device configuration, interoperability, time, authentication, sessions, multiple users, network doubles, and provider handoffs |
| [Android APIs](compose-ui-testing-robolectric-best-practices/android-apis) | Platform services, WebView, live updates, background work, and system UI |
| [Architecture](compose-ui-testing-robolectric-best-practices/architecture) | Test layer selection, reusable test code, and test doubles |
| [Frameworks](compose-ui-testing-robolectric-best-practices/frameworks) | Compose integrations such as Navigation, Hilt, Glance, and A2UI |
| [Infrastructure and CI](compose-ui-testing-robolectric-best-practices/infrastructure-ci-cd) | Gradle execution, CI providers and containers, parallel runs, performance, reports, and coverage |

The [parity audit](PARITY.md) maps upstream files and workflows to their Android equivalents and records deviations.

## Official sources

Adapted sections cite official documentation on a `Sources:` line. The ledgers in [`verification/`](verification/) record the original source of each quotation. [`sources.txt`](sources.txt) lists the allowed sources.

Check the documentation and release notes against your project's versions, especially when using v2 APIs or migrating from instrumented tests. Use the official documentation links in `SKILL.md` for APIs outside the bundled excerpts.

## Validation

```bash
python3 -m venv .cache/validation
source .cache/validation/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 scripts/check_skill.py
python3 -m unittest discover -s tests
python3 scripts/fetch_sources.py
python3 scripts/verify_claims.py
```

GitHub Actions runs these checks and Agnix. `check_skill.py` checks that procedures, mechanisms, and rules are complete and reachable inside the installation. The source check matches quotations to official pages and checks that citations for adapted guidance resolve. The Gradle smoke test below checks that selected examples run.

GitHub Actions also runs `python3 tests/gradle_doc_smoke.py` with Java 21, Gradle 9.8.0, and Android SDK 37.2. The smoke test uses the documented host dependencies to run Kotlin examples, select a method, filter by JUnit category, and force a variant task to rerun in a sample Android project.

## Releases

After a PR merges to `main`, GitHub Actions validates the merged commit. If every check passes, the workflow publishes to npm with [automatic provenance](https://docs.npmjs.com/trusted-publishers/#automatic-provenance-generation), then tags the same commit and [creates a GitHub Release](https://cli.github.com/manual/gh_release_create) with generated notes.

The first release run uses the version in `package.json`. Later runs add their [workflow run number](https://docs.github.com/en/actions/reference/workflows-and-actions/variables#default-environment-variables) minus one to the patch number. Rerunning a release keeps its version. If a newer version is already live, an unpublished older version is skipped.

Before the first release, add an [npm trusted publisher](https://docs.npmjs.com/trusted-publishers/#for-github-actions) with these settings:

| npm setting | Value |
| --- | --- |
| Organization or user | `just-joshn` |
| Repository | `compose-ui-testing-robolectric-best-practices-skill` |
| Workflow filename | `publish.yml` |
| Environment name | `npm-publish` |
| Allowed actions | Allow `npm publish` |

npm's [configuration expiry](https://docs.npmjs.com/trusted-publishers/#trusted-publisher-configuration-expiry) applies: “A newly created trusted publisher configuration must complete its first successful publish within 2 days.”

## License

MIT. The activity guide, decision tree, and test validation loop are adapted from the [Currents Playwright Best Practices Skill](https://github.com/currents-dev/playwright-best-practices-skill) at [`0b75b58`](https://github.com/currents-dev/playwright-best-practices-skill/tree/0b75b5835a87de1fdd202ba965f3bc5a27738fdf). See [LICENSE](LICENSE). Android Developers excerpts and code samples are subject to the [Android content license](https://developer.android.com/license).
