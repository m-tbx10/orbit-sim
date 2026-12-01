import pygame

# Default setup for Pygame
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

# Variables to hold positions for the planets
sun_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)

planet_pos = sun_pos + pygame.Vector2(200, 0)

# Assigning the planet a velocity 
planet_vel = pygame.Vector2(0, -150)


while running:
    # Polling for events
    # pygame.QUIT is for user clicking the X to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Getting time since last frame in seconds
    dt = clock.tick(60) / 1000

    # background colour
    screen.fill("black")

    # drawing the sun
    pygame.draw.circle(screen, "orange", sun_pos, 60)

    # giving planet velocity
    planet_pos += planet_vel * dt

    # drawing the planet
    pygame.draw.circle(screen, "green", planet_pos, 30)


    # calling flip() to display changes on screen
    pygame.display.flip()


    # Checking if the fps is actually 60
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()


