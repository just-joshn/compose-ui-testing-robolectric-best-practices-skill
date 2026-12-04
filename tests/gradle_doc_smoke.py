#!/usr/bin/env python3
"""Run the skill's Gradle and Robolectric examples for real.

Config, commands and Kotlin are extracted from the Markdown, so a doc edit that breaks an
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

# Fixture scaffolding only. The doc blocks below append to it.
BUILD_PREAMBLE = """plugins {
    id("com.android.application") version "9.5.3"
    id("org.jetbrains.kotlin.plugin.compose") version "2.4.21"
}

val compose_version = "1.13.0"
val robolectric_version = "4.18.1"

android {
    namespace = "com.example.smoke"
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
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Button
import androidx.compose.material3.Card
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
fun CardListScreen() = Column {
    for (i in 1..3) Card(onClick = {}, modifier = Modifier.testTag("card_$i")) { Text("Card $i") }
}

@Composable
fun GridLayoutScreen() = Column {
    Row {
        Button(onClick = {}, modifier = Modifier.testTag("btn_top_left")) { Text("TL") }
        Button(onClick = {}, modifier = Modifier.testTag("btn_top_right")) { Text("TR") }
    }
    Row {
        Button(onClick = {}, modifier = Modifier.testTag("btn_bottom_left")) { Text("BL") }
        Button(onClick = {}, modifier = Modifier.testTag("btn_bottom_right")) { Text("BR") }
    }
}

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
"""

FOCUS_IMPORTS = """@file:OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)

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
import androidx.compose.ui.test.requestFocus
import androidx.compose.ui.test.withKeyDown
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

"""

# Category fixtures. Names match the categories used in the docs' includeCategories example.
CATEGORY_KT = """package org.gradle.junit

interface CategoryA
interface CategoryB
"""

CATEGORY_TESTS_KT = """package example

import org.gradle.junit.CategoryA
import org.gradle.junit.CategoryB
import org.junit.Test
import org.junit.experimental.categories.Category

class CategoryTests {
    @Test @Category(CategoryA::class) fun onlyA() {}
    @Test @Category(CategoryB::class) fun onlyB() {}
    @Test @Category(CategoryA::class, CategoryB::class) fun bothAandB() {}
    @Test fun uncategorized() {}
}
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
    rel = "testing-patterns/accessibility.md"
    body = section((docs / rel).read_text(), "Focus Navigation Tests")
    header = one_block(body, "kotlin", "class FocusNavigationTest")
    tests = [b for lang, b in FENCE.findall(body) if lang == "kotlin" and "@Test" in b]
    names = [m for t in tests for m in re.findall(r"fun (\w+)\(", t)]
    if len(names) < 4:
        raise SmokeFailure(f"{rel}: expected at least 4 focus tests, found {names}")
    indented = "\n".join("    " + line if line else line for t in tests for line in t.splitlines() + [""])
    imports = set(FOCUS_IMPORTS.splitlines())
    header = "\n".join(line for line in header.splitlines() if not line.startswith("import ") or line not in imports)
    return FOCUS_IMPORTS + header.rstrip() + "\n\n" + indented + "\n}\n", names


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


def run_smoke(docs, workdir):
    project = Project(workdir)
    project.write("settings.gradle.kts", SETTINGS)
    project.write("src/main/AndroidManifest.xml", "<manifest />\n")
    project.write("src/test/java/example/Support.kt", SUPPORT_KT)

    config = one_block((docs / "core/configuration.md").read_text(), "kotlin", "isIncludeAndroidResources")
    execution = (docs / "infrastructure-ci-cd/test-execution.md").read_text()
    category = one_block(section(execution, "Group and skip tests"), "kotlin", "includeCategories")
    project.write("build.gradle.kts", BUILD_PREAMBLE + config)

    focus_source, focus_names = focus_test_source(docs)
    project.write("src/test/java/example/FocusNavigationTest.kt", focus_source)

    rerun = doc_command(execution, "Force tests to run", "--rerun")
    select = [arg.replace("sampleTestMethod", focus_names[1])
              for arg in doc_command(execution, "Select tests", "--tests")]
    expect("--rerun" in rerun, f"documented rerun command is `gradle {' '.join(rerun)}`")

    # Documented config plus focus examples run and pass.
    project.run([TASK])
    cases = project.testcases()
    for name in focus_names:
        expect(cases.get(f"example.FocusNavigationTest.{name}") == [], f"doc focus example {name} passes")

    # The detector must tell a rerun from a skipped task.
    status = project.task_status([TASK])
    expect(status == "UP-TO-DATE", f"plain repeat is not a rerun ({status})")
    status = project.task_status(["test", "--rerun"])
    expect(status == "UP-TO-DATE", f"old aggregate `test --rerun` does not rerun {TASK} ({status})")
    status = project.task_status(rerun)
    expect(status == "EXECUTED", f"documented `{' '.join(rerun)}` reruns {TASK} ({status})")
    cases = project.testcases()
    expect(all(not v for v in cases.values()) and len(cases) == len(focus_names), "tests still pass after rerun")

    # Documented --tests filter selects one test.
    project.run(select)
    cases = project.testcases()
    expect(list(cases) == [f"example.FocusNavigationTest.{focus_names[1]}"], f"documented `{' '.join(select)}` ran only {focus_names[1]}")

    # Documented category filter is honoured by the Android local test task.
    project.write("build.gradle.kts", BUILD_PREAMBLE + config + "\n" + category)
    project.write("src/test/java/org/gradle/junit/Categories.kt", CATEGORY_KT)
    project.write("src/test/java/example/CategoryTests.kt", CATEGORY_TESTS_KT)
    status = project.task_status(rerun)
    expect(status == "EXECUTED", f"rerun with category filter executes {TASK} ({status})")
    cases = project.testcases()
    expect(list(cases) == ["example.CategoryTests.onlyA"], f"includeCategories A / excludeCategories B ran only onlyA, got {sorted(cases)}")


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
