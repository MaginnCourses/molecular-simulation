"""Generate the RANDU figure of Chapter 2 (fig-randu).

Successive triples (u_k, u_{k+1}, u_{k+2}) from two generators, plotted as
points in the unit cube:

* RANDU, the IBM generator of the 1960s, x_{k+1} = 65539 x_k mod 2^31.
  Because 65539 = 2^16 + 3, every triple satisfies
  9 u_k - 6 u_{k+1} + u_{k+2} = integer, so all of the points lie on 15
  parallel planes. The view is chosen to look along the planes, so they
  appear as lines.
* PCG64, NumPy's default generator, seen from the same direction. No
  structure is visible.

Both generators pass the simple tests of Section 2.3 (mean 1/2, variance
1/12, no correlation between successive numbers); the script checks this
for RANDU and prints the results.

Run from the repository root:

    pixi run python chapters/math-probability/figures/randu.py

Writes ``randu.svg`` (for the web) and ``randu.pdf`` (for the book) next
to this script, using the shared style file ``_matplotlib-common.mplstyle``.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

N_POINTS = 3000      # triples plotted from each generator
SEED = 2027
BLUE, ORANGE = "#2C6AA8", "#C0661A"

# Viewing direction lying in the RANDU planes (perpendicular to their
# normal, (9, -6, 1)): (2, 3, 0), so azimuth atan2(3, 2) and elevation 0.
AZIM = np.degrees(np.arctan2(3, 2))
ELEV = 0.0


def randu(n, seed):
    """Return n uniform numbers on (0, 1) from RANDU, started from an odd
    seed. Python integers are exact, so the modulus is applied exactly."""
    x = seed | 1  # RANDU needs an odd seed
    out = np.empty(n)
    for k in range(n):
        x = (65539 * x) % 2**31
        out[k] = x / 2**31
    return out


def check_simple_tests(u):
    """Print the moments and lag-1 correlation, which RANDU passes."""
    print(f"RANDU: mean {u.mean():.4f} (1/2), variance {u.var():.4f} "
          f"(1/12 = {1 / 12:.4f}), lag-1 correlation "
          f"{np.corrcoef(u[:-1], u[1:])[0, 1]:+.4f} (0)")
    planes = np.unique(np.round(9 * u[:-2] - 6 * u[1:-1] + u[2:], 6))
    print(f"RANDU triples lie on {planes.size} planes")


def triples(u):
    """Non-overlapping triples (u_k, u_{k+1}, u_{k+2}) as three arrays."""
    t = u[: 3 * (u.size // 3)].reshape(-1, 3)
    return t[:, 0], t[:, 1], t[:, 2]


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    u_randu = randu(3 * N_POINTS, SEED)
    check_simple_tests(randu(300_000, SEED))
    u_pcg = np.random.default_rng(SEED).random(3 * N_POINTS)

    fig = plt.figure(figsize=(6.6, 3.4))
    panels = [(u_randu, "RANDU", BLUE), (u_pcg, "PCG64 (NumPy default)",
                                         ORANGE)]
    for i, (u, title, color) in enumerate(panels):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d",
                             proj_type="ortho")
        x, y, z = triples(u)
        ax.scatter(x, y, z, s=1.5, color=color, alpha=0.7,
                   depthshade=False, linewidths=0)
        ax.view_init(elev=ELEV, azim=AZIM)
        ax.set_title(title, fontsize=10, pad=-4)
        # The axes carry no useful numbers in this view, so hide them and
        # draw the outline of the cube's face instead.
        ax.set_axis_off()
        ax.set_xlim(0, 1), ax.set_ylim(0, 1), ax.set_zlim(0, 1)
        ax.set_box_aspect((1, 1, 1), zoom=1.25)

    fig.subplots_adjust(wspace=0.02, left=0, right=1, top=0.95, bottom=0)
    # No creation dates, so rerunning changes nothing in git unless the
    # figure itself changes.
    fig.savefig(HERE / "randu.svg", metadata={"Date": None})
    fig.savefig(HERE / "randu.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
