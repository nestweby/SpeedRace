import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pygame
from speed_race.config import GameConfig
from speed_race.entities import TrafficCar
from speed_race.game import Game, HEIGHT
from speed_race.stats import StatsStore


class GameTests(unittest.TestCase):
    def test_player_can_enter_all_four_lanes(self) -> None:
        game = Game(GameConfig())

        game.player.change_lane(-1)
        game.player.change_lane(-1)
        game.player.change_lane(-1)

        self.assertEqual(game.player.lane, 0)

    def test_game_over_m_returns_to_menu(self) -> None:
        game = Game(GameConfig())
        game.game_over = True
        events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m)]

        with (
            patch("speed_race.game.pygame.init"),
            patch("speed_race.game.pygame.display.set_mode"),
            patch("speed_race.game.pygame.display.set_caption"),
            patch(
                "speed_race.game.pygame.time.Clock",
                return_value=Mock(tick=Mock(return_value=16)),
            ),
            patch("speed_race.game.pygame.font.SysFont"),
            patch("speed_race.game.pygame.event.get", return_value=events),
            patch("speed_race.game.pygame.quit"),
            patch.object(game, "_draw"),
        ):
            self.assertTrue(game.run())

    def test_each_traffic_flow_spawns_from_its_entry_edge(self) -> None:
        game = Game(GameConfig())
        cases = ((0, 1, -55, 270), (3, -1, HEIGHT + 55, 130))

        for lane, direction, expected_y, expected_speed in cases:
            with self.subTest(direction=direction):
                with (
                    patch("speed_race.game.random.randrange", return_value=lane),
                    patch("speed_race.game.random.randint", return_value=200),
                    patch("speed_race.game.random.choice", return_value=(255, 0, 0)),
                ):
                    game._spawn_traffic()

                car = game.traffic[-1]
                self.assertEqual(car.direction, direction)
                self.assertEqual(car.rect.centery, expected_y)
                self.assertAlmostEqual(car.speed, expected_speed)

    def test_collision_finishes_round_and_saves_result_once(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.json"
            game = Game(GameConfig(player_name="Алекс"), stats_path=path)
            game.score = 17.8
            game.traffic.append(
                TrafficCar(
                    game.player.rect.centerx,
                    game.player.rect.centery,
                    speed=0,
                    direction=1,
                    color=(255, 0, 0),
                )
            )

            game._update(0)
            game._update(0)

            self.assertTrue(game.game_over)
            self.assertEqual(len(StatsStore(path).load()), 1)
            self.assertEqual(StatsStore(path).load()[0]["score"], 17)


if __name__ == "__main__":
    unittest.main()
