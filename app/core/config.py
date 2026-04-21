from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# 프로젝트 루트의 .env 파일을 명시적으로 지정 (실행 위치 무관)
_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    google_ai_api_key: str
    riss_api_key: str = ""
    openalex_email: str = ""

    gemini_model: str = "gemini-2.5-flash-lite"

    riss_base_url: str = "https://openapi.riss.kr/api/v2/search"
    openalex_base_url: str = "https://api.openalex.org/works"
    search_results_per_source: int = 5


settings = Settings()
