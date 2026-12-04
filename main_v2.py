import pygame
from collections import deque

# --- Constants ---
WIDTH, HEIGHT = 1280, 720
FPS = 60

SUN_RADIUS = 60
TRAIL_LENGTH = 100
TRAIL_WIDTH = 2

G = 1
SUN_MASS = 4_000_000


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
        pygame.draw.circle(screen, self.colour, self.pos, self.radius)

def make_planet(orbit_radius, radius, colour, mass):
    planet_pos = sun_pos + pygame.Vector2(orbit_radius, 0)

    # Circular orbit speed: v = sqrt(GM / r), at right angles to the sun
    planet_speed = (G * SUN_MASS / orbit_radius) ** 0.5

    return Body(planet_pos, pygame.Vector2(0, -planet_speed), mass, radius, colour)

# --- Setup ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()


sun_pos = pygame.Vector2(WIDTH / 2, HEIGHT / 2)

sun = Body(sun_pos, pygame.Vector2(0, 0), SUN_MASS, SUN_RADIUS, "orange")
planet_1 = make_planet(150, 15, "green", 2_000)
planet_2 = make_planet(320, 25, "yellow", 5_000)
bodies = [sun, planet_1, planet_2]

total_momentum = pygame.Vector2(0, 0)

for body in bodies:
    if body is sun: continue
    total_momentum += body.mass * body.vel

sun.vel = -total_momentum / SUN_MASS

# --- Main loop ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    dt = clock.tick(FPS) / 1000

    # --- Physics ---
    # Gravity: a = GM / r², pointing at each body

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
        body.trail.append(body.pos.copy())
        body.acc *= 0
            

    # --- Drawing ---
    screen.fill("black")
    for body in bodies:
        body.show(screen)
    pygame.display.flip()

    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()