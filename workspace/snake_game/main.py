# main.py
import pygame
import sys

from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    BLACK,
    UP,
    DOWN,
    LEFT,
    RIGHT,
)
from game import Snake, Food, draw_grid, show_score, show_game_over


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()

    snake = Snake()
    food = Food()
    score = 0
    running = True
    game_over = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key in (pygame.K_r, pygame.K_q):
                        if event.key == pygame.K_r:
                            snake.reset()
                            food.randomize_position(snake.body)
                            score = 0
                            game_over = False
                        else:
                            running = False
                else:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        snake.change_direction(RIGHT)

        if not game_over:
            # Move snake (check for game over)
            alive = snake.update()
            if not alive:
                game_over = True

            # Check if snake ate the food
            head = snake.get_head_position()
            if head == food.position:
                snake.grow_snake()
                score += 1
                food.randomize_position(snake.body)
                # Slightly increase speed every 5 points
                # (FPS is defined in constants; we can adjust per-game if desired)

        # Draw everything
        screen.fill(BLACK)
        draw_grid(screen)
        snake.draw(screen)
        food.draw(screen)
        show_score(screen, score)

        if game_over:
            show_game_over(screen, score)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()