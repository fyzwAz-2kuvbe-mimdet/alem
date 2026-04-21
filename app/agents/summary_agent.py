from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from typing import List, Tuple

import requests
from google import genai
from google.genai import types

from app.core.config import settings
from app.core.models import GradeLevel, PaperResult, PaperSource, SummaryResult
from app.utils.retry import with_retry
from app.utils.text_utils import safe_parse_json, truncate_abstract

_SYSTEM = """당신은 학술 논문을 초중고 학생 수준에 맞게 쉽게 설명해 주는 전문가입니다.
반드시 JSON만 출력하세요. 설명·마크다운 없이 JSON 객체만 반환하세요."""

_PROMPT_TMPL = """다음 논문 초록을 [{grade}] 수준에 맞게 요약해 주세요.

제목: {title}
초록: {abstract}

아래 JSON 형식으로만 답하세요:
{{
  "summary": "학생이 이해할 수 있는 요약 (200-300자)",
  "key_concepts": ["핵심 개념1", "핵심 개념2", "핵심 개념3"],
  "difficulty_score": 3
}}
difficulty_score는 해당 학년 기준 1(매우 쉬움)~5(매우 어려움)."""

_GRADE_LABELS = {
    GradeLevel.elementary_low: "초등 1-3학년",
    GradeLevel.elementary_high: "초등 4-6학년",
    GradeLevel.middle: "중학교",
    GradeLevel.high: "고등학교",
}


def search_riss(topic: str) -> List[PaperResult]:
    if not settings.riss_api_key:
        return []
    try:
        resp = requests.get(
            settings.riss_base_url,
            params={
                "apiKey": settings.riss_api_key,
                "query": topic,
                "start": 1,
                "display": settings.search_results_per_source,
                "publishType": "thesis",
            },
            timeout=10,
        )
        resp.raise_for_status()
        return _parse_riss_xml(resp.text)
    except Exception:
        return []


def _parse_riss_xml(xml_text: str) -> List[PaperResult]:
    papers: List[PaperResult] = []
    try:
        root = ET.fromstring(xml_text)
        for item in root.findall(".//item"):
            title = (item.findtext("title") or "").strip()
            abstract = (item.findtext("abstract") or "").strip()
            url = (item.findtext("controlNo") or "").strip()
            year_text = item.findtext("pubYear") or ""
            year = int(year_text) if year_text.isdigit() else None
            authors_text = item.findtext("author") or ""
            authors = [a.strip() for a in re.split(r"[,;]", authors_text) if a.strip()]
            if title:
                papers.append(PaperResult(
                    title=title,
                    authors=authors,
                    year=year,
                    abstract=abstract,
                    source=PaperSource.riss,
                    url=f"https://www.riss.kr/link?id={url}" if url else "",
                ))
    except Exception:
        pass
    return papers


def search_openalex(topic: str) -> List[PaperResult]:
    params: dict = {
        "search": topic,
        "per-page": settings.search_results_per_source,
        "filter": "language:ko|language:en",
    }
    if settings.openalex_email:
        params["mailto"] = settings.openalex_email

    try:
        resp = requests.get(
            settings.openalex_base_url,
            params=params,
            headers={"User-Agent": f"ALEM/0.1 ({settings.openalex_email})"},
            timeout=10,
        )
        resp.raise_for_status()
        return _parse_openalex_json(resp.json())
    except Exception:
        return []


def _parse_openalex_json(data: dict) -> List[PaperResult]:
    papers: List[PaperResult] = []
    for work in data.get("results", []):
        title = work.get("title") or ""
        abstract_inv = work.get("abstract_inverted_index") or {}
        abstract = _reconstruct_abstract(abstract_inv)
        year = work.get("publication_year")
        url = work.get("id", "")
        authors = [
            a.get("author", {}).get("display_name", "")
            for a in work.get("authorships", [])
        ]
        journal_info = (work.get("primary_location") or {}).get("source") or {}
        journal = journal_info.get("display_name", "")
        if title:
            papers.append(PaperResult(
                title=title,
                authors=[a for a in authors if a],
                year=year,
                abstract=abstract,
                source=PaperSource.openalex,
                url=url,
                journal=journal,
            ))
    return papers


def _reconstruct_abstract(inverted: dict) -> str:
    if not inverted:
        return ""
    words = sorted(
        ((pos, word) for word, positions in inverted.items() for pos in positions),
        key=lambda x: x[0],
    )
    return " ".join(w for _, w in words)


class SummaryAgent:
    def __init__(self) -> None:
        self._client = genai.Client(api_key=settings.google_ai_api_key)

    @with_retry
    def summarize(self, paper: PaperResult, grade_level: GradeLevel) -> SummaryResult:
        abstract = truncate_abstract(paper.abstract)
        if not abstract:
            abstract = "초록 없음"

        prompt = _PROMPT_TMPL.format(
            grade=_GRADE_LABELS[grade_level],
            title=paper.title,
            abstract=abstract,
        )
        response = self._client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM,
                response_mime_type="application/json",
                temperature=0.5,
            ),
        )
        data = safe_parse_json(response.text)
        return SummaryResult(
            paper=paper,
            grade_level=grade_level,
            summary=data.get("summary", ""),
            key_concepts=data.get("key_concepts", []),
            difficulty_score=max(1, min(5, int(data.get("difficulty_score", 3)))),
        )

    def summarize_all(
        self, papers: List[PaperResult], grade_level: GradeLevel
    ) -> List[SummaryResult]:
        results: List[SummaryResult] = []
        for paper in papers:
            try:
                results.append(self.summarize(paper, grade_level))
            except Exception:
                pass
        return results
