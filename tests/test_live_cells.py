"""Run every quarto-live Python cell in the book under ordinary Python.

The ```{pyodide} cells in the chapters run in the reader's browser,
so a render never executes them and an error in one would go
unnoticed. This test extracts each cell and runs it here, with the
same packages (decision 3e). Cells that need the browser (for
example, interactive input) are not expected in the book.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CELL = re.compile(r"^```\{pyodide\}[^\n]*\n(.*?)^```\s*$",
                  re.DOTALL | re.MULTILINE)


def _cells():
    """Yield (id, source) for every pyodide cell in the chapters."""
    for qmd in sorted((ROOT / "chapters").rglob("*.qmd")):
        text = qmd.read_text(encoding="utf-8")
        for i, match in enumerate(CELL.finditer(text), start=1):
            yield pytest.param(match.group(1),
                               id=f"{qmd.stem}-{i}")


CELLS = list(_cells())


@pytest.mark.parametrize("source", CELLS)
def test_live_cell_runs(source):
    # Quarto-live option lines (#| ...) are comments to Python.
    exec(compile(source, "<pyodide cell>", "exec"), {})


def test_cells_found():
    # Guards against the pattern silently matching nothing.
    assert CELLS, "no ```{pyodide} cells found in chapters/"
