#!/usr/bin/env python3
"""Generate a small, deterministic startup-sales sample dataset.

Writes sample_data.csv next to this script by default (override with an
output-path argument). No network, no API key, stdlib only.

Columns: date, product, region, units, revenue
~30 rows spanning Jan-Jun 2024 across 4 products and 4 regions.
Run:  python3 make_sample.py [output.csv]
"""

import csv
import random
import sys
from datetime import date, timedelta
from pathlib import Path

# product -> unit price (USD); revenue = units * price, rounded to 2dp
PRODUCTS = {
    "Analytics Pro": 49.00,
    "Cloud Platform": 89.00,
    "Mobile App": 19.00,
    "AI Assistant": 129.00,
}
REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America"]
START = date(2024, 1, 1)
END = date(2024, 6, 30)


def main() -> int:
    out = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).resolve().parent / "sample_data.csv"
    )
    rng = random.Random(42)  # fixed seed -> reproducible output
    span_days = (END - START).days

    rows = []
    for _ in range(30):
        product = rng.choice(list(PRODUCTS))
        region = rng.choice(REGIONS)
        day = START + timedelta(days=rng.randint(0, span_days))
        units = rng.randint(5, 120)
        revenue = round(units * PRODUCTS[product] * rng.uniform(0.95, 1.05), 2)
        rows.append(
            {
                "date": day.isoformat(),
                "product": product,
                "region": region,
                "units": units,
                "revenue": f"{revenue:.2f}",
            }
        )
    rows.sort(key=lambda r: r["date"])

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["date", "product", "region", "units", "revenue"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
