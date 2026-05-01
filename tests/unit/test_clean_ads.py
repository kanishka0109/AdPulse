"""Unit tests for clean_social_ads."""

from __future__ import annotations

import pandas as pd

from pipeline.clean import clean_social_ads, normalize_channel


def test_clean_social_ads_basic_shape(ads_sample):
    out = clean_social_ads(ads_sample)
    assert not out.empty
    expected = {
        "campaign_id",
        "campaign_name",
        "company",
        "channel_name",
        "perf_date",
        "impressions",
        "clicks",
        "spend",
        "revenue",
        "duration_days",
    }
    assert expected.issubset(set(out.columns))


def test_clean_social_ads_currency_parsed(ads_sample):
    out = clean_social_ads(ads_sample)
    assert (out["spend"] >= 0).all()
    assert out["spend"].iloc[0] == 1000.0


def test_clean_social_ads_revenue_from_roi(ads_sample):
    out = clean_social_ads(ads_sample)
    expected_revenue_first = round(1000.0 * 4.5, 2)
    assert out["revenue"].iloc[0] == expected_revenue_first


def test_normalize_channel_aliases():
    s = pd.Series(["Facebook", "fb", "Insta", "GOOGLE", "Mystery"])
    out = normalize_channel(s)
    assert out.tolist() == ["Facebook", "Facebook", "Instagram", "Google Ads", "Other"]
