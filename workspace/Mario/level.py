"""Level data, tile map, camera offset, and static level objects."""

import pygame
from entities import Flagpole, MysteryBlock
from settings import (
    TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT,
    SKY_BLUE, GREEN, DARK_GREEN, BROWN, DARK_BROWN,
    BLACK, BRICK, BRICK_DARK, STONE, STONE_DARK,
    USED_BLOCK, USED_BLOCK_DARK,
    PIPE_GREEN, PIPE_GREEN_DARK, PIPE_GREEN_LIGHT,
    FLAG_GOLD, FLAG_POLE
)


def make_rect(x, y, w=TILE_SIZE, h=TILE_SIZE):
    return pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, w * TILE_SIZE, h * TILE_SIZE)


class Tile:
    """A single drawable tile with an optional collision rect."""
    __slots__ = ("rect", "kind", "solid")

    def __init__(self, rect, kind, solid=True):
        self.rect = rect
        self.kind = kind   # "ground", "brick", "pipe", "question", "pipe_cap", ...
        self.solid = solid

    def draw(self, surface, camera_x, camera_y):
        r = self.rect.copy()
        r.x -= camera_x
        r.y -= camera_y

        # quick cull
        if r.right < -TILE_SIZE or r.left > SCREEN_WIDTH + TILE_SIZE:
            return
        if r.bottom < -TILE_SIZE or r.top > SCREEN_HEIGHT + TILE_SIZE:
            return

        kind = self.kind
        if kind == "sky":
            pygame.draw.rect(surface, SKY_BLUE, r)
        elif kind == "ground":
            pygame.draw.rect(surface, GREEN, r)
            pygame.draw.rect(surface, DARK_GREEN, r, 2)
        elif kind == "ground_top":
            pygame.draw.rect(surface, GREEN, r)
            pygame.draw.rect(surface, (120, 180, 40), r, 2)
        elif kind == "ground_bottom":
            pygame.draw.rect(surface, DARK_GREEN, r)
        elif kind == "brick":
            pygame.draw.rect(surface, BRICK, r)
            pygame.draw.rect(surface, BRICK_DARK, r, 2)
        elif kind == "stone":
            pygame.draw.rect(surface, STONE, r)
            pygame.draw.rect(surface, STONE_DARK, r, 2)
        elif kind == "used_block":
            pygame.draw.rect(surface, USED_BLOCK, r, border_radius=4)
            pygame.draw.rect(surface, USED_BLOCK_DARK, r, 3, border_radius=4)
            for cx in (r.centerx - 8, r.centerx, r.centerx + 8):
                pygame.draw.rect(surface, BLACK, (cx, r.top + 6, 4, 4))
        elif kind == "pipe":
            pygame.draw.rect(surface, PIPE_GREEN, r)
            pygame.draw.rect(surface, PIPE_GREEN_DARK, r, 2)
        elif kind == "pipe_cap":
            pygame.draw.rect(surface, PIPE_GREEN_LIGHT, r)
            pygame.draw.rect(surface, PIPE_GREEN_DARK, r, 2)


class Flagpole:
    def __init__(self, x, y, height):
        # x, y in *pixels* (top-left of pole)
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


class Level:
    def __init__(self):
        self.tiles = []          # list of Tile
        self.camera_x = 0
        self.camera_y = 0
        self.flagpole = None
        self.build_level()

    # ----------------------------------------------------------------- build --
    def build_level(self):
        W = 200   # level width in tiles
        H = 15    # level height in tiles

        # empty sky
        for y in range(H):
            for x in range(W):
                self.tiles.append(Tile(make_rect(x, y), "sky", solid=False))

        # ---- ground row (y = 11) ----
        for x in range(W):
            self.tiles.append(Tile(make_rect(x, 11, h=1), "ground", solid=True))
        # add bottom layer underneath for visual depth
        for x in range(W):
            self.tiles.append(Tile(make_rect(x, 12, h=3), "ground_bottom", solid=False))

        # ---- platforms at various heights ----
        platforms = [(12, 9), (14, 9), (16, 9),
                     (20, 7), (22, 7),
                     (28, 5), (30, 5),
                     (36, 4), (38, 4),
                     (44, 3), (46, 3)]
        for x, y in platforms:
            self.tiles.append(Tile(make_rect(x, y, h=1), "ground_top", solid=True))
            self.tiles.append(Tile(make_rect(x, y + 1, h=2), "ground_bottom", solid=False))

        # ---- pits: leave gaps at certain x ----
        # Already gaps because we only placed platforms above, not full ground.
        # But ground row at y=11 is continuous; remove some ground tiles to make pits:
        pit_spans = [(4, 6), (10, 11), (18, 20)]
        for px0, px1 in pit_spans:
            for x in range(px0, px1 + 1):
                # remove ground tile at y=11
                self.tiles = [t for t in self.tiles
                              if not (t.kind in ("ground", "ground_top", "ground_bottom")
                                     and abs(t.rect.left - x * TILE_SIZE) < 1
                                     and abs(t.rect.top - 11 * TILE_SIZE) < TILE_SIZE * 3)]
                # fill pit with sky (already sky)

        # ---- pipes ----
        pipes = [(24, 7), (34, 5), (50, 4), (60, 3), (72, 2)]
        for px, py in pipes:
            # pipe body 2 wide x 3 tall
            for dx in range(2):
                for dy in range(3):
                    self.tiles.append(Tile(make_rect(px + dx, py + dy, h=1), "pipe", solid=True))
            # pipe cap
            for dx in range(2):
                self.tiles.append(Tile(make_rect(px + dx, py - 1, h=1), "pipe_cap", solid=True))

        # ---- brick blocks ----
        bricks = [(8, 8), (9, 8),
                  (26, 6), (27, 6),
                  (32, 6), (33, 6),
                  (40, 5), (41, 5),
                  (52, 4), (53, 4)]
        for bx, by in bricks:
            self.tiles.append(Tile(make_rect(bx, by), "brick", solid=True))

        # ---- mystery blocks ----
        self.mystery_blocks = []
        mystery = [(5, 7), (15, 4), (24, 2), (34, 0), (50, 0), (56, 0)]
        for i, (mx, my) in enumerate(mystery):
            contains = "mushroom" if i % 2 == 0 else "coin"
            mb = MysteryBlock(mx * TILE_SIZE, my * TILE_SIZE, contains=contains)
            self.mystery_blocks.append(mb)
            tile = Tile(mb.rect, "question", solid=True)
            self.tiles.append(tile)
            
        # ---- flagpole at far right ----
        self.flagpole = Flagpole(W * TILE_SIZE - 60, 11 * TILE_SIZE, 160)

    # ----------------------------------------------------------------- camera --
    def update_camera(self, player_rect):
        target_x = player_rect.centerx - SCREEN_WIDTH // 2
        target_y = player_rect.centery - SCREEN_HEIGHT // 2
        # clamp
        level_w = 200 * TILE_SIZE
        level_h = 15 * TILE_SIZE
        target_x = max(0, min(target_x, level_w - SCREEN_WIDTH))
        target_y = max(0, min(target_y, level_h - SCREEN_HEIGHT))
        self.camera_x = target_x
        self.camera_y = target_y

    def colliding_tiles(self, rect):
        """Return solid tiles overlapping rect."""
        return [t for t in self.tiles if t.solid and t.rect.colliderect(rect)]

    def draw(self, surface):
        for tile in self.tiles:
            tile.draw(surface, self.camera_x, self.camera_y)
        if self.flagpole:
            self.flagpole.draw(surface, self.camera_x, self.camera_y)
