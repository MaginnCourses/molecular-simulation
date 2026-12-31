"""Draw the structures in the SMILES table of Section 5.6.2 (tbl-smiles).

One small skeletal-formula drawing per molecule, written as
``smiles_<name>.svg`` (web) and ``smiles_<name>.pdf`` (book) next to
this script. Each drawing is made from the SMILES string itself: RDKit
parses the string and lays the molecule out in 2-D, and matplotlib
draws it in the book's style (_matplotlib-common.mplstyle), so the
picture cannot disagree with the string in the table.

Conventions are those of ordinary skeletal formulas: carbons and the
hydrogens on them are not labeled, other atoms are labeled with their
hydrogens (OH), charges are shown on the atom (or, for the central
atom of PF6-, outside the drawing), and aromatic rings are drawn in
one Kekule form. Every drawing uses the same bond length on
the page, so the molecules appear at the same scale in the table (except PF6-, drawn
a little larger so its crowded labels stay readable).

The script also checks each string: it must parse, and its molecular
formula must be the one written here, so a typo in a SMILES string
stops the script instead of drawing the wrong molecule.

Run from the repository root:

    pixi run python chapters/intermolecular-interactions/figures/smiles_structures.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

# (file name, SMILES, expected formula). Order follows tbl-smiles.
MOLECULES = [
    ("butane", "CCCC", "C4H10"),
    ("isobutane", "CC(C)C", "C4H10"),
    ("ethanol", "CCO", "C2H6O"),
    ("acetic_acid", "CC(=O)O", "C2H4O2"),
    ("cyclohexane", "C1CCCCC1", "C6H12"),
    ("benzene", "c1ccccc1", "C6H6"),
    ("bmim", "CCCCn1cc[n+](C)c1", "C8H15N2+"),
    ("pf6", "F[P-](F)(F)(F)(F)F", "F6P-"),
]

BOND_INCHES = 0.22     # length of one bond on the page
# PF6- has six labels crowded around one atom, so it is drawn larger
# to keep its bonds visible between the letters.
SCALE = {"pf6": 1.35}
LINE_COLOR = "#222222"
LINE_WIDTH = 1.1
FONT_SIZE = 9
LABEL_GAP = 0.32       # bond trimmed at a labeled atom, in bond lengths
DOUBLE_GAP = 0.16      # spacing of the two lines of a double bond
RING_TRIM = 0.15       # inner line of a ring double bond is shorter


def layout(smiles):
    """Parse a SMILES string and return the molecule with 2-D coordinates.

    Coordinates are scaled so that the mean bond length is 1. Aromatic
    rings are converted to one Kekule structure, so that every bond is
    drawn as single or double.
    """
    mol = Chem.MolFromSmiles(smiles)
    Chem.Kekulize(mol, clearAromaticFlags=True)
    rdDepictor.SetPreferCoordGen(True)
    rdDepictor.Compute2DCoords(mol)
    xy = mol.GetConformer().GetPositions()[:, :2]
    lengths = [np.linalg.norm(xy[b.GetBeginAtomIdx()]
                              - xy[b.GetEndAtomIdx()])
               for b in mol.GetBonds()]
    xy = (xy - xy.mean(axis=0)) / np.mean(lengths)
    return mol, xy


def label(atom):
    """Return the parts of an atom's label, or None for a carbon.

    The parts are the element symbol, the hydrogens on the atom as text
    ("H" or "H$_2$", empty if none), and the charge sign ("+", "-", or
    empty).
    """
    if atom.GetSymbol() == "C":
        return None
    n_h = atom.GetTotalNumHs()
    hyd = "" if n_h == 0 else ("H" if n_h == 1 else f"H$_{n_h}$")
    charge = atom.GetFormalCharge()
    sign = "+" if charge > 0 else ("\u2212" if charge < 0 else "")
    return atom.GetSymbol(), hyd, sign


def ring_center(mol, xy, bond):
    """Center of the smallest ring containing a bond, or None."""
    rings = [r for r in mol.GetRingInfo().BondRings()
             if bond.GetIdx() in r]
    if not rings:
        return None
    ring = min(rings, key=len)
    atoms = {mol.GetBondWithIdx(i).GetBeginAtomIdx() for i in ring}
    return xy[sorted(atoms)].mean(axis=0)


def draw(mol, xy, path_stem, scale=1.0):
    """Draw one molecule and save it as SVG and PDF.

    ``scale`` multiplies the bond length on the page.
    """
    labels = [label(a) for a in mol.GetAtoms()]
    # Where each text item goes: the symbol on the atom, its hydrogens
    # on the side away from its bonds (HO-C, but C-OH), and its charge
    # at the upper right. A charged atom with four or more bonds (the
    # P of PF6-) has no free corner, so its charge goes outside the
    # drawing, as for the whole ion.
    texts, ion_sign = [], ""
    for atom, parts in zip(mol.GetAtoms(), labels):
        if parts is None:
            continue
        sym, hyd, sign = parts
        x, y = xy[atom.GetIdx()]
        texts.append((x, y, sym, FONT_SIZE))
        if hyd:
            nbrs = [n.GetIdx() for n in atom.GetNeighbors()]
            dx = np.mean(xy[nbrs, 0]) - x if nbrs else -1.0
            side = -1.0 if dx > 0 else 1.0
            texts.append((x + side * 0.38, y, hyd, FONT_SIZE))
        if sign and atom.GetDegree() >= 4:
            ion_sign = sign
        elif sign:
            texts.append((x + 0.28, y + 0.25, sign, FONT_SIZE - 2))
    pad = 0.35
    pts = np.array([[t[0], t[1]] for t in texts] + list(xy))
    lo = pts.min(axis=0) - pad - np.array([0.2, 0.1])
    hi = pts.max(axis=0) + pad + np.array([0.2, 0.1])
    if ion_sign:
        hi = hi + np.array([0.35, 0.0])
        texts.append((hi[0] - 0.25, hi[1] - 0.3, ion_sign, FONT_SIZE))
    size = (hi - lo) * BOND_INCHES * scale
    fig = plt.figure(figsize=size)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_aspect("equal")
    ax.axis("off")

    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        p, q = xy[i].copy(), xy[j].copy()
        u = (q - p) / np.linalg.norm(q - p)
        # Stop the bond short of a labeled atom, so it doesn't
        # run into the letters.
        if labels[i]:
            p = p + LABEL_GAP * u
        if labels[j]:
            q = q - LABEL_GAP * u
        normal = np.array([-u[1], u[0]])
        style = dict(color=LINE_COLOR, lw=LINE_WIDTH,
                     solid_capstyle="round")
        double = bond.GetBondType() == Chem.BondType.DOUBLE
        center = ring_center(mol, xy, bond)
        if double and center is not None:
            # Ring double bond: the full bond plus a shorter line
            # inside the ring.
            ax.plot(*zip(p, q), **style)
            side = np.sign(np.dot(center - p, normal))
            off = side * DOUBLE_GAP * 1.4 * normal
            trim = RING_TRIM * (q - p)
            ax.plot(*zip(p + off + trim, q + off - trim), **style)
        elif double:
            # Chain double bond (C=O): two lines centered on the bond.
            off = 0.5 * DOUBLE_GAP * normal
            ax.plot(*zip(p + off, q + off), **style)
            ax.plot(*zip(p - off, q - off), **style)
        else:
            ax.plot(*zip(p, q), **style)

    for x, y, text, size in texts:
        ax.text(x, y, text, ha="center", va="center",
                fontsize=size, color=LINE_COLOR)

    for ext in ("svg", "pdf"):
        fig.savefig(f"{path_stem}.{ext}", bbox_inches=None,
                    pad_inches=0, transparent=True)
    plt.close(fig)


def main():
    plt.style.use(REPO_ROOT / "_matplotlib-common.mplstyle")
    for name, smiles, formula in MOLECULES:
        mol, xy = layout(smiles)
        found = CalcMolFormula(Chem.MolFromSmiles(smiles))
        if found != formula:
            raise ValueError(f"{name}: {smiles} is {found}, "
                             f"expected {formula}")
        draw(mol, xy, HERE / f"smiles_{name}", SCALE.get(name, 1.0))
        print(f"smiles_{name}: {smiles} ({formula})")


if __name__ == "__main__":
    main()
