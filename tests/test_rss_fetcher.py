import unittest
from unittest.mock import patch

from fetchers.rss_fetcher import fetch_rss_feeds


class RssFetcherContractTests(unittest.TestCase):
    @patch("fetchers.rss_fetcher.save_items", return_value=0)
    def test_fetch_rss_feeds_accepts_days_argument(self, mock_save_items):
        inserted_count, success_count, fail_count = fetch_rss_feeds([], days=2)

        self.assertEqual(inserted_count, 0)
        self.assertEqual(success_count, 0)
        self.assertEqual(fail_count, 0)
        mock_save_items.assert_called_once_with([], source_type="rss")


if __name__ == "__main__":
    unittest.main()
