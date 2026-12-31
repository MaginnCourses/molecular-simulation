"""Generate fig-starting-configs: two ways to build a starting
configuration (sec-initial-config), sketched in two dimensions.

(a) A square lattice of 8 x 8 = 64 atoms, the 2-D counterpart of the
    n x n x n lattices used in three dimensions, and the start used by
    the Chapter 4 demos.
(b) The same 64 atoms inserted at random with a minimum separation,
    then moved apart by a short steepest-descent minimization. Only the
    repulsive part of the Lennard-Jones potential is used (cut at
    2^(1/6) sigma), because the goal is to remove close contacts:
    minimizing the full potential at zero temperature would pull the
    atoms into clusters (the minimization demo in the chapter shows
    this).

Both boxes have the same area. Every atom is kept wholly inside its box
(the centers stay at least sigma/2 from each edge), so the figure does
not depend on periodic boundaries, which the chapter introduces in the
next section. Lengths are in units of sigma, and each atom is drawn as
a disk of diameter sigma.

Run from the repository root:

    pixi run python chapters/molecular-simulation-intro/figures/starting_configs.py

The figure is written as SVG (web) and PDF (book) next to this script.
The random seed is fixed, so the output is the same on every run.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PatchCollection
from matplotlib.patches import Circle, Rectangle

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

N_SIDE = 8                 # lattice sites along each edge
N = N_SIDE**2              # 64 atoms
RHO = 0.7                  # number density, atoms per sigma^2
L = np.sqrt(N / RHO)       # box edge, sigma
LO, HI = 0.5, L - 0.5      # allowed range of atom centers
SEED = 2027
BLUE, GRAY = "#2C6AA8", "#444444"
BLUE_FILL = "#DCE9F5"


def lattice():
    """Return (N, 2) positions on a square lattice filling the box."""
    a = L / N_SIDE
    i, j = np.meshgrid(np.arange(N_SIDE), np.arange(N_SIDE))
    return np.column_stack([(i.ravel() + 0.5) * a,
                            (j.ravel() + 0.5) * a])


def random_insertion(rng, r_min=0.8):
    """Insert N atoms at random, rejecting any closer than r_min."""
    placed = np.empty((0, 2))
    while len(placed) < N:
        trial = LO + rng.random(2) * (HI - LO)
        d2 = np.sum((placed - trial) ** 2, axis=1)
        if np.all(d2 >= r_min**2):
            placed = np.vstack([placed, trial])
    return placed


def repulsive_forces(pos):
    """Forces from the repulsive part of the Lennard-Jones potential
    (epsilon = sigma = 1), cut at its minimum, r = 2^(1/6)."""
    d = pos[:, None, :] - pos[None, :, :]
    r2 = np.sum(d**2, axis=-1)
    np.fill_diagonal(r2, np.inf)
    inv6 = np.where(r2 < 2.0 ** (1.0 / 3.0), 1.0 / r2**3, 0.0)
    # f_ij = 24 (2/r^12 - 1/r^6) / r^2 * d_ij
    scale = 24.0 * (2.0 * inv6**2 - inv6) / r2
    return np.sum(scale[:, :, None] * d, axis=1)


def minimize(pos, steps=200, max_move=0.05):
    """Steepest descent: move each atom along its force, with the
    largest move capped at max_move, keeping atoms inside the box."""
    pos = pos.copy()
    for _ in range(steps):
        f = repulsive_forces(pos)
        f_max = np.max(np.linalg.norm(f, axis=1))
        if f_max < 1e-8:
            break
        pos = np.clip(pos + f * min(0.01, max_move / f_max), LO, HI)
    return pos


def draw(ax, pos, title):
    """Draw the atoms as disks of diameter 1 inside the box outline."""
    disks = [Circle(p, 0.5) for p in pos]
    ax.add_collection(PatchCollection(disks, facecolor=BLUE_FILL,
                                      edgecolor=BLUE, linewidth=0.8))
    ax.add_patch(Rectangle((0, 0), L, L, fill=False, edgecolor=GRAY,
                           linewidth=1.2))
    pad = 0.15
    ax.set_xlim(-pad, L + pad)
    ax.set_ylim(-pad, L + pad)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10, loc="left")


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    rng = np.random.default_rng(SEED)
    fig, axes = plt.subplots(1, 2, figsize=(4.6, 2.5))
    draw(axes[0], lattice(), "(a) Lattice")
    draw(axes[1], minimize(random_insertion(rng)),
         "(b) Random, then minimized")
    fig.tight_layout(w_pad=1.5)
    for ext in ("svg", "pdf"):
        fig.savefig(HERE / f"starting_configs.{ext}")
    print(f"N = {N}, L = {L:.2f} sigma")


if __name__ == "__main__":
    main()
