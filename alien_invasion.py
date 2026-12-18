"""
Program Name: alien_invasion.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Main game class, game-state machine and main loop.
    Milestone 1: four-way movement, three firing modes, weapon heat, power-ups.
    Milestone 2: alien fleet with three types, return fire, drops, lives,
    levels and loss conditions.
    Final Submission: game states (MENU, PLAYING, PAUSED, RESPAWNING,
    GAME_OVER), a Play / Play Again button, scoring with a saved high score,
    and a HUD matched to the custom mechanics.

    Controls: WASD / arrow keys move, hold SPACE to fire, P or ESC pauses,
    ENTER or the Play button starts, Q quits.
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-12-17
"""
import sys
import pygame
from ship import Ship
from settings import Settings
from arsenal import Arsenal
from powerup import PowerUpManager
from alien_fleet import AlienFleet
from game_stats import GameStats
from button import Button
from hud import HUD

# Game states. Only PLAYING advances the world; RESPAWNING holds it for a
# moment after a lost ship; PAUSED freezes it; MENU and GAME_OVER show the button.
MENU, PLAYING, PAUSED, RESPAWNING, GAME_OVER = (
    'menu', 'playing', 'paused', 'respawning', 'game_over')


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

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption(self.settings.name)
        self.game_stats = GameStats(self)

        self.bg = pygame.image.load(self.settings.bg_file).convert()
        self.bg = pygame.transform.scale(
            self.bg, (self.settings.screen_width, self.settings.screen_height))
        self.overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        self.overlay.fill(self.settings.overlay_color)
        self.running = True
        self.clock = pygame.time.Clock()

        pygame.mixer.init()
        # Alien hits, shield blocks and power-up pickups.
        self.impact_sound = pygame.mixer.Sound(str(self.settings.impact_sound))
        self.impact_sound.set_volume(0.5)

        self.ship = Ship(self, Arsenal(self))
        self.powerups = PowerUpManager(self)
        self.alien_fleet = AlienFleet(self)
        self.play_button = Button(self, 'Play', y_offset=40)
        self.HUD = HUD(self)

        self.state = MENU
        self.last_tick = 0           # clock at the previous frame (for pause)
        self.respawn_until = 0       # when RESPAWNING ends
        self.banner_until = 0        # when the "LEVEL N" banner disappears
        pygame.mouse.set_visible(True)

    @property
    def game_active(self) -> bool:
        """True while a game is in progress (playing or respawning)."""
        return self.state in (PLAYING, RESPAWNING)

    # ------------------------------------------------------------ main loop
    def run_game(self) -> None:
        """Run the main loop: input, update for the current state, draw, tick."""
        while self.running:
            self._check_events()
            self._update_state()
            self._update_screen()
            self.clock.tick(self.settings.FPS)

    def _update_state(self) -> None:
        """Do one frame of work for the current state.

        PLAYING advances the world, RESPAWNING runs the blink timer, PAUSED
        pushes every timer forward so nothing runs down, and MENU / GAME_OVER
        only wait for the Play button.
        """
        now = pygame.time.get_ticks()
        if self.state == PAUSED:
            self._shift_timers(now - self.last_tick)
        self.last_tick = now
        if self.state == PLAYING:
            self._update_world()
        elif self.state == RESPAWNING:
            self._update_respawn()

    def _update_world(self) -> None:
        """Advance one frame of gameplay (only called while PLAYING)."""
        self.ship.update()
        self.alien_fleet.update_fleet()
        self.powerups.update()
        self._check_powerup_pickups()
        self._check_collisions()

    def _update_respawn(self) -> None:
        """Blink the ship, then hand control back once the timer runs out."""
        now = pygame.time.get_ticks()
        self.ship.visible = (now // 120) % 2 == 0
        if now >= self.respawn_until:
            self.ship.visible = True
            self.alien_fleet.next_fire_at = now + 1000   # brief grace period
            self.state = PLAYING

    # --------------------------------------------------------------- drawing
    def _update_screen(self) -> None:
        """Draw the world, then the HUD and whatever overlay the state needs."""
        self.screen.blit(self.bg, (0, 0))
        self._draw_invasion_line()
        self.alien_fleet.draw()
        self.powerups.draw()
        if self.state != MENU:
            self.ship.draw()
            self.HUD.draw()
        self._draw_state_overlay()
        pygame.display.flip()

    def _draw_state_overlay(self) -> None:
        """Draw the menu, pause, game-over or level-up text for the state."""
        hud = self.HUD
        if self.state == MENU:
            self.screen.blit(self.overlay, (0, 0))
            hud.draw_center_text([
                ('STARBASE OVERDRIVE', 'big', None),
                ('Track 1 - Custom Game Mechanics', 'small', (150, 210, 255)),
                (f'Hi-Score: {self.game_stats.hi_score:,}', 'small', None)],
                top=170)
            self.play_button.draw()
            hud.draw_center_text([
                ('WASD / Arrows: move     Space: fire', 'small', (200, 200, 200)),
                ('P: pause     Q: quit     Enter: play', 'small', (200, 200, 200))],
                top=self.play_button.rect.bottom + 50)
        elif self.state == PAUSED:
            self.screen.blit(self.overlay, (0, 0))
            hud.draw_center_text([('PAUSED', 'big', None),
                                  ('Press P to resume', 'small', None)], top=300)
        elif self.state == GAME_OVER:
            self.screen.blit(self.overlay, (0, 0))
            lines = [('GAME OVER', 'big', (255, 90, 90)),
                     (f'Score: {self.game_stats.score:,}   Level: {self.game_stats.level}',
                      'mid', None)]
            if self.game_stats.new_high_score:
                lines.append(('NEW HIGH SCORE!', 'mid', (255, 220, 60)))
            hud.draw_center_text(lines, top=170)
            self.play_button.draw()
        elif self.state == PLAYING and pygame.time.get_ticks() < self.banner_until:
            hud.draw_center_text([(f'LEVEL {self.game_stats.level}', 'big', None)],
                                 top=330)

    def _draw_invasion_line(self) -> None:
        """Draw the dashed line aliens must not cross (top of the flight zone)."""
        y = self.ship.top_limit
        for x in range(0, self.settings.screen_width, 30):
            pygame.draw.line(self.screen, self.settings.invasion_line_color,
                             (x, y), (x + 15, y), 1)

    # ----------------------------------------------------------------- input
    def _check_events(self) -> None:
        """Respond to window, keyboard and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._check_button_clicked()

    def _check_keydown_events(self, event: pygame.event.Event) -> None:
        """Route a key press according to the current game state."""
        if event.key == pygame.K_q:
            self._quit()
        elif event.key in (pygame.K_p, pygame.K_ESCAPE):
            self._toggle_pause()
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and \
                self.state in (MENU, GAME_OVER):
            self.restart_game()
        elif self.state == PLAYING:
            self._check_play_keys(event)

    def _check_play_keys(self, event: pygame.event.Event) -> None:
        """Start moving/firing (and debug keys) while PLAYING."""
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

    def _check_button_clicked(self) -> None:
        """Start a new game when Play / Play Again is clicked."""
        if self.state in (MENU, GAME_OVER) and \
                self.play_button.check_clicked(pygame.mouse.get_pos()):
            self.restart_game()

    # ----------------------------------------------------------- game states
    def _toggle_pause(self) -> None:
        """Switch PLAYING <-> PAUSED (run_game freezes timers while paused)."""
        if self.state == PLAYING:
            self.state = PAUSED
            self.ship.firing = False
            pygame.mouse.set_visible(True)
        elif self.state == PAUSED:
            self.state = PLAYING
            pygame.mouse.set_visible(False)

    def _shift_timers(self, delta: int) -> None:
        """Push every running timer forward by `delta` ms (time spent paused)."""
        if delta <= 0:
            return
        arsenal = self.ship.arsenal
        if arsenal.mode_expires_at:
            arsenal.mode_expires_at += delta
            arsenal.mode_started_at += delta
        if arsenal.coolant_until:
            arsenal.coolant_until += delta
        arsenal.last_shot_at += delta
        self.alien_fleet.next_fire_at += delta
        if self.powerups.next_spawn_at is not None:
            self.powerups.next_spawn_at += delta
        if self.banner_until:
            self.banner_until += delta

    def restart_game(self) -> None:
        """Reset settings, stats, ship and fleet, then go to PLAYING."""
        self.settings.initialize_dynamic_settings()
        self.game_stats.reset_stats()
        self._reset_level()
        self._reset_ship()
        self.play_button.set_msg('Play Again')
        self.banner_until = pygame.time.get_ticks() + self.settings.level_banner_ms
        self.state = PLAYING
        pygame.mouse.set_visible(False)

    # ------------------------------------------------------------ collisions
    def _check_powerup_pickups(self) -> None:
        """Apply any power-ups the ship touched and play the pickup sound."""
        if self.powerups.check_pickups(self.ship):
            self._play_impact()

    def _check_collisions(self) -> None:
        """Resolve bullet hits, enemy fire, loss conditions and level clears."""
        # 1. Player bullets damage aliens; destroyed aliens score and may drop.
        hit_count, destroyed = self.alien_fleet.check_collisions(
            self.ship.arsenal.arsenal)
        if hit_count:
            self._play_impact()
        for alien in destroyed:
            self.powerups.drop_from(alien)
        if destroyed:
            self.game_stats.update(destroyed)

        # 2. Enemy shots: each shield charge blocks one, otherwise lose a ship.
        for _ in self.alien_fleet.check_enemy_fire(self.ship):
            if self.ship.absorb_hit():
                self._play_impact()
            else:
                self._ship_destroyed()
                return

        # 3. Loss conditions that shields cannot stop.
        if (self.alien_fleet.check_ship_rammed(self.ship)
                or self.alien_fleet.check_invasion(self.ship.top_limit)):
            self._ship_destroyed()
            return

        # 4. Whole fleet destroyed: next, harder level.
        if self.alien_fleet.check_destroyed_status():
            self._next_level()

    # ------------------------------------------------------- lives and levels
    def _ship_destroyed(self) -> None:
        """Lose a life: go to RESPAWNING, or to GAME_OVER at 0 lives."""
        if self.game_stats.lose_ship():
            self._reset_level()
            self._reset_ship()
            self.respawn_until = pygame.time.get_ticks() + self.settings.respawn_ms
            self.state = RESPAWNING
        else:
            self.ship.firing = False
            self.game_stats.save_scores()
            self.state = GAME_OVER
            pygame.mouse.set_visible(True)

    def _next_level(self) -> None:
        """Speed the game up, bump the level and send in a new fleet."""
        self.settings.increase_difficulty()
        self.game_stats.update_level()
        self._reset_level()
        self.banner_until = pygame.time.get_ticks() + self.settings.level_banner_ms

    def _reset_level(self) -> None:
        """Clear player shots and power-ups and build a new fleet."""
        self.ship.arsenal.arsenal.empty()
        self.powerups.clear()
        self.alien_fleet.reset()

    def _reset_ship(self) -> None:
        """Center the ship with no shield and a cool, basic weapon."""
        self.ship.center_ship()
        self.ship.shield = 0
        self.ship.visible = True
        self.ship.arsenal.reset()

    def _play_impact(self) -> None:
        """Play the short impact sound."""
        self.impact_sound.play()
        self.impact_sound.fadeout(400)

    def _quit(self) -> None:
        """Save the high score, shut pygame down and exit."""
        self.running = False
        self.game_stats.save_scores()
        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
