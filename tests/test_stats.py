import json
import tempfile
import unittest
from pathlib import Path

from speed_race.stats import StatsStore


class StatsStoreTests(unittest.TestCase):
    def test_rounds_are_saved_and_best_score_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "scores.json"
            store = StatsStore(path)

            store.record("Алекс", 12)
            store.record("Мария", 25)

            self.assertEqual(store.best_score(), 25)
            records = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual([row["player"] for row in records], ["Алекс", "Мария"])
            self.assertEqual([row["score"] for row in records], [12, 25])

    def test_missing_file_has_no_records(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = StatsStore(Path(directory) / "missing.json")

            self.assertEqual(store.load(), [])
            self.assertEqual(store.best_score(), 0)

    def test_top_scores_are_sorted_and_limited(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = StatsStore(Path(directory) / "scores.json")
            store.record("Алекс", 12)
            store.record("Мария", 25)
            store.record("Олег", 18)

            self.assertEqual(
                [(row["player"], row["score"]) for row in store.top_scores(2)],
                [("Мария", 25), ("Олег", 18)],
            )

    def test_top_scores_reject_negative_limit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = StatsStore(Path(directory) / "scores.json")

            with self.assertRaises(ValueError):
                store.top_scores(-1)


if __name__ == "__main__":
    unittest.main()
