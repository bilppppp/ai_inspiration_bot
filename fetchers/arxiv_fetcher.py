from datetime import datetime, timedelta
from typing import List, Dict

import arxiv
import requests
from io import BytesIO
from pypdf import PdfReader
from tqdm import tqdm
from tenacity import retry, stop_after_attempt, wait_exponential

from core.db import save_items

# ============================================================================
# Arxiv Fetching Logic
# ============================================================================

FETCH_POOL_SIZE = 30

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def get_papers_by_category(
    category: str, max_results: int = FETCH_POOL_SIZE, days: int = 5
) -> List[dict]:
    """Fetches recent papers for a specific Arxiv category."""
    arxiv_client = arxiv.Client()
    search = arxiv.Search(
        query=f"cat:{category}",
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
    )

    papers = []
    cutoff = datetime.now() - timedelta(days=days)

    try:
        results = list(arxiv_client.results(search))
        for r in results:
            if r.published.replace(tzinfo=None) > cutoff:
                papers.append(
                    {
                        "id": r.entry_id,
                        "title": r.title,
                        "link": r.entry_id,
                        "summary": r.summary.replace("\n", " ")[:2000], # Keep a good chunk of abstract
                        "authors": [a.name for a in r.authors[:5]],
                        "pdf_url": r.pdf_url,
                        "published_at": r.published.isoformat(),
                        "source_name": category, 
                    }
                )
    except Exception as e:
        print(f"[warn] {category} fetch failed: {e}")
        pass

    return papers

def fetch_arxiv_papers(categories: List[str], days: int) -> int:
    """
    Fetches papers across all specified categories and saves them to the DB.
    Returns the number of new papers inserted into the database.
    """
    print(f"Scanning Arxiv ({', '.join(categories)}, last {days} days)...")
    
    all_papers = []

    for cat in tqdm(categories, desc="Arxiv Scan"):
        try:
            papers = get_papers_by_category(cat, days=days)
            all_papers.extend(papers)
        except Exception as e:
            pass

    # Save to SQLite
    inserted_count = save_items(all_papers, source_type="arxiv")
    
    print(f"Done: {inserted_count} new papers inserted.")
    return inserted_count


# ============================================================================
# PDF Downloading Logic (For X-Ray Analyzers)
# ============================================================================

def download_pdf_text(url: str, max_pages: int = 15) -> str | None:
    """Downloads a PDF and extracts its text."""
    try:
        response = requests.get(url, timeout=30)
        f = BytesIO(response.content)
        reader = PdfReader(f)
        text = ""
        for i, page in enumerate(reader.pages):
            if i >= max_pages:
                break
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"[warn] PDF parse failed: {e}")
        return None
