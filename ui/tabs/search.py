from __future__ import annotations

import streamlit as st

from app.core.models import GradeLevel, PaperResult

_GRADE_OPTIONS = {
    "초등 1-3학년": GradeLevel.elementary_low,
    "초등 4-6학년": GradeLevel.elementary_high,
    "중학교":       GradeLevel.middle,
    "고등학교":     GradeLevel.high,
}


def render() -> None:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#1a73e8,#0d47a1);border-radius:12px;
    padding:14px 18px;margin-bottom:18px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">🔍 논문 검색</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        RISS(국내) · OpenAlex(해외) 논문을 학년에 맞게 검색합니다
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── 입력 ─────────────────────────────────────────────────────────────────
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input(
            "관심 주제",
            placeholder="예: 인공지능 윤리, 기후변화, CRISPR 유전자 편집",
            key="search_topic_input",
        )
    with col2:
        grade_label = st.selectbox("학년", list(_GRADE_OPTIONS.keys()), key="search_grade_select")

    col_a, col_b = st.columns(2)
    with col_a:
        riss_on = st.checkbox("RISS (국내 논문)", value=True, key="riss_on")
    with col_b:
        alex_on = st.checkbox("OpenAlex (해외 논문)", value=True, key="alex_on")

    if st.button("🔍 논문 검색", type="primary", use_container_width=True, key="btn_search"):
        if not topic.strip():
            st.warning("주제를 입력해 주세요.")
            return

        grade  = _GRADE_OPTIONS[grade_label]
        papers: list[PaperResult] = []

        with st.spinner("논문 검색 중..."):
            if riss_on:
                try:
                    from app.agents.summary_agent import search_riss
                    riss_papers = search_riss(topic)
                    papers.extend(riss_papers)
                except Exception as e:
                    _api_error("RISS", e)

            if alex_on:
                try:
                    from app.agents.summary_agent import search_openalex
                    alex_papers = search_openalex(topic)
                    papers.extend(alex_papers)
                except Exception as e:
                    _api_error("OpenAlex", e)

        if not papers:
            st.info("검색 결과가 없습니다. 다른 주제로 시도해 보세요.")
            return

        st.session_state.search_papers = papers
        st.session_state.search_topic  = topic
        st.session_state.search_grade  = grade
        st.success(f"총 {len(papers)}편 수집 완료 — 📝 학년별 요약 탭으로 이동하세요.")

    # ── 결과 ─────────────────────────────────────────────────────────────────
    papers = st.session_state.get("search_papers")
    if not papers:
        return

    st.divider()

    # 메트릭
    riss_cnt = sum(1 for p in papers if p.source.value == "RISS")
    alex_cnt = sum(1 for p in papers if p.source.value == "OpenAlex")
    c1, c2, c3 = st.columns(3)
    c1.metric("전체 논문", len(papers))
    c2.metric("RISS",      riss_cnt)
    c3.metric("OpenAlex",  alex_cnt)

    st.markdown("### 검색 결과")
    for p in papers:
        _paper_card(p)


def _paper_card(p: PaperResult) -> None:
    source_color = "#34a853" if p.source.value == "RISS" else "#1a73e8"
    source_bg    = "#e6f4ea" if p.source.value == "RISS" else "#e8f0fe"
    authors      = ", ".join(p.authors[:3]) + ("…" if len(p.authors) > 3 else "")
    year         = f" · {p.year}" if p.year else ""
    link         = (f'<a href="{p.url}" target="_blank" '
                    f'style="color:#1a73e8;text-decoration:none;">링크 →</a>') if p.url else ""
    abstract_preview = (p.abstract[:220] + "…") if len(p.abstract) > 220 else p.abstract

    st.markdown(f"""
<div style="border:1px solid #e8eaed;border-radius:10px;padding:14px 16px;
margin-bottom:10px;background:#fafafa;
box-shadow:0 1px 4px rgba(0,0,0,0.05);transition:box-shadow 0.2s;">
  <span style="background:{source_bg};color:{source_color};font-size:0.72rem;
  font-weight:700;text-transform:uppercase;letter-spacing:0.06em;
  padding:2px 8px;border-radius:20px;">{p.source.value}</span>
  <div style="font-size:0.95rem;font-weight:600;color:#202124;margin:7px 0 4px;">
    {p.title}
  </div>
  <div style="font-size:0.78rem;color:#3c4043;">{authors}{year} &nbsp;{link}</div>
  <div style="font-size:0.85rem;color:#3c4043;margin-top:7px;line-height:1.7;">
    {abstract_preview}
  </div>
</div>
""", unsafe_allow_html=True)


def _api_error(source: str, e: Exception) -> None:
    from app.utils.retry import is_daily_quota_error
    if is_daily_quota_error(e):
        st.error(f"{source}: 오늘 API 사용량을 초과했습니다. 내일 다시 시도해 주세요.")
    else:
        st.error(f"{source} 오류: {e}")
