from __future__ import annotations

import streamlit as st

from app.core.models import GradeLevel


def render() -> None:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#34a853,#1e7e34);border-radius:12px;
    padding:14px 18px;margin-bottom:18px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">📝 학년별 요약</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        Gemini가 논문 초록을 학년 수준에 맞게 쉽게 요약합니다
      </div>
    </div>
    """, unsafe_allow_html=True)

    papers = st.session_state.get("search_papers")
    grade: GradeLevel | None = st.session_state.get("search_grade")

    if not papers:
        st.info("먼저 **🔍 논문 검색** 탭에서 논문을 검색해 주세요.")
        return

    # 현황 메트릭
    col1, col2, col3 = st.columns(3)
    col1.metric("검색된 논문", len(papers))
    col2.metric("학년",       grade.label() if grade else "—")
    existing = st.session_state.get("summaries")
    col3.metric("완료된 요약", len(existing) if existing else 0)

    st.divider()

    if st.button("📝 학년별 요약 생성", type="primary", use_container_width=True, key="btn_summary"):
        from app.agents.summary_agent import SummaryAgent
        from app.utils.retry import is_daily_quota_error

        summaries = []
        progress  = st.progress(0, text="요약 준비 중...")
        total     = len(papers)

        for i, paper in enumerate(papers):
            try:
                result = SummaryAgent().summarize(paper, grade)
                summaries.append(result)
            except Exception as e:
                if is_daily_quota_error(e):
                    st.error("일일 API 사용량을 초과했습니다. 내일 다시 시도해 주세요.")
                    break
                st.warning(f"'{paper.title[:35]}…' 요약 실패: {e}")
            progress.progress((i + 1) / total, text=f"요약 중… {i+1}/{total}")

        progress.empty()
        if summaries:
            st.session_state.summaries = summaries
            st.success(f"{len(summaries)}편 요약 완료 — 🎯 교육과정 연계 탭으로 이동하세요.")

    # ── 결과 ─────────────────────────────────────────────────────────────────
    summaries = st.session_state.get("summaries")
    if not summaries:
        return

    st.divider()
    st.markdown("### 요약 결과")

    for s in summaries:
        source_color = "#34a853" if s.paper.source.value == "RISS" else "#1a73e8"
        source_bg    = "#e6f4ea" if s.paper.source.value == "RISS" else "#e8f0fe"
        stars        = "⭐" * s.difficulty_score + "☆" * (5 - s.difficulty_score)

        with st.expander(
            f"📄 {s.paper.title[:65]}{'…' if len(s.paper.title)>65 else ''}",
            expanded=False,
        ):
            st.markdown(f"""
<div style="background:#ffffff;border:1px solid #e8eaed;border-radius:8px;
padding:14px 16px;margin-bottom:10px;">
  <span style="background:{source_bg};color:{source_color};font-size:0.72rem;
  font-weight:700;text-transform:uppercase;letter-spacing:0.06em;
  padding:2px 8px;border-radius:20px;">{s.paper.source.value}</span>
  <div style="margin-top:10px;font-size:0.92rem;line-height:1.75;color:#202124;">
    {s.summary}
  </div>
</div>
""", unsafe_allow_html=True)

            if s.key_concepts:
                st.markdown("**핵심 개념**")
                badges = " &nbsp;".join(
                    f'<span style="background:#e8f0fe;color:#1a73e8;border-radius:20px;'
                    f'padding:3px 11px;font-size:0.8rem;font-weight:500;">{c}</span>'
                    for c in s.key_concepts
                )
                st.markdown(badges, unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.caption(f"난이도: {stars} ({s.difficulty_score}/5)")
            with col_b:
                year = f"{s.paper.year}년" if s.paper.year else "—"
                st.caption(f"발행: {year}")
