"""Smoke test that the package installs and COURSE_QUICK is wired up.

Chapter-specific tests (LJ energies, energy conservation, MC sampling,
block averaging) are added as each chapter's code is written
(see DECISIONS.md, decision 3c).
"""

import os

import molsim


def test_course_quick_reads_environment(monkeypatch):
    monkeypatch.setenv("COURSE_QUICK", "1")
    import importlib

    importlib.reload(molsim)
    assert molsim.QUICK is True
