"""
Program Name: hud.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Heads-Up Display matched to the custom mechanics. Top row: lives
    (ship icons) and level, high score, score and max score. Bottom-left
    panel: current weapon mode with its power-up timer, shield charges, and
    weapon heat (flashing OVERHEAT / COOLANT tags). Also draws centered
    overlay text for the menu, pause, level-up and game-over states.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-12-17
"""
import pygame
import pygame.font
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class HUD:
    """Draw scores, lives, level and the ship's weapon/shield/heat status."""

    def __init__(self, game: 'AlienInvasion') -> None:
        """Load fonts and the life icon, and render the starting values."""
        self.game = game
        self.settings = game.settings
        self.screen = game.screen
        self.boundaries = game.screen.get_rect()
        self.game_stats = game.game_stats
        self.font = pygame.font.Font(self.settings.font_file, self.settings.HUD_font_size)
        self.small_font = pygame.font.Font(self.settings.font_file, 14)
        self.big_font = pygame.font.Font(self.settings.font_file,
                                         self.settings.title_font_size)
        self.mid_font = pygame.font.Font(self.settings.font_file, 28)
        self.padding = 20
        self._cache = {}
        self._setup_life_image()

    def _setup_life_image(self) -> None:
        """Load a small copy of the ship image to show remaining lives."""
        self.life_image = pygame.image.load(self.settings.ship_file).convert_alpha()
        self.life_image = pygame.transform.scale(self.life_image, (
            self.settings.ship_width * 2 // 3, self.settings.ship_height * 2 // 3))
        self.life_rect = self.life_image.get_rect()

    def _text(self, text: str, font=None, color=None) -> pygame.Surface:
        """Render text once and reuse the image until the text changes."""
        font = font or self.font
        color = color or self.settings.text_color
        key = (text, id(font), color)
        if key not in self._cache:
            if len(self._cache) > 200:
                self._cache.clear()
            self._cache[key] = font.render(text, True, color)
        return self._cache[key]

    # ------------------------------------------------------------- top row
    def _draw_lives_and_level(self) -> None:
        """Draw one ship icon per life, with the level underneath."""
        x = y = self.padding
        for _ in range(self.game_stats.ships_left):
            self.screen.blit(self.life_image, (x, y))
            x += self.life_rect.width + 10
        level = self._text(f'Level: {self.game_stats.level}')
        self.screen.blit(level, (self.padding, y + self.life_rect.height + 8))

    def _draw_scores(self) -> None:
        """Draw the high score (center) and score / max score (right)."""
        stats = self.game_stats
        hi = self._text(f'Hi-Score: {stats.hi_score:,}')
        self.screen.blit(hi, hi.get_rect(midtop=(self.boundaries.centerx, self.padding)))
        score = self._text(f'Score: {stats.score:,}')
        score_rect = score.get_rect(topright=(self.boundaries.right - self.padding,
                                              self.padding))
        self.screen.blit(score, score_rect)
        best = self._text(f'Max-Score: {stats.max_score:,}', self.small_font)
        self.screen.blit(best, best.get_rect(topright=(score_rect.right,
                                                       score_rect.bottom + 8)))

    # ------------------------------------------------------- status panel
    def _draw_status_panel(self) -> None:
        """Draw weapon mode + timer, shield charges and heat, bottom-left."""
        ship = self.game.ship
        arsenal = ship.arsenal
        now = pygame.time.get_ticks()
        x = self.padding
        bottom = self.boundaries.bottom - self.padding
        panel = pygame.Rect(x - 10, bottom - 104, 250, 114)
        shade = pygame.Surface(panel.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 110))
        self.screen.blit(shade, panel)

        # Weapon mode, colored like its power-up, with a draining timer bar.
        mode = arsenal.mode
        color = self.settings.powerup_types.get(mode, {}).get('color', (200, 200, 200))
        self.screen.blit(self._text(f'Weapon: {mode.upper()}', self.small_font, color),
                         (x, bottom - 96))
        if arsenal.mode_expires_at:
            total = max(1, arsenal.mode_expires_at - arsenal.mode_started_at)
            left = max(0, arsenal.mode_expires_at - now) / total
            pygame.draw.rect(self.screen, (60, 60, 60), (x, bottom - 76, 220, 6))
            pygame.draw.rect(self.screen, color, (x, bottom - 76, int(220 * left), 6))

        # Shield charges as pips.
        self.screen.blit(self._text('Shield:', self.small_font), (x, bottom - 62))
        for i in range(self.settings.shield_max):
            center = (x + 100 + i * 22, bottom - 55)
            filled = i < ship.shield
            pygame.draw.circle(self.screen, self.settings.shield_color, center, 7,
                               0 if filled else 2)

        # Heat bar, with OVERHEAT / COOLANT tags.
        self.screen.blit(self._text('Heat:', self.small_font), (x, bottom - 34))
        bar = pygame.Rect(x + 70, bottom - 32, 150, 12)
        pygame.draw.rect(self.screen, (60, 60, 60), bar)
        fill = bar.copy()
        fill.width = int(bar.width * arsenal.heat / self.settings.heat_max)
        pygame.draw.rect(self.screen, arsenal.heat_color(), fill)
        tag = None
        if arsenal.overheated:
            tag = ('OVERHEAT!', (255, 60, 60)) if (now // 200) % 2 == 0 else None
        elif arsenal.coolant_active():
            tag = ('COOLANT', self.settings.powerup_types['coolant']['color'])
        if tag:
            self.screen.blit(self._text(tag[0], self.small_font, tag[1]), (x, bottom - 14))

    # ----------------------------------------------------------- overlays
    def draw_center_text(self, lines: list, top: int = None) -> int:
        """Draw lines of (text, size) centered on screen.

        Args:
            lines: List of (text, 'big' | 'mid' | 'small', color or None).
            top: Y position of the first line; defaults to a third down.

        Returns:
            The y position just below the last line.
        """
        fonts = {'big': self.big_font, 'mid': self.mid_font, 'small': self.font}
        y = top if top is not None else self.boundaries.height // 4
        for text, size, color in lines:
            img = self._text(text, fonts[size], color)
            self.screen.blit(img, img.get_rect(midtop=(self.boundaries.centerx, y)))
            y += img.get_height() + 16
        return y

    def draw(self) -> None:
        """Draw the full in-game HUD."""
        self._draw_lives_and_level()
        self._draw_scores()
        self._draw_status_panel()
