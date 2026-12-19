import json
import tempfile
import unittest
from pathlib import Path

from monitor import check_source, fingerprint


class MonitorTests(unittest.TestCase):
    def test_fingerprint(self):
        self.assertEqual(fingerprint(b"a"), fingerprint(b"a"))
        self.assertNotEqual(fingerprint(b"a"), fingerprint(b"b"))

    def test_detect_change(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            page = folder / "page.html"
            state_file = folder / "state.json"
            page.write_text("<h1>First version</h1>", encoding="utf-8")

            self.assertEqual(check_source(str(page), state_file),
                             "First check: baseline saved.")
            self.assertEqual(check_source(str(page), state_file),
                             "No change detected.")

            page.write_text("<h1>Second version</h1>", encoding="utf-8")
            self.assertEqual(check_source(str(page), state_file),
                             "CHANGE DETECTED!")
            self.assertEqual(check_source(str(page), state_file),
                             "No change detected.")

            saved = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(saved[str(page.resolve())]["sha256"],
                             fingerprint(page.read_bytes()))

    def test_independent_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            state_file = folder / "state.json"
            for file_name in ("first.html", "second.html"):
                page = folder / file_name
                page.write_text("identical content", encoding="utf-8")
                self.assertEqual(check_source(str(page), state_file),
                                 "First check: baseline saved.")
            self.assertEqual(len(json.loads(state_file.read_text())), 2)


if __name__ == "__main__":
    unittest.main()
