import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any

DB_PATH = Path(__file__).parent.parent / 'data' / 'inspire.db'

def get_db_connection() -> sqlite3.Connection:
    """Gets a connection to the SQLite database, creating the directory if needed."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create the unified items table (stores both RSS articles and Arxiv papers)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id TEXT PRIMARY KEY,          -- URL for RSS, Arxiv ID for papers
            source_type TEXT NOT NULL,    -- 'rss' or 'arxiv'
            source_name TEXT,             -- Originating feed/category name
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            published_at TEXT NOT NULL,   -- ISO format date
            authors TEXT,
            summary TEXT,                 -- Original summary/abstract
            content TEXT,                 -- Full fetched content (if available)
            raw_data TEXT,                -- JSON dump of original parsed dict for fallback
            fetched_at TEXT NOT NULL      -- When we fetched it
        )
    ''')
    
    # Indexes for fast querying
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_source on items(source_type)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_pubdate on items(published_at DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_fetchdate on items(fetched_at DESC)')
    
    conn.commit()
    conn.close()

def save_items(items: List[Dict[str, Any]], source_type: str):
    """
    Saves a batch of items (either RSS entries or Arxiv papers) to the DB.
    Ignores duplicates based on the ID.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    now = datetime.now().isoformat()
    inserted_count = 0
    
    for item in items:
        # Determine unique ID
        item_id = item.get('id') or item.get('link') or item.get('url')
        if not item_id:
            continue
            
        try:
            cursor.execute('''
                INSERT INTO items 
                (id, source_type, source_name, title, link, published_at, authors, summary, content, raw_data, fetched_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                item_id,
                source_type,
                item.get('source_name') or item.get('category') or 'unknown',
                item.get('title', 'No Title'),
                item.get('link') or item.get('url', ''),
                item.get('published_at') or item.get('date', now),
                json.dumps(item.get('authors', [])),
                item.get('summary', ''),
                item.get('content', ''),
                json.dumps(item),
                now
            ))
            inserted_count += 1
        except sqlite3.IntegrityError:
            # Duplicate ID, skip
            pass
            
    conn.commit()
    conn.close()
    return inserted_count

def get_recent_items(source_type: Optional[str] = None, hours: int = 24, limit: int = 100) -> List[Dict]:
    """Retrieves items fetched within the last N hours."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT * FROM items 
        WHERE datetime(fetched_at) >= datetime('now', ?)
    '''
    params = [f'-{hours} hours']
    
    if source_type:
        query += ' AND source_type = ?'
        params.append(source_type)
        
    query += ' ORDER BY published_at DESC LIMIT ?'
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    results = [dict(row) for row in rows]
    # Parse JSON fields back to dicts/lists
    for item in results:
        try:
            item['authors'] = json.loads(item['authors']) if item['authors'] else []
            item['raw_data'] = json.loads(item['raw_data']) if item['raw_data'] else {}
        except json.JSONDecodeError:
            pass
            
    conn.close()
    return results

# Auto-initialize DB on import
init_db()
