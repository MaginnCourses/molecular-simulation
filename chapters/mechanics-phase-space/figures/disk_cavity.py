"""Generate Figure fig-disk-cavity: one hard disk in a circular cavity.

After the example in Haile, *Molecular Dynamics Simulation*. A hard disk
of diameter 1 moves at unit speed inside a circular cavity, in a
straight line between collisions. At each collision the component of its
velocity normal to the surface it hits is reversed and the tangential
component is unchanged.

- Smooth wall: a circle. Every collision pushes along a radius, so the
  disk's angular momentum about the center never changes. Every chord is
  tangent to the same inner circle, which the disk never enters, so the
  motion is quasi-periodic and not ergodic.
- Rough wall: a ring of 24 fixed disks of the same diameter, each
  touching its neighbors. Hitting a convex bump scatters the disk, and the
  motion becomes chaotic and fills the cavity.

The 2 x 2 figure shows the path of the disk's center for both walls,
after a few collisions and after many, from the same starting point. The
interactive demo in the chapter uses the same algorithm, in JavaScript.

Run from the repository root:

    pixi run python chapters/mechanics-phase-space/figures/disk_cavity.py

Writes ``disk_cavity.svg`` (for the web) and ``disk_cavity.pdf`` (for the
book) next to this script, using ``_matplotlib-common.mplstyle``.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

BLUE, ORANGE, GRAY = "#2C6AA8", "#C0661A", "#444444"
MICRO = "#DCE9F5"

N_WALL = 24  # disks in the rough wall
# Wall disks of diameter 1 that just touch their neighbors sit on a circle
# of this radius.
R_WALL = 1 / (2 * np.sin(np.pi / N_WALL))
WALL_CENTERS = R_WALL * np.column_stack(
    [np.cos(2 * np.pi * np.arange(N_WALL) / N_WALL),
     np.sin(2 * np.pi * np.arange(N_WALL) / N_WALL)])
# The smooth wall, chosen so the moving disk's center has about the same
# room as in the rough cavity: its center stays within R_SMOOTH of the
# middle, so the wall itself (drawn) is half a diameter further out.
R_SMOOTH = R_WALL - 0.9

X0 = np.array([-1.0, -1.2])  # starting position of the disk's center
V0 = np.array([1.0, 0.0])    # starting velocity (unit speed)
FEW, MANY = 8, 300            # collisions shown in the two columns


def next_hit_smooth(x, v):
    """Time to reach the smooth wall, and the unit normal there."""
    b = x @ v
    t = -b + np.sqrt(b * b - (x @ x - R_SMOOTH**2))
    hit = x + v * t
    return t, hit / np.linalg.norm(hit)


def next_hit_rough(x, v):
    """Time to touch the nearest wall disk ahead, and the unit normal."""
    best_t, best_n = np.inf, None
    for c in WALL_CENTERS:
        d = x - c
        b = d @ v
        disc = b * b - (d @ d - 1.0)  # contact at center distance 1
        if disc <= 0:
            continue
        t = -b - np.sqrt(disc)  # the first contact, on the way in
        if 1e-10 < t < best_t:
            best_t, best_n = t, x + v * t - c  # length 1 at contact
    # Normalize: rounding leaves the length slightly off 1, and an error
    # in the normal would change the disk's speed at every collision.
    return best_t, best_n / np.linalg.norm(best_n)


def path(next_hit, n_collisions):
    """Positions of the disk's center at its start and at each collision."""
    x, v = X0.copy(), V0.copy()
    points = [x.copy()]
    for _ in range(n_collisions):
        t, n = next_hit(x, v)
        x = x + v * t
        v = v - 2 * (v @ n) * n  # reverse the normal component
        v = v / np.linalg.norm(v)  # keep unit speed despite rounding
        points.append(x.copy())
    return np.array(points)


def draw(ax, wall, points, title, linewidth):
    if wall == "smooth":
        ax.add_patch(Circle((0, 0), R_SMOOTH + 0.5, fill=False,
                            edgecolor=GRAY, linewidth=2.0))
    else:
        for c in WALL_CENTERS:
            ax.add_patch(Circle(c, 0.5, facecolor="#d9d9d9",
                                edgecolor=GRAY, linewidth=0.8))
    ax.plot(points[:, 0], points[:, 1], color=BLUE, linewidth=linewidth)
    ax.add_patch(Circle(X0, 0.5, facecolor=MICRO, edgecolor=BLUE,
                        linewidth=1.0, zorder=3))
    ax.annotate("", xy=X0 + 0.9 * V0, xytext=X0 + 0.5 * V0,
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.0),
                zorder=4)
    lim = R_WALL + 0.6
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9.5)


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    fig, axes = plt.subplots(2, 2, figsize=(5.6, 5.8))
    for row, (wall, next_hit, name) in enumerate(
            [("smooth", next_hit_smooth, "Smooth wall"),
             ("rough", next_hit_rough, "Wall of fixed disks")]):
        for col, n in enumerate([FEW, MANY]):
            points = path(next_hit, n)
            # The disk must stay inside the cavity.
            if np.max(np.linalg.norm(points, axis=1)) > R_WALL:
                raise RuntimeError(f"{name}: the disk left the cavity")
            # Thinner lines for the long path, so it doesn't fill in solid.
            draw(axes[row, col], wall, points, f"{name}, {n} collisions",
                 linewidth=0.7 if n == FEW else 0.25)
    fig.tight_layout()
    for ext in ("svg", "pdf"):
        fig.savefig(HERE / f"disk_cavity.{ext}")
    # Report the inner circle of the smooth case, which the path never
    # enters: its radius is the magnitude of the angular momentum.
    print(f"smooth wall: inner circle radius |x0 x v0| = "
          f"{abs(X0[0] * V0[1] - X0[1] * V0[0]):.2f}")


if __name__ == "__main__":
    main()
