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

## Run it

    pip install -r requirements.txt
    python main_v3.py      # or main.py / main_v2.py for the earlier versions

## Things I learned
- Vectors, Newton's gravity, and why a planet's own mass cancels out
- Why the orbit speed is `sqrt(GM / r)`, and why it has to point at right angles to the sun
- Updating velocity before position, or the orbit spirals
- Cancelling momentum so the whole system doesn't drift off-screen
- Perspective projection and draw order, without a 3D engine

See how-it-works.md for a walkthrough of the code.

## Next
Light bending around a black hole.