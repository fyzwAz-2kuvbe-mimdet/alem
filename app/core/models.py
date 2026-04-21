from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class GradeLevel(str, Enum):
    elementary_low  = "elementary_low"   # 초등 1-3학년
    elementary_high = "elementary_high"  # 초등 4-6학년
    middle          = "middle"           # 중학교 1-3학년
    high            = "high"             # 고등학교 1-3학년

    def label(self) -> str:
        return {
            "elementary_low":  "초등 1-3학년",
            "elementary_high": "초등 4-6학년",
            "middle":          "중학교",
            "high":            "고등학교",
        }[self.value]


class PaperSource(str, Enum):
    riss      = "RISS"
    openalex  = "OpenAlex"


class PaperResult(BaseModel):
    title:    str
    authors:  List[str]      = Field(default_factory=list)
    year:     Optional[int]  = None
    abstract: str            = ""
    source:   PaperSource
    url:      str            = ""
    journal:  str            = ""
    keywords: List[str]      = Field(default_factory=list)


class SummaryResult(BaseModel):
    paper:          PaperResult
    grade_level:    GradeLevel
    summary:        str
    key_concepts:   List[str] = Field(default_factory=list)
    difficulty_score: int     = Field(ge=1, le=5, default=3)


class CurriculumLink(BaseModel):
    subject:             str
    unit:                str
    grade:               str
    relevance_reason:    str
    learning_objectives: List[str] = Field(default_factory=list)


# ── 학습 로드맵 모드 전용 ──────────────────────────────────────────────────────

class RoadmapTopic(BaseModel):
    """관련 탐구 주제 하나."""
    topic:             str
    description:       str
    why_interesting:   str   # 학생 눈높이 설명
    curiosity_question: str  # 스스로 탐구해볼 질문


class SubjectConnection(BaseModel):
    """교과 연결."""
    subject:    str
    connection: str


class RoadmapOutput(BaseModel):
    """학습 로드맵 모드의 최종 출력."""
    main_topic:          str
    grade_level:         GradeLevel
    key_learnings:       List[str]              = Field(default_factory=list)
    related_topics:      List[RoadmapTopic]     = Field(default_factory=list)
    deeper_questions:    List[str]              = Field(default_factory=list)
    next_steps:          List[str]              = Field(default_factory=list)
    subject_connections: List[SubjectConnection] = Field(default_factory=list)


# ── 세특 작성 모드 전용 ───────────────────────────────────────────────────────

class StudentActivity(BaseModel):
    """
    세특 3공식 입력 데이터.
    동기(trigger) → 탐구 과정(process) → 성장(growth)
    """
    grade_level: GradeLevel
    subject:     str = ""          # 관련 과목
    trigger:     str = ""          # ① 동기: 어떤 수업/계기로 호기심이 생겼나
    process:     str = ""          # ② 탐구 과정: 무엇을 했나 (정책 제안, 실험, 논문 탐색 등)
    difficulty:  str = ""          # 어려움 및 극복 과정
    growth:      str = ""          # ③ 성장: 생각·후속 탐구가 어떻게 확장됐나


class LearningRoadmap(BaseModel):
    """파이프라인 내부 중간 데이터."""
    topic:               str
    grade_level:         GradeLevel
    papers:              List[PaperResult]   = Field(default_factory=list)
    summaries:           List[SummaryResult] = Field(default_factory=list)
    curriculum_links:    List[CurriculumLink] = Field(default_factory=list)
    key_insights:        List[str]           = Field(default_factory=list)
    suggested_activities: List[str]          = Field(default_factory=list)


class SetechGuide(BaseModel):
    student_activity: StudentActivity
    roadmap:          LearningRoadmap
    draft_text:       str
    word_count:       int       = 0
    highlights:       List[str] = Field(default_factory=list)
    revision_tips:    List[str] = Field(default_factory=list)

    def model_post_init(self, __context) -> None:
        if not self.word_count:
            self.word_count = len(self.draft_text)
