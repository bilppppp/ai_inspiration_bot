import argparse
import sys
import os
from datetime import datetime

from core.db import init_db
from fetchers.rss_fetcher import fetch_rss_feeds
from fetchers.arxiv_fetcher import fetch_arxiv_papers
from fetchers.config_data import RSS_FEEDS_V1, DEFAULT_CATEGORIES
from reporters.markdown_gen import render_raw_feed, render_ai_digest

def main():
    parser = argparse.ArgumentParser(
        description="AI Inspiration Bot CLI - Fetch and render tech/research news."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # --- Fetch Command ---
    fetch_parser = subparsers.add_parser("fetch", help="Fetch latest articles and papers")
    fetch_parser.add_argument("--source", type=str, choices=["rss", "arxiv", "all"], default="all")
    fetch_parser.add_argument("--days", type=int, default=2, help="Number of days to look back")
    
    # --- Digest Command ---
    digest_parser = subparsers.add_parser("digest", help="Generate a markdown digest")
    digest_parser.add_argument("--mode", type=str, choices=["raw", "ai"], default="raw")
    digest_parser.add_argument("--hours", type=int, default=48, help="Number of hours of data to include")
    digest_parser.add_argument("--output", type=str, default="inspire/", help="Output directory")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
        
    init_db()
    
    if args.command == "fetch":
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行 Fetch 任务...")
        if args.source in ["rss", "all"]:
            fetch_rss_feeds(RSS_FEEDS_V1, days=args.days)
        if args.source in ["arxiv", "all"]:
            fetch_arxiv_papers(DEFAULT_CATEGORIES, days=args.days)
            
    elif args.command == "digest":
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行 Digest 任务...")
        
        if args.mode == "raw":
            report = render_raw_feed(hours=args.hours)
        elif args.mode == "ai":
            report = render_ai_digest(hours=args.hours)
        else:
            print("[error] Unknown mode.")
            sys.exit(1)
            
        output_path = args.output
        if os.path.isdir(output_path) or output_path.endswith("/"):
            os.makedirs(output_path, exist_ok=True)
            filename = f"digest_{args.mode}_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.md"
            output_path = os.path.join(output_path, filename)
            
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Done! Report saved to {output_path}")

if __name__ == "__main__":
    main()
