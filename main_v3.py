import pygame
from collections import deque

# =============================================================================
# CONSTANTS: all the knobs live up here, so tweaking never means hunting.
# =============================================================================
 
# Camera / window
FOCAL = 600          # "zoom" of the camera. Bigger = more zoomed in, less perspective.
WIDTH = 1280
HEIGHT = 720
FPS = 60
 
# The grid floor and its gravity well
GRID_SIZE = 21       # total grid size 21x21
SPACING = 100        # distance between each point on a grid
SAG = 90000          # depth of the gravity well
SOFT = 500           # used for stopping divide-by-zero and to smooth out the bottom of the well
FLOOR_Y = 200        # how far the floor is from the camera
 
# The sun
SUN_X = 0            # sun starts in the middle of the grid, left to right...
SUN_Z = 1300         # ...and in the middle, near to far (300 + 10 rows * 100)
SUN_MASS = 4_000_000
SUN_RADIUS = 100
SUN_LIFT = 1.5       # how far the sun is lifted from the bottom of the well * by radius
 
# Trails and gravity
TRAIL_LENGTH = 100   # how many past positions each planet remembers
TRAIL_WIDTH = 2
G = 1                # made-up gravity constant
 
 
# =============================================================================
# BODY: anything that has mass and moves: the sun and every planet.
# =============================================================================
 
class Body:
    def __init__(self, pos, vel, mass, radius, colour):
        self.pos = pos           # 2D position on the "table" (x = left/right, y = near/far)
        self.vel = vel           # 2D velocity, in units per second
        self.mass = mass
        self.radius = radius     # size in WORLD units (the screen size depends on distance)
        self.colour = colour

        # deque with maxlen = a list that automatically drops its oldest item
        # when full, which is perfect for a trail of fixed length.
        self.trail = deque(maxlen=TRAIL_LENGTH)
        # Total pull from everyone else THIS frame. Added up, used, then reset to 0.
        self.acc = pygame.Vector2(0, 0)
 
    def show_trail(self, screen):
        # Trails are drawn in their own pass BEFORE any body, so a trail never
        # suddenly pops in front of the sun. (Trail points are already screen points.)
        if len(self.trail) >= 2:   # draw.lines needs at least 2 points
            pygame.draw.lines(screen, "gray40", False, list(self.trail), TRAIL_WIDTH)
 
    def show(self, screen):
        # Lift the body so it sits ON the surface instead of half-sunk into it.
        # The sun floats a bit higher (SUN_LIFT) so it doesn't hide the well.
        lift = self.radius * SUN_LIFT if self is sun else self.radius
 
        # Our 2D sim position becomes a 3D point:
        #   x      -> x (left/right)
        #   height -> the funnel's surface at this spot, minus the lift (up is NEGATIVE y)
        #   pos.y  -> z (distance into the screen)
        centre = project((self.pos.x, surface_y(self.pos.x, self.pos.y) - lift, self.pos.y))
        # Perspective for size too: twice as far away = half as big on screen.
        screen_r = int(self.radius * FOCAL / self.pos.y)
 
        pygame.draw.circle(screen, self.colour, centre, screen_r)
        if self is sun:
            # A pale yellow "hot core" makes the sun look bright instead of flat orange.
            pygame.draw.circle(screen, (255, 235, 150), centre, int(screen_r * 0.7))
        else:
            # Find which way the sun is, so the light spot faces it
            sun_centre = project((sun.pos.x, surface_y(sun.pos.x, sun.pos.y) - SUN_RADIUS * SUN_LIFT, sun.pos.y))
            to_sun = sun_centre - centre
            if to_sun.length() > 0:
                to_sun = to_sun.normalize()
            spot = centre + to_sun * screen_r * 0.3

            # Soft light spot: 3 circles, big and faint -> small and bright
            pygame.draw.circle(screen, lighten(self.colour, 0.15), spot, int(screen_r * 0.7))
            pygame.draw.circle(screen, lighten(self.colour, 0.25), spot, int(screen_r * 0.5))
            pygame.draw.circle(screen, lighten(self.colour, 0.35), spot, int(screen_r * 0.3))
 
 
# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
 
def make_planet(orbit_radius, radius, colour, mass, angle=0):
    """Make a planet on a perfect circular orbit around the sun.
 
    angle (degrees) is where around the sun it starts, so planets don't all
    begin lined up in a row.
    """
    # Start orbit_radius away from the sun, rotated round to the chosen angle.
    offset = pygame.Vector2(orbit_radius, 0).rotate(angle)
    planet_pos = sun_pos + offset
 
    # Circular orbit speed comes from setting gravity = the pull a circle needs:
    #   GM / r^2 = v^2 / r   ->   v = sqrt(GM / r)
    # Closer planets go faster, which is Kepler's law, for free.
    speed = (G * SUN_MASS / orbit_radius) ** 0.5
 
    # The velocity must be at RIGHT ANGLES to the line to the sun, or the orbit
    # turns into an oval. (0, -speed) is at right angles to (r, 0); rotating BOTH
    # by the same angle keeps them at right angles.
    vel = pygame.Vector2(0, -speed).rotate(angle)
    return Body(planet_pos, vel, mass, radius, colour)
 
 
def make_glow(radius, colour, layers=20, spread=1.4):
    """Build the sun's glow once, as a picture we stamp on every frame.
 
    It's a black square with circles painted from big and dark (outside) to
    small and bright (centre). We stamp it with BLEND_RGB_ADD, which ADDS its
    colours to whatever is underneath: black adds nothing, orange brightens.
    That's why it looks like light shining on the grid rather than a sticker.
 
    spread = how far the glow reaches, as a multiple of the sun's radius.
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
 
# The glow is built at the sun's ON-SCREEN size (world radius shrunk by distance).
sun_glow = make_glow(int(SUN_RADIUS * FOCAL / SUN_Z), (255, 150, 30))

def lighten(colour, amount):
    """Move a colour toward white. amount 0 = no change, 1 = pure white."""
    r, g, b = colour
    return (int(r + (255 - r) * amount),
            int(g + (255 - g) * amount),
            int(b + (255 - b) * amount))
 
def project(coordinates):
    """Turn a 3D world point (x, y, z) into a 2D screen point.
 
    This one function make up the 3D. Things further away (bigger z) shrink toward
    the centre of the screen. Dividing by z does exactly that.
    Adding WIDTH/2 and HEIGHT/2 moves (0, 0) from the top-left corner to the middle.
    """
    x, y, z = coordinates
    sx = WIDTH / 2 + x * FOCAL / z
    sy = HEIGHT / 2 + y * FOCAL / z
    return pygame.Vector2(sx, sy)
 
 
def surface_y(x, z):
    """Height of the gravity well at floor position (x, z).
 
    Flat floor at FLOOR_Y, pushed DOWN (positive y = down) more the closer you
    are to the sun's starting spot. SAG / (d + SOFT) is big near the sun and
    fades to nearly nothing far away, which gives the funnel shape.
    Note: the well stays where the sun STARTED; it doesn't follow the sun's wobble.
    """
    d = ((x - SUN_X) ** 2 + (z - SUN_Z) ** 2) ** 0.5   # flat distance to the sun (Pythagoras)
    y = FLOOR_Y + SAG / (d + SOFT)
    return y
 
 
# =============================================================================
# BUILD THE WORLD
# =============================================================================
 
# The grid: GRID_SIZE rows, each a list of GRID_SIZE 3D points, so grid[row][col].
# Rows go AWAY from the camera (z), columns go left to right (x).
grid = []
for row in range(0, GRID_SIZE):
    z = 300 + row * SPACING          # start 300 in front of the camera
    row_points = []
    grid.append(row_points)
    for col in range(0, GRID_SIZE):
        x = -1000 + col * SPACING    # from 1000 left to 1000 right
        y = surface_y(x, z)          # sag this point into the funnel
        row_points.append((x, y, z))
 
sun_pos = pygame.Vector2(SUN_X, SUN_Z)
 
sun = Body(sun_pos, pygame.Vector2(0, 0), SUN_MASS, SUN_RADIUS, "orange")

mercury = make_planet(orbit_radius=220, radius=14, colour=(180, 170, 160), mass=300, angle=0)
venus   = make_planet(330, 22, (230, 190, 120), 1_500, angle=140)
earth   = make_planet(450, 24, (80, 160, 255),  2_000, angle=250)
mars    = make_planet(570, 18, (220, 90, 60),   800,   angle=60)
jupiter = make_planet(760, 45, (210, 170, 130), 8_000, angle=200)
neptune = make_planet(900, 32, (90, 120, 255),  3_000, angle=320)
 
bodies = [sun, mercury, venus, earth, mars, jupiter, neptune]
 
# Stop the whole system drifting off-screen.
# Momentum = mass * velocity. The planets' momenta don't add up to zero, so the
# system as a whole would slowly slide away. We give the sun the exact opposite
# momentum, so the total is zero and the centre of mass stays put.
total_momentum = pygame.Vector2(0, 0)
for body in bodies:
    if body is sun:
        continue
    total_momentum += body.mass * body.vel
sun.vel = -total_momentum / SUN_MASS
 
 
# =============================================================================
# SETUP
# =============================================================================
 
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.FULLSCREEN)
clock = pygame.time.Clock()
running = True
 
 
# =============================================================================
# MAIN LOOP: runs ~60 times a second: events -> draw grid -> physics -> draw bodies
# =============================================================================
 
while running:
    
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
        if event.type == pygame.QUIT:
            running = False
 
    # dt = seconds since the last frame (about 0.0167). Multiplying by dt makes
    # speeds "per second" instead of "per frame", so it runs the same on any PC.
    dt = clock.tick(FPS) / 1000
 
    screen.fill("black")
 
    # --- Grid -----------------------------------------------------------------
    # Turn every 3D grid point into a 2D screen point calling the project helper function
    screen_grid = []
    for row in range(0, GRID_SIZE):
        row_points = []
        screen_grid.append(row_points)
        for col in range(0, GRID_SIZE):
            row_points.append(project(grid[row][col]))
 
    # ...then join each point to its right neighbour and the one behind it.
    # The checks skip the last column/row, which have no neighbour
    for row in range(0, GRID_SIZE):
        for col in range(0, GRID_SIZE):
            if col < GRID_SIZE - 1:
                pygame.draw.line(screen, (60, 90, 140), screen_grid[row][col], screen_grid[row][col + 1])
            if row < GRID_SIZE - 1:
                pygame.draw.line(screen, (60, 90, 140), screen_grid[row][col], screen_grid[row + 1][col])
 
    # --- Physics, pass 1: add up every pull ----------------------------------------
    # Every body feels every other body: a = G * M / r^2, pointing at the other body.
    # We ONLY do calculations here. If we moved bodies as we went,
    # later bodies would feel the NEW positions of earlier ones, which is wrong bro.
    for body in bodies:
        for other in bodies:
            if other is body:
                continue                                # you don't pull on yourself
            direction = other.pos - body.pos            # arrow pointing at the other body
            distance = direction.length()               # "r"
            # normalize() = same direction, length 1, then scaled by gravity's strength
            acceleration = direction.normalize() * (G * other.mass / distance ** 2)
            body.acc += acceleration                    # accumulate pulls from everyone
 
    # --- Physics, pass 2: move everyone ----------------------------------------------
    # Order matters: velocity comes first, then position
    for body in bodies:
        body.vel += body.acc * dt
        body.pos += body.vel * dt
        # Remember where we were on screen, so the trail follows the surface.
        body.trail.append(project((body.pos.x, surface_y(body.pos.x, body.pos.y) - body.radius, body.pos.y)))
        body.acc *= 0          # dont forget resetting the acceleration else it accumulates
 
    # --- Drawing ------------------------------------------------------------------
    # All trails first, so they always sit underneath the bodies.
    for body in bodies:
        body.show_trail(screen)
 
    # Painter's algorithm: pygame has no idea what's "behind" anything, so it just
    # paints in order. Draw the FARTHEST bodies first (biggest z = pos.y) and the
    # nearest last, so near things cover far things. That's how planets
    # disappear behind the sun.
    for body in sorted(bodies, key=lambda b: b.pos.y, reverse=True):
        if body is sun:
            # Glow goes down right before the sun, at the same lifted position.
            centre = project((sun.pos.x, surface_y(sun.pos.x, sun.pos.y) - SUN_RADIUS * SUN_LIFT, sun.pos.y))
            screen.blit(sun_glow, sun_glow.get_rect(center=centre), special_flags=pygame.BLEND_RGB_ADD)
        body.show(screen)
 
    pygame.display.flip()      # show the finished frame
    pygame.display.set_caption(f"FPS: {clock.get_fps():.1f}")
 
pygame.quit()