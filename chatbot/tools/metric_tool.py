"""Deterministic metric calculators called as agent tools.

Centralizes definitions so the LLM never invents formulas.
"""

from __future__ import annotations


def ctr(clicks: float, impressions: float) -> float:
    return clicks / impressions if impressions else 0.0


def roas(revenue: float, spend: float) -> float:
    return revenue / spend if spend else 0.0


def cpa(spend: float, conversions: float) -> float:
    return spend / conversions if conversions else 0.0


def ctor(clicks: float, opens: float) -> float:
    """Click-to-open rate."""
    return clicks / opens if opens else 0.0


def conversion_rate(conversions: float, clicks: float) -> float:
    return conversions / clicks if clicks else 0.0


METRIC_REGISTRY = {
    "ctr": ctr,
    "roas": roas,
    "cpa": cpa,
    "ctor": ctor,
    "conversion_rate": conversion_rate,
}
