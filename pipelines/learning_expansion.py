from __future__ import annotations

from app.core.models import GradeLevel, LearningRoadmap
from pipelines.base import BasePipeline, PipelineResult


class LearningExpansionPipeline(BasePipeline):
    """논문 검색 → 요약 → 교육과정 연계 파이프라인."""

    name = "learning_expansion"

    def run(self, result: PipelineResult, topic: str, grade_level: GradeLevel) -> None:
        from app.agents.summary_agent import SummaryAgent
        from app.agents.curriculum_agent import CurriculumAgent

        # Phase 1: 논문 검색
        result.log("검색", f"주제: {topic} / 학년: {grade_level.label()}")
        papers = self._search_papers(topic)
        result.log("검색", f"총 {len(papers)}편 수집")

        # Phase 2: 요약
        result.log("요약", "논문 요약 시작")
        summaries = SummaryAgent().summarize_all(papers, grade_level)
        result.log("요약", f"{len(summaries)}편 요약 완료")

        # Phase 3: 교육과정 연계
        result.log("연계", "교육과정 연계 분석 시작")
        agent = CurriculumAgent()
        links, insights, activities = agent.analyze(summaries, grade_level)

        roadmap = LearningRoadmap(
            topic=topic,
            grade_level=grade_level,
            papers=papers,
            summaries=summaries,
            curriculum_links=links,
            key_insights=insights,
            suggested_activities=activities,
        )
        result.outputs["roadmap"] = roadmap
        result.log("완료", "학습 로드맵 생성 완료")

    def _search_papers(self, topic: str):
        from app.agents.summary_agent import search_riss, search_openalex
        riss = search_riss(topic)
        alex = search_openalex(topic)
        return riss + alex
