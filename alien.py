"""
Program Name: alien.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Defines one alien in the fleet. Milestone 2 gives each alien a type
    (Grunt, Gunner or Tank) with its own hit points, tint, firing behavior
    and power-up drop chance; aliens flash when hit, and multi-hit aliens
    show a small health bar once damaged.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-11-30
"""
import pygame
from pygame.sprite import Sprite
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_fleet import AlienFleet


class Alien(Sprite):
    """A single alien that moves with the fleet and can take several hits."""

    def __init__(self, fleet: 'AlienFleet', kind: str, col: int,
                 x: float, y: float) -> None:
        """Create an alien of the given type at (x, y).

        Args:
            fleet: The fleet this alien belongs to (shares direction/images).
            kind: A key of settings.alien_types ('grunt', 'gunner', 'tank').
            col: The fleet column this alien started in, used to find the
                front-line alien that is allowed to shoot.
            x: Starting left position in pixels.
            y: Starting top position in pixels.
        """
        super().__init__()
        self.fleet = fleet
        self.screen = fleet.game.screen
        self.boundaries = fleet.game.screen.get_rect()
        self.settings = fleet.game.settings

        self.kind = kind
        self.col = col
        self.stats = self.settings.alien_types[kind]
        self.max_hp = self.stats['hp']
        self.hp = self.max_hp
        self.hit_until = 0     # time (ms) the white hit-flash ends

        self.image, self.flash_image = fleet.images[kind]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self) -> None:
        """Move sideways in the fleet's current direction."""
        self.x += self.settings.fleet_speed * self.fleet.fleet_direction
        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

    def check_edges(self) -> bool:
        """Return True if the alien is touching the left or right edge."""
        return (self.rect.right >= self.boundaries.right
                or self.rect.left <= self.boundaries.left)

    def take_hit(self, damage: int = 1) -> bool:
        """Lose hit points and flash white.

        Returns:
            True if this hit destroyed the alien.
        """
        self.hp -= damage
        self.hit_until = pygame.time.get_ticks() + self.settings.hit_flash_ms
        return self.hp <= 0

    def draw_alien(self) -> None:
        """Draw the alien (flashing if just hit) and its health bar if damaged."""
        flashing = pygame.time.get_ticks() < self.hit_until
        self.screen.blit(self.flash_image if flashing else self.image, self.rect)

        if self.max_hp > 1 and self.hp < self.max_hp:
            bar = pygame.Rect(self.rect.left, self.rect.top - 6, self.rect.width, 4)
            pygame.draw.rect(self.screen, (60, 60, 60), bar)
            bar.width = int(self.rect.width * self.hp / self.max_hp)
            pygame.draw.rect(self.screen, (255, 80, 80), bar)
