import unittest
import xml.etree.ElementTree as ET
from datetime import date

from profilegen.config import THEMES
from profilegen.panels import (GAP, PAD, W, Card, Page, Panel, Row, Stack, button, cube, level, slot, sketch_defs, black_hole)


class Box(Panel):
    """Records where it was asked to draw."""

    def __init__(self, h):
        self.h, self.calls = h, []

    def render(self, t, x, w):
        self.calls.append((x, w))
        return self.h, f'<rect x="{x}" width="{w}" height="{self.h}"/>'


class Layout(unittest.TestCase):
    t = THEMES[0]

    def test_row_splits_width_by_weight_with_gutters(self):
        a, b = Box(10), Box(30)
        h, _ = Row(a, b, weights=[1, 3], gutter=20).render(self.t, 0, 420)
        self.assertEqual(h, 30)
        self.assertEqual(a.calls, [(0, 100)])
        self.assertEqual(b.calls, [(120, 300)])

    def test_row_with_spare_weight_leaves_a_slot_empty(self):
        a = Box(5)
        Row(a, weights=[1, 1], gutter=0).render(self.t, 0, 100)
        self.assertEqual(a.calls, [(0, 50)])

    def test_stack_heights_and_gaps(self):
        h, body = Stack(Box(10), Box(20), gap=5).render(self.t, 0, 100)
        self.assertEqual(h, 35)
        self.assertIn('translate(0 15)', body)

    def test_page_is_one_valid_svg_with_optional_backdrop(self):
        for backdrop in (black_hole, None):
            root = ET.fromstring(Page(Box(100), Box(50), backdrop=backdrop).svg(self.t))
            self.assertEqual(root.get("height"), str(150 + GAP))
            self.assertEqual("url(#halftone)" in ET.tostring(root, encoding="unicode"), backdrop is not None)

    def test_slots_stay_inside_their_cells_and_align_to_pad(self):
        for n, gap in ((5, GAP), (2, 80)):
            cell = W / n
            first, last = slot(0, n, gap), slot(n - 1, n, gap)
            self.assertAlmostEqual(first[0], PAD)
            self.assertAlmostEqual((n - 1) * cell + last[0] + last[1], W - PAD)
            for i in range(n):
                x, w = slot(i, n, gap)
                self.assertTrue(0 <= x and x + w <= cell)

    def test_slot_rejects_impossible_gaps(self):
        with self.assertRaises(AssertionError):
            slot(4, 5, 0)

    def test_activity_icons_follow_the_verb_and_figures_show_trends(self):
        from profilegen.panels import Activity, Figures
        from profilegen.svg import glyph
        _, body = Activity([(date(2026, 1, 1), "Forked a"), (date(2026, 1, 1), "Merged PR in b")]).render(self.t, 0, 500)
        self.assertIn(glyph("fork", 88, 112 - 17, 20, self.t.accent), body)
        self.assertIn(glyph("pr", 88, 170 - 17, 20, self.t.accent), body)
        _, body = Figures("y", [("9", "c", "+5 vs 2025"), ("1", "d", "-2 vs 2025"), ("3", "e")]).render(self.t, 0, 900)
        self.assertEqual(body.count("<polygon"), 2)

    def test_month_grid_marks_empty_and_outside_months_differently(self):
        from profilegen.panels import MonthGrid
        _, body = MonthGrid({(2026, 3): 4}, date(2026, 2, 1), date(2026, 4, 10)).render(self.t, 0, 1144)
        self.assertEqual(body.count("stroke-dasharray=\"4 4\""), 1 + 8)      # Jan (before) + May..Dec (ahead)
        self.assertEqual(body.count('fill="url(#nilhatch)"'), 2 + 1)  # Feb, Apr + the legend swatch
        self.assertIn('id="nilhatch"', body)

    def test_level_is_log_scaled(self):
        self.assertEqual([level(n, 1468) for n in (0, 1, 7, 49, 1468)], [0, 1, 2, 3, 4])

    def test_cube_is_sketched_with_hatched_faces(self):
        c = cube(0, 0, 40, 40, self.t)
        self.assertEqual(c.count("<polygon"), 2)
        self.assertEqual((c.count('fill="url(#hatch)"'), c.count('fill="url(#hatch2)"')), (1, 1))  # shadow side, lit side
        self.assertIn('filter="url(#soft)"', c)
        self.assertIn('filter="url(#sketch)"', c)

    def test_buttons_and_cards_are_valid_svg(self):
        for t in THEMES:
            ET.fromstring(button("X / Twitter", "x", t, 4))
            ET.fromstring(Card("n", "d", ["python-icon"], date(2026, 1, 1), "u").image(t, 1))

    def test_images_with_keys_carry_their_sketch_defs(self):
        for svg in (button("Email", "mail", self.t, 0), Card("n", "d", [], date(2026, 1, 1), "u").image(self.t, 0)):
            for d in ("sketch", "hatch", "hatch2", "soft"):
                self.assertIn(f'id="{d}"', svg)


if __name__ == "__main__":
    unittest.main()
