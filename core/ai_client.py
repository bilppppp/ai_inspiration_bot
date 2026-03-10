"""
AI Client with automatic fallback: Gemini → OpenAI-compatible API
Shared utility for ai_inspiration_bot

Features:
- Gemini REST API (primary)
- OpenAI-compatible API fallback (DeepSeek, OpenAI, Qwen, etc.)
- Configuration persistence (~/.ai_inspiration_bot/config.json)
- JSON response parsing helpers
"""

import os
import json
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# Configuration Persistence
# ============================================================================

CONFIG_DIR = Path.home() / ".ai_inspiration_bot"
CONFIG_FILE = CONFIG_DIR / "config.json"


def load_config() -> dict:
    """从持久化文件加载配置"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_config(config: dict):
    """保存配置到持久化文件"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    config["last_used"] = datetime.now().isoformat()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"[config] Saved to {CONFIG_FILE}")


# ============================================================================
# JSON Helpers
# ============================================================================


def clean_json_text(text: str) -> str:
    """清洗 AI 返回的 JSON 文本 (去除 markdown 代码块)"""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def parse_json_response(text: str):
    """解析 AI 返回的 JSON 响应"""
    cleaned = clean_json_text(text)
    return json.loads(cleaned)


# ============================================================================
# AI Client
# ============================================================================


class AIClient:
    """
    AI 客户端：支持 Gemini (主) → OpenAI兼容API (备) 自动降级

    Usage:
        client = AIClient()
        response = client.call("你好", json_mode=False)

    Environment variables:
        GEMINI_API_KEY   - Gemini API Key (推荐, 免费)
        GEMINI_MODEL     - Gemini model name (default: gemini-3-flash-preview)
        OPENAI_API_KEY   - OpenAI/兼容API Key (备用)
        OPENAI_API_BASE  - OpenAI API base URL (default: https://api.openai.com/v1)
        OPENAI_MODEL     - OpenAI model name (auto-inferred if not set)
    """

    GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(
        self,
        gemini_api_key: str = None,
        gemini_model: str = None,
        openai_api_key: str = None,
        openai_api_base: str = None,
        openai_model: str = None,
    ):
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = gemini_model or os.getenv(
            "GEMINI_MODEL", "gemini-3-flash-preview"
        )
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY", "")
        self.openai_api_base = (
            openai_api_base or os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        ).rstrip("/")
        self.openai_model = openai_model or os.getenv("OPENAI_MODEL", "")

        self._gemini_enabled = bool(self.gemini_api_key)
        self._fallback_logged = False

        if not self.openai_model:
            self.openai_model = self._infer_openai_model()

        if not self.gemini_api_key and not self.openai_api_key:
            raise ValueError(
                "Need at least one API Key:\n"
                "  - GEMINI_API_KEY (free: https://aistudio.google.com/apikey)\n"
                "  - OPENAI_API_KEY (or compatible: DeepSeek, Qwen, etc.)"
            )

        # Print AI configuration
        if self._gemini_enabled:
            print(f"[ai] Primary: Gemini ({self.gemini_model})")
        if self.openai_api_key:
            role = "Fallback" if self._gemini_enabled else "Primary"
            print(f"[ai] {role}: {self.openai_model} ({self.openai_api_base})")

    def _infer_openai_model(self) -> str:
        base = self.openai_api_base.lower()
        if "deepseek" in base:
            return "deepseek-chat"
        if "dashscope" in base:
            return "qwen-plus"
        return "gpt-4o-mini"

    def call(
        self, prompt: str, json_mode: bool = False, temperature: float = 0.3
    ) -> str:
        """
        调用 AI 模型，失败时自动降级

        Args:
            prompt: 提示词
            json_mode: 是否要求返回 JSON 格式
            temperature: 生成温度 (0-1)

        Returns:
            AI 生成的文本
        """
        if self._gemini_enabled:
            try:
                return self._call_gemini(prompt, json_mode, temperature)
            except Exception as e:
                if self.openai_api_key:
                    if not self._fallback_logged:
                        print(f"\n[ai] Gemini failed: {e}")
                        print(
                            f"[ai] Falling back to {self.openai_model} ({self.openai_api_base})"
                        )
                        self._fallback_logged = True
                    self._gemini_enabled = False
                    return self._call_openai(prompt, json_mode, temperature)
                raise

        if self.openai_api_key:
            return self._call_openai(prompt, json_mode, temperature)

        raise ValueError("No available AI API")

    def _call_gemini(self, prompt: str, json_mode: bool, temperature: float) -> str:
        url = f"{self.GEMINI_API_BASE}/{self.gemini_model}:generateContent?key={self.gemini_api_key}"

        gen_config = {
            "temperature": temperature,
            "topP": 0.8,
            "topK": 40,
        }
        if json_mode:
            gen_config["responseMimeType"] = "application/json"

        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": gen_config,
        }

        response = requests.post(url, json=body, timeout=120)
        if not response.ok:
            error_text = response.text[:300]
            raise Exception(f"Gemini API error ({response.status_code}): {error_text}")

        data = response.json()
        text = (
            data.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
        )
        if not text:
            raise Exception("Gemini returned empty response")
        return text

    def _call_openai(self, prompt: str, json_mode: bool, temperature: float) -> str:
        url = f"{self.openai_api_base}/chat/completions"

        body = {
            "model": self.openai_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "top_p": 0.8,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.openai_api_key}",
        }

        response = requests.post(url, json=body, headers=headers, timeout=120)
        if not response.ok:
            error_text = response.text[:300]
            raise Exception(f"OpenAI API error ({response.status_code}): {error_text}")

        data = response.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        if not content:
            raise Exception("OpenAI returned empty response")
        return content
