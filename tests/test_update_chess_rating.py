import unittest

from scripts.update_chess_rating import END_MARKER, START_MARKER, rapid_rating, update_readme


class UpdateChessRatingTests(unittest.TestCase):
    def test_extracts_current_rapid_rating(self):
        stats = {"chess_rapid": {"last": {"rating": 1234}, "best": {"rating": 1300}}}
        self.assertEqual(1234, rapid_rating("haonna", stats))

    def test_rejects_missing_rapid_rating(self):
        with self.assertRaises(ValueError):
            rapid_rating("haonna", {"chess_blitz": {"last": {"rating": 1000}}})

    def test_updates_rating_without_changing_belt_or_surrounding_text(self):
        before = (
            "Amateur Chess Player ([Rating](https://www.chess.com/member/haonna): **1240**) "
            'Brazilian Jiu-Jitsu Practitioner <img src="assets/belt-white-0.svg" height="14" '
            'align="absmiddle">'
        )
        readme = f"before\n{START_MARKER}\n{before}\n{END_MARKER}\nafter\n"
        self.assertEqual(readme.replace("**1240**", "**1234**"), update_readme(readme, "haonna", 1234))
        self.assertEqual(readme, update_readme(readme, "haonna", 1240))

    def test_rejects_missing_or_ambiguous_rating(self):
        link = "[Rating](https://www.chess.com/member/haonna): **1240**"
        for content in ("no rating", f"{link} {link}"):
            with self.subTest(content=content), self.assertRaises(ValueError):
                update_readme(f"{START_MARKER}\n{content}\n{END_MARKER}", "haonna", 1234)

    def test_rejects_missing_or_reversed_markers(self):
        for readme in ("no markers", f"{END_MARKER}\n{START_MARKER}"):
            with self.subTest(readme=readme), self.assertRaises(ValueError):
                update_readme(readme, "haonna", 1234)


if __name__ == "__main__":
    unittest.main()
