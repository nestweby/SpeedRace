"""Persistent storage for completed game rounds."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any


class StatsStore:
    """Stores one JSON record per finished round in a single JSON file."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as file:
            records = json.load(file)
        if not isinstance(records, list):
            raise ValueError(f"Файл статистики должен содержать список: {self.path}")
        return records

    def record(self, player_name: str, score: int) -> dict[str, Any]:
        records = self.load()
        result = {
            "player": player_name,
            "score": score,
            "played_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        records.append(result)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
            file.write("\n")
        return result

    def best_score(self) -> int:
        return max((int(row["score"]) for row in self.load()), default=0)

    def top_scores(self, limit: int = 10) -> list[dict[str, Any]]:
        if limit < 0:
            raise ValueError("Лимит таблицы рекордов не может быть отрицательным.")
        return sorted(self.load(), key=lambda row: int(row["score"]), reverse=True)[:limit]
