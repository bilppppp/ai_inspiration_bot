from collections import Counter
from typing import List

def render_score_distribution_chart(items: List[dict]) -> str:
    """Generates an ASCII chart and Mermaid distribution graph of scores."""
    if not items:
        return ""
        
    scores = [item.get("ai_score", 0) for item in items]
    score_counts = Counter(scores)
    
    # 1. Mermaid Timeline/Distribution
    chart = "### 📊 价值发现分布模型 (Value Distribution)\n\n"
    chart += "```mermaid\n"
    chart += "pie title 第一性原理得分占比\n"
    
    # Bucket scores
    buckets = {"S级 (90-100)": 0, "A级 (80-89)": 0, "B级 (70-79)": 0, "过滤 (<=69)": 0}
    for s in scores:
        if s is None:
            continue
        if s >= 90: buckets["S级 (90-100)"] += 1
        elif s >= 80: buckets["A级 (80-89)"] += 1
        elif s >= 70: buckets["B级 (70-79)"] += 1
        else: buckets["过滤 (<=69)"] += 1
        
    for k, v in buckets.items():
        if v > 0:
            chart += f"    \"{k}\" : {v}\n"
    chart += "```\n\n"
    
    # 2. ASCII Distribution
    chart += "```text\n[Score Distribution]\n"
    for k, v in buckets.items():
        bar = "█" * v
        chart += f"{k:>14} | {bar} ({v})\n"
    chart += "```\n\n"
    
    return chart
