import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
from tqdm import tqdm

from core.ai_client import AIClient, parse_json_response

PROMPT_SCOUT = """
你是顶级的信息侦察中枢。你的任务是根据【第一性原理】过滤和评估新闻/文章/论文的真正价值。

评估标准 (基于赚钱与创造价值的第一性原理)：
1. 创造价值的第一性原理是解决问题，不是提供劳动。（它是否解决了一个真实的痛点？）
2. 解决问题的第一性原理是识别真需求，不是自我感动。（它是伪需求还是硬核的工具/理论？）
3. 实践反馈的第一性原理是快速迭代，不是仔细打磨。（它是否有提供闭环反馈和迭代方向的应用潜力？）
4. 系统复制的第一性原理是杠杆思维，不是线性积累。（它是否具备高杠杆？能被复用、被扩展甚至能颠覆旧模式？）

请对以下文章摘要进行严苛评估。对于那些只是 PR 通稿、概念炒作、或者自我感动的“线性积累”型文章，一律打低分。

输入文章内容：
Title: {title}
Source: {source}
Summary: {summary}

请以 JSON 格式输出评估结果：
{{
    "score": 0-100 (整数，代表这篇文章的综合潜力与真实价值得分),
    "leverage_potential": "评估它是否具备系统复制和高杠杆特性（一句话简评）",
    "real_need": "评估它是否直击真实需求解决痛点，而非闭门造车的产物（一句话简评）",
    "is_worth_reading": true/false (分数>=75则为true，否则false)
}}
"""

def evaluate_item(ai: AIClient, item: dict) -> dict:
    """"Evaluates a single item using the core value first principles."""
    prompt = PROMPT_SCOUT.format(
        title=item.get("title", ""),
        source=item.get("source_type", "") + " - " + item.get("source_name", ""),
        summary=item.get("summary", "")[:1500] # Safe limit
    )
    
    try:
        response_text = ai.call(prompt, json_mode=True, temperature=0.2)
        result = parse_json_response(response_text)
        
        item["ai_score"] = result.get("score", 0)
        item["leverage_potential"] = result.get("leverage_potential", "")
        item["real_need"] = result.get("real_need", "")
        item["is_worth_reading"] = result.get("is_worth_reading", False)
        return item
    except Exception as e:
        print(f"[warn] Scaffold AI Eval fail for '{item.get('title')[:30]}...': {e}")
        item["ai_score"] = 0
        item["is_worth_reading"] = False
        return item

def score_items(items: List[dict], max_workers: int = 5) -> List[dict]:
    """Scores a batch of items in parallel, returning only those worth reading, sorted by score."""
    if not items:
        return []
        
    ai = AIClient()
    scored_items = []
    
    print(f"🕵️ Scout Mode: Evaluating {len(items)} items based on Core Value First Principles...")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_item = {executor.submit(evaluate_item, ai, item): item for item in items}
        for future in tqdm(as_completed(future_to_item), total=len(items), desc="AI Scoring"):
            try:
                result_item = future.result()
                if result_item.get("is_worth_reading", False):
                    scored_items.append(result_item)
            except Exception:
                pass
                
    # Sort by descending score
    scored_items.sort(key=lambda x: x.get("ai_score", 0), reverse=True)
    return scored_items
