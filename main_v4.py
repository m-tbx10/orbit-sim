"""
v4: light bending around a black hole
 
A bunch of light rays fly in from the left. Gravity bends them as they pass
the black hole. Close ones get pulled in and swallowed (they turn orange),
the rest swing past and keep going. When a ray leaves the screen or gets
eaten, it starts over, so the light never stops.
"""

import pygame
import random
from collections import deque


# --- Settings -----------------------------------------------------------------
 
WIDTH = 1280
HEIGHT = 720
FPS = 60
 
BH_POS = pygame.Vector2(WIDTH / 2, HEIGHT / 2)   # black hole sits dead centre
BH_RADIUS = 25                                   # black hole radius
C = 800              # speed of light (made up, pixels per second). was 300, felt too slow
GM = 25_000_000      # how hard the hole pulls. bumped this up along with C so the bend is still visibly present and smoother
 
TRAIL_LENGTH = 45    # trail length measured in pixel size (unsure what that means still)
TRAIL_WIDTH = 2
 
 
class Ray:
    def __init__(self, pos):
        self.start = pos.copy()                  # holds self.pos initial position, works with the reset() method shown later
        self.trail = deque(maxlen=TRAIL_LENGTH)  # each ray needs its OWN deque or they'd all share one trail
        self.reset()                             # sets everything else up, same as a fresh start
 
    def update(self, dt):
        # if ray gets eaten wait a second then reset.
        if self.captured:
            self.capture_timer += dt
            if self.capture_timer >= 0.5:
                self.reset()
            return
 
        direction_to_bh = BH_POS - self.pos
        distance = direction_to_bh.length()
 
        if distance > BH_RADIUS:
            # Same gravity as the orbit sim: a = GM / r^2, pointing at the hole.
            # (this check also saves normalize() from crashing on a zero vector)
            unit_direction = direction_to_bh.normalize()
            acceleration = unit_direction * (GM / distance ** 2)
 
            self.vel += acceleration * dt
            # light never speeds up or slows down so we mult with the C (speed of light) constant above
            self.vel.scale_to_length(C)
            self.pos += self.vel * dt
            self.trail.append(self.pos.copy())   # .copy() or every trail point ends up being the same vector
        else:
            self.captured = True
 
        # If off the screen in both axis' call reset() method
        if self.pos.x > WIDTH or self.pos.y > HEIGHT or self.pos.x < -650 or self.pos.y < 0:
            self.reset()
 
    def show(self, screen):
        points = list(self.trail)
        n = len(points)
        if n >= 2:
            # Draw the trail one segment at a time so each bit can have
            # its own brightness: old end fades to black, new end is full bright.
            for i in range(n - 1):
                t = i / (n - 1)   # 0 at the tail (dark) ... 1 at the head (bright)
                if self.captured:
                    # Multiplying by t will give the colour a brightness value
                    halo = (int(90 * t), int(45 * t), 0)
                    core = (int(255 * t), int(170 * t), int(60 * t))
                else:
                    halo = (int(60 * t), int(50 * t), int(15 * t))
                    core = (int(255 * t), int(245 * t), int(200 * t))
                # Fat dim line under a thin bright one gives a small glow
                pygame.draw.line(screen, halo, points[i], points[i + 1], 4)
                pygame.draw.line(screen, core, points[i], points[i + 1], 2)
 
    def reset(self):
        self.pos = self.start.copy()
        self.vel = pygame.Vector2(C, 0)
        self.trail.clear()
        self.captured = False
        self.capture_timer = 0.0
 
 
def make_glow(radius, colour, layers=20, spread=3):
    """The orange haze around the hole. Built once, stamped every frame.
 
    Circles from big + dark on the outside to small + bright in the middle.
    It gets stamped with BLEND_RGB_ADD, which adds light instead of painting
    over stuff, so black does nothing and orange makes things glow.
    spread = how far out the glow reaches (x the hole's radius).
    """
    size = int(radius * spread * 2)
    glow = pygame.Surface((size, size))
    for i in range(layers):
        t = i / (layers - 1)                     # 0 = outer ring ... 1 = centre
        r = int(radius * (spread - (spread - 1) * t))
        b = t ** 2                               # squared so it gets bright fast near the middle
        pygame.draw.circle(glow, (int(colour[0] * b), int(colour[1] * b), int(colour[2] * b)),
                           (size // 2, size // 2), r)
    return glow
 
bh_glow = make_glow(int(BH_RADIUS), (255, 120, 20))
 
 
# --- Scene ----------------------------------------------------------------
 
# 200 random dim dots. Made once so they don't flicker around every frame.
stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(200)]
 
# 40 rays stacked down the left side. Each one starts a random distance
# off-screen so they arrive at different times.
rays = [Ray(pygame.Vector2(-random.randint(0, 600), 40 + i * 16)) for i in range(40)]
 
# Separate layer just for the light, so it can be ADDED onto the screen. Used to make
# overlapping rays brighter
light = pygame.Surface((WIDTH, HEIGHT))
 
 
# --- Setup ------------------------------------------------------------------------
 
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.FULLSCREEN)
clock = pygame.time.Clock()
running = True
 
 
# --- Main loop ---------------------------------------------------------------------
 
while running:
    for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            if event.type == pygame.QUIT:
                running = False
 
    dt = clock.tick(FPS) / 1000   # seconds since last frame, keeps speed the same on any PC
 
    # Background + stars
    screen.fill("black")
    for star in stars:
        pygame.draw.circle(screen, (90, 90, 110), star, 1)
 
    # Moving the rays 
    for ray in rays:
        ray.update(dt)
 
    # Then drawing them on the scene. Wiping the light scene so old trails disappear.
    light.fill("black")
    for ray in rays:
        ray.show(light)
    screen.blit(light, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
 
    # Black hole goes last so it sits on top of everything.
    # Order: glow -> black circle (covers the glow's bright middle) -> orange ring
    screen.blit(bh_glow, bh_glow.get_rect(center=BH_POS), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.circle(screen, "black", BH_POS, BH_RADIUS)
    pygame.draw.circle(screen, "orange", BH_POS, BH_RADIUS, 2)
 
    pygame.display.flip()
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")
 