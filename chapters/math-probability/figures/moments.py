"""Generate the moment figures of Chapter 2 (fig-mean-sd, fig-skewness,
fig-kurtosis, fig-gaussian-sigma).

- fig-mean-sd: two Gaussian distributions with the same mean and different
  standard deviations, with the mean and one standard deviation marked.
- fig-skewness: distributions with positive, zero, and negative skewness,
  all with mean 0 and variance 1.
- fig-kurtosis: uniform, Gaussian, and Laplace distributions, all with mean
  0 and variance 1, so they differ only in their higher moments. A linear
  and a logarithmic panel; the log scale shows the tails, which is where
  the kurtosis comes from.

Every moment printed on a figure is computed here by numerical
integration and checked against its exact value, so the labels can't
drift from the curves.

Run from the repository root:

    pixi run python chapters/math-probability/figures/moments.py

Writes SVG (for the web) and PDF (for the book) next to this script, using
the shared style file ``_matplotlib-common.mplstyle``.
"""

from math import erf, gamma, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

# Book palette (decision 5j).
BLUE, ORANGE, PURPLE, DARK = "#2C6AA8", "#C0661A", "#6A4C93", "#444444"

X = np.linspace(-6, 6, 24001)  # grid for plotting
# Much wider grid for computing moments, so no tail is cut off.
X_INT = np.linspace(-40, 40, 400001)
DX_INT = X_INT[1] - X_INT[0]


# ---------------------------------------------------------------------
# Probability densities. All but the first have mean 0 and variance 1.
# ---------------------------------------------------------------------

def gaussian(x, mean=0.0, sigma=1.0):
    return np.exp(-0.5 * ((x - mean) / sigma) ** 2) / (sqrt(2 * np.pi) * sigma)


def gamma_standardized(x, k=4.0):
    """Gamma distribution with shape k, shifted and scaled to mean 0 and
    variance 1. Its skewness is 2/sqrt(k), so k = 4 gives alpha_3 = 1."""
    s = sqrt(k)
    y = s * x + k  # back to the unscaled gamma variable, which has mean k
    out = np.zeros_like(x)
    pos = y > 0
    out[pos] = s * y[pos] ** (k - 1) * np.exp(-y[pos]) / gamma(k)
    return out


def uniform_unit(x):
    """Uniform on (-sqrt(3), sqrt(3)), which has variance 1. alpha_4 = 1.8."""
    a = sqrt(3)
    return np.where(np.abs(x) <= a, 1 / (2 * a), 0.0)


def laplace_unit(x):
    """Laplace (double exponential) with variance 1. alpha_4 = 6."""
    b = 1 / sqrt(2)
    return np.exp(-np.abs(x) / b) / (2 * b)


def moments(density):
    """Return (mean, sigma, alpha_3, alpha_4) of a density function."""
    rho = density(X_INT)
    norm = np.sum(rho) * DX_INT
    mean = np.sum(X_INT * rho) * DX_INT / norm
    mu = [np.sum((X_INT - mean) ** k * rho) * DX_INT / norm
          for k in (2, 3, 4)]
    sigma = sqrt(mu[0])
    return mean, sigma, mu[1] / sigma**3, mu[2] / sigma**4


def check(name, density, exact, tol=2e-3):
    """Stop with an error if a figure label would disagree with its curve."""
    got = moments(density)
    for g, e, label in zip(got, exact, ("mean", "sigma", "alpha_3", "alpha_4")):
        if abs(g - e) > tol:
            raise ValueError(f"{name}: {label} = {g:.4f}, expected {e}")


def save(fig, stem):
    # No creation dates, so rerunning changes nothing in git unless the
    # figure itself changes.
    fig.savefig(HERE / f"{stem}.svg", metadata={"Date": None})
    fig.savefig(HERE / f"{stem}.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def bare_axes(ax, xlabel="$x$", ylabel=r"$\rho(x)$"):
    """Schematic axes: no numbers on the y axis, labels at the axis ends."""
    ax.set_yticks([])
    ax.set_xlabel(xlabel, loc="right", fontsize=11)
    ax.set_ylabel(ylabel, loc="top", rotation=0, fontsize=11)
    ax.yaxis.set_label_coords(-0.02, 1.0)
    ax.yaxis.label.set_horizontalalignment("right")


# ---------------------------------------------------------------------
# Figure 1: same mean, different spread.
# ---------------------------------------------------------------------

def figure_mean_sd():
    mean = 0.0
    curves = [(1.0, BLUE), (2.0, ORANGE)]
    for sigma, _ in curves:
        check(f"gaussian sigma={sigma}", lambda x: gaussian(x, mean, sigma),
              (mean, sigma, 0.0, 3.0))

    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ax.grid(False)
    for sigma, color in curves:
        rho = gaussian(X, mean, sigma)
        ax.plot(X, rho, color=color)
        # One standard deviation, drawn at the height where the curve
        # crosses x = mean + sigma, which is exp(-1/2) of the peak.
        h = gaussian(mean + sigma, mean, sigma)
        ax.annotate("", xy=(mean + sigma, h), xytext=(mean, h),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.2,
                                    shrinkA=0, shrinkB=0))
        # Label just above the arrow, starting next to the mean line, so
        # it stays clear of both curves.
        ax.text(mean + 0.12, h + 0.008, rf"$\sigma = {sigma:g}$",
                ha="left", va="bottom", color=color, fontsize=9)
    ax.plot([mean, mean], [0, 0.415], color=DARK, linestyle="--",
            linewidth=1)
    ax.text(mean, 0.42, r"$\langle x \rangle$", ha="center", va="bottom",
            color=DARK, fontsize=11)
    ax.set_xlim(-5, 5)
    ax.set_ylim(0, 0.47)
    ax.set_xticks([])
    bare_axes(ax)
    save(fig, "moments_mean_sd")


# ---------------------------------------------------------------------
# Figure 2: skewness.
# ---------------------------------------------------------------------

def figure_skewness():
    right = gamma_standardized(X)
    left = gamma_standardized(-X)  # mirror image
    mid = gaussian(X)
    check("gamma k=4", gamma_standardized, (0.0, 1.0, 1.0, 4.5))
    check("mirrored gamma", lambda x: gamma_standardized(-x),
          (0.0, 1.0, -1.0, 4.5))

    fig, axes = plt.subplots(1, 3, figsize=(6.4, 2.4), sharey=True)
    panels = [
        (left, ORANGE, r"$\alpha_3 = -1$", "longer tail\nto the left"),
        (mid, DARK, r"$\alpha_3 = 0$", "symmetric"),
        (right, BLUE, r"$\alpha_3 = +1$", "longer tail\nto the right"),
    ]
    for ax, (rho, color, label, note) in zip(axes, panels):
        ax.grid(False)
        ax.plot(X, rho, color=color)
        ax.fill_between(X, 0, rho, color=color, alpha=0.15, linewidth=0)
        # Mean line stops below the note at the top of the panel.
        ax.plot([0, 0], [0, 0.45], color=DARK, linestyle="--", linewidth=0.8)
        ax.set_title(label, fontsize=11, color=color)
        ax.text(0.5, 0.93, note, transform=ax.transAxes, ha="center",
                va="top", fontsize=8.5, color=DARK)
        ax.set_xlim(-4, 4)
        ax.set_ylim(0, 0.62)
        ax.set_xticks([0])
        ax.set_xticklabels([r"$\langle x \rangle$"])
        ax.set_yticks([])
        ax.set_xlabel("$x$", loc="right", fontsize=11)
    axes[0].set_ylabel(r"$\rho(x)$", loc="top", rotation=0, fontsize=11)
    axes[0].yaxis.set_label_coords(-0.04, 1.0)
    axes[0].yaxis.label.set_horizontalalignment("right")
    fig.tight_layout(w_pad=1.5)
    save(fig, "moments_skewness")


# ---------------------------------------------------------------------
# Figure 3: kurtosis, on linear and logarithmic axes.
# ---------------------------------------------------------------------

def figure_kurtosis():
    densities = [
        (uniform_unit, PURPLE, r"uniform, $\alpha_4 = 1.8$", (0, 1, 0, 1.8)),
        (gaussian, DARK, r"Gaussian, $\alpha_4 = 3$", (0, 1, 0, 3.0)),
        (laplace_unit, ORANGE, r"Laplace, $\alpha_4 = 6$", (0, 1, 0, 6.0)),
    ]
    for density, _, label, exact in densities:
        check(label, density, exact)
    curves = [(d(X), c, lab, ex) for d, c, lab, ex in densities]

    fig, (lin, log) = plt.subplots(1, 2, figsize=(6.4, 2.8))
    for rho, color, label, _ in curves:
        lin.plot(X, rho, color=color, label=label)
        # Leave out the zeros outside the uniform distribution on the log
        # axis, where they would plunge off the bottom of the plot.
        shown = rho > 0
        log.plot(X[shown], rho[shown], color=color)

    lin.grid(False)
    lin.set_xlim(-4.5, 4.5)
    lin.set_ylim(0, 0.75)
    lin.set_xticks([-3, -2, -1, 0, 1, 2, 3])
    lin.set_yticks([])
    lin.set_xlabel(r"$(x - \langle x \rangle)/\sigma$", fontsize=10)
    lin.set_ylabel(r"$\rho(x)$", loc="top", rotation=0, fontsize=11)
    lin.yaxis.set_label_coords(-0.02, 1.0)
    lin.yaxis.label.set_horizontalalignment("right")
    lin.legend(loc="upper left", fontsize=8.5, handlelength=1.5,
               borderaxespad=0.2)
    lin.set_title("linear scale", fontsize=9.5, color=DARK)

    log.set_yscale("log")
    log.set_xlim(-6, 6)
    log.set_ylim(1e-4, 1.5)
    log.set_xticks([-6, -4, -2, 0, 2, 4, 6])
    log.set_xlabel(r"$(x - \langle x \rangle)/\sigma$", fontsize=10)
    log.grid(True, which="major", axis="y")
    log.set_title("logarithmic scale: the tails", fontsize=9.5, color=DARK)
    log.annotate("heavy tails", xy=(4.3, laplace_unit(np.array([4.3]))[0]),
                 xytext=(2.2, 2e-4), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.8))
    fig.tight_layout(w_pad=2.0)
    save(fig, "moments_kurtosis")


# ---------------------------------------------------------------------
# Figure 4: probability within k standard deviations of a Gaussian.
# ---------------------------------------------------------------------

def figure_gaussian_sigma():
    # Probability within k sigma, by numerical integration, checked
    # against erf(k / sqrt 2) before it is printed on the figure.
    z = X_INT
    rho = gaussian(z)
    fractions = {}
    for k in (1, 2, 3):
        inside = np.abs(z) <= k
        numeric = np.sum(rho[inside]) * DX_INT
        exact = erf(k / sqrt(2))
        if abs(numeric - exact) > 1e-3:
            raise ValueError(f"within {k} sigma: {numeric:.4f} vs {exact:.4f}")
        fractions[k] = exact

    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    ax.grid(False)
    x = np.linspace(-4, 4, 2001)
    y = gaussian(x)
    # Nested bands, widest (lightest) first, so the inner ones sit on top.
    for k, alpha in ((3, 0.15), (2, 0.3), (1, 0.5)):
        band = np.abs(x) <= k
        ax.fill_between(x[band], 0, y[band], color=BLUE, alpha=alpha,
                        linewidth=0)
    ax.plot(x, y, color=BLUE)

    # Brackets above the curve showing each range and its probability.
    heights = {1: 0.445, 2: 0.505, 3: 0.565}
    for k in (1, 2, 3):
        h = heights[k]
        ax.annotate("", xy=(-k, h), xytext=(k, h), annotation_clip=False,
                    arrowprops=dict(arrowstyle="|-|,widthA=0.25,widthB=0.25",
                                    color=DARK, lw=0.8))
        ax.text(0, h + 0.008, f"{100 * fractions[k]:.1f}%", ha="center",
                va="bottom", fontsize=9, color=DARK,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))

    ax.set_xlim(-4, 4)
    ax.set_ylim(0, 0.62)
    ax.set_xticks([-3, -2, -1, 0, 1, 2, 3])
    ax.set_xticklabels([r"$-3\sigma$", r"$-2\sigma$", r"$-\sigma$",
                        r"$\langle x \rangle$", r"$+\sigma$", r"$+2\sigma$",
                        r"$+3\sigma$"])
    ax.set_yticks([])
    ax.set_xlabel("$x$", loc="right", fontsize=11)
    ax.set_ylabel(r"$\rho(x)$", loc="top", rotation=0, fontsize=11)
    ax.yaxis.set_label_coords(-0.02, 1.0)
    ax.yaxis.label.set_horizontalalignment("right")
    save(fig, "moments_gaussian_sigma")


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    figure_mean_sd()
    figure_skewness()
    figure_kurtosis()
    figure_gaussian_sigma()
    print("All moment labels checked against their curves.")


if __name__ == "__main__":
    main()
