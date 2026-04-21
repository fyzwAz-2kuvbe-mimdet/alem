"""파이프라인 연기 테스트 — python -m pipelines.tests.test_learning_expansion"""
from __future__ import annotations

import sys

from app.core.models import GradeLevel
from pipelines.learning_expansion import LearningExpansionPipeline


def main() -> None:
    topic = sys.argv[1] if len(sys.argv) > 1 else "인공지능 윤리"
    grade = GradeLevel.high

    print(f"\n=== ALEM 파이프라인 테스트 ===")
    print(f"주제: {topic} / 학년: {grade.label()}\n")

    pipeline = LearningExpansionPipeline()
    result = pipeline.execute(topic=topic, grade_level=grade)

    print("\n--- 로그 ---")
    for log in result.logs:
        print(log)

    if result.errors:
        print("\n--- 오류 ---")
        for err in result.errors:
            print(err)
        return

    roadmap = result.outputs.get("roadmap")
    if roadmap:
        print(f"\n논문 수: {len(roadmap.papers)}")
        print(f"요약 수: {len(roadmap.summaries)}")
        print(f"연계 단원 수: {len(roadmap.curriculum_links)}")
        if roadmap.summaries:
            s = roadmap.summaries[0]
            print(f"\n[첫 번째 요약]\n{s.summary}")


if __name__ == "__main__":
    main()
