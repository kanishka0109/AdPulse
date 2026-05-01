"""Unit tests for clean_customers."""

from __future__ import annotations

from pipeline.clean import clean_customers


def test_clean_customers_two_outputs(customers_sample):
    dim, fact = clean_customers(customers_sample)
    assert not dim.empty
    assert not fact.empty
    assert {"customer_id", "age", "income"}.issubset(dim.columns)
    assert {"customer_id", "recency_days", "total_spend", "num_purchases"}.issubset(fact.columns)


def test_clean_customers_age_derived(customers_sample):
    dim, _ = clean_customers(customers_sample)
    assert (dim["age"] > 0).all()


def test_clean_customers_total_spend_sums_categories(customers_sample):
    _, fact = clean_customers(customers_sample)
    breakdown = (
        fact[["spend_wines", "spend_fruits", "spend_meat", "spend_fish", "spend_sweets", "spend_gold"]]
        .sum(axis=1)
        .round(2)
    )
    assert (breakdown == fact["total_spend"]).all()


def test_clean_customers_num_purchases_sums_channels(customers_sample):
    _, fact = clean_customers(customers_sample)
    expected = (
        fact["num_deals_purchases"]
        + fact["num_web_purchases"]
        + fact["num_catalog_purchases"]
        + fact["num_store_purchases"]
    )
    assert (expected == fact["num_purchases"]).all()
