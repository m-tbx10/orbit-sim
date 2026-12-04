import pygame
from collections import deque

# Constants

WIDTH = 1280
HEIGHT = 720
FPS = 60
SUN_RADIUS = 60
PLANET_RADIUS = 15
TRAIL_LENGTH = 100
TRAIL_WIDTH = 2
G = 1
SUN_MASS = 4000000


# Default setup for Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True


class Body:
    def __init__(self, pos, vel, mass, radius, colour):
        self.pos = pos
        self.vel = vel
        self.mass = mass
        self.radius = radius
        self.colour = colour
        self.trail = deque(maxlen=TRAIL_LENGTH) 

    def show(self, screen):
        if len(self.trail) >= 2:
                pygame.draw.lines(screen, "gray40", False, list(self.trail), TRAIL_WIDTH)
        pygame.draw.circle(screen, self.colour, self.pos, self.radius)






# Variables to hold positions for the planets
sun_pos = pygame.Vector2(WIDTH / 2, HEIGHT / 2)

planet_pos = sun_pos + pygame.Vector2(200, 0)




# Grabbing initial distance from planet to sun 
starting_distance = (sun_pos - planet_pos).length()

# Working out the speed using the formula v = sqrt(GM / r [starting distance])
speed = (G * SUN_MASS / starting_distance) ** 0.5

# Updated planet velocity to use speed instead of a random number
planet_vel = pygame.Vector2(0, -speed)

# initializing object
sun = Body(pos=sun_pos, vel=pygame.Vector2(0, 0), mass=SUN_MASS, radius=SUN_RADIUS, colour="orange")
planet = Body(pos=planet_pos, vel=planet_vel, mass=1, radius=PLANET_RADIUS, colour="green")
bodies = [sun, planet]


while running:
    # Polling for events
    # pygame.QUIT is for user clicking the X to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Getting time since last frame in seconds
    dt = clock.tick(FPS) / 1000

    # --- in the loop ---
    # TODO: your v1 gravity lines, but using planet.pos, planet.vel, G * sun.mass
    # TODO: planet.trail.append(...)
    # TODO: for body in bodies: body.show(screen)

    # Vector variable that points from the planet to the sun every frame
    direction_to_sun = sun.pos - planet.pos

    # Distance (r) which is the length of that vector
    distance = direction_to_sun.length()

    # The same vector at length 1 that only gives direction, no regards to strength
    unit_direction = direction_to_sun.normalize()

    # a = GM / r**2 
    acceleration = unit_direction * (G * sun.mass / (distance ** 2))

    # Updating velocity to add acceleration
    planet.vel += acceleration * dt
        
    # Moving the planet
    planet.pos += planet.vel * dt

    # Planet pos appended to list every frame
    planet.trail.append(planet.pos.copy())
        
    # background colour
    screen.fill("black")

    for body in bodies:
         body.show(screen)

    # calling flip() to display changes on screen
    pygame.display.flip()

    # Checking if the fps is actually 60
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()


