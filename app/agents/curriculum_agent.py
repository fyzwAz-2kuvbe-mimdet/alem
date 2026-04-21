from __future__ import annotations

import json
from typing import List, Tuple

from google import genai
from google.genai import types

from app.core.config import settings
from app.core.models import CurriculumLink, GradeLevel, SummaryResult
from app.utils.retry import with_retry
from app.utils.text_utils import safe_parse_json

_SYSTEM = """당신은 한국 교육과정 전문가입니다.
논문 요약을 바탕으로 교육과정 단원 연계, 핵심 인사이트, 탐구 활동을 분석합니다.
반드시 JSON만 출력하세요."""

_PROMPT_TMPL = """다음은 [{grade}] 수준으로 요약된 논문 목록입니다:

{summaries_text}

위 내용을 한국 교육과정과 연계하여 분석해 주세요.

JSON 형식으로만 답하세요:
{{
  "curriculum_links": [
    {{
      "subject": "과목명",
      "unit": "단원명",
      "grade": "적용 학년",
      "relevance_reason": "연계 이유 (2-3문장)",
      "learning_objectives": ["학습목표1", "학습목표2"]
    }}
  ],
  "key_insights": ["핵심 인사이트1", "핵심 인사이트2", "핵심 인사이트3"],
  "suggested_activities": ["탐구활동1", "탐구활동2", "탐구활동3"]
}}"""

_GRADE_LABELS = {
    GradeLevel.elementary_low: "초등 1-3학년",
    GradeLevel.elementary_high: "초등 4-6학년",
    GradeLevel.middle: "중학교",
    GradeLevel.high: "고등학교",
}


class CurriculumAgent:
    def __init__(self) -> None:
        self._client = genai.Client(api_key=settings.google_ai_api_key)

    @with_retry
    def analyze(
        self, summaries: List[SummaryResult], grade_level: GradeLevel
    ) -> Tuple[List[CurriculumLink], List[str], List[str]]:
        summaries_text = "\n\n".join(
            f"[논문 {i+1}] {s.paper.title}\n요약: {s.summary}\n핵심 개념: {', '.join(s.key_concepts)}"
            for i, s in enumerate(summaries)
        )
        prompt = _PROMPT_TMPL.format(
            grade=_GRADE_LABELS[grade_level],
            summaries_text=summaries_text,
        )
        response = self._client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM,
                response_mime_type="application/json",
                temperature=0.6,
            ),
        )
        data = safe_parse_json(response.text)

        links = [
            CurriculumLink(**link)
            for link in data.get("curriculum_links", [])
        ]
        insights: List[str] = data.get("key_insights", [])
        activities: List[str] = data.get("suggested_activities", [])
        return links, insights, activities
