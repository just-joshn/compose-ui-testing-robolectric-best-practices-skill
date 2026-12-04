import contextlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_skill
from official import LEDGER, ROOT, SKILL
from verify_claims import not_verbatim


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


class VerbatimCodeTests(unittest.TestCase):
    def test_reordered_or_spliced_code_is_rejected(self):
        click = 'rule.onNodeWithText("Continue").performClick()'
        assertion = 'rule.onNodeWithText("Welcome").assertIsDisplayed()'
        source = f"```kotlin\n    {click}\n\n    {assertion}\n```"
        self.assertEqual(not_verbatim("code", f"{click}\n{assertion}", [source]), [])
        self.assertTrue(not_verbatim("code", f"{assertion}\n{click}", [source]))
        self.assertTrue(not_verbatim("code", f"{click}\n{assertion}", [click, assertion]))
        self.assertTrue(not_verbatim("code", f"{click}\n{assertion}", [
            f"{click}\nrule.waitForIdle()\n{assertion}"
        ]))
