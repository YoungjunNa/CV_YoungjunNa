import unittest

from scripts.update_chess_rating import END_MARKER, START_MARKER, render_rating, update_readme


class UpdateChessRatingTests(unittest.TestCase):
    def test_render_rating_includes_current_and_best_rapid_rating(self):
        stats = {"chess_rapid": {"last": {"rating": 1234}, "best": {"rating": 1300}}}

        self.assertEqual(
            "- ♟️ [Chess.com](https://www.chess.com/member/haonna) Rapid rating: **1234** (best 1300)\n",
            render_rating("haonna", stats),
        )

    def test_render_rating_rejects_missing_rapid_rating(self):
        with self.assertRaises(ValueError):
            render_rating("haonna", {"chess_blitz": {"last": {"rating": 1000}}})

    def test_update_readme_replaces_only_marked_section(self):
        readme = f"before\n{START_MARKER}\nold\n{END_MARKER}\nafter\n"

        self.assertEqual(
            f"before\n{START_MARKER}\nnew\n{END_MARKER}\nafter\n",
            update_readme(readme, "new\n"),
        )


if __name__ == "__main__":
    unittest.main()
