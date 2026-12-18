"""
Program Name: game_stats.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Tracks every statistic the game rules and HUD depend on: lives,
    level, score, best score this session (max score) and the all-time high
    score saved to Assets/file/scores.json. Each alien type is worth its own
    points, multiplied by a value that grows every level.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-12-17
"""
import json
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion
    from alien import Alien


class GameStats:
    """Track lives, level and scores, and save/load the high score."""

    def __init__(self, game: 'AlienInvasion') -> None:
        """Load the saved high score and start a fresh set of stats."""
        self.game = game
        self.settings = game.settings
        self.max_score = 0
        self.init_saved_scores()
        self.reset_stats()

    def reset_stats(self) -> None:
        """Reset the stats that change during a single game."""
        self.ships_left = self.settings.ship_limit
        self.level = 1
        self.score = 0
        self.new_high_score = False

    # ------------------------------------------------------------ lives/level
    def lose_ship(self) -> bool:
        """Remove one life.

        Returns:
            True if the player still has ships left, False on game over.
        """
        self.ships_left -= 1
        return self.ships_left > 0

    def update_level(self) -> None:
        """Advance to the next level after a fleet is destroyed."""
        self.level += 1

    # ---------------------------------------------------------------- scores
    def init_saved_scores(self) -> None:
        """Load the saved high score, creating the file if it is missing."""
        self.path = self.settings.scores_file
        self.hi_score = 0
        if self.path.exists() and self.path.stat().st_size > 0:
            try:
                scores = json.loads(self.path.read_text())
                self.hi_score = int(scores.get('hi_score', 0))
            except (ValueError, OSError) as e:
                print(f'Could not read high score ({e}); starting at 0.')
        else:
            self.save_scores()

    def save_scores(self) -> None:
        """Write the high score to disk."""
        contents = json.dumps({'hi_score': self.hi_score}, indent=4)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(contents)
        except OSError as e:
            print(f'Could not save high score: {e}')

    def update(self, destroyed: Iterable['Alien']) -> int:
        """Score destroyed aliens and update the max and high scores.

        Args:
            destroyed: Aliens destroyed this frame.

        Returns:
            The points earned this frame.
        """
        earned = sum(int(alien.stats['points'] * self.settings.points_multiplier)
                     for alien in destroyed)
        self.score += earned
        self._update_max_score()
        self._update_hi_score()
        return earned

    def _update_max_score(self) -> None:
        """Track the best score reached during this session."""
        if self.score > self.max_score:
            self.max_score = self.score

    def _update_hi_score(self) -> None:
        """Track the all-time best score (saved on game over and quit)."""
        if self.score > self.hi_score:
            self.hi_score = self.score
            self.new_high_score = True
