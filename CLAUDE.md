# ALEM — Academic Learning Expansion Mentor

초중고 학생이 관심 주제를 입력하면 국내외 논문을 검색하고, 학년별로 요약하여 세특 작성을 돕는 AI 멘토링 도구.

---

## 디렉터리 구조

```
alem/
├── app/
│   ├── agents/
│   │   ├── summary_agent.py      # Gemini — 논문 초록 → 학년별 요약
│   │   ├── curriculum_agent.py   # Gemini — 요약 → 교육과정 단원 연계
│   │   └── setech_agent.py       # Gemini — 연계 결과 → 세특 초안
│   ├── core/
│   │   ├── config.py             # pydantic-settings 환경변수
│   │   └── models.py             # Pydantic 도메인 모델
│   └── utils/
│       ├── retry.py              # 지수 백오프 재시도
│       └── text_utils.py         # 텍스트 정제 유틸
├── pipelines/
│   ├── base.py                   # BasePipeline 추상 클래스
│   ├── learning_expansion.py     # 논문 검색 → 요약 파이프라인
│   ├── setech_pipeline.py        # 세특 작성 파이프라인
│   └── tests/                    # 파이프라인 단위 테스트
├── ui/
│   ├── streamlit_app.py          # Streamlit 진입점 (다크 테마)
│   └── tabs/
│       ├── search.py             # 논문 검색 탭
│       ├── summary.py            # 요약 탭
│       ├── curriculum.py         # 교육과정 연계 탭
│       └── setech.py             # 세특 작성 탭
├── data/
│   └── curriculum_db.json        # 교육과정 키워드 DB
├── output/                       # 생성된 세특 저장
├── .env.example
├── requirements.txt
└── CLAUDE.md
```

---

## API 키 관리

모든 키는 `.env` 파일에서 관리 (`app/core/config.py`의 `Settings` 로드).
- `GOOGLE_AI_API_KEY` — Gemini API (전 에이전트 공용)
- `RISS_API_KEY` — RISS Open API (국내 논문)
- `OPENALEX_EMAIL` — OpenAlex polite pool 등록용 이메일

---

## 에이전트 목록

| 에이전트 | 모델 | 역할 |
|---|---|---|
| `summary_agent` | `gemini-2.5-flash-lite` | 논문 초록 → 학년별 요약 생성 |
| `curriculum_agent` | `gemini-2.5-flash-lite` | 요약 → 교육과정 단원 연계 |
| `setech_agent` | `gemini-2.5-flash-lite` | 연계 결과 → 세특 초안 작성 |

### 공통 Gemini 패턴

```python
from google import genai
from google.genai import types
from app.core.config import settings

client = genai.Client(api_key=settings.google_ai_api_key)

response = client.models.generate_content(
    model=settings.gemini_model,
    contents=prompt,
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        response_mime_type="application/json",
        temperature=0.7,
    ),
)
data = json.loads(response.text)
```

### JSON 파싱 안전 패턴

```python
import re, json

def safe_parse(text: str) -> dict:
    # thinking 태그 제거
    text = re.sub(r"<think(?:ing)?>[\s\S]*?</think(?:ing)?>", "", text, flags=re.IGNORECASE)
    # 마크다운 코드블록 제거
    text = re.sub(r"```(?:json)?\s*([\s\S]*?)```", r"\1", text).strip()
    return json.loads(text)
```

---

## 파이프라인 구조

### LearningExpansionPipeline
```
입력(주제 + 학년)
  → RISS API  → PaperResult 목록
  → OpenAlex API → PaperResult 목록
  → summary_agent → SummaryResult 목록
  → curriculum_agent → CurriculumLink 목록
  → 출력: LearningRoadmap
```

### SetechPipeline
```
입력(LearningRoadmap + 학생 정보)
  → setech_agent → SetechGuide
  → 출력: 세특 초안 텍스트
```

---

## 논문 검색 API

### RISS Open API
- Base URL: `https://openapi.riss.kr/api/v2/search`
- 파라미터: `query`, `apiKey`, `start`, `display`
- 결과 파싱: XML → `PaperResult`

### OpenAlex API
- Base URL: `https://api.openalex.org/works`
- 파라미터: `search`, `filter`, `per-page`, `mailto`
- 결과 파싱: JSON → `PaperResult`
- Polite pool: `mailto` 파라미터에 이메일 포함

---

## 재시도 정책 (`app/utils/retry.py`)

- 일반 속도 제한(429, 503): 지수 백오프, 최대 4회 (2s → 4s → 8s → 16s)
- 일일 할당량 초과(`PerDay`, `free_tier_requests`): 즉시 실패, 사용자에게 안내
- `@with_retry` 데코레이터로 에이전트 함수에 적용

---

## UI 스타일 (다크 테마)

```
배경:     #0d1117
카드/패널: #161b22
강조색:   #58a6ff (파랑), #3fb950 (초록), #f85149 (빨강)
폰트:     시스템 sans-serif
레이아웃: 탭 기반, 상단 헤더 + 메인 콘텐츠
```

---

## 학년 구분

| 코드 | 설명 |
|---|---|
| `elementary_low` | 초등 1-3학년 |
| `elementary_high` | 초등 4-6학년 |
| `middle` | 중학교 1-3학년 |
| `high` | 고등학교 1-3학년 |

---

## 실행 명령어

```bash
# 의존성 설치
pip install -r requirements.txt

# 앱 실행
cd C:\Users\user\alem
python -m streamlit run ui/streamlit_app.py

# 파이프라인 테스트
python -m pipelines.tests.test_learning_expansion
```
