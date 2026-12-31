"""Check that the course environment works on this computer.

Run it with:  pixi run check

Imports each package the course uses, compiles one small Numba function,
and runs one NumPy calculation with a known answer. Prints OK or FAILED
for each item, and exits with status 1 if anything failed.
"""

import contextlib
import importlib
import io
import sys
import warnings

# (module to import, name to show)
PACKAGES = [
    ("numpy", "NumPy"),
    ("scipy", "SciPy"),
    ("matplotlib", "matplotlib"),
    ("numba", "Numba"),
    ("MDAnalysis", "MDAnalysis"),
    ("pymbar", "pymbar"),
    ("rdkit", "RDKit"),
    ("mbuild", "mBuild"),
    ("foyer", "foyer"),
    ("gmso", "GMSO"),
    ("molsim", "molsim (course package)"),
]


def check_imports():
    """Import each package; return True if all imported."""
    ok = True
    for module, name in PACKAGES:
        try:
            # Some packages (pymbar) print notices on import that look
            # like errors but are not; hide them.
            with contextlib.redirect_stdout(io.StringIO()), \
                    warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mod = importlib.import_module(module)
            version = getattr(mod, "__version__", "")
            print(f"  {name} {version}".rstrip() + ": OK")
        except Exception as err:  # report any failure, keep going
            print(f"  {name}: FAILED ({err})")
            ok = False
    return ok


def check_numba():
    """Compile a small function with Numba and compare with NumPy."""
    import numpy as np
    from numba import njit

    @njit
    def sum_of_squares(x):
        total = 0.0
        for value in x:
            total += value * value
        return total

    x = np.arange(1000.0)
    # 0^2 + 1^2 + ... + 999^2 = 999 * 1000 * 1999 / 6
    exact = 999 * 1000 * 1999 / 6
    ok = sum_of_squares(x) == exact == np.sum(x * x)
    print(f"  Numba compile and run: {'OK' if ok else 'FAILED'}")
    return ok


def main():
    print("Course environment check")
    ok = check_imports()
    if ok:
        ok = check_numba()
    print("Everything works." if ok else "Some checks failed.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
