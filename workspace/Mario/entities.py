"""Game entities: Player, enemies, coins, mushrooms, mystery blocks."""

import pygame
from settings import (
    GRAVITY, MAX_FALL_SPEED, PLAYER_SPEED, ACCEL, FRICTION, JUMP_STRENGTH, JUMP_CUT,
    TILE_SIZE, PLAYER_WIDTH, PLAYER_HEIGHT, BIG_HEIGHT, ENEMY_WIDTH, ENEMY_HEIGHT,
    COIN_SIZE, MUSHROOM_SIZE, BLOCK_SIZE,
    SKY_BLUE, GREEN, DARK_GREEN, BROWN, BLACK, WHITE, RED,
    YELLOW, BLUE, ORANGE, PIPE_GREEN, PIPE_GREEN_DARK, FLAG_GOLD, FLAG_POLE,
    GRAY, SKIN, OVERALLS, GOOMBA, GOOMBA_DARK, SCREEN_HEIGHT
)
USED_BLOCK = (139, 90, 43)  # gray for used mystery block

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.on_ground = False
        self.facing_right = True
        self.dead = False
        self.invincible_timer = 0
        self.coins = 0
        self.lives = 3
        self.score = 0
        self.win = False
        self.big = False

    def get_input(self):
        keys = pygame.key.get_pressed()
        target = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            target = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            target = PLAYER_SPEED
            self.facing_right = True

        # smooth acceleration / friction
        if target != 0:
            if abs(self.vel_x) < abs(target):
                self.vel_x += ACCEL if target > 0 else -ACCEL
            if self.vel_x * target < 0:  # reversing direction
                self.vel_x += (ACCEL * 2) if target > 0 else -(ACCEL * 2)
        else:
            if self.vel_x > 0:
                self.vel_x = max(0, self.vel_x - FRICTION)
            elif self.vel_x < 0:
                self.vel_x = min(0, self.vel_x + FRICTION)

        # clamp speed
        self.vel_x = max(-PLAYER_SPEED, min(PLAYER_SPEED, self.vel_x))

    def jump(self, keys):
        if self.on_ground:
            self.vel_y = JUMP_STRENGTH
            self.on_ground = False
        elif self.vel_y < 0 and not keys[pygame.K_SPACE]:
            # variable jump height: cut jump short when releasing jump button
            self.vel_y = max(self.vel_y, JUMP_CUT)

    def update(self, level_tiles, entities, keys):
        if self.dead:
            self.vel_y += GRAVITY
            if self.vel_y > MAX_FALL_SPEED:
                self.vel_y = MAX_FALL_SPEED
            self.rect.y += self.vel_y
            if self.rect.top > SCREEN_HEIGHT + 200:
                self.lives -= 1
                self.respawn()
            return

        self.get_input()

        # Apply gravity
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        # Horizontal movement and collision (separate X then Y)
        self.rect.x += self.vel_x
        self.on_ground = False
        self.collide_tiles(level_tiles, "x")
        self.collide_entities(entities, "x")

        # Vertical movement and collision
        self.rect.y += self.vel_y
        self.collide_tiles(level_tiles, "y")
        self.collide_entities(entities, "y")

        # Variable jump height
        self.jump(keys)

        # Invincibility
        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        # Keep player within level horizontally (left edge)
        if self.rect.left < 0:
            self.rect.left = 0
            self.vel_x = 0

    def collide_tiles(self, tiles, direction):
        for tile in tiles:
            if not tile.solid:
                continue
            if self.rect.colliderect(tile.rect):
                if direction == "x":
                    if self.vel_x > 0:
                        self.rect.right = tile.rect.left
                    elif self.vel_x < 0:
                        self.rect.left = tile.rect.right
                    self.vel_x = 0
                elif direction == "y":
                    if self.vel_y > 0:
                        self.rect.bottom = tile.rect.top
                        self.vel_y = 0
                        self.on_ground = True
                    elif self.vel_y < 0:
                        self.rect.top = tile.rect.bottom
                        self.vel_y = 0

    def collide_entities(self, entities, direction):
        for entity in entities:
            if entity is self:
                continue
            if not entity.active:
                continue
            if self.rect.colliderect(entity.rect):
                if isinstance(entity, Enemy):
                    if direction == "y" and self.vel_y > 0:
                        # Stomp enemy
                        self.rect.bottom = entity.rect.top
                        self.vel_y = JUMP_STRENGTH / 1.5
                        self.on_ground = False
                        entity.die()
                        self.score += 100
                    elif direction == "x":
                        if self.invincible_timer <= 0:
                            self.die()
                elif isinstance(entity, Coin):
                    entity.collect()
                    self.coins += 1
                    self.score += 10
                elif isinstance(entity, Mushroom):
                    entity.collect()
                    self.score += 200
                    self.big = True
                    if self.rect.height == PLAYER_HEIGHT:
                        self.rect.height = BIG_HEIGHT
                        self.rect.y -= BIG_HEIGHT - PLAYER_HEIGHT

    def die(self):
        self.dead = True
        self.vel_y = JUMP_STRENGTH / 2
        self.lives -= 1

    def respawn(self):
        self.dead = False
        self.win = False
        self.rect.x = 100
        self.rect.y = 400
        self.vel_x = 0
        self.vel_y = 0
        self.invincible_timer = 60

    def draw(self, surface, camera_x):
        if self.dead:
            color = RED if self.invincible_timer % 4 < 2 else WHITE
        else:
            color = (200, 50, 50) if self.invincible_timer % 4 < 2 else BLUE

        draw_rect = pygame.Rect(
            self.rect.x - camera_x, self.rect.y,
            self.rect.width, self.rect.height
        )
        pygame.draw.rect(surface, color, draw_rect, border_radius=4)

        # Hat
        hat = pygame.Rect(draw_rect.x, draw_rect.y - 6, draw_rect.width, 8)
        pygame.draw.rect(surface, RED, hat, border_radius=2)

        # Overalls
        overalls = pygame.Rect(draw_rect.x + 4, draw_rect.y + 24, draw_rect.width - 8, draw_rect.height - 24)
        pygame.draw.rect(surface, OVERALLS, overalls, border_radius=4)

        # Eyes
        eye_x = draw_rect.right - 10 if self.facing_right else draw_rect.left + 10
        pygame.draw.circle(surface, WHITE, (eye_x, draw_rect.centery - 8), 6)
        pygame.draw.circle(surface, BLACK, (eye_x + (2 if self.facing_right else -2), draw_rect.centery - 8), 3)


class Enemy:
    def __init__(self, x, y, patrol_left, patrol_right):
        # x, y in pixels
        self.start_x = x
        self.rect = pygame.Rect(x, y, ENEMY_WIDTH, ENEMY_HEIGHT)
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.vel_x = 2.0
        self.active = True
        self.dying_timer = 0

    def update(self, tiles):
        if not self.active:
            if self.dying_timer > 0:
                self.dying_timer -= 1
            return

        self.rect.x += self.vel_x
        if self.rect.left <= self.patrol_left:
            self.vel_x = abs(self.vel_x)
        if self.rect.right >= self.patrol_right:
            self.vel_x = -abs(self.vel_x)

    def die(self):
        self.active = False
        self.dying_timer = 20

    @property
    def top(self):
        return self.rect.top

    def draw(self, surface, camera_x):
        if not self.active:
            if self.dying_timer > 0:
                draw_rect = pygame.Rect(
                    self.rect.x - camera_x, self.rect.y,
                    self.rect.width, self.rect.height
                )
                pygame.draw.rect(surface, RED, draw_rect)
                pygame.draw.rect(surface, BLACK, draw_rect, 2)
            return

        draw_rect = pygame.Rect(
            self.rect.x - camera_x, self.rect.y,
            self.rect.width, self.rect.height
        )
        pygame.draw.rect(surface, GOOMBA, draw_rect, border_radius=6)
        pygame.draw.rect(surface, GOOMBA_DARK, draw_rect, 2, border_radius=6)
        # Eyes
        eye_size = 6
        pygame.draw.circle(surface, WHITE, (draw_rect.left + 10, draw_rect.top + 12), eye_size)
        pygame.draw.circle(surface, WHITE, (draw_rect.right - 10, draw_rect.top + 12), eye_size)
        pygame.draw.circle(surface, BLACK, (draw_rect.left + 10, draw_rect.top + 12), 3)
        pygame.draw.circle(surface, BLACK, (draw_rect.right - 10, draw_rect.top + 12), 3)
        # Feet
        pygame.draw.rect(surface, GOOMBA_DARK, (draw_rect.left + 4, draw_rect.bottom - 6, 12, 6))
        pygame.draw.rect(surface, GOOMBA_DARK, (draw_rect.right - 16, draw_rect.bottom - 6, 12, 6))


class Coin:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, COIN_SIZE, COIN_SIZE)
        self.active = True
        self.collected = False
        self.float_offset = 0
        self.float_dir = 1

    def collect(self):
        self.active = False
        self.collected = True

    def update(self):
        if self.active:
            self.float_offset += 0.15 * self.float_dir
            if abs(self.float_offset) > 4:
                self.float_dir *= -1

    def draw(self, surface, camera_x):
        if not self.active:
            return
        draw_rect = pygame.Rect(
            self.rect.x - camera_x,
            self.rect.y + int(self.float_offset),
            self.rect.width, self.rect.height
        )
        pygame.draw.circle(surface, YELLOW, draw_rect.center, draw_rect.width // 2)
        pygame.draw.circle(surface, ORANGE, draw_rect.center, draw_rect.width // 2, 3)
        pygame.draw.line(surface, ORANGE,
                         (draw_rect.centerx, draw_rect.top + 4),
                         (draw_rect.centerx, draw_rect.bottom - 4), 2)


class Mushroom:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, MUSHROOM_SIZE, MUSHROOM_SIZE)
        self.active = True
        self.collected = False
        self.vel_x = 1.5
        self.vel_y = 0
        self.on_ground = False

    def collect(self):
        self.active = False
        self.collected = True

    def update(self, tiles):
        if not self.active:
            return
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED
        self.rect.y += self.vel_y
        self.rect.x += self.vel_x
        # Tile collision
        for tile in tiles:
            if not tile.solid:
                continue
            if self.rect.colliderect(tile.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0
        # Turn around at edges (simple patrol boundaries)
        self.vel_x = abs(self.vel_x)

    def draw(self, surface, camera_x):
        if not self.active:
            return
        draw_rect = pygame.Rect(
            self.rect.x - camera_x, self.rect.y,
            self.rect.width, self.rect.height
        )
        pygame.draw.rect(surface, RED, draw_rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, (draw_rect.centerx - 6, draw_rect.top + 4, 4, 4))
        pygame.draw.rect(surface, WHITE, (draw_rect.centerx + 2, draw_rect.top + 4, 4, 4))
        pygame.draw.rect(surface, WHITE, (draw_rect.centerx - 4, draw_rect.top + 10, 4, 4))
        pygame.draw.rect(surface, WHITE, (draw_rect.centerx, draw_rect.top + 10, 4, 4))


class MysteryBlock:
    def __init__(self, x, y, contains="coin"):
        self.rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
        self.contains = contains
        self.hit = False
        self.bump_offset = 0
        self.bump_dir = 0
        self.spawned_items = []

    def hit_block(self, player):
        if self.hit:
            return
        self.hit = True
        self.bump_offset = 0
        self.bump_dir = -4
        if self.contains == "coin":
            coin = Coin(self.rect.centerx - COIN_SIZE // 2, self.rect.top - COIN_SIZE)
            coin.active = True
            self.spawned_items.append(coin)
            player.coins += 1
            player.score += 10
        elif self.contains == "mushroom":
            mushroom = Mushroom(self.rect.centerx - MUSHROOM_SIZE // 2, self.rect.top - MUSHROOM_SIZE)
            self.spawned_items.append(mushroom)
            player.score += 50

    def update(self, tiles):
        if self.bump_dir != 0:
            self.bump_offset += self.bump_dir
            if self.bump_offset <= -12:
                self.bump_dir = 4
            elif self.bump_offset >= 0:
                self.bump_offset = 0
                self.bump_dir = 0
        for item in self.spawned_items:
            if isinstance(item, Mushroom):
                item.update(tiles)
            else:
                item.update()

    def draw(self, surface, camera_x):
        draw_rect = pygame.Rect(
            self.rect.x - camera_x,
            self.rect.y + self.bump_offset,
            self.rect.width, self.rect.height
        )
        color = USED_BLOCK if self.hit else YELLOW
        pygame.draw.rect(surface, color, draw_rect, border_radius=4)
        pygame.draw.rect(surface, ORANGE, draw_rect, 3, border_radius=4)
        if not self.hit:
            font = pygame.font.SysFont(None, 36)
            text = font.render("?", True, BLUE)
            text_rect = text.get_rect(center=draw_rect.center)
            surface.blit(text, text_rect)
        for item in self.spawned_items:
            item.draw(surface, camera_x)


class Flagpole:
    def __init__(self, x, y, height):
        # x, y in pixels (top-left of pole)
        self.rect = pygame.Rect(x, y - height, 10, height)
        self.flag_rect = pygame.Rect(x + 10, y - height + 10, 40, 30)
        self.reached = False

    @property
    def top(self):
        return self.rect.top

    @property
    def right(self):
        return self.rect.right

    def draw(self, surface, camera_x, camera_y):
        pole = self.rect.copy()
        pole.x -= camera_x
        pole.y -= camera_y
        pygame.draw.rect(surface, FLAG_POLE, pole)
        cap = pygame.Rect(pole.x - 2, pole.y - 4, 14, 6)
        pygame.draw.rect(surface, FLAG_POLE, cap)

        flag = self.flag_rect.copy()
        flag.x -= camera_x
        flag.y -= camera_y
        color = GREEN if self.reached else FLAG_GOLD
        pygame.draw.rect(surface, color, flag)
        pygame.draw.rect(surface, BLACK, flag, 2)

    def hit(self):
        self.reached = True
