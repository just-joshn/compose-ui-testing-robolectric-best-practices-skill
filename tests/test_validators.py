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
from official import LEDGER, ROOT, SKILL, prose
from fetch_sources import html_to_text
from verify_claims import is_verbatim


class StructureTests(unittest.TestCase):
    def check_reference(self, edit):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            skill = root / SKILL.name
            ledger = root / LEDGER.name
            shutil.copytree(SKILL, skill)
            shutil.copytree(LEDGER, ledger)
            for name in ("README.md", "LICENSE", "sources.txt"):
                shutil.copyfile(ROOT / name, root / name)
            reference = skill / "infrastructure-ci-cd/test-execution.md"
            original = reference.read_text()
            updated = edit(original)
            self.assertNotEqual(original, updated)
            reference.write_text(updated)
            with patch.multiple(check_skill, ROOT=root, SKILL=skill, LEDGER=ledger):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    return check_skill.main(), output.getvalue()

    def test_duplicate_exempt_section_is_rejected(self):
        status, output = self.check_reference(lambda text: text.replace(
            "## Sources", "## Related References\n\nRobolectric matches device rendering exactly.\n\n## Sources"
        ))
        self.assertNotEqual(status, 0)
        self.assertIn("duplicate '## Related References'", output)

    def test_claim_in_related_link_label_is_rejected(self):
        status, output = self.check_reference(lambda text: re.sub(
            r"\[[^\]]+\]\(ci-cd\.md\)",
            "[Robolectric matches device rendering exactly](ci-cd.md)", text,
        ))
        self.assertNotEqual(status, 0)
        self.assertIn("link label must match", output)

    def test_code_in_exempt_section_is_rejected(self):
        status, output = self.check_reference(lambda text: text.replace(
            "## Related References\n", "## Related References\n\n```kotlin\nclaim()\n```\n"
        ))
        self.assertNotEqual(status, 0)
        self.assertIn("'## Related References' may only hold links", output)


class VerbatimTests(unittest.TestCase):
    def test_code_requires_identical_lines_and_indentation(self):
        click = 'rule.onNodeWithText("Continue").performClick()'
        assertion = 'rule.onNodeWithText("Welcome").assertIsDisplayed()'
        source = f"```kotlin\n    {click}\n\n    {assertion}\n```"
        self.assertTrue(is_verbatim("code", f"{click}\n\n{assertion}", [(source, "")]))
        self.assertFalse(is_verbatim("code", f"{assertion}\n\n{click}", [(source, "")]))
        self.assertFalse(is_verbatim("code", f"{click}\n{assertion}", [(source, "")]))
        self.assertFalse(is_verbatim("code", f"{click}\n\n  {assertion}", [(source, "")]))
        self.assertFalse(is_verbatim("code", f"{click}\n{assertion}", [(click, ""), (assertion, "")]))

    def test_prose_requires_contiguous_text_with_original_punctuation(self):
        source = "Use the rule. Observe the clock. Then assert the result."
        pages = [(source, [source])]
        self.assertTrue(is_verbatim("prose", "Observe the clock.\nThen assert the result.", pages))
        self.assertFalse(is_verbatim("prose", "Use the rule. Then assert the result.", pages))
        self.assertFalse(is_verbatim("prose", "Use the rule:", pages))
        self.assertFalse(is_verbatim("prose", "Use a rule.", pages))
        self.assertFalse(is_verbatim("prose", "Use the rule. Observe the clock.", [
            ("Use the rule.\n\nObserve the clock.", ["Use the rule.", "Observe the clock."])
        ]))
        self.assertEqual(prose("Use **this** `a**b`."), "Use this a**b.")

    def test_html_table_preserves_cell_boundaries(self):
        source = html_to_text("<table><tr><th>SDK</th><th>Java</th></tr>"
                              "<tr><td>API 37</td><td>21</td></tr></table>")
        table = "| SDK | Java |\n| --- | --- |\n| API 37 | 21 |"
        self.assertTrue(is_verbatim("table", table, [(source, source)]))
        self.assertFalse(is_verbatim("table", table.replace("API 37 | 21", "API | 37 21"), [(source, source)]))

    def test_ledger_cannot_exempt_adapted_content(self):
        url = "https://robolectric.org/configuring"
        text = "Run the example."
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "ref.md").write_text(f"{text}\n\n## Sources\n\n- {url}\n")
            entry = {"text": text, "url": url}
            ledger = root / "ref.md.json"
            with patch.multiple(verify_claims, SKILL=root, LEDGER=root):
                with patch.object(verify_claims, "official_pages", return_value=[(text, [text])]):
                    ledger.write_text(json.dumps({"units": [entry]}))
                    self.assertEqual(verify_claims.check_file("ref.md"), [])
                    ledger.write_text(json.dumps({"units": [{**entry, "adapted": True}]}))
                    self.assertIn("ledger must record", verify_claims.check_file("ref.md")[0])
