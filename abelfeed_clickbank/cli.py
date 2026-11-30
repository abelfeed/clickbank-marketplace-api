from __future__ import annotations

import argparse
import json

from .client import ClickBankClient


def main() -> None:
    p = argparse.ArgumentParser(description="Fetch ClickBank Marketplace offers via Abelfeed API.")
    p.add_argument("--keywords", default="", help="Optional search keywords (e.g. keto, fitness)")
    p.add_argument(
        "--sort-field",
        default="rank",
        help="rank, gravity, bi_gravity, popularity, average_epc, initial_epc, future_epc, net_epc, conversion_rate",
    )
    p.add_argument("--sort-descending", action="store_true", help="Sort descending (recommended for gravity/EPC)")
    p.add_argument("--category", default="", help="Optional category substring filter")
    p.add_argument("--language", default="", help="Optional language code (en, fr, es, de, it, pt)")
    p.add_argument("--rebill-only", action="store_true", help="Keep recurring/rebill offers only")
    p.add_argument("--min-gravity", type=float, default=0)
    p.add_argument("--min-avg-sale", type=float, default=0)
    p.add_argument("--max-results", type=int, default=20)
    args = p.parse_args()

    client = ClickBankClient()
    rows = client.fetch(
        include_keywords=args.keywords,
        sort_field=args.sort_field,
        sort_descending=args.sort_descending,
        category_filter=args.category,
        language=args.language,
        rebill_only=args.rebill_only,
        min_gravity=args.min_gravity,
        min_avg_dollars_per_sale=args.min_avg_sale,
        max_results=args.max_results,
    )
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
