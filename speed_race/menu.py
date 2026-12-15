"""Main menu and leaderboard for Speed Race."""

import pygame

from speed_race.stats import StatsStore

WIDTH = 640
HEIGHT = 720
BACKGROUND = (24, 31, 42)
PANEL = (36, 46, 61)
ACCENT = (255, 195, 65)
TEXT = (242, 245, 249)
MUTED = (171, 183, 198)


class MainMenu:
    """Collects the player's name and lets them view the leaderboard."""

    def __init__(self, stats: StatsStore) -> None:
        self.stats = stats
        self.records = stats.top_scores(10)
        self.player_name = ""
        self.records_visible = False
        self.input_active = True
        self.message = ""
        self.name_rect = pygame.Rect(120, 285, 400, 58)
        self.play_rect = pygame.Rect(120, 390, 190, 58)
        self.records_rect = pygame.Rect(330, 390, 190, 58)
        self.back_rect = pygame.Rect(220, 615, 200, 52)

    def _draw_button(
        self,
        screen: pygame.Surface,
        font: pygame.font.Font,
        rect: pygame.Rect,
        label: str,
    ) -> None:
        pygame.draw.rect(screen, (62, 78, 99), rect, border_radius=10)
        text = font.render(label, True, TEXT)
        screen.blit(text, text.get_rect(center=rect.center))

    def _draw(self, screen: pygame.Surface, title_font: pygame.font.Font,
              font: pygame.font.Font, small_font: pygame.font.Font) -> None:
        screen.fill(BACKGROUND)
        title = title_font.render("SPEED RACE", True, ACCENT)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))

        if self.records_visible:
            heading = font.render("Таблица рекордов", True, TEXT)
            screen.blit(heading, heading.get_rect(center=(WIDTH // 2, 175)))
            pygame.draw.rect(screen, PANEL, (55, 215, 530, 365), border_radius=12)
            headers = (("Игрок", 85), ("Счёт", 365), ("Дата", 435))
            for label, x in headers:
                screen.blit(small_font.render(label, True, ACCENT), (x, 235))

            if not self.records:
                empty = small_font.render("Пока нет завершённых заездов", True, MUTED)
                screen.blit(empty, empty.get_rect(center=(WIDTH // 2, 300)))
            for index, row in enumerate(self.records):
                y = 273 + index * 29
                player = str(row["player"])[:22]
                score = str(int(row["score"]))
                played_at = str(row.get("played_at", ""))[:16].replace("T", " ")
                screen.blit(small_font.render(f"{index + 1}. {player}", True, TEXT), (75, y))
                screen.blit(small_font.render(score, True, TEXT), (365, y))
                screen.blit(small_font.render(played_at, True, MUTED), (435, y))
            self._draw_button(screen, font, self.back_rect, "Назад")
        else:
            prompt = font.render("Введите имя игрока", True, TEXT)
            screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 240)))
            pygame.draw.rect(screen, PANEL, self.name_rect, border_radius=10)
            border_color = ACCENT if self.input_active else (86, 101, 121)
            pygame.draw.rect(screen, border_color, self.name_rect, 2, border_radius=10)
            name = self.player_name or "Ваше имя"
            name_color = TEXT if self.player_name else MUTED
            name_text = font.render(name, True, name_color)
            screen.blit(name_text, name_text.get_rect(midleft=(self.name_rect.x + 16, self.name_rect.centery)))
            self._draw_button(screen, font, self.play_rect, "Играть")
            self._draw_button(screen, font, self.records_rect, "Рекорды")
            hint = small_font.render("Введите имя и нажмите Enter. Esc — выход.", True, MUTED)
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 490)))
            if self.message:
                error = small_font.render(self.message, True, (255, 125, 115))
                screen.blit(error, error.get_rect(center=(WIDTH // 2, 530)))

        pygame.display.flip()

    def run(self) -> str | None:
        pygame.init()
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Speed Race — меню")
        title_font = pygame.font.SysFont("arial", 44, bold=True)
        font = pygame.font.SysFont("arial", 25)
        small_font = pygame.font.SysFont("arial", 18)
        clock = pygame.time.Clock()
        pygame.key.start_text_input()
        selected_name: str | None = None

        try:
            running = True
            while running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.TEXTINPUT and self.input_active and not self.records_visible:
                        remaining = 20 - len(self.player_name)
                        self.player_name += event.text[:remaining]
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                        elif self.records_visible and event.key == pygame.K_RETURN:
                            self.records_visible = False
                        elif not self.records_visible and event.key == pygame.K_BACKSPACE:
                            self.player_name = self.player_name[:-1]
                            self.message = ""
                        elif not self.records_visible and event.key == pygame.K_RETURN:
                            selected_name = self.player_name.strip()
                            if selected_name:
                                running = False
                            else:
                                self.message = "Введите имя игрока."
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.records_visible:
                            if self.back_rect.collidepoint(event.pos):
                                self.records_visible = False
                        elif self.name_rect.collidepoint(event.pos):
                            self.input_active = True
                            self.message = ""
                        elif self.play_rect.collidepoint(event.pos):
                            selected_name = self.player_name.strip()
                            if selected_name:
                                running = False
                            else:
                                self.message = "Введите имя игрока."
                        elif self.records_rect.collidepoint(event.pos):
                            self.records_visible = True

                self._draw(screen, title_font, font, small_font)
                clock.tick(30)
        finally:
            pygame.key.stop_text_input()
            pygame.quit()

        return selected_name
