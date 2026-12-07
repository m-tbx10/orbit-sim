# Orbit Sim

Gravity simulations in Python + pygame, built one small step at a time.

![gravity well](v3-new.gif)

I saw a video thumbnail of planets orbiting a sun over a bending 3D grid and wanted to
build it myself. I didn't want to start with the hard version, so I split it into
versions that each had to *work* before I moved on.

## Versions

**v1: one planet, one sun** (`main.py`)
A planet orbiting a sun with a trail. Six tiny stages, from an empty window to a stable orbit.
The bug that got me: writing `vel = acc * dt` instead of `vel += acc * dt`. The planet fell
straight into the sun.

**v2: everything pulls on everything** (`main_v2.py`)
Refactored into a `Body` class, added a second planet, then made every body pull on every
other body (n-body gravity). The first attempt was chaos. Heavy planets close together kick
each other out of orbit within a minute. Lighter planets spread further apart fixed it.

**v3: the gravity well** (`main_v3.py`)
The thing I actually wanted. A fake 3D grid that sags around the sun, with the v2 physics
running on top of it. The 3D is one function: divide by distance. Planets go behind the sun
by drawing far things first (the painter's algorithm). v3.5 added a sun glow, a deeper well
and a six-planet system.

**v4: light bending around a black hole** (`main_v4.py`)
Light rays fly past a black hole and bend around it; the close ones get swallowed
and turn orange. It's the same gravity code as v1 with one twist: light can't speed up,
so after gravity pulls on it, I snap its speed back to C. Gravity only steers it.
v4.5 added a starfield, fading light streaks, a cheap glow (thick dim line under a
thin bright one) and staggered starts so the light arrives as a stream, not a wall.

![black hole](v4.gif)

## Run it

    pip install -r requirements.txt
    python main_v3.py      # or main.py / main_v2.py / main_v4.py

## Things I learned
- Vectors, Newton's gravity, and why a planet's own mass cancels out
- Why the orbit speed is `sqrt(GM / r)`, and why it has to point at right angles to the sun
- Updating velocity before position, or the orbit spirals
- Cancelling momentum so the whole system doesn't drift off-screen
- Perspective projection and draw order, without a 3D engine
- Light bending: same gravity, constant speed. Plus additive blending for glows

See how-it-works.md for a walkthrough of the code.

## Next
A 3D ray-traced black hole. Probably needs NumPy, will see.