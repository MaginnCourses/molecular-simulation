"""Partial charges and dipole moments of ethanol (Section 5.6.5,
tbl-ethanol-charges and the live dipole cell), from OPLS-AA and from
AM1-BCC as used with GAFF2.

Builds one ethanol geometry for each of the two conformers about the
C-O bond (H-O-C-C trans, 180 degrees, and gauche, 60 degrees) with
RDKit and MMFF94, then

- types the trans geometry with foyer's OPLS-AA and reads the charges
  that come with the types, and
- runs antechamber (AmberTools, ``amber`` pixi environment) on each
  geometry to get GAFF2 types and AM1-BCC charges.

It prints the charges, the dipole moment of each geometry with each of
the three charge sets, and the coordinates used in the book's live
cell. MMFF94 supplies a reasonable geometry that belongs to neither
force field being compared, and holding the geometry fixed isolates
the effect of the charges. Antechamber relaxes the geometry with AM1
before computing charges (a local minimization, which normally stays
in the conformer it starts from), which is one reason
the AM1-BCC charges depend on the conformer it is given.

Run from the repository root (needs both environments installed):

    pixi run python chapters/intermolecular-interactions/tables/ethanol_charges.py
"""

from pathlib import Path
import subprocess
import tempfile

import numpy as np
import parmed
from foyer import Forcefield
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolTransforms

REPO_ROOT = Path(__file__).resolve().parents[3]
ANTECHAMBER = REPO_ROOT / ".pixi/envs/amber/bin/antechamber"
# 1 e*A in debye: e = 1.602176634e-19 C, 1 D = 3.33564e-30 C m
D_PER_E_ANGSTROM = 4.80320


def build_ethanol(hocc_deg, seed=2027):
    """Return an RDKit ethanol with H-O-C-C set to hocc_deg (MMFF)."""
    mol = Chem.AddHs(Chem.MolFromSmiles("CCO"))
    AllChem.EmbedMolecule(mol, randomSeed=seed)
    # Atom order from AddHs: C0 C1 O2, then H3-H5 on C0, H6-H7 on C1,
    # H8 on O2.
    conf = mol.GetConformer()
    rdMolTransforms.SetDihedralDeg(conf, 0, 1, 2, 8, hocc_deg)
    props = AllChem.MMFFGetMoleculeProperties(mol)
    ff = AllChem.MMFFGetMoleculeForceField(mol, props)
    ff.MMFFAddTorsionConstraint(0, 1, 2, 8, False,
                                hocc_deg, hocc_deg, 1.0e4)
    ff.Minimize(maxIts=5000)
    return mol


def dipole_debye(xyz, charges):
    """Dipole moment magnitude (D) of point charges (e) at xyz (A)."""
    mu = (np.asarray(charges)[:, None] * np.asarray(xyz)).sum(axis=0)
    return np.linalg.norm(mu) * D_PER_E_ANGSTROM


def opls_charges(mol, workdir):
    """Atom types and charges from foyer's OPLS-AA."""
    pdb = workdir / "ethanol_opls.pdb"
    Chem.MolToPDBFile(mol, str(pdb))
    structure = parmed.load_file(str(pdb), structure=True)
    typed = Forcefield(name="oplsaa").apply(structure)
    return ([a.type for a in typed.atoms],
            [a.charge for a in typed.atoms])


def am1bcc_charges(mol, workdir, tag):
    """GAFF2 types and AM1-BCC charges from antechamber."""
    pdb = workdir / f"ethanol_{tag}.pdb"
    out = workdir / f"ethanol_{tag}.mol2"
    Chem.MolToPDBFile(mol, str(pdb))
    subprocess.run(
        [str(ANTECHAMBER), "-i", pdb.name, "-fi", "pdb",
         "-o", out.name, "-fo", "mol2", "-c", "bcc", "-nc", "0",
         "-at", "gaff2", "-pf", "y"],
        cwd=workdir, check=True, capture_output=True)
    types, charges = [], []
    in_atoms = False
    for line in out.read_text().splitlines():
        if line.startswith("@<TRIPOS>"):
            in_atoms = line.strip() == "@<TRIPOS>ATOM"
            continue
        if in_atoms and line.strip():
            fields = line.split()
            types.append(fields[5])
            charges.append(float(fields[8]))
    return types, charges


def main():
    labels = ["C (CH3)", "C (CH2)", "O", "H (CH3)", "H (CH3)",
              "H (CH3)", "H (CH2)", "H (CH2)", "H (O)"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        mols = {"trans": build_ethanol(180.0),
                "gauche": build_ethanol(60.0)}
        o_types, o_q = opls_charges(mols["trans"], work)
        bcc = {tag: am1bcc_charges(m, work, tag)
               for tag, m in mols.items()}

    print("Charges (e), trans geometry")
    print(f"{'atom':10s} {'OPLS type':10s} {'q':>7s}  "
          f"{'GAFF2':6s} {'AM1-BCC':>8s} {'(gauche)':>9s}")
    g_t, g_q = bcc["trans"]
    for k, lab in enumerate(labels):
        print(f"{lab:10s} {o_types[k]:10s} {o_q[k]:7.3f}  "
              f"{g_t[k]:6s} {g_q[k]:8.4f} {bcc['gauche'][1][k]:9.4f}")
    print(f"net charge: OPLS {sum(o_q):+.4f}, AM1-BCC "
          f"{sum(g_q):+.4f}")

    print("\nDipole moments (D): each charge set on each geometry")
    print(f"{'geometry':9s} {'OPLS-AA':>8s} {'BCC(trans)':>11s} "
          f"{'BCC(gauche)':>12s}")
    for tag, mol in mols.items():
        xyz = mol.GetConformer().GetPositions()
        print(f"{tag:9s} {dipole_debye(xyz, o_q):8.2f} "
              f"{dipole_debye(xyz, bcc['trans'][1]):11.2f} "
              f"{dipole_debye(xyz, bcc['gauche'][1]):12.2f}")

    print("\nCoordinates (A) for the live cell")
    for tag, mol in mols.items():
        print(tag)
        for lab, p in zip(labels, mol.GetConformer().GetPositions()):
            print(f"  {lab:8s} {p[0]:7.3f} {p[1]:7.3f} {p[2]:7.3f}")


if __name__ == "__main__":
    main()
