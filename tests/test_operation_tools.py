import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "compose-ui-testing-robolectric-best-practices" / "scripts"


def png(pixels):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", len(pixels) // 4, 1, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(b"\x00" + pixels)) + chunk(b"IEND", b"")
    )


class OperationToolsTests(unittest.TestCase):
    def test_decision_record_appends_and_normalizes_cells(self):
        with tempfile.TemporaryDirectory() as directory:
            record = Path(directory) / "decisions.tsv"
            command = [sys.executable, SCRIPTS / "record_decision.py", record]
            subprocess.run(command + ["reproduce", "Captured failure", "original", "before.xml", "Failed"], check=True)
            prefix = record.read_bytes()
            subprocess.run(
                command + ["verify", "run\twith\nfilter", "=formula", "@report", "Verified"],
                check=True,
            )
            self.assertTrue(record.read_bytes().startswith(prefix))
            lines = record.read_text().splitlines()
            self.assertEqual(len(lines), 3)
            self.assertEqual(lines[-1].split("\t")[1:], [
                "verify", "run with filter", "'=formula", "'@report", "Verified",
            ])

    @unittest.skipUnless(shutil.which("java"), "pixel comparison requires a JDK")
    def test_pixel_comparison_distinguishes_match_difference_and_unreadable_input(self):
        with tempfile.TemporaryDirectory() as directory:
            reference = Path(directory) / "reference.png"
            actual = Path(directory) / "actual.png"
            reference.write_bytes(png(b"\x20\x20\x20\xff"))
            command = ["java", SCRIPTS / "ComparePixels.java", reference, actual]
            cases = [
                (reference.read_bytes(), 0, "Differing pixels: 0"),
                (png(b"\x20\x20\x21\xff"), 3, "Differing pixels: 1"),
                (png(b"\x20\x20\x20\xff" * 2), 3, "Dimensions differ"),
                (b"not a PNG", 2, "Comparison unavailable"),
            ]
            for image, status, message in cases:
                with self.subTest(status=status, message=message):
                    actual.write_bytes(image)
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                    self.assertIn(message, result.stdout + result.stderr)

            missing_script = Path(directory) / "MissingComparator.java"
            result = subprocess.run(
                ["java", "--source", "11", missing_script, reference, actual],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertNotEqual(result.returncode, 3)
