# Customer Segmentation with RFM Analysis

Segmenting the customers of an omnichannel shoe retailer (FLO) by their purchasing behaviour, and using the segments to pick target customers for two marketing campaigns.

## Business problem

FLO wants to group its customers by behaviour and build a marketing strategy for each group. RFM analysis does this with three simple metrics:

| Metric | Meaning |
|---|---|
| **Recency** | Days since the customer's last purchase |
| **Frequency** | Total number of purchases |
| **Monetary** | Total amount spent |

Each metric is turned into a score from 1 to 5 using quintiles. The recency and frequency scores are then combined into ten segments such as *champions*, *loyal customers*, *at risk* and *hibernating*.

## Data

About 20,000 customers who made their last purchase in 2020–2021 and shopped both online and offline.

| Column | Description |
|---|---|
| `master_id` | Unique customer ID |
| `order_channel` | Channel used for shopping (Android, iOS, Desktop, Mobile, Offline) |
| `last_order_channel` | Channel of the most recent purchase |
| `first_order_date` / `last_order_date` | Dates of the first and the most recent purchase |
| `last_order_date_online` / `last_order_date_offline` | Most recent online / offline purchase date |
| `order_num_total_ever_online` / `_offline` | Total number of online / offline purchases |
| `customer_value_total_ever_online` / `_offline` | Total online / offline spend |
| `interested_in_categories_12` | Categories bought in the last 12 months |

> The dataset is private and is not included in this repository.

## Method

1. **Preparation:** combine online and offline orders and spend, and convert date columns.
2. **RFM metrics:** the analysis date is set to two days after the last purchase in the data.
3. **Scoring:** quintile scores (1–5) for each metric, plus combined RF and RFM scores.
4. **Segmentation:** RF scores are mapped to ten named segments.
5. **Campaign targeting:**
   - *New premium women's shoe brand:* champions and loyal customers who buy women's products.
   - *~40% discount on men's and kids' products:* customers in the *can't lose*, *hibernating* and *new customers* segments who buy men's or kids' products.

## Results

Segment averages on the full dataset:

| Segment | Customers | Recency (days) | Frequency | Monetary |
|---|---:|---:|---:|---:|
| champions | 1,932 | 17.1 | 8.9 | 1,406.6 |
| loyal_customers | 3,361 | 82.6 | 8.4 | 1,216.8 |
| cant_lose | 1,200 | 235.4 | 10.7 | 1,474.5 |
| at_risk | 3,131 | 241.6 | 4.5 | 646.6 |
| potential_loyalists | 2,938 | 37.2 | 3.3 | 533.2 |
| need_attention | 823 | 113.8 | 3.7 | 562.1 |
| about_to_sleep | 1,629 | 113.8 | 2.4 | 359.0 |
| hibernating | 3,604 | 248.0 | 2.4 | 366.3 |
| new_customers | 680 | 17.9 | 2.0 | 340.0 |
| promising | 647 | 58.9 | 2.0 | 335.7 |

The *can't lose* segment stands out: these customers have the highest spend and purchase frequency, but they have not shopped for about eight months. This makes them a high-priority group for a win-back campaign.

## How to run

```bash
pip install -r requirements.txt
python rfm_analysis.py --data data/flo_data_20K.csv
```

The script prints the segment summary and saves two CSV files of customer IDs in the `output/` folder.

## Tech stack

Python, pandas
