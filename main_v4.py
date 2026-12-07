import pygame
from collections import deque


# Constants

WIDTH = 1280
HEIGHT = 720
FPS = 60

BH_POS = pygame.Vector2(WIDTH / 2, HEIGHT / 2)
BH_RADIUS = 25
C = 300
GM = 1_000_000

TRAIL_LENGTH = 200
TRAIL_WIDTH = 2

class Ray:
    def __init__(self, pos):
        self.start = pos.copy()
        self.trail = deque(maxlen=TRAIL_LENGTH)
        self.reset()

    def update(self, dt):

        if self.captured:
            self.capture_timer += dt
            if self.capture_timer >= 0.5:
                self.reset()
            return

        direction_to_bh = BH_POS - self.pos
        distance = direction_to_bh.length()
            
        if distance > BH_RADIUS:
            unit_direction = direction_to_bh.normalize()
    
            acceleration = unit_direction * (GM / distance ** 2)
    
            self.vel += acceleration * dt
            self.vel.scale_to_length(C)
            self.pos += self.vel * dt
            self.trail.append(self.pos.copy())
        else:
            self.captured = True

        if self.pos.x > WIDTH or self.pos.y > HEIGHT or self.pos.x < 0 or self.pos.y < 0:
            self.reset()

    def show(self, screen):
        if len(self.trail) >= 2:
            color = "orange" if self.captured else (120, 190, 255)
            pygame.draw.lines(screen, color, False, list(self.trail), TRAIL_WIDTH)

    def reset(self):
        self.pos = self.start.copy()
        self.vel = pygame.Vector2(C, 0)
        self.trail.clear()
        self.captured = False
        self.capture_timer = 0.0
             


def make_glow(radius, colour, layers=20, spread=1.5):
    """Build the black hole's glow once, as a picture we stamp on every frame.
 
    It's a black square with circles painted from big and dark (outside) to
    small and bright (centre). We stamp it with BLEND_RGB_ADD, which ADDS its
    colours to whatever is underneath: black adds nothing, orange brightens.
    That's why it looks like light shining on the grid rather than a sticker.
 
    spread = how far the glow reaches, as a multiple of the black hole's radius.
    """
    size = int(radius * spread * 2)
    glow = pygame.Surface((size, size))            # no alpha needed: black = "add nothing"
    for i in range(layers):
        t = i / (layers - 1)                       # 0 = outer ring ... 1 = centre
        r = int(radius * (spread - (spread - 1) * t))
        b = t ** 2                                 # squaring makes it brighten FAST near the middle
        pygame.draw.circle(glow, (int(colour[0] * b), int(colour[1] * b), int(colour[2] * b)),
                           (size // 2, size // 2), r)
    return glow

bh_glow = make_glow(int(BH_RADIUS), (255, 150, 30))

rays = [Ray(pygame.Vector2(0, 40 + i * 16)) for i in range(40)]

# pygame initialization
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

    for ray in rays:
        ray.update(dt)

    for ray in rays: 
        ray.show(screen)
    

    screen.blit(bh_glow, bh_glow.get_rect(center=BH_POS), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.circle(screen, "black", BH_POS, BH_RADIUS)
    pygame.draw.circle(screen, "orange", BH_POS, BH_RADIUS, 2)


    pygame.display.flip()
    
    
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")
