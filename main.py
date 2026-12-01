import pygame

# Default setup for Pygame
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True



# Variables to hold positions for the planets
sun_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)

planet_pos = sun_pos + pygame.Vector2(200, 0)



# GM constant in acceleration formula (can change later)
GM = 4000000

# Grabbing initial distance from planet to sun 
starting_distance = (sun_pos - planet_pos).length()

# Working out the speed using the formula v = sqrt(GM / r [starting distance])
speed = (GM / starting_distance) ** 0.5

# Updated planet velocity to use speed instead of a random number
planet_vel = pygame.Vector2(0, -speed)


trail = []



while running:
    # Polling for events
    # pygame.QUIT is for user clicking the X to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Getting time since last frame in seconds
    dt = clock.tick(60) / 1000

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

    trail.append(planet_pos.copy())

    if len(trail) > 300:
        trail.pop(0)

    # background colour
    screen.fill("black")

    # drawing the sun
    pygame.draw.circle(screen, "orange", sun_pos, 60)

    # drawing the trailing line behind planet
    if len(trail) >= 2:
        pygame.draw.lines(screen, "red", False, trail, 1)

    # drawing the planet
    pygame.draw.circle(screen, "green", planet_pos, 30)

    # calling flip() to display changes on screen
    pygame.display.flip()


    # Checking if the fps is actually 60
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()


