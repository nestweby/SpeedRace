"""Pygame loop and rendering for Speed Race."""

import random
from pathlib import Path

import pygame

from speed_race.config import GameConfig
from speed_race.entities import PlayerCar, TrafficCar
from speed_race.stats import StatsStore

WIDTH = 640
HEIGHT = 720
FPS = 60
ROAD_LEFT = 70
ROAD_WIDTH = 500
LANE_COUNT = 4
LANE_CENTERS = tuple(
    ROAD_LEFT + round(ROAD_WIDTH * (index + 0.5) / LANE_COUNT)
    for index in range(LANE_COUNT)
)
TRAFFIC_COLORS = (
    (235, 90, 75),
    (245, 180, 55),
    (165, 115, 220),
    (225, 225, 230),
    (75, 205, 155),
)
SAME_FLOW_SPEED_FACTOR = 0.65
ONCOMING_SPEED_FACTOR = 1.35
DIFFICULTY = {
    "easy": {"spawn_interval": 1.25, "traffic_speed": 0.8},
    "normal": {"spawn_interval": 0.95, "traffic_speed": 1.0},
    "hard": {"spawn_interval": 0.7, "traffic_speed": 1.2},
}


class Game:
    """Runs the game, updates entities, and saves completed rounds."""

    def __init__(self, config: GameConfig, stats_path: Path | None = None) -> None:
        self.config = config
        default_stats_path = Path(__file__).resolve().parent.parent / "data" / "scores.json"
        self.stats = StatsStore(stats_path or default_stats_path)
        self._reset_round()

    def _reset_round(self) -> None:
        self.player = PlayerCar(LANE_CENTERS, lane=LANE_COUNT - 1, y=HEIGHT - 125)
        self.traffic: list[TrafficCar] = []
        self.elapsed = 0.0
        self.score = 0.0
        self.spawn_timer = 0.4
        self.game_over = False
        self.round_saved = False

    def _spawn_traffic(self) -> None:
        lane = random.randrange(LANE_COUNT)
        direction = 1 if lane < LANE_COUNT // 2 else -1
        base_speed = random.randint(190, 270)
        flow_speed_factor = (
            ONCOMING_SPEED_FACTOR
            if direction != self.player.direction
            else SAME_FLOW_SPEED_FACTOR
        )
        traffic_speed = (
            base_speed
            * flow_speed_factor
            * DIFFICULTY[self.config.difficulty]["traffic_speed"]
            * self.config.speed_multiplier
        )
        y = -55 if direction > 0 else HEIGHT + 55
        self.traffic.append(
            TrafficCar(
                LANE_CENTERS[lane],
                y,
                traffic_speed,
                direction,
                random.choice(TRAFFIC_COLORS),
            )
        )

    def _update(self, delta_time: float) -> None:
        if self.game_over:
            return

        self.elapsed += delta_time
        self.score += delta_time * 10
        self.spawn_timer -= delta_time
        if self.spawn_timer <= 0:
            self._spawn_traffic()
            interval = DIFFICULTY[self.config.difficulty]["spawn_interval"]
            self.spawn_timer = max(0.35, interval - self.elapsed / 180)

        for car in self.traffic:
            car.update(delta_time)
        self.traffic = [car for car in self.traffic if not car.is_off_screen(HEIGHT)]

        if any(self.player.rect.colliderect(car.rect) for car in self.traffic):
            self.game_over = True
            self._save_round()

    def _save_round(self) -> None:
        if not self.round_saved:
            self.stats.record(self.config.player_name, int(self.score))
            self.round_saved = True

    def _draw_road(self, screen: pygame.Surface) -> None:
        screen.fill((43, 125, 70))
        road = pygame.Rect(ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
        pygame.draw.rect(screen, (48, 50, 57), road)

        for divider in range(1, LANE_COUNT):
            x = ROAD_LEFT + ROAD_WIDTH * divider // LANE_COUNT
            color = (245, 197, 70) if divider == LANE_COUNT // 2 else (210, 212, 216)
            if divider == LANE_COUNT // 2:
                pygame.draw.line(screen, (255, 200, 55), (x - 3, 0), (x - 3, HEIGHT), 3)
                pygame.draw.line(screen, (255, 200, 55), (x + 3, 0), (x + 3, HEIGHT), 3)
            else:
                offset = int(self.elapsed * 240) % 70
                for y in range(-70 + offset, HEIGHT, 70):
                    pygame.draw.line(screen, color, (x, y), (x, y + 36), 3)

    def _draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        self._draw_road(screen)
        for car in self.traffic:
            car.draw(screen)
        self.player.draw(screen)

        score_text = font.render(f"{self.config.player_name}   Счёт: {int(self.score)}", True, (255, 255, 255))
        screen.blit(score_text, (18, 16))
        hint = font.render("← → / A D: смена полосы   ESC: выход", True, (245, 245, 245))
        screen.blit(hint, (18, HEIGHT - 38))

        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 175))
            screen.blit(overlay, (0, 0))
            title = font.render("Авария!", True, (255, 105, 95))
            result = font.render(f"Ваш счёт: {int(self.score)}", True, (255, 255, 255))
            best = font.render(f"Рекорд: {self.stats.best_score()}", True, (255, 220, 100))
            restart = font.render("R — заново   M — меню   Esc — выход", True, (255, 255, 255))
            for text, y in ((title, 275), (result, 325), (best, 365), (restart, 425)):
                screen.blit(text, text.get_rect(center=(WIDTH // 2, y)))

        pygame.display.flip()

    def run(self) -> bool:
        pygame.init()
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Speed Race")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("arial", 24)
        running = True
        return_to_menu = False

        try:
            while running:
                delta_time = min(clock.tick(FPS) / 1000, 0.05)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                        elif self.game_over and event.key == pygame.K_r:
                            self._reset_round()
                        elif self.game_over and event.key == pygame.K_m:
                            return_to_menu = True
                            running = False
                        elif not self.game_over and event.key in (pygame.K_LEFT, pygame.K_a):
                            self.player.change_lane(-1)
                        elif not self.game_over and event.key in (pygame.K_RIGHT, pygame.K_d):
                            self.player.change_lane(1)

                self._update(delta_time)
                self._draw(screen, font)
        finally:
            pygame.quit()

        return return_to_menu
