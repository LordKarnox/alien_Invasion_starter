"""
Program Name: game_stats.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Tracks the statistics the game rules depend on. Milestone 2 uses
    it for lives (ships left) and the current level, which drive the loss
    condition and fleet progression. Scoring and the saved high-score file
    belong to the Final Submission and are isolated (commented out) here.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-11-30
"""
# import json   # FINAL SUBMISSION - only needed for the saved high score
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion


class GameStats:
    """Track lives and level for one run of the game."""

    def __init__(self, game: 'AlienInvasion') -> None:
        """Store the settings and start a fresh set of stats."""
        self.game = game
        self.settings = game.settings
        # self.max_score = 0          # FINAL SUBMISSION
        # self.init_saved_scores()    # FINAL SUBMISSION
        self.reset_stats()

    def reset_stats(self) -> None:
        """Reset the stats that change during a game."""
        self.ships_left = self.settings.ship_limit
        self.level = 1
        # self.score = 0              # FINAL SUBMISSION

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

    # ==================================================================
    # FINAL SUBMISSION - scoring and saved high score (isolated in M2)
    # ==================================================================
    # def init_saved_scores(self) -> None:
    #     """Load the saved high score, creating the file if needed."""
    #     self.path = self.settings.scores_file
    #     if self.path.exists() and self.path.stat().st_size > 0:
    #         scores = json.loads(self.path.read_text())
    #         self.hi_score = scores.get('hi_score', 0)
    #     else:
    #         self.hi_score = 0
    #         self.save_scores()
    #
    # def save_scores(self) -> None:
    #     """Write the high score to disk."""
    #     contents = json.dumps({'hi_score': self.hi_score}, indent=4)
    #     try:
    #         self.path.write_text(contents)
    #     except FileNotFoundError as e:
    #         print(f'File Not Found: {e}')
    #
    # def update(self, collisions) -> None:
    #     """Add points for destroyed aliens and update max/high scores."""
    #     self._update_score(collisions)
    #     self._update_max_score()
    #     self._update_hi_score()
    #
    # def _update_max_score(self) -> None:
    #     if self.score > self.max_score:
    #         self.max_score = self.score
    #
    # def _update_hi_score(self) -> None:
    #     if self.score > self.hi_score:
    #         self.hi_score = self.score
    #
    # def _update_score(self, collisions) -> None:
    #     for alien in collisions.values():
    #         self.score += self.settings.alien_points
