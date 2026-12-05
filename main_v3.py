import pygame

# Constants 
FOCAL = 600
WIDTH = 1280
HEIGHT = 720
FPS = 60

GRID_SIZE = 21
SPACING = 100
SUN_X = 0
SUN_Z = 1300

SAG = 80000
SOFT = 400


def project(coordinates):
    x, y, z = coordinates
    sx = WIDTH/2 + x * FOCAL / z
    sy = HEIGHT/2 + y * FOCAL / z

    return pygame.Vector2(sx, sy)

grid = []


for row in range(0, GRID_SIZE):
    z = 300 + row * SPACING
    row_points = []
    grid.append(row_points)
    for col in range(0, GRID_SIZE):
        x = -1000 + col * SPACING
        d = ((x - SUN_X)** 2 + (z - SUN_Z)** 2) ** 0.5
        y = 200 + SAG / (d + SOFT)
        row_points.append((x, y, z))

# --- Setup ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True


while running:
    # Polling for events
    # pygame.QUIT is for user clicking the X to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Getting time since last frame in seconds
    dt = clock.tick(FPS) / 1000

    screen.fill("black")
    
    screen_grid = []

    for row in range(0, GRID_SIZE):
        row_points = []
        screen_grid.append(row_points)
        for col in range(0, GRID_SIZE):
            row_points.append(project(grid[row][col]))

    for row in range(0, GRID_SIZE):
        for col in range(0, GRID_SIZE):
            if col < GRID_SIZE - 1:
                pygame.draw.line(screen, "dimgray", screen_grid[row][col], screen_grid[row][col + 1])
            if row < GRID_SIZE - 1:
                pygame.draw.line(screen, "dimgray", screen_grid[row][col], screen_grid[row + 1][col])
            
    


    pygame.display.flip()
    
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()