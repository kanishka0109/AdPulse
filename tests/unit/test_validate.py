"""Unit tests for date / currency / metric helpers."""

from __future__ import annotations

import pandas as pd

from chatbot.tools.metric_tool import cpa, ctor, ctr, roas
from pipeline.utils.date_utils import coerce_date, parse_duration_to_days
from pipeline.utils.schema_utils import parse_currency


def test_parse_currency_strips_symbols():
    s = pd.Series(["$1,000.00", "$500", "n/a", None])
    out = parse_currency(s)
    assert out.iloc[0] == 1000.0
    assert out.iloc[1] == 500.0
    assert pd.isna(out.iloc[2])


def test_coerce_date_handles_format():
    s = pd.Series(["04-09-2012", "08-03-2014"])
    out = coerce_date(s, fmt="%d-%m-%Y")
    assert out.dt.year.tolist() == [2012, 2014]


def test_parse_duration_to_days():
    s = pd.Series(["30 days", "15 Days", "60", "bad"])
    out = parse_duration_to_days(s)
    assert out.dropna().tolist() == [30, 15, 60]


def test_metric_helpers():
    assert ctr(50, 1000) == 0.05
    assert roas(200, 100) == 2.0
    assert cpa(100, 5) == 20
    assert ctor(2, 10) == 0.2
    assert ctr(1, 0) == 0.0
    assert roas(1, 0) == 0.0
