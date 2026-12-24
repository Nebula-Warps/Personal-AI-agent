"""Main game loop, HUD (score/lives), Game Over / Win states, restart with 'R'."""

import pygame
import sys
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, TILE_SIZE,
    PLAYER_WIDTH, PLAYER_HEIGHT, ENEMY_WIDTH, ENEMY_HEIGHT,
    COIN_SIZE, MUSHROOM_SIZE, BLOCK_SIZE,
    SKY_BLUE, GREEN, DARK_GREEN, BROWN, BLACK, WHITE, RED,
    YELLOW, BLUE, ORANGE, PIPE_GREEN, PIPE_GREEN_DARK,
    FLAG_GOLD, FLAG_POLE, GRAY, OVERALLS, GOOMBA, GOOMBA_DARK,
    START_LIVES, GRAVITY, MAX_FALL_SPEED, PLAYER_SPEED, JUMP_STRENGTH,
    ACCEL, FRICTION, JUMP_CUT
)
from entities import Player, Enemy, Coin, Mushroom, MysteryBlock, Flagpole
from level import Level


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 36)
        self.running = True
        self.level = Level()
        self.reset()

    def reset(self):
        self.player = Player(100, 400)
        self.entities = []
        self.score = 0
        self.lives = START_LIVES
        self.camera_x = 0
        self.camera_y = 0
        self.mystery_blocks = self.level.mystery_blocks
        self.game_over = False
        self.win = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.reset()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False

    def update(self):
        if self.game_over or self.win:
            return

        keys = pygame.key.get_pressed()
        self.player.get_input()

        # Variable jump height when releasing jump button
        if self.player.on_ground and keys[pygame.K_SPACE]:
            self.player.jump(keys)
        elif not keys[pygame.K_SPACE] and self.player.vel_y < 0:
            self.player.vel_y = max(self.player.vel_y, -7)

        # Gravity
        self.player.vel_y += GRAVITY
        if self.player.vel_y > MAX_FALL_SPEED:
            self.player.vel_y = MAX_FALL_SPEED

        # Horizontal movement & collision
        self.player.rect.x += self.player.vel_x
        self.player.on_ground = False
        self.player.collide_tiles(self.level.tiles, "x")
        self.player.collide_entities(self.entities, "x")

        # Vertical movement & collision
        self.player.rect.y += self.player.vel_y
        self.player.collide_tiles(self.level.tiles, "y")
        self.player.collide_entities(self.entities, "y")

        # Invincibility timer
        if self.player.invincible_timer > 0:
            self.player.invincible_timer -= 1

        # Keep player within left edge
        if self.player.rect.left < 0:
            self.player.rect.left = 0
            self.player.vel_x = 0

        # Check pits / falling off screen
        if self.player.rect.top > SCREEN_HEIGHT + 200:
            self.player.lives -= 1
            self.player.respawn()

        # Mystery block hits
        for mb in self.mystery_blocks:
            if (self.player.rect.colliderect(mb.rect.move(0, 2)) and self.player.vel_y <= 0):
                mb.hit_block(self.player)

        # Update entities
        for entity in self.entities:
            if hasattr(entity, "update"):
                entity.update(self.level.tiles)

        # Update spawned items (coins from mystery blocks float)
        for mb in self.mystery_blocks:
            mb.update(self.level.tiles)
            for item in mb.spawned_items[:]:
                if isinstance(item, Mushroom):
                    self.entities.append(item)
                    mb.spawned_items.remove(item)

        # Camera follow
        self.level.update_camera(self.player.rect)

        # Check flagpole collision
        if self.level.flagpole and not self.level.flagpole.reached:
            if self.player.rect.colliderect(self.level.flagpole.rect):
                self.level.flagpole.hit()
                self.win = True

        # Check if player died (lives depleted)
        if self.player.lives <= 0:
            self.game_over = True

    def draw(self):
        # Clear screen
        self.screen.fill(SKY_BLUE)

        # Draw level
        self.level.draw(self.screen)

        # Draw entities
        for entity in self.entities:
            if isinstance(entity, Enemy):
                entity.draw(self.screen, self.level.camera_x)
            elif isinstance(entity, Coin):
                entity.draw(self.screen, self.level.camera_x)
            elif isinstance(entity, Mushroom):
                entity.draw(self.screen, self.level.camera_x)

        # Draw mystery blocks
        for mb in self.mystery_blocks:
            mb.draw(self.screen, self.level.camera_x)

        # Draw player
        self.player.draw(self.screen, self.level.camera_x)

        # Draw HUD
        score_text = self.font.render(f"Score: {self.player.score}", True, BLACK)
        self.screen.blit(score_text, (10, 10))
        lives_text = self.font.render(f"Lives: {self.player.lives}", True, BLACK)
        self.screen.blit(lives_text, (10, 40))
        coins_text = self.font.render(f"Coins: {self.player.coins}", True, BLACK)
        self.screen.blit(coins_text, (10, 70))

        # Game Over / Win screens
        if self.game_over:
            self.draw_centered_text("GAME OVER", RED)
            self.draw_centered_text("Press 'R' to Restart", BLACK, offset_y=40)
        elif self.win:
            self.draw_centered_text("YOU WIN!", GREEN)
            self.draw_centered_text("Press 'R' to Restart", BLACK, offset_y=40)

    def draw_centered_text(self, text, color, offset_y=0):
        surf = self.font.render(text, True, color)
        rect = surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + offset_y))
        self.screen.blit(surf, rect)

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
