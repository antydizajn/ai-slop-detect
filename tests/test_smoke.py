"""Quick smoke tests — pure stdlib, run with python -m unittest tests/test_smoke.py"""
import unittest
from ai_slop_detect import scan_text, score


HUMAN_TEXT = """This is a short note. I wrote it myself last week.
Nothing fancy. It just works. The cat sat on the mat and that was that."""

AI_TEXT = """In conclusion, this revolutionary tool will transform your workflow.
Let me know if you have any questions — I'd be happy to help! 🚀
Furthermore, it harnesses the power of cutting-edge technology.
Certainly, this is a groundbreaking solution. ✨"""

PL_AI_TEXT = """Ponadto, warto zauważyć że to rewolucyjne rozwiązanie.
Mam nadzieję, że ten post Wam się spodoba 🚀
Razem osiągniemy więcej! Co o tym myślicie?"""


class SmokeTests(unittest.TestCase):
    def test_human_text_low_score(self):
        hits = scan_text(HUMAN_TEXT)
        s = score(HUMAN_TEXT, hits)
        self.assertLess(s["ai_score"], 15, f"got {s}")
        self.assertEqual(s["verdict"], "HUMAN_LIKE")

    def test_en_ai_text_high_score(self):
        hits = scan_text(AI_TEXT)
        s = score(AI_TEXT, hits)
        self.assertGreaterEqual(s["ai_score"], 40, f"got {s}")
        self.assertIn(s["verdict"], ("LIKELY_AI", "STRONG_AI"))
        kinds = {h.kind for h in hits}
        self.assertIn("phrase", kinds)
        self.assertIn("char:em_dash", kinds)
        self.assertIn("emoji:decorative", kinds)
        self.assertIn("opener", kinds)

    def test_pl_ai_text_high_score(self):
        hits = scan_text(PL_AI_TEXT)
        s = score(PL_AI_TEXT, hits)
        self.assertGreaterEqual(s["ai_score"], 30, f"got {s}")

    def test_empty_text(self):
        hits = scan_text("")
        s = score("", hits)
        self.assertEqual(s["ai_score"], 0)

    def test_hit_positions_are_valid(self):
        hits = scan_text(AI_TEXT)
        lines = AI_TEXT.splitlines()
        for h in hits:
            self.assertGreaterEqual(h.line, 1)
            self.assertLessEqual(h.line, len(lines))
            self.assertGreaterEqual(h.col, 1)


if __name__ == "__main__":
    unittest.main()
