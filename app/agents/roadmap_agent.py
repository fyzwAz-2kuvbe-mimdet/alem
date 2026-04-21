"""학습 로드맵 에이전트 — 논문 요약 → '더 알아볼 수 있어요!' 로드맵 생성."""
from __future__ import annotations

from typing import List

from google import genai
from google.genai import types

from app.core.config import settings
from app.core.models import (
    GradeLevel,
    RoadmapOutput,
    RoadmapTopic,
    SubjectConnection,
    SummaryResult,
)
from app.utils.retry import with_retry
from app.utils.text_utils import safe_parse_json

_SYSTEM = """당신은 초중고 학생의 학습 멘토입니다.
논문 요약을 바탕으로 학생이 스스로 탐구하고 싶어지도록 학습 로드맵을 만들어 줍니다.
학생의 지적 호기심을 자극하고, '꼬리에 꼬리를 무는 탐구'를 이끌어 주세요.
반드시 JSON만 출력하세요. 설명·마크다운 없이 JSON 객체만 반환하세요."""

_PROMPT_TMPL = """학년: {grade}
주제: {topic}

논문 요약 목록:
{summaries_text}

위 내용을 바탕으로 학습 로드맵을 만들어 주세요.
key_learnings, related_topics, deeper_questions, next_steps, subject_connections 모두 {grade} 수준에 맞는 언어로 작성하세요.

JSON 형식으로만 답하세요:
{{
  "key_learnings": [
    "이 주제에서 가장 중요하게 배운 내용 (3~5개)"
  ],
  "related_topics": [
    {{
      "topic": "탐구해볼 관련 주제명",
      "description": "이 주제가 무엇인지 2문장 설명",
      "why_interesting": "왜 흥미로운지 학생 눈높이로",
      "curiosity_question": "이 주제를 탐구할 때 스스로 던져볼 질문 하나"
    }}
  ],
  "deeper_questions": [
    "더 깊이 생각해볼 질문들 (3~5개)"
  ],
  "next_steps": [
    "다음 탐구 단계 제안 (3개): 책 읽기, 실험, 뉴스 탐색 등"
  ],
  "subject_connections": [
    {{
      "subject": "연결되는 교과목 (예: 과학, 사회, 수학)",
      "connection": "어떻게 연결되는지 1~2문장"
    }}
  ]
}}"""

_GRADE_LABELS = {
    GradeLevel.elementary_low:  "초등 1-3학년",
    GradeLevel.elementary_high: "초등 4-6학년",
    GradeLevel.middle:          "중학교",
    GradeLevel.high:            "고등학교",
}


class RoadmapAgent:
    def __init__(self) -> None:
        self._client = genai.Client(api_key=settings.google_ai_api_key)

    @with_retry
    def generate(
        self,
        topic: str,
        grade_level: GradeLevel,
        summaries: List[SummaryResult],
    ) -> RoadmapOutput:
        summaries_text = "\n\n".join(
            f"[논문 {i+1}] {s.paper.title}\n"
            f"요약: {s.summary}\n"
            f"핵심 개념: {', '.join(s.key_concepts)}"
            for i, s in enumerate(summaries)
        ) or "수집된 요약 없음"

        prompt = _PROMPT_TMPL.format(
            grade=_GRADE_LABELS[grade_level],
            topic=topic,
            summaries_text=summaries_text,
        )
        response = self._client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM,
                response_mime_type="application/json",
                temperature=0.75,
            ),
        )
        data = safe_parse_json(response.text)

        return RoadmapOutput(
            main_topic=topic,
            grade_level=grade_level,
            key_learnings=data.get("key_learnings", []),
            related_topics=[
                RoadmapTopic(**t) for t in data.get("related_topics", [])
            ],
            deeper_questions=data.get("deeper_questions", []),
            next_steps=data.get("next_steps", []),
            subject_connections=[
                SubjectConnection(**s) for s in data.get("subject_connections", [])
            ],
        )
