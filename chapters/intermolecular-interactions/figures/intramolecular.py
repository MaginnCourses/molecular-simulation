"""Generate the data figures of Section 5.5 (Intramolecular Interactions).

Two figures, drawn from the equations in the text:

- ``bond_morse``: the harmonic and Morse bond potentials for parameters
  typical of a C-C single bond (fig-bond-morse). Left, the full curves up
  to dissociation; right, a close-up of the bottom of the well with the
  thermal energy at 300 K marked.
- ``torsion_butane``: the torsion potential of n-butane in the TraPPE-UA
  model, with its three Fourier terms and the trans and gauche states
  marked (fig-torsion-butane). Angles use the IUPAC convention, with
  trans at 180 degrees.

Parameters:

- Harmonic C-C: the AMBER CT-CT force constant, 310 kcal/mol/A^2 in
  AMBER's convention k (l - l0)^2 (no factor of 1/2), so k_b = 620
  kcal/mol/A^2 = 2594 kJ/mol/A^2 in the convention of the text, and
  l0 = 1.526 A (Cornell et al. 1995).
- Morse C-C: well depth D_e = 350 kJ/mol, roughly the C-C bond
  dissociation energy in ethane; the width a is chosen so the Morse
  curvature at the minimum equals the harmonic k_b, a = (k_b/2D_e)^(1/2).
- TraPPE-UA torsion (Martin and Siepmann 1998; values checked against
  the TraPPE website, 2026-12-15):
  c1/k_B = 355.03 K, c2/k_B = -68.19 K, c3/k_B = 791.32 K in
  V = c1 (1 + cos phi) + c2 (1 - cos 2 phi) + c3 (1 + cos 3 phi).
  In the OPLS form of the text, V_n = 2 c_n.

Run from the repository root:

    pixi run python chapters/intermolecular-interactions/figures/intramolecular.py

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
KB = 0.0083144626  # Boltzmann constant, kJ/(mol K)

# Bond parameters (kJ/mol, angstrom)
KB_CC = 2 * 310 * 4.184  # harmonic force constant, kJ/mol/A^2
L0_CC = 1.526  # equilibrium length, A
D_CC = 350.0  # Morse well depth, kJ/mol
A_CC = np.sqrt(KB_CC / (2 * D_CC))  # Morse width, 1/A

# TraPPE-UA butane torsion, as OPLS Fourier coefficients in kJ/mol
V1, V2, V3 = (2 * KB * c for c in (355.03, -68.19, 791.32))


def harmonic(ell):
    """Harmonic bond energy (kJ/mol) at length ell (A)."""
    return 0.5 * KB_CC * (ell - L0_CC) ** 2


def morse(ell):
    """Morse bond energy (kJ/mol) at length ell (A), zero at the minimum."""
    return D_CC * (1 - np.exp(-A_CC * (ell - L0_CC))) ** 2


def torsion_terms(phi):
    """The three OPLS Fourier terms (kJ/mol) at dihedral phi (radians)."""
    return (0.5 * V1 * (1 + np.cos(phi)),
            0.5 * V2 * (1 - np.cos(2 * phi)),
            0.5 * V3 * (1 + np.cos(3 * phi)))


def save(fig, name):
    for ext in ("svg", "pdf"):
        fig.savefig(HERE / f"{name}.{ext}")
    plt.close(fig)


def bond_morse():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 3.2))
    # Left: the whole well, out to dissociation
    ell = np.linspace(1.15, 4.0, 600)
    ax1.axhline(D_CC, color=GRAY, linestyle=":", linewidth=1)
    ax1.annotate(r"$D_e$", (3.6, D_CC), xytext=(3.62, D_CC - 45),
                 fontsize=11)
    ax1.plot(ell, harmonic(ell), "--", color=ORANGE, linewidth=1.6,
             label="harmonic")
    ax1.plot(ell, morse(ell), color=BLUE, linewidth=2.0, label="Morse")
    ax1.set_xlim(1.15, 4.0)
    ax1.set_ylim(0, 500)
    ax1.set_xlabel(r"bond length, $\ell$ (Å)")
    ax1.set_ylabel(r"$\mathcal{V}_b$ (kJ/mol)")
    ax1.legend(loc="lower right", frameon=False, fontsize=9)
    # Right: the bottom of the well, where molecules spend their time
    ell = np.linspace(1.40, 1.66, 400)
    kt = KB * 300
    ax2.plot(ell, harmonic(ell), "--", color=ORANGE, linewidth=1.6)
    ax2.plot(ell, morse(ell), color=BLUE, linewidth=2.0)
    ax2.axhline(kt, color=GRAY, linestyle=":", linewidth=1)
    ax2.annotate(r"$k_\mathrm{B}T$ at 300 K", (1.403, kt),
                 xytext=(1.403, kt - 1.6), fontsize=8.5, color="#555555")
    ax2.set_xlim(1.40, 1.66)
    ax2.set_ylim(0, 20)
    ax2.set_xlabel(r"bond length, $\ell$ (Å)")
    fig.tight_layout()
    save(fig, "bond_morse")


def torsion_butane():
    phi = np.radians(np.linspace(0, 360, 721))
    t1, t2, t3 = torsion_terms(phi)
    total = t1 + t2 + t3
    deg = np.degrees(phi)
    fig, ax = plt.subplots(figsize=(5.6, 3.5))
    ax.axhline(0, color="black", linewidth=0.8)
    ax.plot(deg, t1, ":", color=GRAY, linewidth=1.3,
            label=r"$\frac{1}{2}V_1(1+\cos\phi)$")
    ax.plot(deg, t2, "-.", color=PURPLE, linewidth=1.3,
            label=r"$\frac{1}{2}V_2(1-\cos 2\phi)$")
    ax.plot(deg, t3, "--", color=ORANGE, linewidth=1.3,
            label=r"$\frac{1}{2}V_3(1+\cos 3\phi)$")
    ax.plot(deg, total, color=BLUE, linewidth=2.2, label="total")
    # Mark the three minima
    for x, name in ((63.5, r"gauche$^+$"), (180, "trans"),
                    (296.5, r"gauche$^-$")):
        ax.annotate(name, (x, 0), xytext=(x, -2.9), ha="center",
                    fontsize=10)
    ax.annotate("cis", (0, total[0]), xytext=(8, total[0] - 0.4),
                fontsize=10)
    ax.set_xlim(0, 360)
    ax.set_xticks(range(0, 361, 60))
    ax.set_ylim(-4, 21)
    ax.set_xlabel(r"dihedral angle, $\phi$ (degrees)")
    ax.set_ylabel(r"$\mathcal{V}_\phi$ (kJ/mol)")
    ax.legend(loc="upper center", frameon=False, fontsize=8.5, ncol=2,
              bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout()
    save(fig, "torsion_butane")


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    # Checks on the equations the figures are drawn from: same curvature
    # at the minimum, trans at zero, cis barrier and gauche energy as in
    # the text.
    h = 1e-4
    curv = (morse(L0_CC + h) - 2 * morse(L0_CC) + morse(L0_CC - h)) / h**2
    assert abs(curv - KB_CC) / KB_CC < 1e-4
    assert abs(sum(torsion_terms(np.pi))) < 1e-12
    assert abs(sum(torsion_terms(0.0)) - 19.06) < 0.01
    assert abs(sum(torsion_terms(np.radians(63.45))) - 3.47) < 0.01
    bond_morse()
    torsion_butane()


if __name__ == "__main__":
    main()
