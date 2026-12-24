"""Global configuration values for Nebula's Mario-style platformer."""

# ---------------------------------------------------------------- Screen ----
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "Nebula's Mario Platformer"

# --------------------------------------------------------------- Physics ----
GRAVITY = 0.7
MAX_FALL_SPEED = 15.0
PLAYER_SPEED = 4.0          # max horizontal speed (pixels / frame)
ACCEL = 0.5                 # how fast we reach max speed
FRICTION = 0.4              # how fast we slow down with no input
JUMP_STRENGTH = -16.0       # initial jump impulse
JUMP_CUT = -7.0             # vertical speed clamp when jump is released early

# ----------------------------------------------------------------- Tiles ----
TILE_SIZE = 40

# ---------------------------------------------------------------- Colors ----
SKY_BLUE = (135, 206, 235)
SKY_TOP = (110, 185, 230)
CLOUD_WHITE = (250, 252, 255)
HILL_LIGHT = (86, 168, 86)
HILL_DARK = (66, 140, 70)

GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
BROWN = (150, 92, 42)
DARK_BROWN = (110, 66, 28)
BRICK = (190, 100, 60)
BRICK_DARK = (140, 66, 36)
STONE = (170, 170, 178)
STONE_DARK = (120, 120, 130)
USED_BLOCK = (150, 130, 96)
USED_BLOCK_DARK = (110, 92, 64)
GOLD = (240, 190, 60)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
RED = (220, 20, 60)
YELLOW = (255, 215, 0)
BLUE = (30, 144, 255)
ORANGE = (255, 140, 0)
SKIN = (255, 200, 150)
OVERALLS = (28, 66, 170)
GOOMBA = (150, 80, 40)
GOOMBA_DARK = (105, 55, 25)

PIPE_GREEN = (0, 150, 0)
PIPE_GREEN_DARK = (0, 100, 0)
PIPE_GREEN_LIGHT = (70, 200, 70)
FLAG_GOLD = (255, 215, 0)
FLAG_POLE = (120, 120, 130)

# --------------------------------------------------------- Entity sizes -----
PLAYER_WIDTH = 32
PLAYER_HEIGHT = 48
BIG_HEIGHT = 72
ENEMY_WIDTH = 32
ENEMY_HEIGHT = 32
COIN_SIZE = 20
MUSHROOM_SIZE = 30
BLOCK_SIZE = 40

# ------------------------------------------------------------ Gameplay ------
START_LIVES = 3
