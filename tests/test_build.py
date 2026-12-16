import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from profilegen import build, config, svg
from tests.fixtures import TODAY, profile


class Build(unittest.TestCase):
    def test_render_makes_every_image_in_every_theme(self):
        p = profile()
        files = build.render(p, TODAY)
        stems = {"hero", "profile"} | {f"btn_{s}" for s, *_ in config.BUTTONS} | {f"project_{i}" for i in range(len(p.pinned))}
        self.assertEqual(set(files), {f"{s}_{t.name}.svg" for s in stems for t in config.THEMES})
        for name, content in files.items():
            with self.subTest(name):
                ET.fromstring(content)

    def test_readme_links_every_button_and_project(self):
        p = profile()
        md = build.readme(p.pinned)
        for *_, url in config.BUTTONS:
            self.assertIn(f'href="{url}"', md)
        for card in p.pinned:
            self.assertIn(f'href="{card.url}"', md)
        self.assertLess(md.index("hero_light"), md.index("btn_email"))  # buttons right under the banner
        self.assertLess(md.index("btn_email"), md.index("project_0"))
        self.assertNotIn("</a> <a", md)  # flush rows: no whitespace between linked images

    def test_write_replaces_stale_images(self):
        with tempfile.TemporaryDirectory() as d:
            out, readme = Path(d) / "img", Path(d) / "README.md"
            out.mkdir()
            (out / "old_light.svg").write_text("<svg/>")
            build.write({"new_light.svg": "<svg/>"}, [], out, readme)
            self.assertEqual([f.name for f in out.iterdir()], ["new_light.svg"])
            self.assertIn("hero_light", readme.read_text())


class Config(unittest.TestCase):
    def test_every_icon_name_exists(self):
        names = [i for _, items in config.STACK + config.SETUP for i in items]
        names += [i for i, _ in config.OFF_SCREEN] + [i for _, _, i, _ in config.BUTTONS]
        names += list(config.TECH_ICONS.values()) + ["arrow", "clock", "repo", "star", "people", "commit", "fire",
                                                     "trophy", "pr", "issue"]
        self.assertEqual([n for n in names if not svg.known_icon(n)], [])

    def test_palettes_and_brands(self):
        self.assertTrue(set(config.EDITOR_THEMES) <= set(config.PALETTES))
        self.assertEqual([k for k in config.BRAND if not svg.known_icon(k)], [])
        self.assertEqual(sorted(t.name for t in config.THEMES), ["dark", "light"])


if __name__ == "__main__":
    unittest.main()
