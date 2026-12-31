#!/usr/bin/env bash
# Short runs of LAMMPS, GROMACS, and Cassandra, to check that the
# engines environment works on this computer. Takes about a minute.
#
# Run it with:  pixi run -e engines smoke
#
# Each program runs in its own folder under .smoke/ (ignored by git), so
# nothing in the repository changes. Build Cassandra first with
#   pixi run -e engines build-cassandra
set -uo pipefail

: "${PIXI_PROJECT_ROOT:?run this through pixi: pixi run -e engines smoke}"
HERE="$PIXI_PROJECT_ROOT/engines/smoke"
WORK="$PIXI_PROJECT_ROOT/.smoke"
rm -rf "$WORK"
mkdir -p "$WORK"
failed=0

report() {   # report <name> <status> <log>
    if [ "$2" -eq 0 ]; then
        echo "  $1: OK"
    else
        echo "  $1: FAILED (see $3)"
        failed=1
    fi
}

echo "LAMMPS"
mkdir -p "$WORK/lammps" && cd "$WORK/lammps"
lmp -in "$HERE/in.lj" -log log.lammps >out.txt 2>&1 \
    && grep -q "^Total wall time" log.lammps
report "LAMMPS (500 LJ atoms, 500 steps)" $? "$WORK/lammps/out.txt"

echo "GROMACS"
mkdir -p "$WORK/gromacs" && cd "$WORK/gromacs"
{ python "$HERE/make_argon_gro.py" start.gro \
    && gmx grompp -f "$HERE/argon.mdp" -c start.gro \
        -p "$HERE/argon.top" -o argon.tpr \
    && gmx mdrun -deffnm argon -ntmpi 1 -nt 2 \
    && test -s argon.edr; } >out.txt 2>&1
report "GROMACS (512 argon atoms, 500 steps)" $? "$WORK/gromacs/out.txt"

echo "Cassandra"
if ! command -v cassandra >/dev/null 2>&1; then
    echo "  Cassandra: NOT BUILT (run: pixi run -e engines build-cassandra)"
    failed=1
else
    cp -r "$CASSANDRA_DIR/Examples/NVT/water_spc" "$WORK/cassandra"
    cd "$WORK/cassandra"
    cassandra nvt.inp >out.txt 2>&1 \
        && grep -q "Cassandra simulation complete" out.txt
    report "Cassandra (600 SPC water, 100 sweeps)" $? \
        "$WORK/cassandra/out.txt"
fi

if [ "$failed" -eq 0 ]; then
    echo "All engines work."
else
    echo "Some engines failed; see the logs named above." >&2
fi
exit "$failed"
