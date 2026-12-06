import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_skill
import verify_claims
from official import LEDGER, OPERATIONS, ROOT, SKILL, prose
from fetch_sources import html_to_text


class StructureTests(unittest.TestCase):
    def check_structure(self, edit, file="infrastructure-ci-cd/test-execution.md"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            skill = root / SKILL.name
            ledger = root / LEDGER.name
            shutil.copytree(SKILL, skill)
            shutil.copytree(LEDGER, ledger)
            for name in ("README.md", "PARITY.md", "LICENSE", "sources.txt"):
                shutil.copyfile(ROOT / name, root / name)
            reference = skill / file
            original = reference.read_text()
            updated = edit(original)
            self.assertNotEqual(original, updated)
            reference.write_text(updated)
            with patch.multiple(check_skill, ROOT=root, SKILL=skill, LEDGER=ledger):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    return check_skill.main(), output.getvalue()

    def test_duplicate_exempt_section_is_rejected(self):
        status, output = self.check_structure(lambda text: text.replace(
            "## Sources", "## Related References\n\nRobolectric matches device rendering exactly.\n\n## Sources"
        ))
        self.assertNotEqual(status, 0)
        self.assertIn("duplicate '## Related References'", output)

    def test_claim_in_related_link_label_is_rejected(self):
        status, output = self.check_structure(lambda text: re.sub(
            r"\[[^\]]+\]\(ci-cd\.md\)",
            "[Robolectric matches device rendering exactly](ci-cd.md)", text,
        ))
        self.assertNotEqual(status, 0)
        self.assertIn("link label must match", output)

    def test_code_in_exempt_section_is_rejected(self):
        status, output = self.check_structure(lambda text: text.replace(
            "## Related References\n", "## Related References\n\n```kotlin\nclaim()\n```\n"
        ))
        self.assertNotEqual(status, 0)
        self.assertIn("'## Related References' may only hold links", output)

    def test_description_limit_applies_after_yaml_folding(self):
        for length, expected_status in ((1024, 0), (1025, 1)):
            with self.subTest(length=length):
                status, output = self.check_structure(lambda text: re.sub(
                    r"^description: .+$", "description: >-\n  " + "a" * 512 +
                    "\n  " + "b" * (length - 513), text, count=1, flags=re.M,
                ), "SKILL.md")
                self.assertEqual(status, expected_status, output)
                if expected_status:
                    self.assertIn("description exceeds 1024 characters", output)

    def test_yaml_boolean_flags_cannot_disable_automatic_invocation(self):
        for setting in ("disable-model-invocation: True", "opencode/autoinvoke: FALSE"):
            with self.subTest(setting=setting):
                status, output = self.check_structure(lambda text: text.replace(
                    "license: MIT", f"{setting}\nlicense: MIT", 1,
                ), "SKILL.md")
                self.assertNotEqual(status, 0, output)
                self.assertIn("automatic invocation must be enabled", output)

    def test_operating_links_cannot_escape_the_installation(self):
        status, output = self.check_structure(
            lambda text: text + "\nSee [project README](../../README.md).\n",
            OPERATIONS / "host.md",
        )
        self.assertNotEqual(status, 0, output)
        self.assertIn("operating link must stay inside the installed skill", output)

    def test_skill_must_link_to_operating_procedures(self):
        status, output = self.check_structure(
            lambda text: text.replace(
                "[Compose operating procedure](operations/procedures.md)",
                "Compose operating procedure",
            ),
            "SKILL.md",
        )
        self.assertNotEqual(status, 0, output)
        self.assertIn("operating policy must link to operations/procedures.md", output)

    def test_operating_procedure_cannot_be_omitted(self):
        status, output = self.check_structure(
            lambda text: re.sub(r"(?ms)^## 10\. .*?(?=^## )", "", text),
            OPERATIONS / "procedures.md",
        )
        self.assertNotEqual(status, 0, output)
        self.assertIn("procedures.md: expected operating sections in order", output)

    def test_operating_mechanism_cannot_be_empty(self):
        status, output = self.check_structure(
            lambda text: re.sub(r"(?ms)(^## 32\. Regression-first correction\n).*?(?=^## )", r"\1\n", text),
            OPERATIONS / "mechanisms.md",
        )
        self.assertNotEqual(status, 0, output)
        self.assertIn("empty operating section 32. Regression-first correction", output)

    def test_operating_work_items_must_keep_their_sequence(self):
        status, output = self.check_structure(
            lambda text: text.replace("2. Trace the behavior through", "9. Trace the behavior through"),
            OPERATIONS / "procedures.md",
        )
        self.assertNotEqual(status, 0, output)
        self.assertIn("requires ordered work items starting at 1", output)

    def test_rule_cannot_be_omitted(self):
        status, output = self.check_structure(
            lambda text: re.sub(r"(?m)^\| G17 \|.*\n", "", text),
            OPERATIONS / "governance.md",
        )
        self.assertNotEqual(status, 0, output)
        self.assertIn("bindings must cover each governing rule in order", output)


URL = "https://robolectric.org/configuring"
PAGE = """# Configuring

## System properties

| Property | Description | Default |
| --- | --- | --- |
| robolectric.offline | Set to true to disable runtime fetching of jars. | false |
| robolectric.logging.enabled | Set to true to enable debug logging. | false |

## Looper

Do not call idle in a loop. Use the PAUSED mode only on SDK 28 or newer. Use a list (e.g. 33, 34) of levels.

If the activity handles the change, it is notified. If not, the activity is recreated.

Use the rule. Observe the clock. Then assert the result.

This table lists the levels.

| Level | Name |
| --- | --- |
| 33 | TIRAMISU |

### advanceTimeBy

| Parameters |
| --- |
| milliseconds: Long | The time to advance. |

```
fun advanceTimeBy(milliseconds: Long): Unit
```

Advances the clock by the given duration.

This function is deprecated.

### advanceTimeByFrame

```
fun advanceTimeByFrame(): Unit
```

Advances the clock by one frame.

## Steps

Configure it like this:

```kotlin
@Test
fun t() {
    rule.setContent { A() }

    rule.onNodeWithText("Welcome").assertIsDisplayed()
}
```
"""


def problems(markdown, page=PAGE):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        text = f"# Reference\n\n{markdown}\n\n## Sources\n\n- {URL}\n"
        (root / "ref.md").write_text(text)
        entries = [{"text": excerpt.text, "url": URL} for excerpt in verify_claims.units(text)]
        if entries:
            (root / "ref.md.json").write_text(json.dumps({"units": entries}))
        verify_claims.official_pages.cache_clear()
        with patch.multiple(verify_claims, SKILL=root, LEDGER=root, page_texts=lambda url: [page]):
            found = verify_claims.check_file("ref.md")
        verify_claims.official_pages.cache_clear()
        return found


class VerbatimTests(unittest.TestCase):
    def assertAccepted(self, markdown, page=PAGE):
        self.assertEqual(problems(markdown, page), [])

    def assertRejected(self, markdown, page=PAGE):
        self.assertNotEqual(problems(markdown, page), [])

    def test_code_requires_identical_lines_and_indentation(self):
        click = 'rule.setContent { A() }'
        assertion = 'rule.onNodeWithText("Welcome").assertIsDisplayed()'
        self.assertAccepted(f"```kotlin\n{click}\n\n{assertion}\n```")
        self.assertRejected(f"```kotlin\n{assertion}\n\n{click}\n```")
        self.assertRejected(f"```kotlin\n{click}\n{assertion}\n```")
        self.assertRejected(f"```kotlin\n{click}\n\n  {assertion}\n```")

    def test_truncated_code_is_rejected(self):
        self.assertRejected("```kotlin\n@Test\nfun t() {\n    rule.setContent { A() }\n```")

    def test_prose_requires_whole_contiguous_sentences(self):
        self.assertAccepted("Observe the clock.\nThen assert the result.")
        self.assertAccepted("Do not call idle in a loop.")
        self.assertRejected("Use the rule. Then assert the result.")
        self.assertRejected("Use the rule:")
        self.assertRejected("Use a rule.")
        self.assertRejected("Use the rule. Observe the clock. Then assert the result. If not, the activity is recreated.")
        self.assertEqual(prose("Use **this** `a**b`."), "Use this a**b.")

    def test_prose_cannot_drop_a_negation_or_condition(self):
        self.assertRejected("call idle in a loop.")
        self.assertRejected("Use the PAUSED mode")
        self.assertRejected("Use a list (e.g.")

    def test_connective_needs_its_antecedent(self):
        self.assertRejected("If not, the activity is recreated.")
        self.assertAccepted("If the activity handles the change, it is notified.\n\nIf not, the activity is recreated.")

    def test_pronoun_needs_a_named_subject(self):
        self.assertRejected("This function is deprecated.")
        self.assertAccepted("#### `advanceTimeBy`\n\nThis function is deprecated.")
        self.assertRejected("#### `advanceTimeByFrame`\n\nThis function is deprecated.")
        self.assertAccepted("This table lists the levels.\n\n| Level | Name |\n| --- | --- |\n| 33 | TIRAMISU |")
        self.assertRejected("This table lists the levels.")

    def test_table_cell_is_not_prose(self):
        self.assertRejected("#### `robolectric.offline`\n\nSet to true to disable runtime fetching of jars.")

    def test_table_keeps_header_columns_and_row_order(self):
        header = "| Property | Description | Default |\n| --- | --- | --- |"
        offline = "| robolectric.offline | Set to true to disable runtime fetching of jars. | false |"
        logging = "| robolectric.logging.enabled | Set to true to enable debug logging. | false |"
        self.assertAccepted(f"{header}\n{logging}")
        self.assertAccepted(f"{header}\n{offline}\n{logging}")
        self.assertRejected(f"{header}\n{logging}\n{offline}")
        self.assertRejected(f"{logging}\n| --- | --- | --- |\n{offline}")
        self.assertRejected(f"{header}\n| robolectric.offline | Set to true to enable debug logging. | false |")
        self.assertRejected("| Property | Description |\n| --- | --- |\n| robolectric.offline | Set to true to disable runtime fetching of jars. |")

    def test_narrow_header_may_be_padded_to_row_width(self):
        self.assertAccepted("| Parameters |  |\n| --- | --- |\n| milliseconds: Long | The time to advance. |")
        self.assertRejected("| Parameters | Description |\n| --- | --- |\n| milliseconds: Long | The time to advance. |")

    def test_code_heading_is_bound_to_its_source_section(self):
        self.assertAccepted("### `fun advanceTimeBy(milliseconds: Long): Unit`\n\nAdvances the clock by the given duration.")
        self.assertRejected("### `fun advanceTimeBy(milliseconds: Long): Unit`\n\nAdvances the clock by one frame.")
        self.assertRejected("### `fun advanceTimeBy(seconds: Int): Unit`\n\nAdvances the clock by the given duration.")
        self.assertRejected("### `fun advanceTimeBy(milliseconds: Long): Unit`\n\n### Other\n\nAdvances the clock by one frame.")

    def test_lead_in_needs_what_it_introduces(self):
        self.assertRejected("Configure it like this:")
        self.assertAccepted("Configure it like this:\n\n```kotlin\n@Test\nfun t() {\n    rule.setContent { A() }\n\n"
                            "    rule.onNodeWithText(\"Welcome\").assertIsDisplayed()\n}\n```")

    def test_html_blocks_and_headings_keep_their_boundaries(self):
        page = html_to_text("<h3>advanceTimeBy</h3><p>Advances the clock.</p>"
                            "<ol><li>Apply the annotation</li><li>Convert any scheduler</li></ol>"
                            "<table><tr><th>SDK</th><th>Java</th></tr><tr><td>API 37</td><td>21</td></tr></table>")
        self.assertAccepted("### `advanceTimeBy`\n\nAdvances the clock.", page)
        self.assertAccepted("Convert any scheduler", page)
        self.assertRejected("Apply the annotation Convert any scheduler", page)
        table = "| SDK | Java |\n| --- | --- |\n| API 37 | 21 |"
        self.assertAccepted(table, page)
        self.assertRejected(table.replace("API 37 | 21", "API | 37 21"), page)
        row_headers = html_to_text("<table><tr><th>Fake</th><td>Preferred.</td></tr><tr><th>Mock</th><td>Strict.</td></tr></table>")
        self.assertAccepted("|  |  |\n| --- | --- |\n| Fake | Preferred. |\n| Mock | Strict. |", row_headers)
        self.assertRejected("| Fake | Preferred. |\n| --- | --- |\n| Mock | Strict. |", row_headers)

    def test_ledger_cannot_exempt_adapted_content(self):
        text = "Do not call idle in a loop."
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "ref.md").write_text(f"{text}\n\n## Sources\n\n- {URL}\n")
            entry = {"text": text, "url": URL}
            ledger = root / "ref.md.json"
            verify_claims.official_pages.cache_clear()
            with patch.multiple(verify_claims, SKILL=root, LEDGER=root, page_texts=lambda url: [PAGE]):
                ledger.write_text(json.dumps({"units": [entry]}))
                self.assertEqual(verify_claims.check_file("ref.md"), [])
                ledger.write_text(json.dumps({"units": [{**entry, "adapted": True}]}))
                self.assertIn("ledger must record", verify_claims.check_file("ref.md")[0])
            verify_claims.official_pages.cache_clear()

    def test_adapted_sections_require_explicit_official_sources(self):
        title = "## Test recipe\n\n"
        source = f"Sources: [Robolectric configuration]({URL})"
        recipe = "\n\nTest offline setup with its dependencies already in the local cache."
        self.assertAccepted(title + source + recipe)
        self.assertRejected(title + "Sources:" + recipe)
        self.assertRejected(title + source.replace(URL, "https://example.com/advice") + recipe)
        self.assertRejected(title + source.replace(URL, "https://robolectric.org/getting-started") + recipe)
        self.assertRejected(title + recipe + "\n\n" + source)
