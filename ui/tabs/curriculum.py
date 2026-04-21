from __future__ import annotations

import streamlit as st


def render() -> None:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#ea4335,#c62828);border-radius:12px;
    padding:14px 18px;margin-bottom:18px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">🎯 교육과정 연계 분석</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        요약된 논문을 한국 교육과정 단원과 연결하고 탐구 활동을 제안합니다
      </div>
    </div>
    """, unsafe_allow_html=True)

    summaries = st.session_state.get("summaries")
    grade     = st.session_state.get("search_grade")

    if not summaries:
        st.info("먼저 **📝 학년별 요약** 탭에서 요약을 생성해 주세요.")
        return

    col1, col2 = st.columns(2)
    col1.metric("요약 논문 수", len(summaries))
    col2.metric("학년",        grade.label() if grade else "—")

    st.divider()

    if st.button("🎯 교육과정 연계 분석", type="primary", use_container_width=True, key="btn_curriculum"):
        from app.agents.curriculum_agent import CurriculumAgent
        from app.utils.retry import is_daily_quota_error

        try:
            with st.spinner("교육과정 연계 분석 중..."):
                links, insights, activities = CurriculumAgent().analyze(summaries, grade)

            st.session_state.curriculum_links     = links
            st.session_state.key_insights         = insights
            st.session_state.suggested_activities = activities
            st.success(f"{len(links)}개 단원 연계 완료 — ✏️ 세특 작성 탭으로 이동하세요.")
        except Exception as e:
            from app.utils.retry import is_daily_quota_error
            if is_daily_quota_error(e):
                st.error("일일 API 사용량을 초과했습니다. 내일 다시 시도해 주세요.")
            else:
                st.error(f"오류: {e}")

    # ── 결과 ─────────────────────────────────────────────────────────────────
    links      = st.session_state.get("curriculum_links")
    insights   = st.session_state.get("key_insights")
    activities = st.session_state.get("suggested_activities")

    if not links:
        return

    st.divider()

    # 연계 단원 카드
    st.markdown("### 📚 연계 단원")
    for link in links:
        st.markdown(f"""
<div style="border:1px solid #e8eaed;border-radius:10px;padding:14px 16px;
margin-bottom:10px;background:#fafafa;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;">
    <div style="font-size:0.95rem;font-weight:600;color:#202124;">
      {link.subject}
      <span style="color:#3c4043;font-weight:400;"> — </span>
      {link.unit}
    </div>
    <span style="background:#e8f0fe;color:#1a73e8;font-size:0.75rem;font-weight:600;
    padding:2px 10px;border-radius:20px;white-space:nowrap;margin-left:10px;">{link.grade}</span>
  </div>
  <div style="font-size:0.85rem;color:#3c4043;margin-top:8px;line-height:1.65;">
    {link.relevance_reason}
  </div>
</div>
""", unsafe_allow_html=True)

        if link.learning_objectives:
            with st.expander("학습 목표 보기", expanded=False):
                for obj in link.learning_objectives:
                    st.markdown(f"- {obj}")

    st.divider()

    col_ins, col_act = st.columns(2)

    with col_ins:
        if insights:
            st.markdown("### 💡 핵심 인사이트")
            for insight in insights:
                st.markdown(f"""
<div style="background:#fff8e1;border-left:4px solid #f9a825;border-radius:0 8px 8px 0;
padding:9px 14px;margin-bottom:8px;font-size:0.88rem;color:#202124;line-height:1.65;">
  {insight}
</div>
""", unsafe_allow_html=True)

    with col_act:
        if activities:
            st.markdown("### 🔬 탐구 활동 제안")
            for i, act in enumerate(activities, 1):
                st.markdown(f"""
<div style="background:#f3e5f5;border-left:4px solid #7c4dff;border-radius:0 8px 8px 0;
padding:9px 14px;margin-bottom:8px;font-size:0.88rem;color:#202124;line-height:1.65;">
  <span style="color:#7c4dff;font-weight:700;margin-right:6px;">{i}.</span>{act}
</div>
""", unsafe_allow_html=True)

    # ── 이어서 작업하기 ───────────────────────────────────────────────────────
    st.divider()
    st.markdown("**이 분석으로 이어서 작업하기**")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("✏️ 세특 작성으로", use_container_width=True, key="curriculum_to_setech"):
            st.info("세특 작성 탭에서 학생 정보를 입력하고 초안을 작성하세요.")
    with c2:
        if links and insights:
            lines = ["# 교육과정 연계 분석 결과\n", "## 연계 단원"]
            for link in links:
                lines += [f"### {link.subject} — {link.unit} ({link.grade})",
                          link.relevance_reason, ""]
            lines += ["\n## 핵심 인사이트"] + [f"- {i}" for i in insights]
            lines += ["\n## 탐구 활동 제안"] + [f"{i+1}. {a}" for i, a in enumerate(activities or [])]
            st.download_button(
                "⬇️ 분석 결과 저장",
                "\n".join(lines),
                file_name="curriculum_analysis.md",
                mime="text/markdown",
                use_container_width=True,
            )
