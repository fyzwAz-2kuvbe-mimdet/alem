from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class PipelineResult:
    outputs: Dict[str, Any] = field(default_factory=dict)
    logs: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def log(self, step: str, message: str) -> None:
        entry = f"[{step}] {message}"
        self.logs.append(entry)
        print(entry)

    def error(self, step: str, message: str) -> None:
        entry = f"[{step}] ERROR: {message}"
        self.errors.append(entry)
        print(entry)

    @property
    def success(self) -> bool:
        return len(self.errors) == 0


class BasePipeline(ABC):
    name: str = "base"

    def execute(self, **inputs) -> PipelineResult:
        result = PipelineResult()
        result.log(self.name, "파이프라인 시작")
        try:
            self.run(result, **inputs)
            result.log(self.name, "파이프라인 완료")
        except Exception as e:
            result.error(self.name, str(e))
        return result

    @abstractmethod
    def run(self, result: PipelineResult, **inputs) -> None: ...
