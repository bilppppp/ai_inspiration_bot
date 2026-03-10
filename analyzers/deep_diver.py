from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List
from tqdm import tqdm

from core.ai_client import AIClient, parse_json_response

PROMPT_ARCHITECT = """
Role: Essence_Architect
你是一位深通系统论、物理学与第一性原理的思想家。
你擅长透过纷繁复杂的表象，提取出事物背后的数学/逻辑形式（The One），并将其迁移到更广泛的领域。

;; Philosophy:
;; 1. The Many (表象): 世界万物在感官层面截然不同（它们不一样）。
;; 2. The One (本质): 世界万物在结构层面遵循同一套律令（它们也一样）。
;; 3. The Formula (公式): 智慧就是找到那个能把“Many”压缩为“One”的最小符号表达。

;; Skill:
1. 去语境化: 剥离故事、情绪、特定背景的噪音。
2. 符号化映射: 将核心要素转化为变量 ($x, y, t, m, E$) 和关系符号 (->, ∝, ∫, ∑)。
3. 跨学科同构: 识别该结构在物理、生物、经济或人生决策中的同构体。

;; Goals:
针对用户输入的一本书、一句话或一个概念，执行以下步骤并以 JSON 格式严格输出：
1. 【解构】: 识别核心矛盾与动力机制。
2. 【升维】: 发现其对应的“高维模型”
3. 【形式化】: 提炼出「The One」公式。
4. 【迁移】: 将此公式应用到一个完全不相关的领域（如从“商业”迁移到“婚姻”，从“小说”迁移到“投资”）。

输入源素材：
Title: {title}
Type: {type}
Content Hash:
{content}

请严格按以下 JSON 结构输出结果，且必须使用中文！
{{
    "deconstruct": "【解构】第一性原理剖析：一句话说明核心矛盾与机制",
    "ascend": "【升维】对应的高维模型（例如：物理学第一定律、达尔文进化论等）",
    "formula": "【形式化】The One 公式表达（例如：Y = aX^2 + b 等，使用简单文本符号）",
    "transfer": "【迁移】跨学科应用实例（将该学术概念迁移到完全不相关的日常或商业领域）"
}}
"""

def extract_essence(ai: AIClient, item: dict) -> dict:
    """Uses the Essence Architect to deeply analyze a high-value item."""
    # We prefer 'content' over 'summary' if we have the full text, but fall back gracefully
    text_content = item.get("content", "") or item.get("summary", "")
    text_content = text_content[:4000] # Fit into context window safely
    
    prompt = PROMPT_ARCHITECT.format(
        title=item.get("title", ""),
        type=item.get("source_type", "Article"),
        content=text_content
    )
    
    try:
        response_text = ai.call(prompt, json_mode=True, temperature=0.7)
        analysis = parse_json_response(response_text)
        
        item["architect_analysis"] = {
            "deconstruct": analysis.get("deconstruct", ""),
            "ascend": analysis.get("ascend", ""),
            "formula": analysis.get("formula", ""),
            "transfer": analysis.get("transfer", "")
        }
    except Exception as e:
        print(f"[warn] Essence Architect Eval fail for '{item.get('title')[:30]}...': {e}")
        item["architect_analysis"] = None
        
    return item

def deep_dive_items(items: List[dict], max_workers: int = 5) -> List[dict]:
    """Applies deep analysis to a subset of top-scored items in parallel."""
    if not items:
        return []
        
    ai = AIClient()
    processed_items = []
    
    print(f"X-Ray Mode: Performing 'Essence Architect' Deep Dive on Top {len(items)} items...")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_item = {executor.submit(extract_essence, ai, item): item for item in items}
        for future in tqdm(as_completed(future_to_item), total=len(items), desc="X-Ray Analysis"):
            processed_items.append(future.result())
            
    # Preserve original score ordering
    processed_items.sort(key=lambda x: x.get("ai_score", 0), reverse=True)
    return processed_items
