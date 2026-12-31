"""Every cross-reference label in the book must be unique.

Quarto keeps one list of labels (``{#eq-...}``, ``{#sec-...}``,
``{#fig-...}``, ...) for the whole book. If two chapters define the same
label, it does not complain. It silently points every reference to one
of them, so a reference can land on the wrong equation in another
chapter. This happened with ``eq-lagrange``, used for both Lagrange's
equations of motion (Chapter 3) and the Lagrange multiplier condition
(Chapter 2).
"""

import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# A label is "{#" followed by a Quarto cross-reference prefix and a name.
LABEL = re.compile(
    r"\{#((?:eq|sec|fig|tbl|lst|thm|lem|cor|prp|cnj|def|exm|exr|sol|rem)"
    r"-[A-Za-z0-9_:-]+)"
)


def book_files():
    """The .qmd files in the render list of _quarto.yml.

    Read with a small parser rather than PyYAML, to avoid a dependency.
    """
    lines = (ROOT / "_quarto.yml").read_text().splitlines()
    files, in_render = [], False
    for line in lines:
        if line.strip() == "render:":
            in_render = True
            continue
        if in_render:
            item = re.match(r"\s+-\s+(\S+\.qmd)\s*$", line)
            if item:
                files.append(ROOT / item.group(1))
            elif line.strip() and not line.strip().startswith("#"):
                break
    return files


def test_render_list_found():
    files = book_files()
    assert len(files) > 5
    assert all(f.exists() for f in files), [str(f) for f in files if not f.exists()]


def test_labels_are_unique():
    where = defaultdict(list)
    for path in book_files():
        for lineno, line in enumerate(path.read_text().splitlines(), start=1):
            for label in LABEL.findall(line):
                where[label].append(f"{path.relative_to(ROOT)}:{lineno}")
    duplicates = {k: v for k, v in where.items() if len(v) > 1}
    assert not duplicates, "Labels defined more than once:\n" + "\n".join(
        f"  {k}: {', '.join(v)}" for k, v in sorted(duplicates.items())
    )
