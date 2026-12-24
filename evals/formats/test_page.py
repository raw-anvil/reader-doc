"""Offline template, navigation, file safety and benchmark checks."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from summary import HERE, load, render

SAMPLE = """<header class="hero"><h1>Requests &amp; retries</h1>
<lanes title="Who sees a failure?">
Client | First call | Timeout | Retry
Server | Save result | Return saved result
</lanes></header>
<section class="chapter" id="why"><header><h2>Why retry?</h2></header>
<p>Read the stored result.</p></section>"""


class TestPage(unittest.TestCase):
    def test_page(self):
        html = render(SAMPLE)
        for expected in ('<body class="toc">', '<title>Requests &amp; retries</title>',
                         'aria-label="Who sees a failure?"', '<figcaption>', 'Return saved result'):
            self.assertIn(expected, html)
        self.assertNotIn("{{", html)
        self.assertNotIn("<lanes", html)
        self.assertIn("<body>", render("<h1>Short guide</h1>"))

    def test_chapter_attribute_order(self):
        fragment = SAMPLE.replace('class="chapter" id="why"', "id='why' class='wide chapter'")
        self.assertIn('<body class="toc">', render(fragment))
        self.assertIn("<body>", render('<h1>Title</h1><!-- <section class="chapter" id="why"> -->'))

    def test_escape_lane_text(self):
        page = render(SAMPLE.replace("Client", "&lt;user&gt;"))
        self.assertIn("&lt;user&gt;", page)
        self.assertNotIn("<user>", page)

    def test_wide_lane(self):
        page = render(SAMPLE.replace("Client", "W" * 16))
        self.assertNotIn("W" * 16, page)
        self.assertIn("W" * 9, page)

    def test_incomplete(self):
        for fragment in ("", "<body><h1>Page</h1></body>", "<h1></h1>", SAMPLE * 2,
                         SAMPLE.replace("Timeout", ""), SAMPLE.replace("</lanes>", "")):
            with self.assertRaises(ValueError):
                render(fragment)

    def test_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft, out = Path(tmp) / "body.html", Path(tmp) / "doc.html"
            draft.write_text(SAMPLE)
            cmd = [sys.executable, HERE.parents[1] / "scripts/page.py", draft, out]
            subprocess.run(cmd, check=True)
            draft.write_text("<h1>Another</h1>")
            self.assertIn(b"FileExistsError", subprocess.run(cmd, capture_output=True).stderr)
            self.assertEqual(out.read_text(), render(SAMPLE))

    def test_archive(self):
        self.assertEqual(len(load(HERE / "results")), 32)
        self.assertEqual(len(load(HERE / "results", HERE / "followup")), 32)


if __name__ == "__main__":
    unittest.main()
