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


# Default setup for Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True


# Variables to hold positions for the planets
sun_pos = pygame.Vector2(WIDTH / 2, HEIGHT / 2)

planet_pos = sun_pos + pygame.Vector2(200, 0)


# GM constant in acceleration formula (can change later)
GM = 4000000

# Grabbing initial distance from planet to sun 
starting_distance = (sun_pos - planet_pos).length()

# Working out the speed using the formula v = sqrt(GM / r [starting distance])
speed = (GM / starting_distance) ** 0.5

# Updated planet velocity to use speed instead of a random number
planet_vel = pygame.Vector2(0, -speed)

# Used deque container for trail
trail = deque(maxlen=TRAIL_LENGTH)


while running:
    # Polling for events
    # pygame.QUIT is for user clicking the X to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Getting time since last frame in seconds
    dt = clock.tick(FPS) / 1000

    # Vector variable that points from the planet to the sun every frame
    direction_to_sun = sun_pos - planet_pos

    # Distance (r) which is the length of that vector
    distance = direction_to_sun.length()

    # The same vector at length 1 that only gives direction, no regards to strength
    unit_direction = direction_to_sun.normalize()

    # a = GM / r**2 
    acceleration = unit_direction * (GM / (distance ** 2))

    # Updating velocity to add acceleration
    planet_vel += acceleration * dt
        
    # Moving the planet
    planet_pos += planet_vel * dt

    # Planet pos appended to list every frame
    trail.append(planet_pos.copy())
        
    # background colour
    screen.fill("black")

    # drawing the sun
    pygame.draw.circle(screen, "orange", sun_pos, SUN_RADIUS)

    # drawing the trailing line behind planet
    if len(trail) >= 2:
        pygame.draw.lines(screen, "gray40", False, list(trail), TRAIL_WIDTH)

    # drawing the planet
    pygame.draw.circle(screen, "green", planet_pos, PLANET_RADIUS)

    # calling flip() to display changes on screen
    pygame.display.flip()

    # Checking if the fps is actually 60
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()


