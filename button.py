"""
Program Name: button.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: A clickable on-screen button. The Final Submission uses it as the
    "Play" button on the start menu and "Play Again" on the game-over screen;
    it highlights when the mouse hovers over it.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-12-17
"""
import pygame.font
import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class Button:
    """A filled rectangle with centered text that reports mouse clicks."""

    def __init__(self, game: 'AlienInvasion', msg: str, y_offset: int = 0) -> None:
        """Build the button centered on screen.

        Args:
            game: The running game, used for the screen and settings.
            msg: The text shown on the button.
            y_offset: Pixels below the screen center to place the button.
        """
        self.game = game
        self.screen = game.screen
        self.boundaries = game.screen.get_rect()
        self.settings = game.settings
        self.font = pygame.font.Font(self.settings.font_file,
                                     self.settings.button_font_size)
        self.rect = pygame.Rect(0, 0, self.settings.button_w, self.settings.button_h)
        self.rect.center = (self.boundaries.centerx,
                            self.boundaries.centery + y_offset)
        self.set_msg(msg)

    def set_msg(self, msg: str) -> None:
        """Change the button's text (e.g. "Play" to "Play Again").

        The button widens if needed so the text always fits inside it.
        """
        self.msg_image = self.font.render(msg, True, self.settings.text_color, None)
        self.msg_image_rect = self.msg_image.get_rect()
        center = self.rect.center
        self.rect.width = max(self.settings.button_w, self.msg_image_rect.width + 48)
        self.rect.center = center
        self.msg_image_rect.center = self.rect.center

    def draw(self) -> None:
        """Draw the button, brighter while the mouse is over it."""
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.settings.button_hover_color if hovered else self.settings.button_color
        self.screen.fill(color, self.rect)
        pygame.draw.rect(self.screen, (255, 255, 255), self.rect, 2)
        self.screen.blit(self.msg_image, self.msg_image_rect)

    def check_clicked(self, mouse_pos: tuple) -> bool:
        """Return True if `mouse_pos` is inside the button."""
        return self.rect.collidepoint(mouse_pos)
