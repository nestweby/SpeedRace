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


if __name__ == "__main__":
    unittest.main()
