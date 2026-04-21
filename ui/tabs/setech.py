"""세특 작성 탭 — 3공식(동기→탐구→성장) 기반."""
from __future__ import annotations

import datetime

import streamlit as st

from app.core.models import GradeLevel, StudentActivity

_GRADE_OPTIONS = {
    "초등 1-3학년": GradeLevel.elementary_low,
    "초등 4-6학년": GradeLevel.elementary_high,
    "중학교":       GradeLevel.middle,
    "고등학교":     GradeLevel.high,
}


def render() -> None:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#f9a825,#e65100);border-radius:12px;
    padding:14px 18px;margin-bottom:18px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">✏️ 세특 초안 작성</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        동기 → 탐구 과정 → 성장 3공식으로 입학사정관이 주목하는 세특을 작성합니다
      </div>
    </div>
    """, unsafe_allow_html=True)

    links  = st.session_state.get("curriculum_links")
    topic  = st.session_state.get("search_topic", "")
    grade: GradeLevel | None = st.session_state.get("search_grade")

    if not links:
        st.info("먼저 **🎯 교육과정 연계** 탭에서 분석을 완료해 주세요.")
        return

    # ── 3공식 입력 가이드 ─────────────────────────────────────────────────────
    st.markdown("""
<div style="background:#e8f0fe;border-radius:10px;padding:14px 18px;margin-bottom:16px;">
  <div style="font-size:0.78rem;font-weight:700;color:#1a73e8;text-transform:uppercase;
  letter-spacing:0.06em;margin-bottom:8px;">💡 합격 세특 3공식</div>
  <div style="display:flex;gap:16px;font-size:0.85rem;color:#202124;">
    <div style="flex:1;background:#fff;border-radius:8px;padding:10px 12px;">
      <b style="color:#1a73e8;">① 동기 (Why)</b><br>
      <span style="color:#3c4043;">어떤 수업·계기로<br>호기심이 생겼나?</span>
    </div>
    <div style="flex:1;background:#fff;border-radius:8px;padding:10px 12px;">
      <b style="color:#34a853;">② 탐구 과정 (How)</b><br>
      <span style="color:#3c4043;">어떤 주도적 행동<br>(논문·실험·정책)을 했나?</span>
    </div>
    <div style="flex:1;background:#fff;border-radius:8px;padding:10px 12px;">
      <b style="color:#ea4335;">③ 성장 (What's next)</b><br>
      <span style="color:#3c4043;">생각이 어떻게<br>확장·변화됐나?</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── 학생 기본 정보 ────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        subject = st.text_input(
            "관련 과목",
            placeholder="예: 생명과학Ⅰ, 통합사회, 수학Ⅱ",
            key="setech_subject",
        )
    with col2:
        default_idx = list(_GRADE_OPTIONS.values()).index(grade) if grade else 3
        grade_label = st.selectbox(
            "학년", list(_GRADE_OPTIONS.keys()), index=default_idx, key="setech_grade"
        )

    st.markdown("---")

    # ── 3공식 입력 ────────────────────────────────────────────────────────────

    # ① 동기
    st.markdown("""
<div style="font-size:0.82rem;font-weight:700;color:#1a73e8;margin-bottom:4px;">
  ① 동기 (Why) — 어떤 수업·계기로 이 주제에 호기심이 생겼나요?
</div>
""", unsafe_allow_html=True)
    trigger = st.text_area(
        "동기",
        placeholder=(
            "예: 수업 시간에 '조건부 확률'을 배운 후, 이것이 실제 AI 알고리즘에 "
            "어떻게 쓰이는지 궁금해졌다.\n"
            "예: 사회 시간에 환경 불평등 문제를 접하고, 우리 지역의 실태가 궁금해졌다."
        ),
        height=90,
        key="setech_trigger",
        label_visibility="collapsed",
    )

    # ② 탐구 과정
    st.markdown("""
<div style="font-size:0.82rem;font-weight:700;color:#34a853;margin-bottom:4px;margin-top:12px;">
  ② 탐구 과정 (How) — 호기심 해결을 위해 어떤 주도적 행동을 했나요?
</div>
""", unsafe_allow_html=True)
    process = st.text_area(
        "탐구 과정",
        placeholder=(
            "예: 관련 논문을 직접 찾아 읽고, 파이썬으로 간단한 모델을 구현해 봤다.\n"
            "예: 지역 환경 데이터를 수집해 정책 제안서를 작성했다.\n"
            "예: 이 주제로 탐구 보고서를 작성하고 교내 발표를 진행했다."
        ),
        height=90,
        key="setech_process",
        label_visibility="collapsed",
    )

    # 어려움 (선택)
    st.markdown("""
<div style="font-size:0.80rem;color:#3c4043;margin-bottom:4px;margin-top:12px;">
  어려움 및 극복 과정 <span style="font-weight:400;">(선택 — 있으면 세특이 더 풍부해집니다)</span>
</div>
""", unsafe_allow_html=True)
    difficulty = st.text_area(
        "어려움",
        placeholder=(
            "예: 초기 모델 정확도가 낮아서 데이터 전처리 문제를 직접 분석하고 수정했다."
        ),
        height=70,
        key="setech_difficulty",
        label_visibility="collapsed",
    )

    # ③ 성장
    st.markdown("""
<div style="font-size:0.82rem;font-weight:700;color:#ea4335;margin-bottom:4px;margin-top:12px;">
  ③ 성장 (What's next) — 탐구 후 생각·후속 학습이 어떻게 확장됐나요?
</div>
""", unsafe_allow_html=True)
    growth = st.text_area(
        "성장",
        placeholder=(
            "예: 단순히 공식을 외우는 것을 넘어, 수학 개념이 실제 기술에 쓰인다는 것을 알게 됐다. "
            "이후 머신러닝 분야를 더 공부하고 싶어졌다.\n"
            "예: 정책 제안 과정에서 데이터를 근거로 주장하는 방법을 배웠고, "
            "사회 문제를 구조적으로 바라보는 시각이 생겼다."
        ),
        height=90,
        key="setech_growth",
        label_visibility="collapsed",
    )

    st.divider()

    if st.button("✏️ 세특 초안 작성", type="primary", use_container_width=True, key="btn_setech"):
        if not trigger.strip():
            st.warning("① 동기를 입력해 주세요. 세특의 출발점이 됩니다.")
            return

        from app.agents.setech_agent import SetechAgent
        from app.utils.retry import is_daily_quota_error
        from app.core.models import LearningRoadmap

        activity = StudentActivity(
            grade_level=_GRADE_OPTIONS[grade_label],
            subject=subject,
            trigger=trigger,
            process=process,
            difficulty=difficulty,
            growth=growth,
        )
        roadmap = LearningRoadmap(
            topic=topic,
            grade_level=grade or GradeLevel.high,
            papers=st.session_state.get("search_papers") or [],
            summaries=st.session_state.get("summaries") or [],
            curriculum_links=links,
            key_insights=st.session_state.get("key_insights") or [],
            suggested_activities=st.session_state.get("suggested_activities") or [],
        )

        try:
            with st.spinner("세특 초안 작성 중... (3공식 적용)"):
                guide = SetechAgent().generate(roadmap, activity)
            st.session_state.setech_guide = guide
            st.success(f"세특 초안 완료 ({guide.word_count}자)")
        except Exception as e:
            if is_daily_quota_error(e):
                st.error("일일 API 사용량을 초과했습니다. 내일 다시 시도해 주세요.")
            else:
                st.error(f"오류: {e}")

    # ── 결과 ─────────────────────────────────────────────────────────────────
    guide = st.session_state.get("setech_guide")
    if not guide:
        return

    st.divider()

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("글자 수",   f"{guide.word_count}자")
    col_m2.metric("연계 단원", len(links))
    col_m3.metric("활용 논문", len(st.session_state.get("summaries") or []))

    st.markdown("### 세특 초안")

    # 3공식 흐름 배지
    st.markdown("""
<div style="display:flex;gap:8px;margin-bottom:12px;">
  <span style="background:#e8f0fe;color:#1a73e8;border-radius:20px;
  padding:3px 12px;font-size:0.78rem;font-weight:600;">① 동기</span>
  <span style="color:#bdc1c6;font-size:1rem;">→</span>
  <span style="background:#e6f4ea;color:#34a853;border-radius:20px;
  padding:3px 12px;font-size:0.78rem;font-weight:600;">② 탐구 과정</span>
  <span style="color:#bdc1c6;font-size:1rem;">→</span>
  <span style="background:#fce8e6;color:#ea4335;border-radius:20px;
  padding:3px 12px;font-size:0.78rem;font-weight:600;">③ 성장</span>
</div>
""", unsafe_allow_html=True)

    st.markdown(f"""
<div style="background:#fffde7;border:1px solid #f9a825;border-radius:10px;
padding:20px 22px;font-size:0.95rem;line-height:2.0;color:#202124;
white-space:pre-wrap;box-shadow:0 2px 8px rgba(249,168,37,0.15);">
{guide.draft_text}
</div>
""", unsafe_allow_html=True)

    if guide.highlights or guide.revision_tips:
        st.markdown("")
        col_a, col_b = st.columns(2)
        with col_a:
            if guide.highlights:
                st.markdown("**💎 이 세특의 강점**")
                for h in guide.highlights:
                    st.markdown(f"""
<div style="background:#e6f4ea;border-left:4px solid #34a853;border-radius:0 8px 8px 0;
padding:8px 13px;margin-bottom:7px;font-size:0.85rem;color:#202124;line-height:1.6;">
{h}</div>
""", unsafe_allow_html=True)
        with col_b:
            if guide.revision_tips:
                st.markdown("**🔧 입학사정관 관점 보완 제안**")
                for tip in guide.revision_tips:
                    st.markdown(f"""
<div style="background:#fce8e6;border-left:4px solid #ea4335;border-radius:0 8px 8px 0;
padding:8px 13px;margin-bottom:7px;font-size:0.85rem;color:#202124;line-height:1.6;">
{tip}</div>
""", unsafe_allow_html=True)

    st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button(
            "⬇️ TXT 다운로드",
            guide.draft_text,
            file_name=f"세특_{topic[:15]}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "⬇️ 전체 리포트",
            _build_report(guide, topic, links),
            file_name=f"ALEM_리포트_{topic[:15]}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with c3:
        if st.button("🔄 재작성", use_container_width=True, key="btn_rewrite"):
            st.session_state.setech_guide = None
            st.rerun()


def _build_report(guide, topic: str, links: list) -> str:
    a = guide.student_activity
    lines = [
        "# ALEM 세특 작성 리포트",
        f"주제: {topic}  |  학년: {a.grade_level.label()}  |  과목: {a.subject or '—'}",
        "",
        "## 세특 3공식 입력",
        f"**① 동기**: {a.trigger}",
        f"**② 탐구 과정**: {a.process}",
        f"**어려움**: {a.difficulty or '—'}",
        f"**③ 성장**: {a.growth}",
        "",
        "## 세특 초안",
        guide.draft_text,
        "",
        "## 교육과정 연계",
    ]
    for link in links:
        lines.append(f"- {link.subject} [{link.unit}] ({link.grade}): {link.relevance_reason}")
    if guide.highlights:
        lines += ["", "## 강점"] + [f"- {h}" for h in guide.highlights]
    if guide.revision_tips:
        lines += ["", "## 보완 제안"] + [f"- {t}" for t in guide.revision_tips]
    return "\n".join(lines)
