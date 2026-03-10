import unittest
from unittest.mock import patch

import cli


class FetchCommandDispatchTests(unittest.TestCase):
    @patch("cli.init_db")
    @patch("cli.fetch_arxiv_papers")
    @patch("cli.fetch_rss_feeds")
    def test_fetch_rss_dispatches_days_to_rss_fetcher(
        self, mock_fetch_rss, mock_fetch_arxiv, mock_init_db
    ):
        with patch("cli.sys.argv", ["cli.py", "fetch", "--source", "rss", "--days", "3"]):
            cli.main()

        mock_init_db.assert_called_once_with()
        mock_fetch_rss.assert_called_once_with(cli.RSS_FEEDS_V1, days=3)
        mock_fetch_arxiv.assert_not_called()

    @patch("cli.init_db")
    @patch("cli.fetch_arxiv_papers")
    @patch("cli.fetch_rss_feeds")
    def test_fetch_arxiv_dispatches_days_to_arxiv_fetcher(
        self, mock_fetch_rss, mock_fetch_arxiv, mock_init_db
    ):
        with patch(
            "cli.sys.argv", ["cli.py", "fetch", "--source", "arxiv", "--days", "4"]
        ):
            cli.main()

        mock_init_db.assert_called_once_with()
        mock_fetch_rss.assert_not_called()
        mock_fetch_arxiv.assert_called_once_with(cli.DEFAULT_CATEGORIES, days=4)

    @patch("cli.init_db")
    @patch("cli.fetch_arxiv_papers")
    @patch("cli.fetch_rss_feeds")
    def test_fetch_all_dispatches_both_fetchers(
        self, mock_fetch_rss, mock_fetch_arxiv, mock_init_db
    ):
        with patch("cli.sys.argv", ["cli.py", "fetch", "--source", "all", "--days", "2"]):
            cli.main()

        mock_init_db.assert_called_once_with()
        mock_fetch_rss.assert_called_once_with(cli.RSS_FEEDS_V1, days=2)
        mock_fetch_arxiv.assert_called_once_with(cli.DEFAULT_CATEGORIES, days=2)


if __name__ == "__main__":
    unittest.main()
