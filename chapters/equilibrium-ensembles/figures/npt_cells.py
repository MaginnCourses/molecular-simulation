"""Cells and molecules for the isothermal-isobaric ensemble figure (fig-npt).

The figure shows 16 systems whose walls can move, so the systems have
different volumes but the same number of molecules. The square is split
into two side-by-side blocks. Each block has its own row heights, and each
row its own wall position, so the horizontal walls do not line up across
the figure and no two cells have the same width and height. Every cell
holds N_PER_CELL molecules, placed at random (fixed seed) with a minimum
separation, and is shaded by an energy chosen at random, as in the
canonical and grand canonical figures. Double arrows mark three walls as
movable; each is placed where it is farthest from any molecule.

This script writes npt_cells.tex, which npt.tex draws. Run it before
building the figure:

    pixi run python chapters/equilibrium-ensembles/figures/npt_cells.py
    bash scripts/build_figures.sh chapters/equilibrium-ensembles/figures/npt.tex
"""

from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SIDE = 5.2  # side of the whole array, in cm (as in grandcanonical.tex)

# Each block: left edge, width, row heights (top row first), and the
# widths of the two cells in each row. Heights and widths sum to SIDE and
# to the block width.
BLOCKS = [
    (0.00, 2.45, [1.15, 1.45, 1.20, 1.40],
     [[1.05, 1.40], [1.30, 1.15], [1.20, 1.25], [1.45, 1.00]]),
    (2.45, 2.75, [1.40, 1.10, 1.50, 1.20],
     [[1.50, 1.25], [1.20, 1.55], [1.35, 1.40], [1.60, 1.15]]),
]
N_PER_CELL = 6
MARGIN = 0.13  # keep molecule centers this far inside each cell, in cm
MIN_SEP = 0.22  # minimum distance between molecule centers, in cm
ARROW_HALF = 0.24  # half-length of a double arrow, in cm


def place_molecules(rng, x0, y0, w, h):
    """Return N_PER_CELL random points in a cell, at least MIN_SEP apart."""
    points = []
    while len(points) < N_PER_CELL:
        p = rng.uniform([x0 + MARGIN, y0 + MARGIN],
                        [x0 + w - MARGIN, y0 + h - MARGIN])
        if all(np.hypot(*(p - q)) >= MIN_SEP for q in points):
            points.append(p)
    return points


def clearest_point(wall, molecules, vertical_arrow):
    """Point on a wall segment where a double arrow is farthest from molecules.

    wall is ((x1, y1), (x2, y2)). A vertical arrow crosses a horizontal
    wall; a horizontal arrow crosses a vertical wall.
    """
    (x1, y1), (x2, y2) = wall
    best, best_d = None, -1.0
    for t in np.linspace(0.2, 0.8, 61):  # stay away from the wall's ends
        cx, cy = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
        s = np.linspace(-ARROW_HALF, ARROW_HALF, 9)
        seg = (np.column_stack([np.full(9, cx), cy + s]) if vertical_arrow
               else np.column_stack([cx + s, np.full(9, cy)]))
        d = min(np.hypot(*(molecules - p).T).min() for p in seg)
        if d > best_d:
            best, best_d = (cx, cy), d
    return best


def main():
    rng = np.random.default_rng(seed=4)
    fills, balls, walls = [], [], []
    h_walls, v_walls = [], []  # horizontal and vertical wall segments
    molecules = []
    for bx, bw, heights, widths in BLOCKS:
        assert abs(sum(heights) - SIDE) < 1e-9
        assert all(abs(sum(row) - bw) < 1e-9 for row in widths)
        y_top = SIDE
        for h, row in zip(heights, widths):
            y0 = y_top - h
            x0 = bx
            for k, w in enumerate(row):
                shade = int(rng.integers(10, 45))
                fills.append(f"\\fill[microedge!{shade}!white] ({x0:.3f},"
                             f"{y0:.3f}) rectangle ++({w:.3f},{h:.3f});")
                for x, y in place_molecules(rng, x0, y0, w, h):
                    molecules.append((x, y))
                    balls.append(f"\\ball{{{x:.3f}}}{{{y:.3f}}}")
                x0 += w
                if k < len(row) - 1:  # wall between the two cells of a row
                    v_walls.append(((x0, y0), (x0, y_top)))
            if y0 > 1e-9:  # wall below this row, across this block only
                h_walls.append(((bx, y0), (bx + bw, y0)))
            y_top = y0
    v_walls.append(((BLOCKS[1][0], 0.0), (BLOCKS[1][0], SIDE)))  # divider
    for (x1, y1), (x2, y2) in h_walls + v_walls:
        walls.append(f"\\draw[inner] ({x1:.3f},{y1:.3f}) -- "
                     f"({x2:.3f},{y2:.3f});")

    # Double arrows: two across horizontal walls (cells grow taller or
    # shorter), one across a vertical wall (cells grow wider or narrower).
    molecules = np.array(molecules)
    arrows = []
    for wall, vertical in [(h_walls[2], True), (h_walls[3], True),
                           (v_walls[7], False)]:
        cx, cy = clearest_point(wall, molecules, vertical)
        if vertical:
            arrows.append(f"\\draw[move] ({cx:.3f},{cy - ARROW_HALF:.3f}) "
                          f"-- ({cx:.3f},{cy + ARROW_HALF:.3f});")
        else:
            arrows.append(f"\\draw[move] ({cx - ARROW_HALF:.3f},{cy:.3f}) "
                          f"-- ({cx + ARROW_HALF:.3f},{cy:.3f});")

    lines = ["% Generated by npt_cells.py; do not edit by hand."]
    lines += fills + balls + walls + arrows
    (HERE / "npt_cells.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
