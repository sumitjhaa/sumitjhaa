import unittest
import xml.etree.ElementTree as ET

from profilegen import config, svg


class Svg(unittest.TestCase):
    def test_width_grows_with_text_and_weight(self):
        self.assertGreater(svg.width("abc", 20), svg.width("ab", 20))
        self.assertGreater(svg.width("abc", 20, 800), svg.width("abc", 20, 500))

    def test_fit_truncates_only_when_needed(self):
        self.assertEqual(svg.fit("short", 20, 1000), "short")
        cut = svg.fit("a fairly long sentence here", 20, 80)
        self.assertTrue(cut.endswith("..."))
        self.assertLessEqual(svg.width(cut, 20), 80)

    def test_wrap_limits_lines_and_width(self):
        lines = svg.wrap("word " * 60, 20, 300, lines=2)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[-1].endswith("..."))
        self.assertTrue(all(svg.width(l, 20) <= 300 for l in lines))
        self.assertEqual(svg.wrap("a b c", 20, 1000), ["a b c"])
        self.assertEqual(svg.wrap("", 20, 100), [])

    def test_text_escapes(self):
        self.assertIn("A &amp; B", svg.text(0, 0, "A & B", 10, "#000"))

    def test_icon_uses_logo_files_and_glyphs(self):
        t = config.THEMES[1]
        self.assertTrue(svg.icon("python-icon", 0, 0, 28, t).startswith("<svg"))
        self.assertIn(t.brand("docker"), svg.icon("docker", 0, 0, 28, t))
        self.assertEqual(svg.icon_width("docker", 28), 28)
        self.assertGreater(svg.icon_width("transformers-icon", 28), 28)

    def test_document_is_valid_xml(self):
        root = ET.fromstring(svg.document(100, 50, svg.text(1, 2, "<x>", 10, "#000")))
        self.assertEqual(root.get("viewBox"), "0 0 100 50")


if __name__ == "__main__":
    unittest.main()
