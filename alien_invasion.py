"""
Program Name: alien_invasion.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Main game loop. Milestone 1 prototyped the ship mechanics
    (four-way movement, three firing modes, weapon heat, power-ups).
    Milestone 2 adds the alien fleet with three alien types, enemy return
    fire, power-up drops from destroyed aliens, lives, levels and the loss
    conditions. Scoring, the HUD and the Play button are isolated (commented
    out) until the Final Submission; lives/level messages print to the console.

    Controls: WASD / arrow keys move, hold SPACE to fire, Q or ESC quits.
    Debug (settings.debug_keys): 1 = Spread, 2 = Rapid, 3 = Coolant,
    4 = Shield power-up dropped above the ship; K = destroy the fleet
    (skip to the next level).
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-11-30
"""
import sys
from time import sleep
import pygame
from ship import Ship
from settings import Settings
from arsenal import Arsenal
from powerup import PowerUpManager
from alien_fleet import AlienFleet
from game_stats import GameStats

# --- FINAL SUBMISSION (Play button / HUD) - isolated, not used in M2 ---
# from button import Button
# from hud import HUD


class AlienInvasion:
    """Overall class that owns the window, the game objects and the main loop."""

    # Maps number keys to the power-up they drop when debug keys are on.
    DEBUG_DROPS = {pygame.K_1: 'spread', pygame.K_2: 'rapid',
                   pygame.K_3: 'coolant', pygame.K_4: 'shield'}

    def __init__(self) -> None:
        """Initialize pygame, the window, sounds and all game objects."""
        pygame.init()
        self.settings = Settings()
        self.settings.initialize_dynamic_settings()
        self.game_stats = GameStats(self)

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption(self.settings.name)

        self.bg = pygame.image.load(self.settings.bg_file).convert()
        self.bg = pygame.transform.scale(
            self.bg, (self.settings.screen_width, self.settings.screen_height))
        self.running = True
        self.clock = pygame.time.Clock()

        pygame.mixer.init()
        # Alien hits, shield blocks and power-up pickups.
        self.impact_sound = pygame.mixer.Sound(str(self.settings.impact_sound))
        self.impact_sound.set_volume(0.5)

        self.ship = Ship(self, Arsenal(self))
        self.powerups = PowerUpManager(self)
        self.alien_fleet = AlienFleet(self)

        # No Play button until the Final Submission, so the game starts active.
        self.game_active = True
        self._print_status('Level 1 start')

        # --- FINAL SUBMISSION - isolated ---
        # self.game_active = False
        # self.play_button = Button(self, 'Play')
        # self.HUD = HUD(self)

    def run_game(self) -> None:
        """Run the main loop: input, update, collisions, draw, tick."""
        while self.running:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self.alien_fleet.update_fleet()
                self.powerups.update()
                self._check_powerup_pickups()
                self._check_collisions()

            self._update_screen()
            self.clock.tick(self.settings.FPS)

    # ---------------------------------------------------------------- drawing
    def _update_screen(self) -> None:
        """Redraw the background, invasion line, fleet, power-ups and ship."""
        self.screen.blit(self.bg, (0, 0))
        self._draw_invasion_line()
        self.alien_fleet.draw()
        self.powerups.draw()
        self.ship.draw()
        # self.HUD.draw()                           # FINAL SUBMISSION
        # if not self.game_active:                  # FINAL SUBMISSION
        #     self.play_button.draw()
        #     pygame.mouse.set_visible(True)
        pygame.display.flip()

    def _draw_invasion_line(self) -> None:
        """Draw the dashed line aliens must not cross (top of the flight zone)."""
        y = self.ship.top_limit
        for x in range(0, self.settings.screen_width, 30):
            pygame.draw.line(self.screen, self.settings.invasion_line_color,
                             (x, y), (x + 15, y), 1)

    # ----------------------------------------------------------------- input
    def _check_events(self) -> None:
        """Respond to window and keyboard events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            # elif event.type == pygame.MOUSEBUTTONDOWN:   # FINAL SUBMISSION
            #     self._check_button_clicked()

    def _check_keydown_events(self, event: pygame.event.Event) -> None:
        """Start moving/firing, use debug keys, or quit on key press.

        Quitting works at any time (including after game over); everything
        else only works while the game is active.
        """
        if event.key in (pygame.K_q, pygame.K_ESCAPE):
            self._quit()
        if not self.game_active:
            return
        if event.key in (pygame.K_d, pygame.K_RIGHT):
            self.ship.moving_right = True
        elif event.key in (pygame.K_a, pygame.K_LEFT):
            self.ship.moving_left = True
        elif event.key in (pygame.K_w, pygame.K_UP):
            self.ship.moving_up = True
        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self.ship.moving_down = True
        elif event.key == pygame.K_SPACE:
            self.ship.firing = True
        elif self.settings.debug_keys and event.key in self.DEBUG_DROPS:
            self.powerups.spawn(self.DEBUG_DROPS[event.key], self.ship.rect.centerx)
        elif self.settings.debug_keys and event.key == pygame.K_k:
            self.alien_fleet.fleet.empty()

    def _check_keyup_events(self, event: pygame.event.Event) -> None:
        """Stop moving/firing when the matching key is released."""
        if event.key in (pygame.K_d, pygame.K_RIGHT):
            self.ship.moving_right = False
        elif event.key in (pygame.K_a, pygame.K_LEFT):
            self.ship.moving_left = False
        elif event.key in (pygame.K_w, pygame.K_UP):
            self.ship.moving_up = False
        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self.ship.moving_down = False
        elif event.key == pygame.K_SPACE:
            self.ship.firing = False

    # ------------------------------------------------------------ collisions
    def _check_powerup_pickups(self) -> None:
        """Apply any power-ups the ship touched and play the pickup sound."""
        if self.powerups.check_pickups(self.ship):
            self._play_impact()

    def _check_collisions(self) -> None:
        """Resolve bullet hits, enemy fire, loss conditions and level clears."""
        # 1. Player bullets damage aliens; destroyed aliens may drop power-ups.
        hit_count, destroyed = self.alien_fleet.check_collisions(
            self.ship.arsenal.arsenal)
        if hit_count:
            self._play_impact()
        for alien in destroyed:
            self.powerups.drop_from(alien)
        # if destroyed:                              # FINAL SUBMISSION
        #     self.game_stats.update(destroyed)
        #     self.HUD.update_scores()

        # 2. Enemy shots: each shield charge blocks one, otherwise lose a ship.
        for _ in self.alien_fleet.check_enemy_fire(self.ship):
            if self.ship.absorb_hit():
                self._play_impact()
                print(f'Shield blocked a shot! Shield left: {self.ship.shield}')
            else:
                self._ship_destroyed('hit by enemy fire')
                return

        # 3. Loss conditions that shields cannot stop.
        if self.alien_fleet.check_ship_rammed(self.ship):
            self._ship_destroyed('rammed by an alien')
            return
        if self.alien_fleet.check_invasion(self.ship.top_limit):
            self._ship_destroyed('aliens crossed the invasion line')
            return

        # 4. Whole fleet destroyed: next, harder level.
        if self.alien_fleet.check_destroyed_status():
            self._next_level()

    # ------------------------------------------------------- lives and levels
    def _ship_destroyed(self, reason: str) -> None:
        """Lose a life; respawn with a fresh fleet, or end the game at 0 lives."""
        print(f'Ship lost - {reason}.')
        if self.game_stats.lose_ship():
            self._print_status('Respawning')
            self._reset_level()
            self.ship.center_ship()
            self.ship.shield = 0
            self.ship.arsenal.reset()
            sleep(0.5)
        else:
            self.game_active = False
            self.ship.firing = False
            print('GAME OVER - no ships left. Press Q to quit.')
            # pygame.mouse.set_visible(True)         # FINAL SUBMISSION

    def _next_level(self) -> None:
        """Speed the game up, bump the level and send in a new fleet."""
        self.settings.increase_difficulty()
        self.game_stats.update_level()
        self._print_status(f'Fleet destroyed! Level {self.game_stats.level} start')
        self._reset_level()
        # self.HUD.update_level()                    # FINAL SUBMISSION

    def _reset_level(self) -> None:
        """Clear player shots and power-ups and build a new fleet."""
        self.ship.arsenal.arsenal.empty()
        self.powerups.clear()
        self.alien_fleet.reset()

    def _print_status(self, message: str) -> None:
        """Print lives and level to the console (stand-in until the HUD)."""
        print(f'{message} | Level: {self.game_stats.level} | '
              f'Ships left: {self.game_stats.ships_left}')

    def _play_impact(self) -> None:
        """Play the short impact sound."""
        self.impact_sound.play()
        self.impact_sound.fadeout(400)

    def _quit(self) -> None:
        """Shut pygame down and exit the program."""
        self.running = False
        # self.game_stats.save_scores()             # FINAL SUBMISSION
        pygame.quit()
        sys.exit()

    # ==================================================================
    # FINAL SUBMISSION - Play button and restart (isolated in M2)
    # ==================================================================
    # def _check_button_clicked(self):
    #     """Start a new game when the Play button is clicked."""
    #     mouse_pos = pygame.mouse.get_pos()
    #     if self.play_button.check_clicked(mouse_pos):
    #         self.restart_game()
    #
    # def restart_game(self):
    #     """Reset settings, stats, HUD and level, then go active."""
    #     self.settings.initialize_dynamic_settings()
    #     self.game_stats.reset_stats()
    #     self.HUD.update_scores()
    #     self.HUD.update_level()
    #     self._reset_level()
    #     self.ship.center_ship()
    #     self.game_active = True
    #     pygame.mouse.set_visible(False)


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
