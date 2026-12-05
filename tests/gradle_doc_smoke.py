#!/usr/bin/env python3
"""Run the skill's Gradle and Robolectric examples for real.

Config, commands and the Kotlin test are extracted from the Markdown, so a doc edit that breaks an
example fails here. Verdicts come from Gradle's task status lines and the JUnit XML results.

Environment:
  GRADLE             gradle executable (default: gradle on PATH). Replaces ./gradlew in doc commands.
  GRADLE_SMOKE_ARGS  extra gradle arguments, e.g. --offline
"""
import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "compose-ui-testing-robolectric-best-practices"
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.M | re.S)
TASK = "testDebugUnitTest"

SETTINGS = """pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositories { google(); mavenCentral() } }
rootProject.name = "doc-smoke"
"""

BUILD_PREAMBLE = """plugins {
    id("com.android.application") version "9.5.3"
    id("org.jetbrains.kotlin.plugin.compose") version "2.4.21"
}

val compose_version = "1.13.1"

android {
    namespace = "example.app"
    compileSdk { version = release(37) { minorApiLevel = 2 } }
    defaultConfig { minSdk = 24; targetSdk = 35 }
    buildFeatures { compose = true }
}

dependencies {
    implementation("androidx.activity:activity-compose:1.12.0")
    implementation("androidx.compose.material3:material3:1.5.0")
}

"""

SUPPORT_KT = """package example

import androidx.compose.foundation.layout.Column
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag

@Composable
fun AppTheme(content: @Composable () -> Unit) = MaterialTheme { content() }

@Composable
fun FormScreen() {
    var a by remember { mutableStateOf("") }
    var b by remember { mutableStateOf("") }
    Column {
        TextField(a, { a = it }, singleLine = true, modifier = Modifier.testTag("single_line_field"))
        TextField(b, { b = it }, singleLine = false, modifier = Modifier.testTag("multi_line_field"))
        Button(onClick = {}, modifier = Modifier.testTag("submit_button")) { Text("Submit") }
    }
}

@Composable
fun NearbyScreen(permissionGranted: Boolean, onManualEntry: () -> Unit) {
    if (!permissionGranted) {
        Column {
            Text("Location access denied")
            Button(onClick = onManualEntry) { Text("Enter ZIP code") }
        }
    }
}

@Composable
fun ChatScreen(message: String, onSend: (String) -> Unit) {
    Column {
        Text(message)
        Button(onClick = { onSend("Hello") }) { Text("Send") }
    }
}

enum class LoadState { Empty }

@Composable
fun ResultsScreen(state: LoadState, onCreate: () -> Unit) {
    when (state) {
        LoadState.Empty -> Column {
            Text("No items yet")
            Button(onClick = onCreate) { Text("Create item") }
        }
    }
}
"""

DOC_EXAMPLES = [
    ("android-apis/platform-services.md", "NearbyScreenTest", ["deniedOffersManualEntry"]),
    ("android-apis/realtime.md", "ChatScreenTest", ["incomingMessageIsRendered"]),
    ("debugging/error-testing.md", "ResultsTest", ["emptyResultsShowCreateAction"]),
    ("testing-patterns/accessibility.md", "SemanticsTest", ["switchExposesChangingState"]),
    ("testing-patterns/canvas-drawing.md", "ChartTest", ["selectsBarFromSurface"]),
    ("testing-patterns/component-testing.md", "EditorTest", ["parentStateAndPayload"]),
    ("testing-patterns/drag-drop.md", "DragTest", ["moveAndUndo"]),
    ("testing-patterns/forms-validation.md", "FormTest", ["invalidThenCorrectedAndReset"]),
    ("testing-patterns/i18n.md", "LocaleTest", ["germanResources", "defaultResources"]),
    ("testing-patterns/i18n.md", "PriceFormatTest", ["formatsUsDollars"]),
    ("testing-patterns/visual-regression.md", "CardCaptureTest", ["captureFixedCard"]),
]

FOCUS_TEST_HEAD = """@file:OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)

package example

import androidx.compose.ui.input.InputMode
import androidx.compose.ui.input.key.Key
import androidx.compose.ui.test.ComposeUiTestConfig
import androidx.compose.ui.test.assertIsFocused
import androidx.compose.ui.test.assertIsNotFocused
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performKeyInput
import androidx.compose.ui.test.pressKey
import androidx.compose.ui.test.withKeyDown
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class)
class FocusNavigationTest {
    @get:Rule
    val composeTestRule = createComposeRule(
        config = ComposeUiTestConfig(inputMode = InputMode.Keyboard)
    )

    @Test fun unselected() {}

"""


class SmokeFailure(Exception):
    pass


def one_block(text, language, contains):
    hits = [body for lang, body in FENCE.findall(text) if lang == language and contains in body]
    if len(hits) != 1:
        raise SmokeFailure(f"expected one {language} block containing {contains!r}, found {len(hits)}")
    return hits[0]


def section(text, heading):
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not match:
        raise SmokeFailure(f"missing section {heading!r}")
    return match.group(1)


def focus_test_source(docs):
    text = (docs / "testing-patterns/accessibility.md").read_text()
    test = one_block(section(text, "Focus Navigation Tests"), "kotlin", "textField_handlesTabAccordingToLineLimits")
    name = re.search(r"fun (\w+)\(", test).group(1)
    indented = "\n".join("    " + line if line else line for line in test.rstrip().splitlines())
    return FOCUS_TEST_HEAD + indented + "\n}\n", name


def doc_command(execution, heading, flag):
    lines = one_block(section(execution, heading), "bash", flag).strip().splitlines()
    if len(lines) != 1 or not lines[0].startswith("./gradlew "):
        raise SmokeFailure(f"{heading}: expected a single ./gradlew command, got {lines}")
    args = shlex.split(lines[0])[1:]
    return [TASK if arg == "testVariantNameUnitTest" else arg for arg in args]


class Project:
    def __init__(self, directory):
        self.dir = directory
        self.gradle = os.environ.get("GRADLE") or shutil.which("gradle")
        if not self.gradle:
            raise SmokeFailure("set GRADLE or put gradle on PATH")
        self.extra = shlex.split(os.environ.get("GRADLE_SMOKE_ARGS", ""))
        self.results = self.dir / "build" / "test-results" / TASK

    def write(self, rel, text):
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run(self, args):
        cmd = [self.gradle, "--console=plain", "--no-build-cache", *self.extra, *args]
        proc = subprocess.run(cmd, cwd=self.dir, capture_output=True, text=True, timeout=1500)
        out = proc.stdout + proc.stderr
        if proc.returncode:
            raise SmokeFailure(f"`gradle {' '.join(args)}` exit {proc.returncode}\n{out[-3000:]}")
        return out

    def task_status(self, args):
        match = re.search(rf"^> Task :{TASK}(?: (\S+))?$", self.run(args), re.M)
        return "NOT-IN-GRAPH" if not match else (match.group(1) or "EXECUTED")

    def testcases(self):
        cases = {}
        for xml in self.results.glob("*.xml"):
            for case in ET.parse(xml).getroot().iter("testcase"):
                bad = [c.tag for c in case if c.tag in ("failure", "error", "skipped")]
                cases[f"{case.get('classname')}.{case.get('name')}"] = bad
        return cases


def expect(cond, message):
    if not cond:
        raise SmokeFailure(message)
    print(f"ok: {message}")


def check_categories(project, docs):
    tags = (docs / "core/test-tags.md").read_text()
    imports, selection = one_block(tags, "kotlin", "includeCategories").split("\n\n", 1)
    build = (project.dir / "build.gradle.kts").read_text()
    project.write("build.gradle.kts", imports + "\n\n" + build + "\n" + selection)
    project.write("src/test/java/example/Categories.kt", one_block(tags, "kotlin", "interface Smoke"))
    project.write("src/test/java/example/LoginTest.kt", """package example

import org.junit.Test
import org.junit.experimental.categories.Category
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class)
@Category(Smoke::class)
class LoginTest {
    @Test fun smoke() {}
    @Test @Category(Slow::class) fun fullJourney() {
        error("The category filter should exclude this test")
    }
}
""")
    project.run([TASK, "--tests", "example.LoginTest"])
    expect(project.testcases() == {"example.LoginTest.smoke": []}, "category filter excludes the slow test")


def run_smoke(docs, workdir):
    project = Project(workdir)
    project.write("settings.gradle.kts", SETTINGS)
    project.write("src/main/AndroidManifest.xml", "<manifest />\n")
    for directory, label in (("values", "Sign in"), ("values-de", "Anmelden")):
        project.write(f"src/main/res/{directory}/strings.xml", f'<resources><string name="sign_in">{label}</string></resources>\n')
    project.write("src/test/java/example/Support.kt", SUPPORT_KT)

    configuration = (docs / "core/configuration.md").read_text()
    config = one_block(configuration, "kotlin", "isIncludeAndroidResources")
    dependencies = one_block(section(configuration, "Compose dependencies for host tests"), "kotlin", "ui-test-junit4")
    project.write("build.gradle.kts", BUILD_PREAMBLE + config + "\n" + dependencies)

    focus_source, focus_name = focus_test_source(docs)
    project.write("src/test/java/example/FocusNavigationTest.kt", focus_source)
    expected = {f"example.FocusNavigationTest.{focus_name}", "example.FocusNavigationTest.unselected"}
    for path, class_name, methods in DOC_EXAMPLES:
        example = one_block((docs / path).read_text(), "kotlin", f"class {class_name}")
        project.write(f"src/test/java/example/{class_name}.kt", "package example\n\n" + example)
        expected.update(f"example.{class_name}.{method}" for method in methods)

    execution = (docs / "infrastructure-ci-cd/test-execution.md").read_text()
    select = [arg.replace("sampleTestMethod", focus_name) for arg in doc_command(execution, "Select tests", "--tests")]
    run_all = doc_command(execution, "Run local tests", "testVariantNameUnitTest")
    rerun = doc_command(execution, "Force tests to run", "--rerun")
    expect(run_all == [TASK], f"documented run command maps to {TASK}")

    project.run(run_all)
    cases = project.testcases()
    for key in sorted(expected):
        expect(cases.get(key) == [], f"doc test {key} passes")
    expect(cases.keys() == expected, f"fixture ran exactly the {len(expected)} expected tests")

    status = project.task_status(run_all)
    expect(status == "UP-TO-DATE", f"plain repeat is not a rerun ({status})")
    status = project.task_status(rerun)
    expect(status == "EXECUTED", f"`{TASK} --rerun` reruns the selected variant ({status})")
    expect(project.testcases() == cases, "tests still pass after rerun")

    project.run(select)
    cases = project.testcases()
    expect(list(cases) == [f"example.FocusNavigationTest.{focus_name}"], f"documented `{' '.join(select)}` ran only {focus_name}")
    check_categories(project, docs)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--docs", type=Path, default=SKILL, help="skill directory to read examples from")
    args = parser.parse_args()

    workdir = Path(tempfile.mkdtemp(prefix="gradle-doc-smoke."))
    try:
        run_smoke(args.docs.resolve(), workdir)
    except (SmokeFailure, subprocess.TimeoutExpired) as err:
        print(f"FAIL: {err}\nfixture kept at {workdir}", file=sys.stderr)
        return 1
    shutil.rmtree(workdir)
    print("gradle doc smoke passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
