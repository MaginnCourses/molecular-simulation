"""Generate the pair-potential figures of Section 5.3 (Repulsion and Dispersion).

Three figures, all in reduced units (energy in units of epsilon, distance
in units of sigma or r_0), drawn from the equations in the text:

- ``lj_pair_potential``: the Lennard-Jones potential with sigma, r_0, and
  epsilon marked, and its repulsive and attractive parts drawn separately
  (fig-pair-potential).
- ``repulsion_forms``: an exponential repulsion B exp(-b r) on a log scale,
  with the power law K r^(-s) that matches it at r_0, where s = b r_0
  (fig-repulsion-forms). b r_0 = 13 is typical of the rare gases.
- ``model_potentials``: hard sphere, square well, Sutherland, and the WCA
  split of the Lennard-Jones potential (fig-model-potentials).

Run from the repository root:

    pixi run python chapters/intermolecular-interactions/figures/potentials.py

Writes an ``.svg`` (for the web) and a ``.pdf`` (for the book) of each
figure next to this script, using the shared style file
``_matplotlib-common.mplstyle``.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

BLUE, ORANGE, PURPLE, GRAY = "#2C6AA8", "#C0661A", "#6A4C93", "#888888"
R0 = 2 ** (1 / 6)  # position of the LJ minimum, in units of sigma


def lj(r):
    """Lennard-Jones potential in units of epsilon, r in units of sigma."""
    return 4 * (r ** -12 - r ** -6)


def save(fig, name):
    for ext in ("svg", "pdf"):
        fig.savefig(HERE / f"{name}.{ext}")
    plt.close(fig)


def lj_pair_potential():
    r = np.linspace(0.88, 3.0, 600)
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    ax.axhline(0, color="black", linewidth=0.8)
    ax.plot(r, 4 * r ** -12, "--", color=ORANGE, linewidth=1.4,
            label=r"repulsion, $4\epsilon(\sigma/r)^{12}$")
    ax.plot(r, -4 * r ** -6, "--", color=PURPLE, linewidth=1.4,
            label=r"attraction, $-4\epsilon(\sigma/r)^{6}$")
    ax.plot(r, lj(r), color=BLUE, linewidth=2.2, label="Lennard-Jones")
    # sigma, r_0, and epsilon
    ax.plot([1], [0], "o", color="black", markersize=4)
    ax.annotate(r"$\sigma$", (1, 0), xytext=(1.03, 0.12), fontsize=12)
    ax.plot([R0, R0], [-1, 0], ":", color=GRAY, linewidth=1)
    ax.annotate(r"$r_0 = 2^{1/6}\sigma$", (R0, -1), xytext=(R0 + 0.07, -1.65),
                fontsize=11)
    ax.annotate("", xy=(R0 + 0.35, -1), xytext=(R0 + 0.35, 0),
                arrowprops=dict(arrowstyle="<->", color="black", lw=1))
    ax.annotate(r"$\epsilon$", (R0 + 0.35, -0.5), xytext=(R0 + 0.4, -0.55),
                fontsize=12)
    ax.plot([R0, R0 + 0.45], [-1, -1], ":", color=GRAY, linewidth=1)
    ax.set_xlim(0.85, 3.0)
    ax.set_ylim(-2.0, 2.0)
    ax.set_xlabel(r"$r/\sigma$")
    ax.set_ylabel(r"$\mathcal{V}(r)/\epsilon$")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout()
    save(fig, "lj_pair_potential")


def repulsion_forms():
    s0 = 13.0  # b r_0, typical of the rare gases
    x = np.linspace(0.4, 1.6, 400)  # r / r_0
    exp_rep = np.exp(-s0 * (x - 1))  # B exp(-b r), scaled to 1 at r_0
    power = x ** -s0  # K r^(-s0), equal to the exponential at r_0
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    ax.semilogy(x, exp_rep, color=BLUE, linewidth=2.2,
                label=r"exponential, $B e^{-br}$")
    ax.semilogy(x, power, "--", color=ORANGE, linewidth=1.8,
                label=r"power law, $K r^{-s}$, $s = b r_0$")
    ax.plot([1], [1], "o", color="black", markersize=4)
    ax.annotate(r"match at $r_0$", (1, 1), xytext=(1.05, 3), fontsize=10)
    ax.set_xlabel(r"$r/r_0$")
    ax.set_ylabel(r"$\mathcal{V}^\mathrm{rep}(r)/\mathcal{V}^\mathrm{rep}(r_0)$")
    ax.set_xlim(0.4, 1.6)
    ax.set_ylim(1e-3, 1e5)
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout()
    save(fig, "repulsion_forms")


def model_potentials():
    fig, axes = plt.subplots(2, 2, figsize=(6.0, 4.6), sharex=True,
                             sharey=True)
    top = 2.0  # draw "infinite" walls up to this height
    lam = 1.5  # square-well width, in units of sigma
    panels = [
        ("Hard sphere", [1, 1, 3], [top, 0, 0]),
        ("Square well", [1, 1, lam, lam, 3], [top, -1, -1, 0, 0]),
    ]
    for ax, (title, xs, ys) in zip(axes[0], panels):
        ax.plot(xs, ys, color=BLUE, linewidth=2.2)
        ax.set_title(title, fontsize=10)
    # The region r < sigma is forbidden (infinite potential) in three panels.
    for ax in [axes[0, 0], axes[0, 1], axes[1, 0]]:
        ax.axvspan(0.5, 1, color="#DCE9F5", zorder=0)
        ax.text(0.75, 1.0, r"$\infty$", ha="center", fontsize=14,
                color=BLUE)
    axes[0, 1].annotate(r"$\lambda\sigma$", (lam, 0), xytext=(lam - 0.08, 0.25),
                        fontsize=10)
    # Sutherland
    ax = axes[1, 0]
    r = np.linspace(1, 3, 300)
    ax.plot([1, 1], [top, -1], color=BLUE, linewidth=2.2)
    ax.plot(r, -r ** -6, color=BLUE, linewidth=2.2)
    ax.set_title("Sutherland", fontsize=10)
    # WCA split of the Lennard-Jones potential
    ax = axes[1, 1]
    r = np.linspace(0.88, 3, 600)
    ax.plot(r, lj(r), ":", color=GRAY, linewidth=1.4, label="Lennard-Jones")
    rep = np.where(r < R0, lj(r) + 1, 0.0)
    att = np.where(r < R0, -1.0, lj(r))
    ax.plot(r, rep, color=BLUE, linewidth=2.2, label="WCA repulsion")
    ax.plot(r, att, "--", color=ORANGE, linewidth=1.8, label="attraction")
    ax.set_title("WCA split of Lennard-Jones", fontsize=10)
    ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    for ax in axes.flat:
        ax.axhline(0, color="black", linewidth=0.8, zorder=0.5)
        ax.set_xlim(0.5, 3.0)
        ax.set_ylim(-1.6, top)
    for ax in axes[1]:
        ax.set_xlabel(r"$r/\sigma$")
    for ax in axes[:, 0]:
        ax.set_ylabel(r"$\mathcal{V}(r)/\epsilon$")
    fig.tight_layout()
    save(fig, "model_potentials")


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    # Checks on the equations the figures are drawn from
    assert abs(lj(1.0)) < 1e-12 and abs(lj(R0) + 1) < 1e-12
    lj_pair_potential()
    repulsion_forms()
    model_potentials()


if __name__ == "__main__":
    main()
