# game.py
import pygame
import random

from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GRID_SIZE,
    GRID_WIDTH,
    GRID_HEIGHT,
    FPS,
    BLACK,
    WHITE,
    GREEN,
    DARK_GREEN,
    RED,
    GRAY,
    UP,
    DOWN,
    LEFT,
    RIGHT,
)


class Snake:
    """Represents the snake's body as a list of [x, y] tuples."""

    def __init__(self):
        self.reset()

    def reset(self):
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [
            [start_x, start_y],
            [start_x - 1, start_y],
            [start_x - 2, start_y],
        ]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grow = False

    def get_head_position(self):
        return self.body[0]

    def change_direction(self, new_direction):
        """Prevent 180-degree turns."""
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.next_direction = new_direction

    def update(self):
        """Move the head according to current direction and check for collisions."""
        self.direction = self.next_direction
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        # Wall collision
        if (
            new_head[0] < 0
            or new_head[0] >= GRID_WIDTH
            or new_head[1] < 0
            or new_head[1] >= GRID_HEIGHT
        ):
            return False

        # Self collision
        if new_head in self.body:
            return False

        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
        return True

    def grow_snake(self):
        """Signal that we should add a new segment at the tail."""
        self.grow = True

    def draw(self, surface):
        """Draw each segment of the snake on the screen."""
        for i, segment in enumerate(self.body):
            x = segment[0] * GRID_SIZE
            y = segment[1] * GRID_SIZE
            rect = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
            color = GREEN if i == 0 else DARK_GREEN
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)


class Food:
    """Holds food position and draws it on the screen."""

    def __init__(self):
        self.position = [0, 0]
        self.color = RED
        self.randomize_position([])

    def randomize_position(self, snake_body):
        while True:
            pos = (
                random.randint(0, GRID_WIDTH - 1),
                random.randint(0, GRID_HEIGHT - 1),
            )
            if pos not in snake_body:
                self.position = pos
                break

    def draw(self, surface):
        x = self.position[0] * GRID_SIZE
        y = self.position[1] * GRID_SIZE
        rect = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)


def draw_grid(surface):
    """Draw the grid lines on the screen."""
    for x in range(0, SCREEN_WIDTH, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (SCREEN_WIDTH, y))


def show_score(surface, score):
    font = pygame.font.SysFont("arial", 24)
    text = font.render(f"Score: {score}", True, WHITE)
    surface.blit(text, (10, 10))


def show_game_over(surface, score):
    """Overlay the 'Game Over' message with final score and hint."""
    font_large = pygame.font.SysFont("arial", 36)
    over_text = font_large.render("GAME OVER", True, RED)
    score_font = pygame.font.SysFont("arial", 24)
    score_text = score_font.render(f"Final Score: {score}", True, WHITE)
    hint_font = pygame.font.SysFont("arial", 24)
    hint_text = hint_font.render("Press R to Restart or Q to Quit", True, WHITE)

    surface.blit(
        over_text,
        (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60),
    )
    surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 10))
    surface.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, SCREEN_HEIGHT // 2 + 40))