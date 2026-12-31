# Engines

Inputs and scripts for the research codes (LAMMPS, GROMACS, Cassandra),
run the way they are used in research.

Third-party force-field files, datasets, or structures placed here must
record their source and license in this folder.

## Smoke tests

`smoke/` holds tiny inputs that check the engines environment works:
a 500-atom Lennard-Jones NVE run for LAMMPS (`in.lj`), a 512-atom
liquid argon NVT run for GROMACS (`argon.mdp`, `argon.top`, and
`make_argon_gro.py`, which writes the starting lattice), and Cassandra's
own SPC water NVT example, copied from `$CASSANDRA_DIR/Examples`. Run
them with `pixi run -e engines smoke`. All inputs here were written for
this course. The argon parameters (sigma = 0.3405 nm, epsilon/k_B =
119.8 K) are the standard values from the literature.
