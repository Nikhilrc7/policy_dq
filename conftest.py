"""Root conftest.py — ensures tests run with the project root as the working directory.

Tests use relative paths to sample_data/ and sample_rules/. This fixture changes
the working directory to the project root before each test so pytest works correctly
regardless of which directory it is invoked from.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def set_project_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Change cwd to the project root for every test."""
    project_root = Path(__file__).parent
    monkeypatch.chdir(project_root)
