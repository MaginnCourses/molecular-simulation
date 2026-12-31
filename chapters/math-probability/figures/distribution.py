"""Generate the continuous-distribution schematic of Chapter 2
(fig-distribution).

A smooth weight function f(x) with a thin shaded strip between x and
x + dx. The area of the strip, divided by the total area under the curve,
is the probability rho(x) dx that the random variable lies in the strip.

This is a schematic, so the axes carry no numbers. It uses the shared
style file ``_matplotlib-common.mplstyle`` so it matches the other data
plots in the chapter.

Run from the repository root:

    pixi run python chapters/math-probability/figures/distribution.py

Writes ``distribution.svg`` (for the web) and ``distribution.pdf`` (for
the book) next to this script.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

BLUE = "#2C6AA8"       # book palette (decision 5j)
DARK = "#444444"

X0, DX = 3.5, 0.4      # left edge and width of the shaded strip


def f(x):
    """An unnormalized, slightly skewed bell-shaped weight function."""
    return np.exp(-0.5 * ((x - 5.0) / 1.4) ** 2) * (1 + 0.15 * np.tanh(x - 5))


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    ax.grid(False)

    x = np.linspace(0.5, 9.5, 400)
    ax.plot(x, f(x), color=BLUE)

    # The strip between x and x + dx, filled up to the curve.
    xs = np.linspace(X0, X0 + DX, 20)
    ax.fill_between(xs, 0, f(xs), color=BLUE, alpha=0.75, linewidth=0)

    # Mark the strip's width, dx, with a bracket just below the axis.
    ax.set_xticks([])
    ax.set_yticks([])
    ax.annotate("", xy=(X0, -0.06), xytext=(X0 + DX, -0.06),
                xycoords="data", annotation_clip=False,
                arrowprops=dict(arrowstyle="|-|,widthA=0.3,widthB=0.3",
                                color=DARK, linewidth=0.8))
    ax.text(X0 + DX / 2, -0.11, "$dx$", ha="center", va="top", color=DARK,
            fontsize=11)

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.2)
    # Axis labels at the ends of the axes, as on a hand-drawn schematic.
    ax.set_xlabel("$x$", loc="right", fontsize=11)
    ax.set_ylabel("$f(x)$", loc="top", rotation=0, fontsize=11)
    ax.yaxis.set_label_coords(-0.02, 1.0)
    ax.yaxis.label.set_horizontalalignment("right")

    # No creation dates in the files, so rerunning the script changes
    # nothing in git unless the figure itself changes.
    fig.savefig(HERE / "distribution.svg", metadata={"Date": None})
    fig.savefig(HERE / "distribution.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
