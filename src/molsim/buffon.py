"""Buffon's needle: estimating pi by dropping needles on ruled lines.

Ed's original Fortran demo (molecular-simulation-private/Demos/Buffon/
buffon.f) only ever reported the final pi estimate as a number. This
reimplements the same experiment so the needles themselves - their
positions, angles, and which ones crossed a line - are available for
plotting, not just the aggregate estimate.
"""

import numpy as np


def drop_needles(n_trials, needle_length, line_spacing, seed=None):
    """Simulate Buffon's needle experiment.

    Drops `n_trials` needles of length `needle_length` onto a plane ruled
    with horizontal parallel lines `line_spacing` apart, and reports which
    needles cross a line. Classically, the crossing probability is
    ``2 * needle_length / (pi * line_spacing)``, so pi can be estimated
    from the observed crossing fraction.

    Parameters
    ----------
    n_trials : int
        Number of needles to drop.
    needle_length : float
        Needle length, in the same units as `line_spacing`. Must be
        strictly less than `line_spacing` - the crossing-probability
        formula used here only holds for a needle shorter than the line
        spacing (matches the constraint in Ed's original Fortran demo).
    line_spacing : float
        Distance between adjacent ruled lines, in arbitrary length units.
    seed : int, optional
        Random number generator seed, for reproducible results.

    Returns
    -------
    centers : ndarray, shape (n_trials, 2)
        (x, y) coordinates of each needle's center. x is spread out
        arbitrarily, just so a plot of the needles doesn't overlap; only
        y (the position relative to the ruled lines) affects crossing.
    angles : ndarray, shape (n_trials,)
        Each needle's orientation, in radians measured from the x-axis.
    crosses_line : ndarray of bool, shape (n_trials,)
        Whether each needle crosses one of the ruled lines.
    pi_estimate : float
        The estimate of pi from all `n_trials` needles:
        ``2 * needle_length * n_trials / (line_spacing * n_crossings)``.
        ``nan`` if none of the needles crossed a line (only likely for a
        very small `n_trials`).
    """
    if needle_length >= line_spacing:
        raise ValueError(
            "needle_length must be strictly less than line_spacing - the "
            "crossing formula used here only holds for a needle shorter "
            "than the line spacing"
        )

    rng = np.random.default_rng(seed)

    # A needle's crossing behavior depends only on where its center falls
    # within one gap between two adjacent lines (lines are at y = 0,
    # line_spacing, 2 * line_spacing, ...), so y is drawn uniformly over
    # one gap. x has no effect on crossing; it just spreads needles out
    # for a plot.
    y = rng.uniform(0.0, line_spacing, size=n_trials)
    x = rng.uniform(0.0, 4.0 * line_spacing, size=n_trials)
    angles = rng.uniform(0.0, 2.0 * np.pi, size=n_trials)

    half_y_span = 0.5 * needle_length * np.abs(np.sin(angles))
    crosses_line = (y - half_y_span < 0.0) | (y + half_y_span > line_spacing)

    centers = np.column_stack([x, y])
    n_crossings = int(np.count_nonzero(crosses_line))
    if n_crossings == 0:
        pi_estimate = float("nan")
    else:
        pi_estimate = 2.0 * needle_length * n_trials / (line_spacing * n_crossings)

    return centers, angles, crosses_line, pi_estimate
