"""Dataset-specific cleaning functions.

Each function is pure: raw DataFrame in, typed cleaned DataFrame(s) out.
No file or DB I/O happens here.
"""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd

from pipeline.utils.date_utils import coerce_date, parse_duration_to_days
from pipeline.utils.schema_utils import normalize_str, parse_currency

# Channel name normalization map. Source values -> canonical dim_channel.channel_name.
CHANNEL_ALIASES: dict[str, str] = {
    "facebook": "Facebook",
    "fb": "Facebook",
    "instagram": "Instagram",
    "insta": "Instagram",
    "ig": "Instagram",
    "twitter": "Twitter",
    "x": "Twitter",
    "youtube": "YouTube",
    "yt": "YouTube",
    "pinterest": "Pinterest",
    "google ads": "Google Ads",
    "google": "Google Ads",
    "google search": "Google Ads",
    "email": "Email",
    "website": "Website",
    "organic": "Organic",
    "direct traffic": "Organic",
    "direct": "Organic",
}


def normalize_channel(series: pd.Series) -> pd.Series:
    s = series.astype("string").str.strip().str.lower()
    return s.map(CHANNEL_ALIASES).fillna("Other").astype("string")


# ---------------------------------------------------------------------------
# Social ads (Meta / Insta / Twitter / YouTube / Pinterest)
# Source: data/raw/social_media_ads.csv.csv
# ---------------------------------------------------------------------------
def clean_social_ads(raw: pd.DataFrame) -> pd.DataFrame:
    """Returns a row per (campaign_id, perf_date) ready for fact_campaign_performance.

    Also returns the campaign-level dimension fields embedded — the orchestrator
    splits these into dim_campaign vs fact_campaign_performance.
    """
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]

    df["campaign_id"] = pd.to_numeric(df["Campaign_ID"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["campaign_id"])
    df["campaign_id"] = df["campaign_id"].astype("int64")

    df["company"] = normalize_str(df["Company"])
    df["target_audience"] = normalize_str(df["Target_Audience"])
    df["campaign_goal"] = normalize_str(df["Campaign_Goal"])
    df["customer_segment"] = normalize_str(df["Customer_Segment"])
    df["location"] = normalize_str(df["Location"])
    df["language"] = normalize_str(df["Language"])
    df["channel_name"] = normalize_channel(df["Channel_Used"])
    df["duration_days"] = parse_duration_to_days(df["Duration"])

    df["spend"] = parse_currency(df["Acquisition_Cost"]).fillna(0)
    df["clicks"] = pd.to_numeric(df["Clicks"], errors="coerce").fillna(0).astype("int64")
    df["impressions"] = pd.to_numeric(df["Impressions"], errors="coerce").fillna(0).astype("int64")
    df["conversion_rate"] = pd.to_numeric(df["Conversion_Rate"], errors="coerce")
    df["engagement_score"] = pd.to_numeric(df["Engagement_Score"], errors="coerce")
    df["roi_reported"] = pd.to_numeric(df["ROI"], errors="coerce")

    df["conversions"] = (df["clicks"] * df["conversion_rate"].fillna(0)).round().astype("int64")
    df["revenue"] = (df["spend"] * df["roi_reported"].fillna(0)).round(2)

    df["perf_date"] = coerce_date(df["Date"], fmt="%Y-%m-%d")
    df = df.dropna(subset=["perf_date"])
    df["perf_date"] = df["perf_date"].dt.date

    df["campaign_type"] = "Social"  # category for dim_campaign
    df["campaign_name"] = df["company"].fillna("Unknown") + " | " + df["campaign_goal"].fillna("Campaign")

    return df[
        [
            "campaign_id",
            "campaign_name",
            "company",
            "campaign_type",
            "campaign_goal",
            "target_audience",
            "customer_segment",
            "location",
            "language",
            "duration_days",
            "channel_name",
            "perf_date",
            "impressions",
            "clicks",
            "conversions",
            "spend",
            "revenue",
            "conversion_rate",
            "engagement_score",
            "roi_reported",
        ]
    ]


# ---------------------------------------------------------------------------
# Marketing campaign logs (Google + email mix)
# Source: data/raw/marketing_campaign_dataset.csv
# ---------------------------------------------------------------------------
def clean_campaign_logs(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]

    df["campaign_id"] = pd.to_numeric(df["Campaign_ID"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["campaign_id"])
    df["campaign_id"] = df["campaign_id"].astype("int64")

    df["company"] = normalize_str(df["Company"])
    df["campaign_type"] = normalize_str(df["Campaign_Type"])
    df["target_audience"] = normalize_str(df["Target_Audience"])
    df["customer_segment"] = normalize_str(df["Customer_Segment"])
    df["location"] = normalize_str(df["Location"])
    df["language"] = normalize_str(df["Language"])
    df["channel_name"] = normalize_channel(df["Channel_Used"])
    df["duration_days"] = parse_duration_to_days(df["Duration"])
    df["campaign_goal"] = pd.NA
    df["campaign_name"] = df["company"].fillna("Unknown") + " | " + df["campaign_type"].fillna("Campaign")

    df["spend"] = parse_currency(df["Acquisition_Cost"]).fillna(0)
    df["clicks"] = pd.to_numeric(df["Clicks"], errors="coerce").fillna(0).astype("int64")
    df["impressions"] = pd.to_numeric(df["Impressions"], errors="coerce").fillna(0).astype("int64")
    df["conversion_rate"] = pd.to_numeric(df["Conversion_Rate"], errors="coerce")
    df["engagement_score"] = pd.to_numeric(df["Engagement_Score"], errors="coerce")
    df["roi_reported"] = pd.to_numeric(df["ROI"], errors="coerce")

    df["conversions"] = (df["clicks"] * df["conversion_rate"].fillna(0)).round().astype("int64")
    df["revenue"] = (df["spend"] * df["roi_reported"].fillna(0)).round(2)

    df["perf_date"] = coerce_date(df["Date"], fmt="%Y-%m-%d")
    df = df.dropna(subset=["perf_date"])
    df["perf_date"] = df["perf_date"].dt.date

    return df[
        [
            "campaign_id",
            "campaign_name",
            "company",
            "campaign_type",
            "campaign_goal",
            "target_audience",
            "customer_segment",
            "location",
            "language",
            "duration_days",
            "channel_name",
            "perf_date",
            "impressions",
            "clicks",
            "conversions",
            "spend",
            "revenue",
            "conversion_rate",
            "engagement_score",
            "roi_reported",
        ]
    ]


# ---------------------------------------------------------------------------
# Customers (Kaggle marketing_campaign.csv, tab-separated)
# Used to build dim_customer + fact_customer_behavior.
# ---------------------------------------------------------------------------
SPEND_COLS = {
    "spend_wines": "MntWines",
    "spend_fruits": "MntFruits",
    "spend_meat": "MntMeatProducts",
    "spend_fish": "MntFishProducts",
    "spend_sweets": "MntSweetProducts",
    "spend_gold": "MntGoldProds",
}


def clean_customers(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (dim_customer_df, fact_customer_behavior_df)."""
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]

    df["customer_id"] = pd.to_numeric(df["ID"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["customer_id"]).copy()
    df["customer_id"] = df["customer_id"].astype("int64")

    # --- dim_customer ---
    df["year_birth"] = pd.to_numeric(df["Year_Birth"], errors="coerce").astype("Int64")
    today_year = datetime.utcnow().year
    df["age"] = (today_year - df["year_birth"]).where(df["year_birth"].notna(), other=pd.NA)

    df["education"] = normalize_str(df["Education"])
    df["marital_status"] = normalize_str(df["Marital_Status"])
    df["income"] = pd.to_numeric(df["Income"], errors="coerce")
    df["kidhome"] = pd.to_numeric(df["Kidhome"], errors="coerce").fillna(0).astype("int64")
    df["teenhome"] = pd.to_numeric(df["Teenhome"], errors="coerce").fillna(0).astype("int64")
    df["enrollment_date"] = coerce_date(df["Dt_Customer"], fmt="%d-%m-%Y").dt.date
    df["country"] = pd.NA
    df["region"] = pd.NA
    df["acquisition_channel"] = "Email"

    dim_customer = df[
        [
            "customer_id",
            "year_birth",
            "age",
            "education",
            "marital_status",
            "income",
            "kidhome",
            "teenhome",
            "enrollment_date",
            "country",
            "region",
            "acquisition_channel",
        ]
    ].copy()

    # --- fact_customer_behavior ---
    fact = pd.DataFrame({"customer_id": df["customer_id"]})
    fact["recency_days"] = pd.to_numeric(df["Recency"], errors="coerce").astype("Int64")
    fact["num_deals_purchases"] = pd.to_numeric(df["NumDealsPurchases"], errors="coerce").fillna(0).astype("int64")
    fact["num_web_purchases"] = pd.to_numeric(df["NumWebPurchases"], errors="coerce").fillna(0).astype("int64")
    fact["num_catalog_purchases"] = pd.to_numeric(df["NumCatalogPurchases"], errors="coerce").fillna(0).astype("int64")
    fact["num_store_purchases"] = pd.to_numeric(df["NumStorePurchases"], errors="coerce").fillna(0).astype("int64")
    fact["num_purchases"] = (
        fact["num_deals_purchases"]
        + fact["num_web_purchases"]
        + fact["num_catalog_purchases"]
        + fact["num_store_purchases"]
    )

    for tgt, src in SPEND_COLS.items():
        fact[tgt] = pd.to_numeric(df[src], errors="coerce").fillna(0).astype(float).round(2)
    fact["total_spend"] = (
        fact["spend_wines"]
        + fact["spend_fruits"]
        + fact["spend_meat"]
        + fact["spend_fish"]
        + fact["spend_sweets"]
        + fact["spend_gold"]
    ).round(2)

    fact["web_visits"] = pd.to_numeric(df["NumWebVisitsMonth"], errors="coerce").fillna(0).astype("int64")

    accept_cols = ["AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3", "AcceptedCmp4", "AcceptedCmp5"]
    fact["accepted_campaigns"] = (
        df[accept_cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1).astype("int64")
    )
    fact["complained"] = pd.to_numeric(df["Complain"], errors="coerce").fillna(0).astype("int64").clip(0, 1)
    fact["response_last_campaign"] = pd.to_numeric(df["Response"], errors="coerce").fillna(0).astype("int64").clip(0, 1)
    enrol = pd.to_datetime(df["enrollment_date"])
    fact["last_purchase_date"] = (
        enrol + pd.to_timedelta(np.where(fact["recency_days"].isna(), 0, fact["recency_days"]), unit="D")
    ).dt.date

    return dim_customer, fact


# ---------------------------------------------------------------------------
# CRM email engagement
# Source: data/raw/CRM_Cleaned_Data_v1.csv
# ---------------------------------------------------------------------------
def clean_email_crm(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]

    df["customer_record_id"] = pd.to_numeric(df["Record ID"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["customer_record_id"]).copy()
    df["customer_record_id"] = df["customer_record_id"].astype("int64")

    df["last_campaign_name"] = normalize_str(df["Last marketing email name"])
    df["emails_sent"] = (
        pd.to_numeric(df["Marketing emails delivered"], errors="coerce").fillna(0)
        + pd.to_numeric(df["Sends Since Last Engagement"], errors="coerce").fillna(0)
    ).astype("int64")
    df["emails_delivered"] = pd.to_numeric(df["Marketing emails delivered"], errors="coerce").fillna(0).astype("int64")
    df["emails_opened"] = pd.to_numeric(df["Marketing emails opened"], errors="coerce").fillna(0).astype("int64")
    df["emails_clicked"] = pd.to_numeric(df["Marketing emails clicked"], errors="coerce").fillna(0).astype("int64")
    df["sends_since_engagement"] = (
        pd.to_numeric(df["Sends Since Last Engagement"], errors="coerce").fillna(0).astype("int64")
    )
    df["lifecycle_stage"] = normalize_str(df["Lifecycle Stage"])
    df["marketing_status"] = normalize_str(df["Marketing contact status"])
    df["latest_source"] = normalize_str(df["Latest Source"])

    return df[
        [
            "customer_record_id",
            "last_campaign_name",
            "emails_sent",
            "emails_delivered",
            "emails_opened",
            "emails_clicked",
            "sends_since_engagement",
            "lifecycle_stage",
            "marketing_status",
            "latest_source",
        ]
    ].drop_duplicates(subset=["customer_record_id"])
