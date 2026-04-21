"""세특 작성 에이전트 — 3공식(동기→탐구→성장) 기반 세특 초안 생성."""
from __future__ import annotations

from google import genai
from google.genai import types

from app.core.config import settings
from app.core.models import LearningRoadmap, SetechGuide, StudentActivity
from app.utils.retry import with_retry
from app.utils.text_utils import safe_parse_json

_SYSTEM = """당신은 학생부 세부능력 및 특기사항(세특) 작성 전문가입니다.

합격하는 세특의 3공식을 반드시 따라야 합니다:
① 동기(Why): 교과 수업 중 어떤 지점에서 호기심이 생겼는가 — 출발점
② 탐구 과정(How): 그 궁금증 해결을 위해 어떤 주도적 행동(논문 탐색, 정책 제안, 실험 등)을 했는가
③ 성장 및 변화(What's next): 어려움을 어떻게 극복했고, 탐구 후 생각·후속 학습이 어떻게 확장됐는가

교사 관찰자 시점의 서술형으로 작성하세요 (학생 1인칭 금지).
단순한 결과 나열이 아닌, 학습과 탐구의 '과정'을 보여주세요.
반드시 JSON만 출력하세요."""

_PROMPT_TMPL = """[학생 정보]
- 과목: {subject}
- 학년: {grade}

[세특 3공식 입력]
① 동기 (어떤 수업/계기로 호기심이 생겼나):
{trigger}

② 탐구 과정 (무엇을 했나 — 논문 탐색, 정책 제안, 실험, 코딩 등):
{process}

③ 어려움 및 극복:
{difficulty}

③ 성장 (생각·후속 탐구가 어떻게 확장됐나):
{growth}

[탐구 주제] {topic}

[논문 탐구 요약]
{summaries_text}

[교육과정 연계]
{curriculum_text}

[핵심 인사이트]
{insights_text}

위 내용으로 학생부 세특을 작성하세요.
반드시 ①동기→②탐구과정→③성장 순서로 흐름이 이어져야 합니다.
500~700자 분량, 교사 관찰자 시점 서술형.

JSON 형식으로만 답하세요:
{{
  "draft_text": "세특 본문",
  "highlights": ["이 세특의 강점 포인트 2~3개"],
  "revision_tips": ["입학사정관 관점 보완 제안 2~3개"]
}}"""

_GRADE_LABELS = {
    "elementary_low":  "초등 1-3학년",
    "elementary_high": "초등 4-6학년",
    "middle":          "중학교",
    "high":            "고등학교",
}


class SetechAgent:
    def __init__(self) -> None:
        self._client = genai.Client(api_key=settings.google_ai_api_key)

    @with_retry
    def generate(
        self,
        roadmap: LearningRoadmap,
        activity: StudentActivity,
    ) -> SetechGuide:
        summaries_text = "\n".join(
            f"- {s.paper.title}: {s.summary}"
            for s in roadmap.summaries
        ) or "없음"

        curriculum_text = "\n".join(
            f"- {link.subject} [{link.unit}]: {link.relevance_reason}"
            for link in roadmap.curriculum_links
        ) or "없음"

        insights_text = "\n".join(
            f"- {i}" for i in roadmap.key_insights
        ) or "없음"

        prompt = _PROMPT_TMPL.format(
            subject=activity.subject or "미지정",
            grade=_GRADE_LABELS.get(activity.grade_level.value, "고등학교"),
            trigger=activity.trigger or "수업 중 자연스럽게 흥미를 가짐",
            process=activity.process or "논문 탐색 및 주제 심화 학습",
            difficulty=activity.difficulty or "없음",
            growth=activity.growth or "심화 탐구로 이어짐",
            topic=roadmap.topic,
            summaries_text=summaries_text,
            curriculum_text=curriculum_text,
            insights_text=insights_text,
        )
        response = self._client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM,
                response_mime_type="application/json",
                temperature=0.8,
            ),
        )
        data = safe_parse_json(response.text)
        return SetechGuide(
            student_activity=activity,
            roadmap=roadmap,
            draft_text=data.get("draft_text", ""),
            highlights=data.get("highlights", []),
            revision_tips=data.get("revision_tips", []),
        )
