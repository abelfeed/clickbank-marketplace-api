from __future__ import annotations

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch

from abelfeed_clickbank import ClickBankClient, __version__
from abelfeed_clickbank.cli import main as cli_main
from abelfeed_clickbank.client import ACTOR_ID


class TestClickBankClient(unittest.TestCase):
    def test_version_defined(self) -> None:
        self.assertTrue(__version__)

    def test_missing_token_raises(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                ClickBankClient()

    @patch("abelfeed_clickbank.client.ApifyClient")
    def test_fetch_calls_actor_with_expected_payload(self, mock_apify_cls: MagicMock) -> None:
        mock_instance = mock_apify_cls.return_value
        mock_instance.actor.return_value.call.return_value = {"defaultDatasetId": "ds-789"}
        mock_instance.dataset.return_value.iterate_items.return_value = [
            {"vendorId": "demooffer", "gravity": 85.4, "netEPC": 2.35}
        ]

        client = ClickBankClient(api_token="test-token")
        offers = client.fetch(
            include_keywords="fitness",
            sort_field="gravity",
            sort_descending=True,
            rebill_only=True,
            min_gravity=20,
            max_results=30,
        )

        mock_apify_cls.assert_called_once_with("test-token")
        mock_instance.actor.assert_called_once_with(ACTOR_ID)
        mock_instance.actor.return_value.call.assert_called_once_with(
            run_input={
                "includeKeywords": "fitness",
                "sortField": "gravity",
                "sortDescending": True,
                "categoryFilter": "",
                "language": "",
                "rebillOnly": True,
                "minGravity": 20,
                "minAvgDollarsPerSale": 0,
                "maxResults": 30,
            }
        )
        self.assertEqual(offers[0]["vendorId"], "demooffer")

    @patch("abelfeed_clickbank.cli.ClickBankClient")
    def test_cli_outputs_valid_json(self, mock_client_cls: MagicMock) -> None:
        mock_client_cls.return_value.fetch.return_value = [{"vendorId": "topvendor", "gravity": 120.0}]
        argv = ["clickbank-fetch", "--sort-field", "gravity", "--sort-descending", "--max-results", "5"]
        buf = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(buf):
            cli_main()

        mock_client_cls.return_value.fetch.assert_called_once_with(
            include_keywords="",
            sort_field="gravity",
            sort_descending=True,
            category_filter="",
            language="",
            rebill_only=False,
            min_gravity=0,
            min_avg_dollars_per_sale=0,
            max_results=5,
        )
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed[0]["vendorId"], "topvendor")

    def test_server_json_manifest_valid(self) -> None:
        manifest = json.loads((Path(__file__).resolve().parents[1] / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "io.github.abelfeed/clickbank-marketplace")
        self.assertEqual(
            manifest["remotes"][0]["url"],
            "https://mcp.apify.com/?tools=abelfeed/clickbank-marketplace-fast-api",
        )


if __name__ == "__main__":
    unittest.main()
