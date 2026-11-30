"""
Program Name: powerup.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: New Milestone 1 module. Defines falling power-up capsules and the
    manager that spawns, moves, draws and collects them. Power-ups grant
    Spread or Rapid fire for a limited time, vent weapon heat (Coolant), or
    add a shield charge. In Milestone 2 destroyed aliens drop them, using
    each alien type's drop chance, instead of on a timer.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-11-30
"""
import random
import pygame
from pygame.sprite import Sprite
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion
    from ship import Ship


class PowerUp(Sprite):
    """A capsule that drifts down the screen until collected or missed."""

    def __init__(self, image: pygame.Surface, kind: str, x: int,
                 speed: float, y: int = 0) -> None:
        """Create a power-up whose bottom edge starts at (x, y).

        Args:
            image: The capsule image for this kind of power-up.
            kind: A key of settings.powerup_types.
            x: Horizontal center of the capsule in pixels.
            speed: Fall speed in pixels per frame.
            y: Starting bottom edge; 0 (default) is just above the screen.
        """
        super().__init__()
        self.kind = kind
        self.image = image
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.y = float(self.rect.y)
        self.speed = speed

    def update(self) -> None:
        """Fall one frame."""
        self.y += self.speed
        self.rect.y = round(self.y)


class PowerUpManager:
    """Spawn power-ups on a timer and apply their effect when the ship grabs one."""

    def __init__(self, game: 'AlienInvasion') -> None:
        """Create the power-up group and pre-draw one capsule image per kind."""
        self.game = game
        self.settings = game.settings
        self.screen = game.screen
        self.screen_rect = game.screen.get_rect()
        self.powerups = pygame.sprite.Group()
        self.font = pygame.font.Font(self.settings.font_file,
                                     self.settings.powerup_font_size)
        self.images = {kind: self._build_image(info['label'], info['color'])
                       for kind, info in self.settings.powerup_types.items()}
        self._schedule_next_spawn()

    def _schedule_next_spawn(self) -> None:
        """Set the next timed drop, or disable timed drops if the interval is 0."""
        interval = self.settings.powerup_spawn_ms
        self.next_spawn_at = (pygame.time.get_ticks() + interval) if interval else None

    def _build_image(self, label: str, color: tuple) -> pygame.Surface:
        """Draw a round, labelled capsule with a transparent background."""
        size = self.settings.powerup_size
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        pygame.draw.circle(image, color, center, size // 2)
        pygame.draw.circle(image, (255, 255, 255), center, size // 2, 2)
        text = self.font.render(label, True, self.settings.text_color)
        image.blit(text, text.get_rect(center=center))
        return image

    def update(self) -> None:
        """Spawn on schedule, move capsules, and drop any that fell off-screen."""
        if self.next_spawn_at is not None and pygame.time.get_ticks() >= self.next_spawn_at:
            self.spawn()
            self._schedule_next_spawn()

        self.powerups.update()
        for powerup in self.powerups.copy():
            if powerup.rect.top > self.screen_rect.bottom:
                self.powerups.remove(powerup)

    def spawn(self, kind: Optional[str] = None, x: Optional[int] = None,
              y: int = 0) -> None:
        """Drop a power-up, from the top of the screen by default.

        Args:
            kind: Which power-up to drop; random if None.
            x: Horizontal position; random if None.
            y: Starting bottom edge in pixels; 0 is the top of the screen.
        """
        if kind is None:
            kind = random.choice(list(self.settings.powerup_types))
        if x is None:
            margin = self.settings.powerup_size
            x = random.randint(margin, self.screen_rect.width - margin)
        self.powerups.add(PowerUp(self.images[kind], kind, x,
                                  self.settings.powerup_speed, y))

    def drop_from(self, alien) -> bool:
        """Roll the alien type's drop chance and maybe drop a random power-up.

        Args:
            alien: The Alien that was just destroyed.

        Returns:
            True if a power-up was dropped.
        """
        if random.random() < alien.stats['drop_chance']:
            self.spawn(x=alien.rect.centerx, y=alien.rect.bottom)
            return True
        return False

    def check_pickups(self, ship: 'Ship') -> list:
        """Collect every power-up touching the ship and apply its effect.

        Returns:
            The list of PowerUp sprites that were collected this frame.
        """
        collected = pygame.sprite.spritecollide(ship, self.powerups, True)
        for powerup in collected:
            self._apply(powerup.kind, ship)
        return collected

    def _apply(self, kind: str, ship: 'Ship') -> None:
        """Give the ship the effect for one kind of power-up."""
        if kind in ('spread', 'rapid'):
            ship.arsenal.set_mode(kind, self.settings.weapon_powerup_ms)
        elif kind == 'coolant':
            ship.arsenal.apply_coolant(self.settings.coolant_ms)
        elif kind == 'shield':
            ship.add_shield()

    def clear(self) -> None:
        """Remove every power-up from the screen."""
        self.powerups.empty()

    def draw(self) -> None:
        """Draw every falling power-up."""
        self.powerups.draw(self.screen)
