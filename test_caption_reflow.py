from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from caption_reflow import reflow


FIRST = "5\n00:00:01,010 --> 00:00:02,030\n"
SECOND = "8\n00:00:05,000 --> 00:00:10,000\n"
SCRIPT = Path(__file__).with_name("caption_reflow.py")


class CaptionReflowTests(unittest.TestCase):
    def test_wraps_words_and_keeps_cue_boundaries(self):
        source = FIRST + "One short caption.\n\n" + SECOND + "Next\n   sentence.\n"
        expected = FIRST + "One short\ncaption.\n\n" + SECOND + "Next\nsentence.\n"
        self.assertEqual(reflow(source, width=10, max_lines=2), expected)

    def test_keeps_hyphenated_words_intact(self):
        with self.assertRaisesRegex(ValueError, "cue 5: cannot fit"):
            reflow(FIRST + "word-by-word\n", width=9, max_lines=2)

    def test_rejects_reversed_times(self):
        with self.assertRaisesRegex(ValueError, "cue 5: invalid timing"):
            reflow("5\n00:00:02,000 --> 00:00:01,000\nHello\n", 42, 2)

    def test_rejects_styled_cue(self):
        with self.assertRaisesRegex(ValueError, "cue 5: expected nonempty plain text"):
            reflow(FIRST + "<i>Hello</i>\n", 42, 2)

    def test_cli_decodes_bom_and_crlf(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "caption.srt"
            source.write_bytes((FIRST + "Café.\n").replace("\n", "\r\n").encode("utf-8-sig"))
            run = subprocess.run([sys.executable, SCRIPT, source], capture_output=True)
        self.assertEqual(run.returncode, 0)
        self.assertEqual(run.stdout, (FIRST + "Café.\n").encode())

    def test_failure_after_valid_cue_writes_no_stdout(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "caption.srt"
            source.write_text(FIRST + "Hi\n\n" + SECOND + "One two three four\n", encoding="utf-8")
            run = subprocess.run(
                [sys.executable, SCRIPT, source, "--width", "6"], capture_output=True
            )
        self.assertEqual(run.returncode, 1)
        self.assertIn(b"cue 8: cannot fit", run.stderr)
        self.assertEqual(run.stdout, b"")


if __name__ == "__main__":
    unittest.main()
