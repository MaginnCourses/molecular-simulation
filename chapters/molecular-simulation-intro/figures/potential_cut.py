"""Generate fig-potential-cut: the Lennard-Jones potential and the four
ways of cutting it off described in sec-truncation.

(a) The full potential, with the cutoff r_c = 2.5 sigma marked and the
    part beyond it (which a cutoff discards) dashed.
(b) A close-up near the cutoff, where the schemes differ: truncated
    (eq-v-truncated), truncated and shifted (eq-v-shifted),
    force-shifted (eq-v-force-shifted), and switched (eq-v-switched,
    with the CHARMM switching function and r_on = 2.0 sigma). The full
    potential is shown for comparison.
(c) The force F = -dV/dr for the same schemes. The truncated and the
    truncated-and-shifted potentials have the same force, which jumps
    to zero at r_c; the force-shifted and switched forces go to zero
    smoothly.

Reduced units: r in sigma, V in epsilon.

Run from the repository root:

    pixi run python chapters/molecular-simulation-intro/figures/potential_cut.py

The figure is written as SVG (web) and PDF (book) next to this script.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

RC = 2.5      # cutoff, sigma
RON = 2.0     # start of the switching region, sigma
BLUE, ORANGE, PURPLE, GRAY = "#2C6AA8", "#C0661A", "#6A4C93", "#444444"
LIGHT = "#999999"


def lj(r):
    """Lennard-Jones potential, epsilon = sigma = 1."""
    return 4.0 * (r**-12 - r**-6)


def dlj(r):
    """Derivative dV/dr of the Lennard-Jones potential."""
    return 4.0 * (-12.0 * r**-13 + 6.0 * r**-7)


def switch(r):
    """CHARMM switching function: 1 below RON, 0 above RC, smooth
    (with a continuous first derivative) in between."""
    rc2, ron2, r2 = RC**2, RON**2, r**2
    s = (rc2 - r2) ** 2 * (rc2 + 2 * r2 - 3 * ron2) / (rc2 - ron2) ** 3
    return np.where(r < RON, 1.0, np.where(r < RC, s, 0.0))


def schemes(r):
    """Return the four cut-off potentials at distances r."""
    inside = r < RC
    truncated = np.where(inside, lj(r), 0.0)
    shifted = np.where(inside, lj(r) - lj(RC), 0.0)
    force_shifted = np.where(
        inside, lj(r) - lj(RC) - (r - RC) * dlj(RC), 0.0)
    switched = switch(r) * lj(r)
    return {"truncated": truncated,
            "truncated and shifted": shifted,
            "force-shifted": force_shifted,
            "switched": switched}


def forces(r):
    """Return the force -dV/dr for each scheme, at distances r. The
    switched force is found numerically from the switched potential."""
    inside = r < RC
    f_trunc = np.where(inside, -dlj(r), 0.0)
    f_fs = np.where(inside, -dlj(r) + dlj(RC), 0.0)
    h = 1e-6
    v_sw = lambda x: switch(x) * lj(x)
    f_sw = -(v_sw(r + h) - v_sw(r - h)) / (2 * h)
    return {"truncated": f_trunc,
            "truncated and shifted": f_trunc,
            "force-shifted": f_fs,
            "switched": f_sw}


def plot_cut(ax, r, v, **kw):
    """Plot a curve, breaking it at the cutoff so that a jump is drawn
    as a jump rather than as a steep line."""
    left = r < RC
    ax.plot(r[left], v[left], **kw)
    kw.pop("label", None)
    ax.plot(r[~left], v[~left], **kw)


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(6.4, 2.75))

    # (a) The whole potential.
    r = np.linspace(0.95, 3.2, 1200)
    inside = r <= RC
    ax1.plot(r[inside], lj(r[inside]), color=BLUE, lw=1.8,
             label="kept")
    ax1.plot(r[~inside], lj(r[~inside]), color=LIGHT, lw=1.5,
             ls="--", label="discarded")
    ax1.axhline(0, color=GRAY, lw=0.6)
    ax1.axvline(RC, color=GRAY, lw=0.8, ls=":")
    ax1.text(RC, 1.03, "$r_c$", fontsize=10, ha="center", va="bottom",
             clip_on=False)
    ax1.set_xlim(0.9, 3.2)
    ax1.set_xticks([1, 2, 3])
    ax1.set_ylim(-1.15, 1.0)
    ax1.set_xlabel(r"$r/\sigma$")
    ax1.set_ylabel(r"$\mathcal{V}/\epsilon$")
    ax1.set_title("(a)", loc="left", fontsize=10, pad=12)
    ax1.legend(frameon=False, fontsize=7.5, loc="lower right")

    # (b) and (c): close-ups of the potential and the force near the
    # cutoff. The truncated-and-shifted force is drawn dashed, on top of
    # the identical truncated force.
    r = np.linspace(1.85, 2.9, 2000)
    colors = [BLUE, ORANGE, PURPLE, GRAY]
    ax2.plot(r, lj(r), color=LIGHT, lw=1.3, ls="--", label="full")
    ax3.plot(r, -dlj(r), color=LIGHT, lw=1.3, ls="--")
    for (name, v), f, c in zip(schemes(r).items(), forces(r).values(),
                              colors):
        plot_cut(ax2, r, v, color=c, lw=1.6, label=name)
        dashed = name == "truncated and shifted"
        plot_cut(ax3, r, f, color=c, lw=1.6, ls=(0, (3, 2)) if dashed
                 else "-")
    for ax, top in ((ax2, 0.0085), (ax3, 0.012)):
        ax.axhline(0, color=GRAY, lw=0.6)
        ax.axvline(RC, color=GRAY, lw=0.8, ls=":")
        ax.axvspan(RON, RC, color=GRAY, alpha=0.07, lw=0)
        # Labels above the plot, clear of the curves and the legend.
        for xpos, lab in ((RC, "$r_c$"), (RON, r"$r_\mathrm{on}$")):
            ax.text(xpos, top, lab, fontsize=9, ha="center",
                    va="bottom", clip_on=False)
        ax.set_xlim(1.85, 2.9)
        ax.set_xlabel(r"$r/\sigma$")
    ax2.set_ylim(-0.095, 0.006)
    ax2.set_title("(b)", loc="left", fontsize=10, pad=12)
    ax3.set_ylim(-0.32, 0.01)
    ax3.set_ylabel(r"$F\sigma/\epsilon$")
    ax3.set_title("(c)", loc="left", fontsize=10, pad=12)
    # One legend for (b) and (c), below the figure.
    handles, labels = ax2.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5,
               frameon=False, fontsize=7.5)
    fig.tight_layout(w_pad=1.0, rect=(0, 0.08, 1, 1))
    for ext in ("svg", "pdf"):
        fig.savefig(HERE / f"potential_cut.{ext}")
    print(f"V(r_c) = {lj(RC):.4f} epsilon")


if __name__ == "__main__":
    main()
