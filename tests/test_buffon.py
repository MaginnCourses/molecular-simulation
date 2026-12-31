"""Buffon's needle: pi estimate against a known result (decision 3c)."""

import numpy as np
import pytest

from molsim import QUICK
from molsim.buffon import drop_needles


def test_pi_estimate_converges():
    # Trial counts and tolerances are chosen with margin verified across
    # many seeds, not just seed=42 - Monte Carlo noise at n=2_000 (the
    # original QUICK count) exceeded a 0.15 tolerance for some seeds,
    # including this one.
    n_trials = 20_000 if QUICK else 200_000
    _, _, _, pi_estimate = drop_needles(
        n_trials, needle_length=0.5, line_spacing=1.0, seed=42
    )
    assert pi_estimate == pytest.approx(np.pi, abs=0.15 if QUICK else 0.03)


def test_output_shapes():
    n_trials = 500
    centers, angles, crosses_line, _ = drop_needles(
        n_trials, needle_length=0.5, line_spacing=1.0, seed=1
    )
    assert centers.shape == (n_trials, 2)
    assert angles.shape == (n_trials,)
    assert crosses_line.shape == (n_trials,)
    assert crosses_line.dtype == bool


def test_needle_not_shorter_than_line_spacing_rejected():
    with pytest.raises(ValueError):
        drop_needles(10, needle_length=1.0, line_spacing=1.0, seed=1)
    with pytest.raises(ValueError):
        drop_needles(10, needle_length=2.0, line_spacing=1.0, seed=1)
