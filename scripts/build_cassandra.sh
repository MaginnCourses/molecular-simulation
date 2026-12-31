#!/usr/bin/env bash
# Download and compile the course version of Cassandra (Ed Maginn's
# modernized code, github.com/MaginnGroup/Cassandra), then put the
# executable on the engines environment's PATH as `cassandra`.
#
# Run it with:  pixi run -e engines build-cassandra
#
# The source goes in .cassandra/Cassandra/ inside this repository (ignored
# by git). CASSANDRA_DIR points there (see pixi.toml), so the helper
# scripts in $CASSANDRA_DIR/Scripts work as the Cassandra examples
# describe. Rerun this script after the course tag moves, or after
# `pixi install` recreates the environment. See DECISIONS.md, decision 2h.
set -euo pipefail

# The commit to build: a tag, a branch, or a commit hash. Override with
#   CASSANDRA_REF=<ref> pixi run -e engines build-cassandra
# A full commit hash is needed; GitHub will not fetch a short one.
# Commit d3f4f45 (branch pixi-env, 2026-12-31) compiles with -O2 by
# default. TODO (Ed, 2026-12-31): replace it with the course tag (for
# example course-2027s) once Cassandra is checked for the MC chapter.
REF="${CASSANDRA_REF:-d3f4f455807ec33115f6aed20498cdeac600628d}"
REPO="https://github.com/MaginnGroup/Cassandra.git"

: "${PIXI_PROJECT_ROOT:?run this through pixi: pixi run -e engines build-cassandra}"
: "${CONDA_PREFIX:?run this through pixi: pixi run -e engines build-cassandra}"
SRC="$PIXI_PROJECT_ROOT/.cassandra/Cassandra"

# On macOS, conda's compilers link against Apple's system libraries,
# which come with the Command Line Tools.
if [ "$(uname)" = "Darwin" ] && ! xcode-select -p >/dev/null 2>&1
then
    echo "Cassandra needs Apple's Command Line Tools. Install them with" >&2
    echo "    xcode-select --install" >&2
    echo "then run this command again." >&2
    exit 1
fi

echo "Cassandra: fetching $REF"
rm -rf "$SRC"
mkdir -p "$SRC"
git -C "$SRC" init -q
git -C "$SRC" remote add origin "$REPO"
# Leave out Cassandra's regression-test suite: it holds a second copy of
# the examples (about 400 MB on disk) and students don't run it. The
# fetch brings the commit without file contents (--filter=blob:none);
# the checkout then downloads only the files the sparse pattern keeps.
git -C "$SRC" sparse-checkout set --no-cone '/*' '!/Scripts/testSuite/'
# Fetching a single commit works for tags, branches, and commit hashes.
git -C "$SRC" fetch -q --depth 1 --filter=blob:none origin "$REF"
git -C "$SRC" -c advice.detachedHead=false checkout -q FETCH_HEAD
COMMIT="$(git -C "$SRC" rev-parse HEAD)"

# The Makefile calls the compiler `gfortran`. On Linux, conda's compiler
# is installed under a prefixed name (in $FC), so give it the plain name.
SHIM="$PIXI_PROJECT_ROOT/.cassandra/bin"
mkdir -p "$SHIM"
if ! command -v gfortran >/dev/null 2>&1; then
    ln -sf "$(command -v "${FC:?no Fortran compiler found}")" \
        "$SHIM/gfortran"
fi
export PATH="$SHIM:$PATH"

echo "Cassandra: compiling (about a minute)"
LOG="$PIXI_PROJECT_ROOT/.cassandra/build.log"
# On Linux the linker must be told about libxdrfile, which the bundled
# libgmxfort depends on; Apple's linker finds it without help. Linking
# it directly also lets the program find it at run time.
# TODO (Ed, 2026-12-31): fix in Cassandra's Makefile.gfortran (add
# -lxdrfile to LIBS), then remove this.
MAKE_ARGS=()
if [ "$(uname)" = "Linux" ]; then
    LIB="$SRC/Libraries/locals/gfortran/local"
    MAKE_ARGS+=("LIBS=-I$LIB/include -L$LIB/lib -lgmxfort -lxdrfile")
fi
if ! make -C "$SRC/Src" -f Makefile.gfortran ${MAKE_ARGS[@]+"${MAKE_ARGS[@]}"} \
        >"$LOG" 2>&1; then
    tail -20 "$LOG"
    echo "Cassandra build failed; the full log is $LOG" >&2
    exit 1
fi

install -m 755 "$SRC/Src/cassandra_gfortran.exe" "$CONDA_PREFIX/bin/cassandra"
echo "$COMMIT" >"$PIXI_PROJECT_ROOT/.cassandra/COMMIT"
echo "Cassandra: built commit $COMMIT"
echo "Cassandra: run it with  pixi run -e engines cassandra input.inp"
