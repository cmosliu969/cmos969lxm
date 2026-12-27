import argparse
import csv

REQUIRED = [
    "code", "name", "industry", "report_date", "source",
    "ocf_3y_sum", "profit_3y_sum", "receivables_growth_pct",
    "revenue_growth_pct", "inventory_growth_pct",
    "short_debt", "cash_unrestricted", "pe_ttm",
    "turnover_20d_pct", "rel_volume_20d",
    "relative_return_20d_pct",
]

def number(row, key):
    try:
        return float(row.get(key, ""))
    except (TypeError, ValueError):
        return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_csv")
    parser.add_argument("output_csv")
    args = parser.parse_args()

    with open(args.input_csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    results = []
    for row in rows:
        missing = [key for key in REQUIRED if not row.get(key, "").strip()]
        flags = []

        ocf = number(row, "ocf_3y_sum")
        profit = number(row, "profit_3y_sum")
        if ocf is not None and profit is not None and profit > 0 and ocf < 0:
            flags.append("三年利润为正但经营现金流为负")

        receivables = number(row, "receivables_growth_pct")
        revenue = number(row, "revenue_growth_pct")
        if receivables is not None and revenue is not None and receivables - revenue >= 20:
            flags.append("应收增速明显高于收入")

        inventory = number(row, "inventory_growth_pct")
        if inventory is not None and revenue
