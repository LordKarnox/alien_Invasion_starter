# Starbase Overdrive — Track 1: Custom Game Mechanics

An extension of the Alien Invasion tutorial game, built with Python and pygame.
All project work is on the `track_1_mechanics` branch.

## Demo Videos

- **Milestone_1_Demo:** (https://youtu.be/wY4r6g-LPCA)
- **Milestone_2_Demo:** (https://youtu.be/pnjEDrdkYek)
- **Final_Project_Demo:** (https://youtu.be/MZh1hH7LXWg)

## Final Presentation

Karnoxia Studios · Boston Deevech

- **Presentation_Video:** (https://youtu.be/3wql6vI5q7Y)
- **Slide_Deck:** (https://docs.google.com/presentation/d/1olAN3UQUmDVhaMSRsMohPgwyxDxrXxAtFrYp3xNxoQU/edit?usp=sharing)

## Milestone 1 — Rapid Prototype of Core Mechanics

- Four-way ship movement inside a lower flight zone
- Hold-to-fire with three firing modes: Single, Spread (3-way), Rapid
- Weapon heat and overheat lockout, with an on-ship heat gauge
- Falling power-ups: **S** Spread, **R** Rapid, **C** Coolant, **SH** Shield
- Base-tutorial fleet, scoring, HUD and Play button isolated until later milestones

## Milestone 2 — Fleet and Collision Logic

- Three alien types by row: **Tank** (red, 3 hits, health bar), **Gunner** (green, aimed shots), **Grunt** (1 hit)
- Enemy return fire from the front-line alien in each column; each shield charge blocks one shot
- Destroyed aliens can drop power-ups (Tanks most often)
- Loss conditions: shot without a shield, rammed by an alien, or the fleet crossing the dashed invasion line
- 3 lives; clearing a fleet starts a faster, more aggressive level; 0 lives = game over
- Lives and level print to the console; scoring, HUD and the Play button stay isolated until the Final Submission

## Final Submission — UI and Game States

- Game states: **MENU → PLAYING ⇄ PAUSED**, **PLAYING → RESPAWNING → PLAYING** (1.5 s blinking grace period), **PLAYING → GAME_OVER → Play Again**
- Play / Play Again button (click or Enter); timers shift while paused so power-ups don't expire
- Scoring by alien type (Grunt 50, Gunner 100, Tank 150), ×1.5 per level; high score saved to `Assets/file/scores.json`
- HUD: lives (ship icons), level, score, max score, high score, weapon mode + power-up timer, shield charges, heat bar with OVERHEAT / COOLANT tags
- Fixed from earlier milestones: lives/level no longer console-only, respawn no longer freezes input, game over now restarts, debug keys off by default

## Controls

| Key | Action |
| --- | --- |
| WASD / Arrow keys | Move |
| Space (hold) | Fire |
| 1 / 2 / 3 / 4 | Debug (settings.debug_keys = True): drop Spread / Rapid / Coolant / Shield above the ship |
| K | Debug (settings.debug_keys = True): destroy the fleet (skip to the next level) |
| P / Esc | Pause / resume |
| Enter | Play / Play Again |
| Q | Quit |

## Running the Game

```
pip install -r requirements.txt
python alien_invasion.py
```

## Starter Code

- https://github.com/RedBeard41/alien_Invasion_starter
