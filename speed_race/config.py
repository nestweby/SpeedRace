"""Validated settings used by the game."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GameConfig:
    player_name: str = "Игрок"
    speed_multiplier: float = 1.0
    difficulty: str = "normal"

    def __post_init__(self) -> None:
        if not self.player_name.strip():
            raise ValueError("Имя игрока не должно быть пустым.")
        if not 0.5 <= self.speed_multiplier <= 3:
            raise ValueError("Множитель скорости должен быть от 0.5 до 3.")
        if self.difficulty not in {"easy", "normal", "hard"}:
            raise ValueError("Сложность должна быть easy, normal или hard.")
