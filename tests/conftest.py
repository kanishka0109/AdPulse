"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def ads_sample() -> pd.DataFrame:
    return pd.read_csv(FIXTURES_DIR / "ads_sample.csv")


@pytest.fixture
def customers_sample() -> pd.DataFrame:
    return pd.read_csv(FIXTURES_DIR / "customers_sample.csv", sep="\t")


@pytest.fixture
def email_sample() -> pd.DataFrame:
    return pd.read_csv(FIXTURES_DIR / "email_sample.csv")
