# Game Configuration - BALANCED FOR COMBAT & STANDARD SCREENS
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
FPS = 60

# Grid Configuration - FITS ON SCREEN
GRID_SIZE = 15  # SMALLER for more encounters (was 20)
CELL_SIZE = 38
GRID_OFFSET_X = 420  # Room for log on left
GRID_OFFSET_Y = 120

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
PURPLE = (128, 0, 128)
WATER_BLUE = (176, 224, 230)
ISLAND_GREEN = (144, 238, 144)
GRID_LINE = (100, 149, 237)
BOARD_BG = (230, 245, 255)
LOG_BG = (40, 40, 40)
LOG_TEXT = (220, 220, 220)

# Ship Configuration - FASTER & MORE AGGRESSIVE
SHIP_STARTING_HEALTH = 80  # Lower health for quicker battles
SHIP_STARTING_AMMO = 6  # Limited ammo for tactical decisions
SHIP_SPEED = 3  # Faster movement to close distance quickly
SHIP_VISION_RADIUS = 7  # Balanced vision range

# Combat - BALANCED TACTICAL
FIRE_RANGE = 3  # Tactical range
FIRE_DAMAGE = 10  # Standard damage
AMMO_COST = 1
CRITICAL_HIT_CHANCE = 0.2  # Increased for more tactical impact

# Resources
AMMO_CRATE_BONUS = 3
REPAIR_KIT_BONUS = 20  # Reduced to match new damage values
RESOURCE_SPAWN_INTERVAL = 4
RESOURCE_LIFETIME = 12

# Mines - INVISIBLE THREAT
MIN_MINES = 8  # More mines
MAX_MINES = 12  # More mines
MINE_DAMAGE = 10

# Islands - FEWER for more combat (was 12-18)
MIN_ISLANDS = 4
MAX_ISLANDS = 10

# Game Rules
MAX_TURNS = 80  # Reduced for more decisive games
SURVIVAL_MODE_THRESHOLD = 20
LOW_HEALTH_THRESHOLD = 40
LOW_AMMO_THRESHOLD = 4  # Adjusted for more ammo
MEDIUM_HEALTH_THRESHOLD = 50

# Scoring
POINTS_DESTROY_ENEMY = 100
POINTS_HIT_ENEMY = 10
POINTS_AMMO_CRATE = 10
POINTS_REPAIR_KIT = 15
POINTS_MINE_PENALTY = -20

# Minimax
MINIMAX_DEPTH = 3

# Animation
ANIMATION_SPEED = 0.2
MOVEMENT_ANIMATION_SPEED = 0.25
PROJECTILE_SPEED = 25
EXPLOSION_DURATION = 15

# Log System
LOG_PANEL_WIDTH = 380
LOG_PANEL_HEIGHT = 650
LOG_MAX_VISIBLE = 28
LOG_FONT_SIZE = 14