import pygame
from collections import deque

# Constants 
FOCAL = 600
WIDTH = 1280
HEIGHT = 720
FPS = 60

GRID_SIZE = 21
SPACING = 100
SAG = 20000
SOFT = 150

SUN_X = 0
SUN_Z = 1300
SUN_MASS = 4_000_000
SUN_RADIUS = 150

TRAIL_LENGTH = 100
TRAIL_WIDTH = 2
G = 1



class Body:
    def __init__(self, pos, vel, mass, radius, colour):
        self.pos = pos
        self.vel = vel
        self.mass = mass
        self.radius = radius
        self.colour = colour
        self.trail = deque(maxlen=TRAIL_LENGTH)
        self.acc = pygame.Vector2(0,0)

    def show(self, screen):
        if len(self.trail) >= 2:
            pygame.draw.lines(screen, "gray40", False, list(self.trail), TRAIL_WIDTH)
        pygame.draw.circle(screen, self.colour, project((self.pos.x, surface_y(self.pos.x, self.pos.y) - self.radius, self.pos.y)), int(self.radius * FOCAL / self.pos.y))


def make_planet(orbit_radius, radius, colour, mass):
    planet_pos = sun_pos + pygame.Vector2(orbit_radius, 0)

    # Circular orbit speed: v = sqrt(GM / r), at right angles to the sun
    planet_speed = (G * SUN_MASS / orbit_radius) ** 0.5

    return Body(planet_pos, pygame.Vector2(0, -planet_speed), mass, radius, colour)


def project(coordinates):
    x, y, z = coordinates
    sx = WIDTH/2 + x * FOCAL / z
    sy = HEIGHT/2 + y * FOCAL / z

    return pygame.Vector2(sx, sy)

def surface_y(x, z):
    d = ((x - SUN_X)** 2 + (z - SUN_Z)** 2) ** 0.5
    y = 200 + SAG / (d + SOFT)
    return y


grid = []


for row in range(0, GRID_SIZE):
    z = 300 + row * SPACING
    row_points = []
    grid.append(row_points)
    for col in range(0, GRID_SIZE):
        x = -1000 + col * SPACING
        y = surface_y(x, z)
        row_points.append((x, y, z))

sun_pos = pygame.Vector2(SUN_X, SUN_Z)

sun = Body(sun_pos, pygame.Vector2(0, 0), SUN_MASS, SUN_RADIUS, "orange")
planet_1 = make_planet(150, 40, "green", 2_000)
planet_2 = make_planet(320, 60, "yellow", 5_000)
bodies = [sun, planet_1, planet_2]

total_momentum = pygame.Vector2(0, 0)

for body in bodies:
    if body is sun: continue
    total_momentum += body.mass * body.vel

sun.vel = -total_momentum / SUN_MASS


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
            
    for body in bodies:
            for other in bodies:
                if other is body: continue
                direction = other.pos - body.pos
                distance = direction.length()
                acceleration = direction.normalize() * (G * other.mass / distance ** 2)
    
                body.acc += acceleration
    
    for body in bodies:
        body.vel += body.acc * dt
        body.pos += body.vel * dt
        body.trail.append(project((body.pos.x, surface_y(body.pos.x, body.pos.y) - body.radius, body.pos.y)))
        body.acc *= 0

    
    for body in sorted(bodies, key=lambda b: b.pos.y, reverse=True):
        body.show(screen)
    pygame.display.flip()
    
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()