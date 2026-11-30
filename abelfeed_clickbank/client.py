from __future__ import annotations

import os
from typing import Any

from apify_client import ApifyClient

ACTOR_ID = "abelfeed/clickbank-marketplace-fast-api"


class ClickBankClient:
    """Thin Python wrapper around the Abelfeed ClickBank Marketplace Fast API Actor."""

    def __init__(self, api_token: str | None = None) -> None:
        token = api_token or os.getenv("APIFY_TOKEN")
        if not token:
            raise ValueError(
                "Missing APIFY_TOKEN. Create a free Apify account ($5/mo free credits) "
                "at https://apify.com/abelfeed/clickbank-marketplace-fast-api"
            )
        self._client = ApifyClient(token)

    def fetch(
        self,
        include_keywords: str = "",
        sort_field: str = "rank",
        sort_descending: bool = False,
        category_filter: str = "",
        language: str = "",
        rebill_only: bool = False,
        min_gravity: float = 0,
        min_avg_dollars_per_sale: float = 0,
        max_results: int = 20,
    ) -> list[dict[str, Any]]:
        run_input: dict[str, Any] = {
            "includeKeywords": include_keywords,
            "sortField": sort_field,
            "sortDescending": sort_descending,
            "categoryFilter": category_filter,
            "language": language,
            "rebillOnly": rebill_only,
            "minGravity": min_gravity,
            "minAvgDollarsPerSale": min_avg_dollars_per_sale,
            "maxResults": max_results,
        }
        run = self._client.actor(ACTOR_ID).call(run_input=run_input)
        return list(self._client.dataset(run["defaultDatasetId"]).iterate_items())
