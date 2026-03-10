from datetime import datetime
from typing import List, Dict

import core.db as db

# Category mappings from the old scripts (can be unified later)
CATEGORY_EMOJIS = {
    "cs.AI": "🤖", "cs.CV": "👁️", "cs.CL": "💬", "cs.LG": "🧠", 
    "cs.SE": "⚙️", "cs.CY": "🌐", "cs.CR": "🔒", "cs.RO": "🦾", "cs.IR": "🔍"
}

def render_raw_feed(hours: int, source_type: str = None) -> str:
    """
    Renders a raw, unedited markdown feed of all fetched items in the given timeframe.
    Bypasses AI processing completely.
    """
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d %H:%M:%S")
    
    items = db.get_recent_items(source_type=source_type, hours=hours, limit=1000)
    
    # Categorize items
    rss_items = [i for i in items if i["source_type"] == "rss"]
    arxiv_items = [i for i in items if i["source_type"] == "arxiv"]
    
    report = f"# 📡 无损原始情报源 (Raw Feed)\n\n"
    report += f"> 生成时间: {date_str} | 时间跨度: 近 {hours} 小时 | 总计 {len(items)} 条\n\n"
    report += "---\n\n"

    # --- Print Arxiv Papers ---
    if arxiv_items:
        report += f"## 📚 Arxiv 论文更新 ({len(arxiv_items)} 篇)\n\n"
        
        # Group by category
        from collections import defaultdict
        grouped_arxiv = defaultdict(list)
        for item in arxiv_items:
            grouped_arxiv[item["source_name"]].append(item)
            
        for cat, papers in grouped_arxiv.items():
            emoji = CATEGORY_EMOJIS.get(cat, "📄")
            report += f"### {emoji} {cat}\n\n"
            for p in papers:
                authors_str = ", ".join(p.get("authors", []))
                link = p.get("link") or p.get("id", "")
                report += f"- **[{p['title']}]({link})**\n"
                report += f"  > *{authors_str}* | Published: {p['published_at'][:10]}\n"
            report += "\n"
        report += "---\n\n"
        
    # --- Print RSS Articles ---
    if rss_items:
        report += f"## 📰 技术博客更新 ({len(rss_items)} 篇)\n\n"
        for i, item in enumerate(rss_items):
            link = item.get("link") or item.get("id", "")
            # Print a clean, dense list. Show a snippet of the summary if present.
            report += f"- **[{item['title']}]({link})** — *{item['source_name']}*\n"
            
            snippet = item.get("summary", "").strip()
            if snippet:
                # Truncate raw summary to 150 chars for scannability
                snippet = snippet[:150] + "..." if len(snippet) > 150 else snippet
                # Sanitize newlines
                snippet = snippet.replace("\n", " ").replace("\r", "")
                report += f"  > {snippet}\n\n"

    # --- Empty State ---
    if not items:
        report += "*没有找到任何符合条件的新数据，请先运行 `fetch` 命令。*\n"
        
    return report

def render_ai_digest(hours: int, source_type: str = None) -> str:
    """
    Renders an AI-analyzed digest using the First Principles logic.
    Passes data through basic_scorer (AI Scout) and deep_diver (X-Ray).
    """
    from analyzers.basic_scorer import score_items
    from analyzers.deep_diver import deep_dive_items
    from reporters.charts_gen import render_score_distribution_chart
    
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d %H:%M:%S")
    
    raw_items = db.get_recent_items(source_type=source_type, hours=hours, limit=100) # Analyze top 100 recent
    if not raw_items:
        return "*没有找到任何符合条件的新数据，请先运行 `fetch` 命令。*\n"
        
    # Phase 1: AI Scout (Basic Scoring)
    scored_items = score_items(raw_items)
    
    # Phase 2: X-Ray Deep Dive (Top 3 items)
    top_items = scored_items[:3]
    deep_dived_items = deep_dive_items(top_items)
    
    # Replace top items with their deep-dived versions
    scored_items[:3] = deep_dived_items
    
    # Generate charts based on scores
    charts_md = render_score_distribution_chart(scored_items)
    
    report = f"# 🧠 第一性原理洞察简报 (AI Driven)\n\n"
    report += f"> 生成时间: {date_str} | 过滤深度: 近 {hours} 小时 | 输入: {len(raw_items)} -> 提供价值: {len(scored_items)}\n\n"
    report += "---\n\n"
    report += charts_md
    
    # --- Top 3 Deep Dives ---
    if deep_dived_items:
        report += "## 🎯 核心解剖 (Essence Architect Deep Dive)\n\n"
        for i, item in enumerate(deep_dived_items):
            link = item.get("link") or item.get("id", "")
            report += f"### {i+1}. [{item['title']}]({link})\n"
            report += f"**得分**: {item.get('ai_score', 0)}/100 | **标签**: {item.get('source_name', 'Tech')}\n\n"
            report += f"- **需求锚点**: *{item.get('real_need', '')}*\n"
            report += f"- **杠杆潜力**: *{item.get('leverage_potential', '')}*\n\n"
            
            analysis = item.get("architect_analysis")
            if analysis:
                report += f"> **{analysis.get('deconstruct', '')}**\n>\n"
                report += f"> **{analysis.get('ascend', '')}**\n>\n"
                report += f"> **{analysis.get('formula', '')}**\n>\n"
                report += f"> **{analysis.get('transfer', '')}**\n\n"
            report += "---\n\n"
            
    # --- Standard High-Value Feed ---
    other_items = scored_items[3:]
    if other_items:
        report += "## 📡 高价值情报流 (Ranked Feed)\n\n"
        for item in other_items:
            score = item.get('ai_score', 0)
            link = item.get("link") or item.get("id", "")
            report += f"- **[{score}分] [{item['title']}]({link})** — *{item['source_name']}*\n"
            report += f"  > 💡 需求: {item.get('real_need', '')}\n"
            report += f"  > 🚀 杠杆: {item.get('leverage_potential', '')}\n\n"

    return report
