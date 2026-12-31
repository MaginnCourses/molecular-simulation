"""Write a simple cubic lattice of 512 argon atoms as a .gro file.

The box edge, 2.875 nm, gives about 21.5 atoms/nm^3, close to liquid
argon near 100 K. Usage: python make_argon_gro.py start.gro
"""
import sys

n_side = 8                # atoms along each edge; 8**3 = 512
box = 2.875               # box edge (nm)
a = box / n_side          # lattice spacing (nm)

lines = ["Liquid argon smoke test", f"{n_side**3:5d}"]
i = 0
for ix in range(n_side):
    for iy in range(n_side):
        for iz in range(n_side):
            i += 1
            x, y, z = (a * (k + 0.5) for k in (ix, iy, iz))
            lines.append(f"{i:5d}AR      AR{i:5d}"
                         f"{x:8.3f}{y:8.3f}{z:8.3f}")
lines.append(f"{box:10.5f}{box:10.5f}{box:10.5f}")
with open(sys.argv[1], "w") as f:
    f.write("\n".join(lines) + "\n")
