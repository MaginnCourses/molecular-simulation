"""Generate the binomial-distribution figure of Chapter 2 (fig-binomial).

The binomial distribution for p = 1/2 and N = 10, 100, and 1000, plotted
against the fraction n/N, with the Gaussian of the same mean and variance
drawn as a dashed line over each. As N grows, the peak narrows in
proportion to N^(-1/2) and its shape approaches the Gaussian.

To put the three on the same axes, each is plotted as a probability
density in the fraction f = n/N. The bins in f are 1/N wide, so the
density is N P(n).

Run from the repository root:

    pixi run python chapters/math-probability/figures/binomial.py

Writes ``binomial.svg`` (for the web) and ``binomial.pdf`` (for the book)
next to this script, using the shared style file
``_matplotlib-common.mplstyle``.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import gammaln

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

P = 0.5
CURVES = [(10, "#6A4C93"), (100, "#C0661A"), (1000, "#2C6AA8")]  # palette


def binomial_pmf(N, p):
    """Return n = 0..N and P(n), computed with logarithms so large N
    doesn't overflow the factorials."""
    n = np.arange(N + 1)
    log_p = (gammaln(N + 1) - gammaln(n + 1) - gammaln(N - n + 1)
             + n * np.log(p) + (N - n) * np.log(1 - p))
    return n, np.exp(log_p)


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    fig, ax = plt.subplots(figsize=(5.8, 3.4))

    for N, color in CURVES:
        n, prob = binomial_pmf(N, P)
        if abs(prob.sum() - 1) > 1e-10:
            raise ValueError(f"N = {N}: probabilities sum to {prob.sum()}")
        f = n / N
        density = N * prob
        if N <= 100:
            # Few enough points to show each one as a marker.
            ax.plot(f, density, "o", color=color, markersize=3.5 if N == 10
                    else 2.2, label=f"$N = {N}$")
        else:
            ax.plot(f, density, "-", color=color, linewidth=1.8,
                    label=f"$N = {N}$")
        # Gaussian with the same mean and variance, also as a density in f.
        mean_f = P
        sigma_f = np.sqrt(P * (1 - P) / N)
        ff = np.linspace(0, 1, 2001)
        gauss = (np.exp(-0.5 * ((ff - mean_f) / sigma_f) ** 2)
                 / (np.sqrt(2 * np.pi) * sigma_f))
        ax.plot(ff, gauss, "--", color=color, linewidth=1.0, alpha=0.8)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 28.5)
    ax.set_xlabel(r"Fraction on the left, $n/N$")
    ax.set_ylabel(r"$N\,P(n)$")
    ax.legend(loc="upper right", title="binomial, $p = 1/2$",
              title_fontsize=9, fontsize=9)
    ax.text(0.02, 27.5, "dashed: Gaussian with the\nsame mean and variance",
            fontsize=8.5, color="#444444", va="top")

    # No creation dates, so rerunning changes nothing in git unless the
    # figure itself changes.
    fig.savefig(HERE / "binomial.svg", metadata={"Date": None})
    fig.savefig(HERE / "binomial.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
