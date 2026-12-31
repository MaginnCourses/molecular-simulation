"""Atom positions and annotation paths for dichloroethane.tex (Fig 4.8).

Builds 1,2-dichloroethane in the anti conformation from standard bond
lengths (C-C 1.53, C-Cl 1.78, C-H 1.09 angstrom) and tetrahedral angles,
orients it in the figure's 3D axes, and prints the TikZ lines for the
"% Molecule (generated)" block of dichloroethane.tex.

The generalized coordinates follow Fig 3.1 (the four-bead chain). Atom 1,
a chlorine, is placed by its Cartesian position r_1. Psi_1 (rotation
about a vertical axis through atom 1) and Psi_2 (tilt of bond 1-2 from
that axis) orient the first bond, and Psi_3 is a rotation about it.

Usage (the figure uses the defaults):
    python3 dichloroethane_coords.py [tilt roll scale]
tilt  : in-plane rotation of the zigzag backbone, degrees (default -35)
roll  : rotation about the world y axis to show depth, degrees (default -20)
scale : centimeters per angstrom (default 1.1)
"""
import sys
from math import cos, sin, radians, degrees, acos

import numpy as np

tilt, roll, scale = [float(v) for v in sys.argv[1:4]] or [-35, -20, 1.1]
r1 = np.array([0.6, 1.6, 2.4])  # where atom 1 (Cl) sits in the figure

# ---- Molecule in its own frame: C-C along X, Cl-C-C-Cl zigzag in XZ ----
TET = radians(109.47)
CC, CCL, CH = 1.53, 1.78, 1.09
X, Y, Z = np.eye(3)


def substituents(axis, start):
    """Three tetrahedral bond directions pointing away from `axis`."""
    return [cos(TET) * axis + sin(TET) * (cos(radians(start + 120 * k)) * Y
                                          + sin(radians(start + 120 * k)) * Z)
            for k in range(3)]


C1, C2 = -CC / 2 * X, CC / 2 * X
d1, d2 = substituents(X, 270), substituents(-X, 90)
# Order: Cl1, C1, C2, Cl2, then the hydrogens (two on each carbon)
atoms = [("Cl", C1 + CCL * d1[0]), ("C", C1), ("C", C2),
         ("Cl", C2 + CCL * d2[0])]
atoms += [("H", C1 + CH * d) for d in d1[1:]]
atoms += [("H", C2 + CH * d) for d in d2[1:]]
bonds = [(0, 1), (1, 2), (2, 3), (1, 4), (1, 5), (2, 6), (2, 7)]

# ---- Orientation: molecule X -> world y (right), Z -> world z (up),
# Y -> world -x (away from the reader); then tilt in the y-z plane and
# roll about y so the hydrogens show some depth. ----
M = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])


def rot_x(a):
    a = radians(a)
    return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])


def rot_y(a):
    a = radians(a)
    return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])


R = rot_y(roll) @ rot_x(tilt) @ M
P = [r1 + scale * (R @ (p - atoms[0][1])) for _, p in atoms]


def f(p):
    return "(%.3f,%.3f,%.3f)" % tuple(p)


def path(points):
    return " -- ".join(f(p) for p in points)


def ring(center, axis, radius, start=200, sweep=330):
    """Points on a circle of `radius` about `axis`, for a rotation arrow."""
    axis = axis / np.linalg.norm(axis)
    u = np.cross(axis, [1.0, 0, 0])
    if np.linalg.norm(u) < 1e-6:
        u = np.cross(axis, [0, 1.0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    return [center + radius * (cos(radians(t)) * u + sin(radians(t)) * v)
            for t in range(start, start + sweep + 1, 10)]


lines = []
for i in range(len(atoms)):
    lines.append(r"  \coordinate (a%d) at %s;" % (i, f(P[i])))
lines.append(r"  \draw[pointer, line width=0.8pt, black!80] (O) -- (a0);")

# Vertical reference axis through atom 1, Psi_1 about it, Psi_2 from it
up = np.array([0, 0, 1.0])
lines.append(r"  \draw[guide] (a0) -- ++(0,0,2.0);")
psi1 = ring(P[0] + 1.55 * up, up, 0.4)
lines.append(r"  \draw[rot] " + path(psi1) + ";")
lines.append(r"  \coordinate (psi1) at %s;" % f(P[0] + 1.55 * up
                                                + 0.4 * np.array([0, -1.0, 0])))
b = (P[1] - P[0]) / np.linalg.norm(P[1] - P[0])
h = b - (b @ up) * up
h /= np.linalg.norm(h)
tilt12 = degrees(acos(b @ up))
arc = [P[0] + 0.6 * (cos(radians(s)) * up + sin(radians(s)) * h)
       for s in np.linspace(0, tilt12 - 3, 14)]
lines.append(r"  \draw[ang, -{Stealth[length=4pt,width=3.5pt]}] "
             + path(arc) + ";")
mid = radians(tilt12 / 2)
lines.append(r"  \coordinate (psi2) at %s;"
             % f(P[0] + 0.88 * (cos(mid) * up + sin(mid) * h)))

# Psi_3: rotation about bond 1-2; phi: rotation about the C-C bond.
# These bonds lie nearly in the page, so a true 3D circle about them would
# be seen edge-on. As in Fig 3.1, draw a narrow ellipse on the page instead.
def screen(p):
    """Page position (cm) of a 3D point in the oblique projection."""
    return np.array([-0.55 * p[0] + p[1], -0.5 * p[0] + p[2]])


def page_ring(p, q, frac, across=0.36, along=0.11):
    """Rotation-arrow ellipse around bond p-q, centered at fraction frac."""
    c = screen(p) + frac * (screen(q) - screen(p))
    a = screen(q) - screen(p)
    a /= np.linalg.norm(a)
    n = np.array([-a[1], a[0]])
    pts = [c + across * cos(radians(t)) * n + along * sin(radians(t)) * a
           for t in range(200, 531, 10)]
    return " -- ".join("(%.3fcm,%.3fcm)" % tuple(s) for s in pts), c


psi3_path, psi3_c = page_ring(P[0], P[1], 0.62)
lines.append(r"  \draw[rot] " + psi3_path + ";")
lines.append(r"  \coordinate (psi3) at (%.3fcm,%.3fcm);" % tuple(psi3_c))
phi_path, phi_c = page_ring(P[1], P[2], 0.5, across=0.4)
lines.append(r"  \draw[rot] " + phi_path + ";")
lines.append(r"  \coordinate (phi) at (%.3fcm,%.3fcm);" % tuple(phi_c))

# Bonds, then atoms from back to front
for i, j in bonds:
    lines.append(r"  \draw[line width=2pt, black!65] (a%d) -- (a%d);" % (i, j))
radius = {"C": 0.17, "Cl": 0.27, "H": 0.10}
for i in sorted(range(len(atoms)), key=lambda i: P[i][0]):
    kind = atoms[i][0]
    if kind == "H":
        lines.append(r"  \fill[white] (a%d) circle[radius=0.10cm]; "
                     r"\draw[line width=0.5pt, black!60] (a%d) "
                     r"circle[radius=0.10cm];" % (i, i))
    elif kind == "C":
        lines.append(r"  \cball{a%d}{%.2f}" % (i, radius[kind]))
    else:
        lines.append(r"  \ball{a%d}{%.2f}" % (i, radius[kind]))

# Bond angle at C2 (between C2->C1 and C2->Cl2); a point on bond C2-Cl2
c2 = P[2]
u1 = (P[1] - c2) / np.linalg.norm(P[1] - c2)
u2 = (P[3] - c2) / np.linalg.norm(P[3] - c2)
w = u2 - (u2 @ u1) * u1
w /= np.linalg.norm(w)
theta = acos(u1 @ u2)
pts = [c2 + 0.42 * (cos(t) * u1 + sin(t) * w)
       for t in np.linspace(0, theta, 12)]
lines.append(r"  \draw[ang] " + path(pts) + ";")
lines.append(r"  \coordinate (thArc) at %s;" % f(pts[6]))
lines.append(r"  \coordinate (clBond) at %s;" % f(P[2] + 0.6 * (P[3] - P[2])))
print("\n".join(lines))
print("%% Psi_2 (tilt of bond 1-2 from vertical) = %.0f degrees" % tilt12,
      file=sys.stderr)
