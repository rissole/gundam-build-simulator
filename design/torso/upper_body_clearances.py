#!/usr/bin/env python3
"""Clearance checks behind upper-body-interfaces.md. Plain Python, metres.

    python3 design/torso/upper_body_clearances.py          # checks
    python3 design/torso/upper_body_clearances.py --svg    # redraw the SVG too

Robot axes: X right, Y forward, Z up. Boxes and sampled surfaces only: this
allocates space; it does not prove finished solids.
"""
import math
import sys

FAILS = []


def check(name, value, need):
    ok = value >= need - 1e-6
    if not ok:
        FAILS.append(name)
    print(f"{'ok  ' if ok else 'FAIL'} {value:6.3f} (need {need:.2f})  {name}")


def gap(a, b):
    """Distance between two boxes (x0, x1, y0, y1, z0, z1); negative = overlap."""
    d = [max(a[i] - b[i + 1], b[i] - a[i + 1]) for i in (0, 2, 4)]
    out = [v for v in d if v > 0]
    return math.sqrt(sum(v * v for v in out)) if out else max(d)


def lerp(a, b, t):
    return a + (b - a) * t


# Chest armour outline of the approved silhouette mannequin:
# (z, half width, rear y, front y)
CHEST = [(11.40, 1.05, -1.00, .95), (12.30, 1.45, -1.20, 1.15), (13.10, 2.05, -1.20, 1.55),
         (14.80, 2.40, -1.15, 1.65), (15.35, 2.05, -1.00, 1.55), (15.62, 1.05, -.80, .90)]


def chest(z):
    for a, b in zip(CHEST, CHEST[1:]):
        if a[0] <= z <= b[0] + 1e-9:
            t = (z - a[0]) / (b[0] - a[0])
            return [lerp(p, q, t) for p, q in zip(a[1:], b[1:])]
    raise ValueError(z)


# --- 5. Core dock ----------------------------------------------------------
CORE = (-.47, .47, -1.16, .65, 11.48, 12.42)
DOCK = (-.56, .56, -1.16, .72, 11.43, 12.45)
CORRIDOR = (-.65, .65, -6.30, -1.15, 11.30, 12.60)
CAPSULE = (-.70, .70, -.55, 1.00, 12.55, 14.75)
BACKPACK = (-1.20, 1.20, -2.20, -1.20, 11.30, 14.10)


def core_checks():
    print("Core dock and corridor")
    check("dock to capsule floor", gap(DOCK, CAPSULE), .10)
    check("dock to spine lower limb", gap(DOCK, (1.08, 1.32, -1.10, -.82, 11.38, 12.95)), .10)
    check("dock to rear waist-bolt window", gap(DOCK, (.72, 1.00, -1.20, -.75, 11.40, 12.40)), .10)
    check("dock floor to spine spreader foot", DOCK[4] - 11.38, .05)
    check("dock nose to chest front skin (0.10 thick)", chest(11.43)[2] - .10 - DOCK[3], .10)
    check("core rear to closed backpack", CORE[2] - BACKPACK[3], .04)
    check("corridor to spine lower limb", gap(CORRIDOR, (1.08, 1.32, -1.10, -.82, 11.38, 12.95)), .10)
    check("corridor to spine foot", gap(CORRIDOR, (.72, 1.32, -1.10, -.44, 11.30, 11.38)), .05)
    check("corridor to spine header", 12.70 - CORRIDOR[5], .10)
    check("corridor to closed backpack strut pivot", 1.01 - CORRIDOR[1], .10)
    # Hip as built: moving waist band top Z11.25, rear skirt top Z10.45.
    check("corridor floor to moving waist band", CORRIDOR[4] - 11.25, .05)
    check("corridor floor to hip rear skirt", CORRIDOR[4] - 10.45, .10)


def main():
    core_checks()
    print("FAILED: " + ", ".join(FAILS) if FAILS else "All checks pass")
    return bool(FAILS)


if __name__ == "__main__":
    sys.exit(main())
