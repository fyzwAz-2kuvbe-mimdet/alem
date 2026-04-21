from __future__ import annotations

from app.core.models import LearningRoadmap, StudentInfo
from pipelines.base import BasePipeline, PipelineResult


class SetechPipeline(BasePipeline):
    """LearningRoadmap + 학생 정보 → 세특 초안 파이프라인."""

    name = "setech"

    def run(
        self,
        result: PipelineResult,
        roadmap: LearningRoadmap,
        student_info: StudentInfo,
    ) -> None:
        from app.agents.setech_agent import SetechAgent

        result.log("세특", "초안 작성 시작")
        guide = SetechAgent().generate(roadmap, student_info)
        result.outputs["guide"] = guide
        result.log("세특", f"초안 완료 ({guide.word_count}자)")
