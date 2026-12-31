"""Generate the Stirling's-approximation figure of Chapter 2 (fig-stirling).

ln N! = ln 1 + ln 2 + ... + ln N is the total area of rectangles of width 1,
where rectangle m spans m - 1 < x < m and has height ln m. The curve ln x
passes through the upper right corner of each rectangle, so the area under
the curve from 1 to N (the integral in Stirling's approximation) is a little
less than the area of the rectangles. The difference, shaded orange, is the
error of the approximation; it grows slowly with N while the total area
grows much faster.

Redrawn from the logic of the 2022 notes' MATLAB script ``stirling.m``.

Run from the repository root:

    pixi run python chapters/math-probability/figures/stirling.py

Writes ``stirling.svg`` (for the web) and ``stirling.pdf`` (for the book)
next to this script, using the shared style file
``_matplotlib-common.mplstyle``.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

N = 20  # number of rectangles shown
BLUE, LIGHT_BLUE = "#2C6AA8", "#DCE9F5"
GAP = "#E9A46C"  # the book orange #C0661A, lightened so the thin gaps read


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    fig, ax = plt.subplots(figsize=(6.4, 3.4))

    m = np.arange(1, N + 1)
    # Rectangle m spans m - 1 < x < m, with height ln m (ln 1 = 0, so the
    # first rectangle is flat).
    ax.bar(m - 0.5, np.log(m), width=1.0, color=LIGHT_BLUE,
           edgecolor=BLUE, linewidth=0.6, label=r"rectangles: $\ln m$")

    # The gap between each rectangle top and the curve: the part of the
    # sum that the integral misses.
    for mm in m[1:]:
        xx = np.linspace(mm - 1, mm, 50)
        ax.fill_between(xx, np.log(np.maximum(xx, 1e-12)), np.log(mm),
                        where=xx >= 1, color=GAP, linewidth=0)

    x = np.linspace(1, N + 0.5, 400)
    ax.plot(x, np.log(x), color=BLUE, linewidth=2, label=r"curve: $\ln x$")
    ax.fill_between([], [], [], color=GAP, linewidth=0,
                    label="sum minus integral")

    ax.set_xlim(0, N + 0.5)
    ax.set_ylim(0, 3.4)
    ax.set_xticks(range(0, N + 1, 2))
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$\ln x$")
    ax.legend(loc="upper left", fontsize=9)

    # No creation dates, so rerunning changes nothing in git unless the
    # figure itself changes.
    fig.savefig(HERE / "stirling.svg", metadata={"Date": None})
    fig.savefig(HERE / "stirling.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
