import unittest

from speed_race.entities import PlayerCar, TrafficCar


class VehicleTests(unittest.TestCase):
    def test_player_stays_within_lane_bounds(self) -> None:
        player = PlayerCar((100, 200, 300, 400), lane=3, y=500)

        player.change_lane(1)
        self.assertEqual(player.lane, 3)
        self.assertEqual(player.rect.centerx, 400)

        player.change_lane(-2)
        self.assertEqual(player.lane, 1)
        self.assertEqual(player.rect.centerx, 200)

    def test_traffic_moves_in_its_flow_direction(self) -> None:
        down = TrafficCar(100, 100, speed=120, direction=1, color=(255, 0, 0))
        up = TrafficCar(200, 100, speed=120, direction=-1, color=(0, 0, 255))
        down_start, up_start = down.rect.y, up.rect.y

        down.update(0.5)
        up.update(0.5)

        self.assertGreater(down.rect.y, down_start)
        self.assertLess(up.rect.y, up_start)

    def test_collision_rectangle_matches_player_position(self) -> None:
        player = PlayerCar((100, 200), lane=0, y=300)
        overlapping_car = TrafficCar(100, 300, 0, direction=1, color=(255, 0, 0))

        self.assertTrue(player.rect.colliderect(overlapping_car.rect))


if __name__ == "__main__":
    unittest.main()
