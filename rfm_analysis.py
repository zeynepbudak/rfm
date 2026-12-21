"""
Customer Segmentation with RFM Analysis
=======================================

Segments FLO customers by Recency, Frequency and Monetary value,
then selects target customers for two marketing campaigns.

Usage:
    python rfm_analysis.py --data data/flo_data_20K.csv
"""

import argparse
from pathlib import Path

import pandas as pd

# Segment names based on the RF score (first digit = recency, second = frequency).
SEGMENT_MAP = {
    r"[1-2][1-2]": "hibernating",
    r"[1-2][3-4]": "at_risk",
    r"[1-2]5": "cant_lose",
    r"3[1-2]": "about_to_sleep",
    r"33": "need_attention",
    r"[3-4][4-5]": "loyal_customers",
    r"41": "promising",
    r"51": "new_customers",
    r"[4-5][2-3]": "potential_loyalists",
    r"5[4-5]": "champions",
}


def load_data(path):
    """Read the raw customer data."""
    return pd.read_csv(path)


def prepare_data(df):
    """Add total orders / total spend and convert date columns to datetime."""
    df = df.copy()
    df["order_num_total"] = df["order_num_total_ever_online"] + df["order_num_total_ever_offline"]
    df["customer_value_total"] = (
        df["customer_value_total_ever_online"] + df["customer_value_total_ever_offline"]
    )
    date_columns = [col for col in df.columns if "date" in col]
    df[date_columns] = df[date_columns].apply(pd.to_datetime)
    return df


def calculate_rfm(df, analysis_date=None):
    """Compute recency, frequency, monetary values, scores and segments."""
    if analysis_date is None:
        # Two days after the last purchase in the data
        analysis_date = df["last_order_date"].max() + pd.Timedelta(days=2)

    rfm = pd.DataFrame({
        "customer_id": df["master_id"],
        "recency": (analysis_date - df["last_order_date"]).dt.days,
        "frequency": df["order_num_total"],
        "monetary": df["customer_value_total"],
    })

    # Scores from 1 (worst) to 5 (best). Lower recency is better, so its labels are reversed.
    rfm["recency_score"] = pd.qcut(rfm["recency"], 5, labels=[5, 4, 3, 2, 1])
    rfm["frequency_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
    rfm["monetary_score"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5])

    rfm["rf_score"] = rfm["recency_score"].astype(str) + rfm["frequency_score"].astype(str)
    rfm["rfm_score"] = rfm["rf_score"] + rfm["monetary_score"].astype(str)
    rfm["segment"] = rfm["rf_score"].replace(SEGMENT_MAP, regex=True)
    return rfm


def summarize_segments(rfm):
    """Mean recency, frequency and monetary value for each segment."""
    return rfm.groupby("segment")[["recency", "frequency", "monetary"]].agg(["mean", "count"])


def select_customers(df, rfm, segments, categories):
    """Customer IDs in the given segments who shopped in any of the given categories."""
    in_segment = rfm.loc[rfm["segment"].isin(segments), "customer_id"]
    in_category = df["interested_in_categories_12"].str.contains("|".join(categories))
    return df.loc[df["master_id"].isin(in_segment) & in_category, "master_id"]


def main():
    parser = argparse.ArgumentParser(description="RFM customer segmentation")
    parser.add_argument("--data", default="data/flo_data_20K.csv", help="Path to the input CSV")
    parser.add_argument("--output", default="output", help="Folder for the result files")
    args = parser.parse_args()

    df = prepare_data(load_data(args.data))
    rfm = calculate_rfm(df)

    print("Segment summary:")
    print(summarize_segments(rfm).round(2))

    output = Path(args.output)
    output.mkdir(exist_ok=True)

    # Case 1: a new premium women's shoe brand -> loyal customers who buy women's products.
    # Category names are kept as they appear in the data (KADIN = women).
    new_brand = select_customers(df, rfm, ["champions", "loyal_customers"], ["KADIN"])
    new_brand.to_csv(output / "new_brand_target_customers.csv", index=False)

    # Case 2: ~40% discount on men's and kids' products -> good customers who have not
    # shopped for a while, plus new customers (ERKEK = men, COCUK = kids).
    discount = select_customers(
        df, rfm, ["cant_lose", "hibernating", "new_customers"], ["ERKEK", "COCUK"]
    )
    discount.to_csv(output / "discount_target_customers.csv", index=False)

    print(f"\nNew brand campaign: {len(new_brand)} customers")
    print(f"Discount campaign:  {len(discount)} customers")


if __name__ == "__main__":
    main()
