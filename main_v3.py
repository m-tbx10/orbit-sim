import pygame
from collections import deque

# Constants 
FOCAL = 600
WIDTH = 1280
HEIGHT = 720
FPS = 60

GRID_SIZE = 21
SPACING = 100
SAG = 90000
SOFT = 500
FLOOR_Y = 200

SUN_X = 0
SUN_Z = 1300
SUN_MASS = 4_000_000
SUN_RADIUS = 100
SUN_LIFT = 1.5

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

    def show_trail(self, screen):
        if len(self.trail) >= 2:
            pygame.draw.lines(screen, "gray40", False, list(self.trail), TRAIL_WIDTH)

    def show(self, screen):
        lift = self.radius * SUN_LIFT if self is sun else self.radius
        centre = project((self.pos.x, surface_y(self.pos.x, self.pos.y) - lift, self.pos.y))
        screen_r = int(self.radius * FOCAL / self.pos.y)
        pygame.draw.circle(screen, self.colour, centre, screen_r)
        if self is sun:
            pygame.draw.circle(screen, (255, 235, 150), centre, int(screen_r * 0.7))
            


def make_planet(orbit_radius, radius, colour, mass, angle=0):
    offset = pygame.Vector2(orbit_radius, 0).rotate(angle)      # position around the sun
    planet_pos = sun_pos + offset
    speed = (G * SUN_MASS / orbit_radius) ** 0.5
    vel = pygame.Vector2(0, -speed).rotate(angle)               # still at right angles to the sun
    return Body(planet_pos, vel, mass, radius, colour)

def make_glow(radius, colour, layers=20, spread=1.4):
    size = int(radius * spread * 2)
    glow = pygame.Surface((size, size))            # plain black surface, no alpha
    for i in range(layers):
        t = i / (layers - 1)                       # 0 = outer edge, 1 = centre
        r = int(radius * (spread - (spread - 1) * t))
        b = t ** 2                                 # brightness ramps up fast toward the centre
        pygame.draw.circle(glow, (int(colour[0] * b), int(colour[1] * b), int(colour[2] * b)),
                           (size // 2, size // 2), r)
    return glow

sun_glow = make_glow(int(SUN_RADIUS * FOCAL / SUN_Z), (255, 150, 30))


def project(coordinates):
    x, y, z = coordinates
    sx = WIDTH/2 + x * FOCAL / z
    sy = HEIGHT/2 + y * FOCAL / z

    return pygame.Vector2(sx, sy)

def surface_y(x, z):
    d = ((x - SUN_X)** 2 + (z - SUN_Z)** 2) ** 0.5
    y = FLOOR_Y + SAG / (d + SOFT)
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
mercury = make_planet(220, 14, (180, 170, 160), 300,   angle=0)
venus   = make_planet(330, 22, (230, 190, 120), 1_500, angle=140)
earth   = make_planet(450, 24, (80, 160, 255),  2_000, angle=250)
mars    = make_planet(570, 18, (220, 90, 60),   800,   angle=60)
jupiter = make_planet(760, 45, (210, 170, 130), 8_000, angle=200)
neptune = make_planet(900, 32, (90, 120, 255),  3_000, angle=320)

bodies = [sun, mercury, venus, earth, mars, jupiter, neptune]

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
                pygame.draw.line(screen, (60, 90, 140), screen_grid[row][col], screen_grid[row][col + 1])
            if row < GRID_SIZE - 1:
                pygame.draw.line(screen, (60, 90, 140), screen_grid[row][col], screen_grid[row + 1][col])
            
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

    for body in bodies:              
        body.show_trail(screen)
    
    for body in sorted(bodies, key=lambda b: b.pos.y, reverse=True):
        if body is sun:
            centre = project((sun.pos.x, surface_y(sun.pos.x, sun.pos.y) - SUN_RADIUS * SUN_LIFT, sun.pos.y))
            screen.blit(sun_glow, sun_glow.get_rect(center=centre), special_flags=pygame.BLEND_RGB_ADD)        
        body.show(screen)
    pygame.display.flip()
    
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()