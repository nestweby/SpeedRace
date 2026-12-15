"""Entry point for the Speed Race game."""

import argparse
from pathlib import Path

from speed_race.config import GameConfig
from speed_race.game import Game
from speed_race.menu import MainMenu
from speed_race.stats import StatsStore


def parse_speed(value: str) -> float:
    """Parse a speed multiplier between 0.5x and 3x."""
    try:
        speed = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("скорость должна быть числом") from exc

    if not 0.5 <= speed <= 3:
        raise argparse.ArgumentTypeError("скорость должна быть от 0.5 до 3")
    return speed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Аркадная гонка Speed Race")
    parser.add_argument("--player", help="имя игрока (запускает игру без меню)")
    parser.add_argument(
        "--speed",
        type=parse_speed,
        default=1.0,
        help="множитель скорости от 0.5 до 3 (по умолчанию: 1)",
    )
    parser.add_argument(
        "--difficulty",
        choices=("easy", "normal", "hard"),
        default="normal",
        help="сложность игры",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    stats_path = Path(__file__).resolve().parent / "data" / "scores.json"
    if args.player is None:
        player_name = MainMenu(StatsStore(stats_path)).run()
        if player_name is None:
            return
    else:
        player_name = args.player.strip()
        if not player_name:
            raise SystemExit("Имя игрока не должно быть пустым.")

    config = GameConfig(
        player_name=player_name,
        speed_multiplier=args.speed,
        difficulty=args.difficulty,
    )
    while Game(config).run():
        player_name = MainMenu(StatsStore(stats_path)).run()
        if player_name is None:
            return
        config = GameConfig(
            player_name=player_name,
            speed_multiplier=args.speed,
            difficulty=args.difficulty,
        )


if __name__ == "__main__":
    main()
