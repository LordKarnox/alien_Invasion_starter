"""
Program Name: alien_fleet.py - Starbase Overdrive (Alien Invasion, Track 1: Custom Game Mechanics)
Author: Boston Deevech
Purpose: Builds and runs the alien fleet. Milestone 2 keeps the tutorial's
    checkerboard formation and edge-bounce movement, and adds mixed alien
    types by row, enemy return fire from the front line of each column,
    multi-hit damage, and the checks the game uses for its loss conditions
    (ship hit, ship rammed, fleet crossing the invasion line).
Starter Code Links:
    https://github.com/RedBeard41/alien_Invasion_starter
    https://github.com/LordKarnox/alien_Invasion_starter
Date Updated: 2026-11-30
"""
import math
import random
import pygame
from alien import Alien
from enemy_bullet import EnemyBullet
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion
    from ship import Ship


class AlienFleet:
    """Create, move, fire and check collisions for the whole alien fleet."""

    def __init__(self, game: 'AlienInvasion') -> None:
        """Prepare alien images, sprite groups and build the first fleet."""
        self.game = game
        self.settings = game.settings
        self.screen = game.screen
        self.boundaries = game.screen.get_rect()
        self.fleet = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.fleet_direction = self.settings.fleet_direction
        self.images = self._build_images()
        self.next_fire_at = 0
        self.create_fleet()

    def _build_images(self) -> dict:
        """Load the alien image once and make a tinted + flash copy per type.

        Returns:
            Dict mapping each alien type to (normal_image, flash_image).
        """
        base = pygame.image.load(self.settings.alien_file).convert_alpha()
        base = pygame.transform.scale(base, (self.settings.alien_w,
                                             self.settings.alien_h))
        images = {}
        for kind, stats in self.settings.alien_types.items():
            tinted = base.copy()
            tinted.fill(stats['tint'], special_flags=pygame.BLEND_RGB_MULT)
            flash = base.copy()
            flash.fill((180, 180, 180), special_flags=pygame.BLEND_RGB_ADD)
            images[kind] = (tinted, flash)
        return images

    # ------------------------------------------------------------ formation
    def create_fleet(self) -> None:
        """Build a new checkerboard fleet in the top part of the screen."""
        alien_w = self.settings.alien_w
        alien_h = self.settings.alien_h
        screen_width = self.settings.screen_width
        area_width = int(screen_width * self.settings.fleet_width_area)
        area_height = int(self.settings.screen_height * self.settings.fleet_area)

        fleet_w, fleet_h = self.calculate_fleet_size(
            alien_w, area_width, alien_h, area_height)
        x_offset, y_offset = self.calculate_offsets(
            alien_w, alien_h, screen_width, area_height, fleet_w, fleet_h)
        self._create_rectangle_fleet(alien_w, alien_h, fleet_w, fleet_h,
                                     x_offset, y_offset)
        # Give the player a moment before the first volley.
        self.next_fire_at = pygame.time.get_ticks() + 1500

    def _create_rectangle_fleet(self, alien_w: int, alien_h: int, fleet_w: int,
                                fleet_h: int, x_offset: int, y_offset: int) -> None:
        """Place aliens on every other cell, choosing each row's alien type."""
        row_types = self.settings.fleet_row_types
        for row in range(fleet_h):
            for col in range(fleet_w):
                if col % 2 == 0 or row % 2 == 0:
                    continue
                alien_row = row // 2
                kind = row_types[min(alien_row, len(row_types) - 1)]
                current_x = alien_w * col + x_offset
                current_y = alien_h * row + y_offset
                self._create_alien(kind, col, current_x, current_y)

    def calculate_offsets(self, alien_w: int, alien_h: int, screen_width: int,
                          area_height: int, fleet_w: int, fleet_h: int) -> tuple:
        """Center the fleet horizontally and inside the fleet area vertically.

        Returns:
            (x_offset, y_offset) in pixels.
        """
        fleet_horizontal_space = fleet_w * alien_w
        fleet_vertical_space = fleet_h * alien_h
        x_offset = int((screen_width - fleet_horizontal_space) // 2)
        y_offset = int((area_height - fleet_vertical_space) // 2)
        return x_offset, y_offset

    def calculate_fleet_size(self, alien_w: int, area_width: int,
                             alien_h: int, area_height: int) -> tuple:
        """Work out how many grid columns and rows fit, always odd numbers.

        Returns:
            (fleet_w, fleet_h) as grid cell counts.
        """
        fleet_w = area_width // alien_w
        fleet_h = area_height // alien_h
        fleet_w -= 1 if fleet_w % 2 == 0 else 2
        fleet_h -= 1 if fleet_h % 2 == 0 else 2
        return int(fleet_w), int(fleet_h)

    def _create_alien(self, kind: str, col: int, current_x: int,
                      current_y: int) -> None:
        """Create one alien and add it to the fleet."""
        self.fleet.add(Alien(self, kind, col, current_x, current_y))

    # ------------------------------------------------------------- movement
    def _check_fleet_edges(self) -> None:
        """Drop the fleet and reverse direction when any alien hits an edge."""
        for alien in self.fleet:
            if alien.check_edges():
                self._drop_alien_fleet()
                self.fleet_direction *= -1
                break

    def _drop_alien_fleet(self) -> None:
        """Move every alien down by the drop speed."""
        for alien in self.fleet:
            alien.y += self.settings.fleet_dropspeed

    def update_fleet(self) -> None:
        """Move the fleet, let it shoot, and move/clean up enemy shots."""
        self._check_fleet_edges()
        self.fleet.update()
        self._fire_if_ready()
        self.enemy_bullets.update()
        for shot in self.enemy_bullets.copy():
            if shot.is_off_screen(self.boundaries):
                self.enemy_bullets.remove(shot)

    # ----------------------------------------------------------- return fire
    def _front_line(self) -> list:
        """Return the lowest surviving alien in each column (the shooters)."""
        lowest = {}
        for alien in self.fleet:
            current = lowest.get(alien.col)
            if current is None or alien.rect.bottom > current.rect.bottom:
                lowest[alien.col] = alien
        return list(lowest.values())

    def _fire_if_ready(self) -> None:
        """Fire one enemy shot whenever the fleet's fire timer is up."""
        now = pygame.time.get_ticks()
        if now < self.next_fire_at or not self.fleet:
            return
        shooters = self._front_line()
        weights = [a.stats['fire_weight'] for a in shooters]
        shooter = random.choices(shooters, weights=weights)[0]
        self._fire_from(shooter)
        # Slight randomness so volleys don't feel metronomic.
        jitter = random.uniform(0.7, 1.3)
        self.next_fire_at = now + int(self.settings.enemy_fire_ms * jitter)

    def _fire_from(self, alien: Alien) -> None:
        """Create a shot from an alien: aimed at the ship or straight down."""
        speed = self.settings.enemy_bullet_speed
        start = alien.rect.midbottom
        if alien.stats['aimed']:
            target = self.game.ship.rect.center
            dx, dy = target[0] - start[0], target[1] - start[1]
            dist = math.hypot(dx, dy) or 1
            velocity = (speed * dx / dist, speed * dy / dist)
            color = self.settings.enemy_aimed_color
        else:
            velocity = (0, speed)
            color = self.settings.enemy_bullet_color
        self.enemy_bullets.add(EnemyBullet(self.game, start, velocity, color))

    # ------------------------------------------------------------ collisions
    def check_collisions(self, other_group: pygame.sprite.Group) -> tuple:
        """Apply player bullet hits to aliens; each bullet is used up once.

        Args:
            other_group: The player's bullet group.

        Returns:
            (hit_count, destroyed_aliens): how many bullets connected, and the
            list of aliens that ran out of hit points (already removed).
        """
        hits = pygame.sprite.groupcollide(self.fleet, other_group, False, True)
        hit_count = 0
        destroyed = []
        for alien, bullets in hits.items():
            for _ in bullets:
                hit_count += 1
                if alien.take_hit():
                    alien.kill()
                    destroyed.append(alien)
                    break
        return hit_count, destroyed

    def check_enemy_fire(self, ship: 'Ship') -> list:
        """Remove and return every enemy shot that touched the ship."""
        return pygame.sprite.spritecollide(ship, self.enemy_bullets, True)

    def check_ship_rammed(self, ship: 'Ship') -> bool:
        """Return True if any alien has flown into the ship."""
        return pygame.sprite.spritecollideany(ship, self.fleet) is not None

    def check_invasion(self, line_y: int) -> bool:
        """Return True if any alien has crossed the invasion line."""
        return any(alien.rect.bottom >= line_y for alien in self.fleet)

    def check_destroyed_status(self) -> bool:
        """Return True when every alien has been destroyed."""
        return len(self.fleet) == 0

    def reset(self) -> None:
        """Clear aliens and their shots, then build a fresh fleet."""
        self.fleet.empty()
        self.enemy_bullets.empty()
        self.fleet_direction = self.settings.fleet_direction
        self.create_fleet()

    def draw(self) -> None:
        """Draw every alien and every enemy shot."""
        for alien in self.fleet:
            alien.draw_alien()
        self.enemy_bullets.draw(self.screen)
