import pygame


# Default setup for Pygame
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True


while running:
    # Polling for events
    # pygame.QUIT is for user clicking the X to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # background colour
    screen.fill("black")

    # calling flip() to display changes on screen
    pygame.display.flip()

    # FPS limit set
    clock.tick(60)

    # Checking if the fps is actually 60
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")

pygame.quit()


