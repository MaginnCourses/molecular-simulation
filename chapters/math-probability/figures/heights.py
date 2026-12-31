"""Generate the height histograms of Chapter 2 (fig-raw100, fig-raw1000,
fig-raw100000).

The graduate students in the Distributions section measure the heights of
N = 100, 1000, and 100,000 adult men with a ruler whose resolution is 1/2
inch, so every height lands in a bin 1/2 inch wide. Each figure is a
histogram of the number of men in each bin.

The heights come from the same model population as the interactive demo
in the chapter: a Gaussian distribution with a mean of
67.5 inches and a standard deviation of 3 inches. The look follows the
demo too, through the shared style file ``_matplotlib-common.mplstyle``.

Run from the repository root:

    pixi run python chapters/math-probability/figures/heights.py

Each figure is written as SVG (for the web) and PDF (for the book) next to
this script. The random seed is fixed, so the output is the same on every
run. The script also prints the sample mean and sample standard
deviation (eq-sample-mean, eq-sample-variance) of each sample, computed
from the binned heights as in the text (eq-avg2), so the numbers quoted
in the text can be checked against the figures.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

MEAN = 67.5            # population mean height, inches
SIGMA = 3.0            # population standard deviation, inches
RULER = 0.5            # ruler resolution, i.e. bin width, inches
SAMPLE_SIZES = [100, 1000, 100_000]
FILE_NAMES = {100: "heights_N100", 1000: "heights_N1000",
              100_000: "heights_N100000"}
SEED = 2027
BAR_COLOR = "#2C6AA8"  # book palette blue, as in the demo


def measure(n, rng):
    """Return the heights of n men read off a ruler of resolution RULER.

    Each true height is drawn from the Gaussian population, then rounded
    to the nearest multiple of RULER, which is what reading a ruler does.
    """
    true_heights = rng.normal(MEAN, SIGMA, size=n)
    return RULER * np.round(true_heights / RULER)


def plot_histogram(heights, path_stem):
    """Draw the histogram of measured heights and save it as SVG and PDF."""
    centers, counts = np.unique(heights, return_counts=True)
    fig, ax = plt.subplots()
    # Bars fill their bins with no gaps, as in the demo.
    ax.bar(centers, counts, width=RULER, color=BAR_COLOR, alpha=0.75,
           linewidth=0)
    ax.axhline(0, color="#444444", linewidth=0.8)
    ax.set_xlim(55, 80)
    ax.set_xlabel("Height, $h$ (inches)")
    ax.set_ylabel("Number of men")
    ax.spines["bottom"].set_visible(False)  # the zero line replaces it
    # No creation dates in the files, so rerunning the script changes
    # nothing in git unless the figure itself changes.
    fig.savefig(HERE / f"{path_stem}.svg", metadata={"Date": None})
    fig.savefig(HERE / f"{path_stem}.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    rng = np.random.default_rng(SEED)
    for n in SAMPLE_SIZES:
        heights = measure(n, rng)
        plot_histogram(heights, FILE_NAMES[n])
        print(f"N = {n:>7,}: mean = {heights.mean():.2f} in, "
              f"sample standard deviation = {heights.std(ddof=1):.2f} in")


if __name__ == "__main__":
    main()
