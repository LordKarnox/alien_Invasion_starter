"""
Program Name: enemy_bullet.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: New Milestone 2 module. Defines the shots aliens fire back at the
    player. Grunt and Tank shots fall straight down; Gunner shots are aimed
    at where the ship was when they fired.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-11-30
"""
import pygame
from pygame.sprite import Sprite
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class EnemyBullet(Sprite):
    """A glowing alien shot that travels in a straight line."""

    def __init__(self, game: 'AlienInvasion', center: tuple,
                 velocity: tuple, color: tuple) -> None:
        """Create a shot centered at `center` moving by `velocity` each frame.

        Args:
            game: The running game, used for the screen and settings.
            center: (x, y) pixel position the shot starts from.
            velocity: (vx, vy) pixels moved per frame.
            color: RGB color of the shot's core.
        """
        super().__init__()
        self.screen = game.screen
        w, h = game.settings.enemy_bullet_size
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, color, self.image.get_rect())
        pygame.draw.ellipse(self.image, (255, 255, 255),
                            self.image.get_rect().inflate(-w // 2, -h // 2))
        self.rect = self.image.get_rect(center=center)
        self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
        self.vx, self.vy = velocity

    def update(self) -> None:
        """Move one frame along the shot's velocity."""
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))

    def is_off_screen(self, boundaries: pygame.Rect) -> bool:
        """Return True once the shot has fully left the screen."""
        return not self.rect.colliderect(boundaries)
