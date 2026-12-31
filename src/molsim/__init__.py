"""molsim: the Molecular Modeling and Simulation course teaching package.

Pure NumPy by default so it runs under Pyodide for layer-2 (quarto-live)
exercises. Numba is used only when importable, as an optional speedup with
identical results (see CLAUDE.md, Code conventions).
"""

import os

#: Set COURSE_QUICK=1 to shrink system sizes and step counts for CI.
#: Read in this one place; every notebook and example respects it.
QUICK = os.environ.get("COURSE_QUICK") == "1"
