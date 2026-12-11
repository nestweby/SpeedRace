"""Game objects and their movement rules."""

import pygame


class Vehicle:
    """A drawable car with a rectangular collision area."""

    def __init__(
        self,
        x: int,
        y: int,
        color: tuple[int, int, int],
        direction: int = -1,
        width: int = 48,
        height: int = 86,
    ) -> None:
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.color = color
        self.direction = direction

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, (20, 20, 24), self.rect.inflate(8, -14), border_radius=8)
        pygame.draw.rect(surface, self.color, self.rect, border_radius=10)

        glass_y = self.rect.top + 13 if self.direction < 0 else self.rect.bottom - 34
        glass = pygame.Rect(self.rect.left + 8, glass_y, self.rect.width - 16, 21)
        pygame.draw.rect(surface, (175, 220, 230), glass, border_radius=5)

        light_y = self.rect.top + 4 if self.direction < 0 else self.rect.bottom - 10
        for offset in (7, self.rect.width - 15):
            pygame.draw.rect(
                surface,
                (255, 238, 150),
                (self.rect.left + offset, light_y, 8, 5),
                border_radius=2,
            )


class PlayerCar(Vehicle):
    """Player-controlled car, constrained to the road's lanes."""

    def __init__(self, lane_centers: tuple[int, ...], lane: int, y: int) -> None:
        self.lane_centers = lane_centers
        self.lane = lane
        super().__init__(lane_centers[lane], y, (45, 170, 255), direction=-1)

    def change_lane(self, offset: int) -> None:
        self.lane = max(0, min(len(self.lane_centers) - 1, self.lane + offset))
        self.rect.centerx = self.lane_centers[self.lane]


class TrafficCar(Vehicle):
    """Traffic car moving along one of the two traffic flows."""

    def __init__(
        self,
        lane_center: int,
        y: int,
        speed: float,
        direction: int,
        color: tuple[int, int, int],
    ) -> None:
        if direction not in (-1, 1):
            raise ValueError("Направление движения должно быть -1 или 1.")
        super().__init__(lane_center, y, color, direction=direction)
        self.speed = speed
        self._precise_y = float(self.rect.y)

    def update(self, delta_time: float) -> None:
        self._precise_y += self.direction * self.speed * delta_time
        self.rect.y = round(self._precise_y)

    def is_off_screen(self, screen_height: int) -> bool:
        if self.direction > 0:
            return self.rect.top > screen_height
        return self.rect.bottom < 0
