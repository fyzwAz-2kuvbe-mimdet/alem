"""대화 분석 에이전트 — Gemini 기반 대화 심층 분석."""
from __future__ import annotations

from google import genai
from google.genai import types

from app.core.config import settings
from app.utils.retry import with_retry

_SYSTEM = """당신은 대화 분석 전문 심리 상담사입니다.
주어진 대화를 깊이 있게 분석하고, 구체적이고 공감적인 인사이트를 제공합니다.
분석은 항상 객관적 증거(대화 내 실제 발언)를 기반으로 합니다.
한국어로 친근하고 이해하기 쉽게 작성하세요."""


class ConversationAgent:
    @with_retry
    def analyze(self, conversation_text: str, analysis_prompt: str) -> str:
        client = genai.Client(api_key=settings.google_ai_api_key)
        full_prompt = (
            "[분석할 대화]\n"
            + conversation_text
            + "\n\n[분석 요청]\n"
            + analysis_prompt
        )
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM,
                temperature=0.7,
            ),
        )
        return response.text
