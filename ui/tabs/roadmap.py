"""학습 로드맵 탭 — '이 주제로 더 알아볼 수 있어요!'"""
from __future__ import annotations

import streamlit as st

from app.core.models import GradeLevel


def render() -> None:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#1a73e8,#7c4dff);border-radius:12px;
    padding:14px 18px;margin-bottom:18px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">🗺️ 학습 로드맵</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        이 주제로 더 알아볼 수 있어요! — 꼬리에 꼬리를 무는 탐구 로드맵
      </div>
    </div>
    """, unsafe_allow_html=True)

    summaries = st.session_state.get("summaries")
    grade: GradeLevel | None = st.session_state.get("search_grade")
    topic: str = st.session_state.get("search_topic", "")

    if not summaries:
        st.info("먼저 **📝 학년별 요약** 탭에서 요약을 완료해 주세요.")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("요약 논문 수", len(summaries))
    col2.metric("학년", grade.label() if grade else "—")
    col3.metric("주제", topic[:12] + "…" if len(topic) > 12 else topic)

    st.divider()

    if st.button("🗺️ 학습 로드맵 생성", type="primary", use_container_width=True, key="btn_roadmap"):
        from app.agents.roadmap_agent import RoadmapAgent
        from app.utils.retry import is_daily_quota_error

        try:
            with st.spinner("학습 로드맵 생성 중..."):
                roadmap_output = RoadmapAgent().generate(topic, grade, summaries)
            st.session_state.roadmap_output = roadmap_output
            st.success("로드맵 생성 완료!")
        except Exception as e:
            if is_daily_quota_error(e):
                st.error("일일 API 사용량을 초과했습니다. 내일 다시 시도해 주세요.")
            else:
                st.error(f"오류: {e}")

    # ── 결과 출력 ─────────────────────────────────────────────────────────────
    ro = st.session_state.get("roadmap_output")
    if not ro:
        return

    st.divider()

    # ① 핵심 배움
    st.markdown("### 📌 이 주제에서 배운 핵심 내용")
    for i, learning in enumerate(ro.key_learnings, 1):
        st.markdown(f"""
<div style="background:#e8f0fe;border-left:4px solid #1a73e8;border-radius:0 8px 8px 0;
padding:9px 14px;margin-bottom:8px;font-size:0.9rem;color:#202124;line-height:1.65;">
  <span style="color:#1a73e8;font-weight:700;margin-right:6px;">{i}.</span>{learning}
</div>
""", unsafe_allow_html=True)

    st.divider()

    # ② 관련 탐구 주제
    st.markdown("### 🔭 이 주제로 더 알아볼 수 있어요!")
    cols = st.columns(min(len(ro.related_topics), 2))
    for i, rt in enumerate(ro.related_topics):
        with cols[i % 2]:
            st.markdown(f"""
<div style="border:1px solid #e8eaed;border-radius:12px;padding:16px;
margin-bottom:12px;background:#fafafa;box-shadow:0 1px 4px rgba(0,0,0,0.06);height:100%;">
  <div style="font-size:1rem;font-weight:700;color:#1a73e8;margin-bottom:6px;">
    {rt.topic}
  </div>
  <div style="font-size:0.85rem;color:#202124;line-height:1.65;margin-bottom:8px;">
    {rt.description}
  </div>
  <div style="font-size:0.82rem;color:#34a853;margin-bottom:8px;">
    ✨ {rt.why_interesting}
  </div>
  <div style="background:#fff8e1;border-radius:6px;padding:8px 10px;
  font-size:0.82rem;color:#e65100;">
    ❓ {rt.curiosity_question}
  </div>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # ③ 더 깊이 생각해볼 질문
    col_q, col_n = st.columns(2)

    with col_q:
        if ro.deeper_questions:
            st.markdown("### 🤔 더 깊이 생각해볼 질문")
            for q in ro.deeper_questions:
                st.markdown(f"""
<div style="background:#fff8e1;border-left:4px solid #f9a825;border-radius:0 8px 8px 0;
padding:8px 13px;margin-bottom:8px;font-size:0.85rem;color:#202124;line-height:1.6;">
  {q}
</div>
""", unsafe_allow_html=True)

    with col_n:
        if ro.next_steps:
            st.markdown("### 🚀 다음 탐구 단계")
            for i, step in enumerate(ro.next_steps, 1):
                st.markdown(f"""
<div style="background:#f3e5f5;border-left:4px solid #7c4dff;border-radius:0 8px 8px 0;
padding:8px 13px;margin-bottom:8px;font-size:0.85rem;color:#202124;line-height:1.6;">
  <span style="color:#7c4dff;font-weight:700;margin-right:6px;">{i}.</span>{step}
</div>
""", unsafe_allow_html=True)

    # ④ 교과 연결
    if ro.subject_connections:
        st.divider()
        st.markdown("### 📚 교과 연결")
        cols2 = st.columns(min(len(ro.subject_connections), 3))
        for i, sc in enumerate(ro.subject_connections):
            with cols2[i % 3]:
                st.markdown(f"""
<div style="border:1px solid #e8eaed;border-radius:8px;padding:12px;
margin-bottom:8px;background:#fafafa;text-align:center;">
  <div style="font-size:0.95rem;font-weight:700;color:#ea4335;margin-bottom:6px;">
    {sc.subject}
  </div>
  <div style="font-size:0.82rem;color:#3c4043;line-height:1.6;">{sc.connection}</div>
</div>
""", unsafe_allow_html=True)

    # 다운로드
    st.divider()
    lines = [
        f"# {ro.main_topic} — 학습 로드맵",
        f"학년: {ro.grade_level.label()}", "",
        "## 핵심 배움",
    ]
    lines += [f"{i+1}. {l}" for i, l in enumerate(ro.key_learnings)]
    lines += ["", "## 더 알아볼 주제"]
    for rt in ro.related_topics:
        lines += [f"### {rt.topic}", rt.description,
                  f"탐구 질문: {rt.curiosity_question}", ""]
    lines += ["## 더 깊이 생각해볼 질문"]
    lines += [f"- {q}" for q in ro.deeper_questions]
    lines += ["", "## 다음 탐구 단계"]
    lines += [f"{i+1}. {s}" for i, s in enumerate(ro.next_steps)]

    st.download_button(
        "⬇️ 학습 로드맵 저장",
        "\n".join(lines),
        file_name=f"학습로드맵_{topic[:15]}.md",
        mime="text/markdown",
        use_container_width=True,
    )
