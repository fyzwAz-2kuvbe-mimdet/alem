import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

st.set_page_config(
    page_title="ALEM — 학술 학습 확장 멘토",
    page_icon="📚",
    layout="wide",
)

# ── Google-style CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"] {
  background-color:#ffffff !important; color:#202124 !important;
}
p, span, div, li, td, th, label {
  color:#202124;
}
.stMarkdown p, .stMarkdown span, .stMarkdown li { color:#202124 !important; }
[data-testid="stMarkdownContainer"] p { color:#202124 !important; }
[data-testid="stMarkdownContainer"] li { color:#202124 !important; }
[data-testid="stSidebar"] {
  background-color:#f8f9fa !important; border-right:1px solid #e8eaed;
}
[data-testid="stSidebar"] > div { background-color:#f8f9fa !important; }

button[kind="primary"] {
  background:linear-gradient(135deg,#1a73e8 0%,#7c4dff 100%) !important;
  color:#fff !important; border:none !important; border-radius:24px !important;
  font-weight:600 !important; padding:0.45rem 1.5rem !important;
  box-shadow:0 2px 10px rgba(26,115,232,.30) !important;
  transition:all .2s ease !important;
}
button[kind="primary"]:hover {
  box-shadow:0 4px 18px rgba(26,115,232,.45) !important;
  transform:translateY(-1px) !important;
}
button[kind="secondary"] {
  background:#fff !important; color:#1a73e8 !important;
  border:1.5px solid #1a73e8 !important; border-radius:24px !important;
  font-weight:500 !important; transition:all .2s ease !important;
}
button[kind="secondary"]:hover { background:#f0f6ff !important; }
button[kind="tertiary"] {
  background:transparent !important; color:#5f6368 !important;
  border:1px solid #dadce0 !important; border-radius:20px !important;
}
button[kind="tertiary"]:hover { background:#f1f3f4 !important; }

.stTabs [data-baseweb="tab-list"] {
  background:#f1f3f4 !important; border-radius:12px !important;
  padding:4px !important; gap:2px !important; border-bottom:none !important;
}
.stTabs [data-baseweb="tab"] {
  border-radius:8px !important; font-weight:500 !important;
  color:#5f6368 !important; border:none !important;
}
.stTabs [data-baseweb="tab"]:hover { background:#e8eaed !important; }
.stTabs [aria-selected="true"] {
  background:linear-gradient(135deg,#1a73e8,#7c4dff) !important;
  color:#fff !important;
}
.stTabs [aria-selected="true"] p,
.stTabs [aria-selected="true"] span { color:#fff !important; }
.stTabs [data-baseweb="tab-panel"] { padding-top:1.2rem !important; }

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
  border:1.5px solid #e8eaed !important; border-radius:8px !important;
  background:#fafafa !important; color:#202124 !important;
  transition:border-color .2s,box-shadow .2s !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
  border-color:#1a73e8 !important;
  box-shadow:0 0 0 3px rgba(26,115,232,.12) !important;
  background:#fff !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder { color:#9aa0a6 !important; }
[data-testid="stSelectbox"] > div > div {
  border:1.5px solid #e8eaed !important; border-radius:8px !important;
  background:#ffffff !important;
}
[data-testid="stSelectbox"] ul {
  background:#ffffff !important;
}
[data-testid="stSelectbox"] li {
  color:#202124 !important; background:#ffffff !important;
}
[data-testid="stSelectbox"] li:hover { background:#f1f3f4 !important; }
[data-testid="stProgressBar"] > div {
  background:linear-gradient(90deg,#1a73e8,#7c4dff) !important;
  border-radius:100px !important;
}
[data-testid="stProgressBar"] {
  background:#e8eaed !important; border-radius:100px !important;
}
[data-testid="stMetricValue"] { color:#1a73e8 !important; font-weight:700 !important; }
[data-testid="stMetricLabel"] { color:#5f6368 !important; }
[data-testid="stExpander"] {
  border:1px solid #e8eaed !important; border-radius:12px !important;
  box-shadow:0 1px 4px rgba(0,0,0,.05) !important; overflow:hidden !important;
}
[data-testid="stExpander"] > details > summary {
  background:#fafafa !important; padding:.75rem 1rem !important;
}
[data-testid="stExpander"] > details > summary:hover { background:#f1f3f4 !important; }
[data-testid="stAlert"] { border-radius:10px !important; }
hr { border-color:#e8eaed !important; margin:1rem 0 !important; }
::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background:#f1f3f4; }
::-webkit-scrollbar-thumb { background:#dadce0; border-radius:3px; }
::-webkit-scrollbar-thumb:hover { background:#bdc1c6; }
[data-testid="stCheckbox"] label,[data-testid="stRadio"] label { color:#202124 !important; }
[data-testid="stSlider"] [role="slider"] { background:#1a73e8 !important; }
[data-testid="stSlider"] > div > div > div { background:#e8eaed !important; }
[data-testid="stSlider"] > div > div > div > div {
  background:linear-gradient(90deg,#1a73e8,#7c4dff) !important;
}
</style>
""", unsafe_allow_html=True)


# ── 세션 상태 초기화 ──────────────────────────────────────────────────────────
def _init_state():
    defaults = {
        "app_mode":            "roadmap",   # "roadmap" | "setech"
        "search_papers":       None,
        "search_grade":        None,
        "search_topic":        "",
        "summaries":           None,
        "roadmap_output":      None,        # 로드맵 모드
        "curriculum_links":    None,        # 세특 모드
        "key_insights":        None,
        "suggested_activities": None,
        "setech_guide":        None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()

# ── 사이드바 ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#1a73e8,#7c4dff);border-radius:14px;
    padding:14px 16px;margin-bottom:16px;color:white;">
      <div style="font-size:1.2rem;font-weight:700;">📚 ALEM</div>
      <div style="font-size:0.78rem;opacity:.85;margin-top:2px;">
        Academic Learning Expansion Mentor
      </div>
    </div>
    """, unsafe_allow_html=True)

    # API 상태
    try:
        from app.core.config import settings
        api_ok = bool(settings.google_ai_api_key)
    except Exception:
        api_ok = False

    st.markdown(
        f'<div style="background:{"#e6f4ea" if api_ok else "#fce8e6"};border-radius:8px;'
        f'padding:8px 12px;color:{"#137333" if api_ok else "#c5221f"};font-size:.88rem;">'
        f'{"🟢 Gemini API 연결됨" if api_ok else "🔴 API 키 없음 — .env 확인"}</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # ── 모드 선택 ─────────────────────────────────────────────────────────────
    st.markdown("**활용 모드**")
    _MODE_LABELS = {
        "roadmap": "🗺️ 학습 로드맵 탐색",
        "setech":  "✏️ 세특 작성 도우미",
        "convo":   "💬 대화 분석",
    }
    mode = st.radio(
        "모드",
        options=list(_MODE_LABELS.keys()),
        format_func=lambda x: _MODE_LABELS[x],
        key="app_mode",
        label_visibility="collapsed",
    )

    _MODE_DESC = {
        "roadmap": ("#e8f0fe", "#1a73e8", "📚 학습 로드맵 탐색",
                    "관심 주제 탐색 → 논문 요약 →<br>'더 알아볼 수 있어요!' 로드맵"),
        "setech":  ("#fff8e1", "#e65100", "✏️ 세특 작성 도우미",
                    "동기 → 탐구 과정 → 성장<br>3공식 기반 세특 초안 작성"),
        "convo":   ("#fce4ec", "#c2185b", "💬 대화 분석",
                    "카톡 대화 입력 → 연애상담·친구관계·<br>MBTI·사회성 Gemini 분석"),
    }
    bg, color, title, desc = _MODE_DESC[mode]
    st.markdown(f"""
<div style="background:{bg};border-radius:8px;padding:10px 12px;font-size:0.82rem;color:{color};">
  <b>{title}</b><br>
  <span style="color:#3c4043;">{desc}</span>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # 작업 현황
    st.markdown("**작업 현황**")
    if mode == "roadmap":
        status_items = [
            ("🔍 논문 검색",   st.session_state.search_papers),
            ("📝 학년별 요약", st.session_state.summaries),
            ("🗺️ 학습 로드맵", st.session_state.roadmap_output),
        ]
    elif mode == "setech":
        status_items = [
            ("🔍 논문 검색",     st.session_state.search_papers),
            ("📝 학년별 요약",   st.session_state.summaries),
            ("🎯 교육과정 연계", st.session_state.curriculum_links),
            ("✏️ 세특 초안",    st.session_state.setech_guide),
        ]
    else:
        msgs  = st.session_state.get("convo_messages", [])
        res   = st.session_state.get("convo_results", {})
        status_items = [
            ("💬 대화 입력",   msgs if msgs else None),
            ("🔍 분석 결과",   res  if res  else None),
        ]

    for label, val in status_items:
        done   = bool(val)
        detail = ""
        if done and isinstance(val, list):
            detail = f": {len(val)}건"
        elif done and isinstance(val, dict):
            detail = f": {len(val)}개 분석"
        elif done and hasattr(val, "word_count"):
            detail = f": {val.word_count}자"
        elif done and hasattr(val, "related_topics"):
            detail = f": {len(val.related_topics)}개 주제"
        bg    = "#e6f4ea" if done else "#f8f9fa"
        color = "#34a853" if done else "#bdc1c6"
        st.markdown(
            f'<div style="background:{bg};border-radius:8px;padding:6px 10px;'
            f'margin-bottom:4px;font-size:.85rem;color:{color};">'
            f'{"✅" if done else "⬜"} {label}{detail}</div>',
            unsafe_allow_html=True,
        )

    st.divider()

    grade = st.session_state.get("search_grade")
    topic = st.session_state.get("search_topic", "")
    if grade:
        st.caption(f"📌 학년: **{grade.label()}**")
    if topic:
        st.caption(f"📌 주제: **{topic[:20]}{'…' if len(topic)>20 else ''}**")

    st.divider()
    st.caption("gemini-2.5-flash-lite · RISS + OpenAlex")


# ── 헤더 ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:1.5rem 0 0.5rem;">
  <h1 style="background:linear-gradient(135deg,#1a73e8 0%,#7c4dff 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  font-size:2rem;font-weight:700;margin:0;letter-spacing:-0.5px;">
    📚 ALEM — Academic Learning Expansion Mentor
  </h1>
  <p style="color:#3c4043;margin:.4rem 0 0;font-size:.92rem;">
    관심 주제를 입력하면 국내외 논문을 검색하고 학년별로 요약해
    <b>학습 로드맵</b> 또는 <b>세특 초안</b>을 작성해 드립니다
  </p>
</div>
""", unsafe_allow_html=True)

# ── 모드별 탭 ─────────────────────────────────────────────────────────────────
from ui.tabs import search, summary, roadmap, curriculum, setech, prompt_builder, conversation

if mode == "convo":
    # ── 대화 분석 모드 ────────────────────────────────────────────────────────
    st.markdown("""
<div style="background:linear-gradient(90deg,#fce4ec,#f3e5f5);border-radius:10px;
padding:10px 18px;margin-bottom:16px;font-size:.85rem;color:#202124;">
  <b style="color:#c2185b;">💬 대화 분석 모드</b> &nbsp;|&nbsp;
  대화 입력 → <b>연애상담 · 친구관계 · MBTI · 사회성 점수</b> Gemini 분석
</div>
""", unsafe_allow_html=True)
    conversation.render()

elif mode == "roadmap":
    # ── 학습 로드맵 모드 (4단계) ──────────────────────────────────────────────
    st.markdown("""
<div style="background:linear-gradient(90deg,#e8f0fe,#f3e5f5);border-radius:10px;
padding:10px 18px;margin-bottom:16px;font-size:.85rem;color:#202124;">
  <b style="color:#1a73e8;">🗺️ 학습 로드맵 탐색 모드</b> &nbsp;|&nbsp;
  논문 검색 → 학년별 요약 → <b>'이 주제로 더 알아볼 수 있어요!'</b> 로드맵 생성
</div>
""", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([
        "🔍 논문 검색",
        "📝 학년별 요약",
        "🗺️ 학습 로드맵",
        "🧩 블록 빌더",
    ])
    with tab1:
        search.render()
    with tab2:
        summary.render()
    with tab3:
        roadmap.render()
    with tab4:
        prompt_builder.render()

else:
    # ── 세특 작성 모드 (5단계) ───────────────────────────────────────────────
    st.markdown("""
<div style="background:linear-gradient(90deg,#fff8e1,#fce8e6);border-radius:10px;
padding:10px 18px;margin-bottom:16px;font-size:.85rem;color:#202124;">
  <b style="color:#e65100;">✏️ 세특 작성 도우미 모드</b> &nbsp;|&nbsp;
  논문 검색 → 요약 → 교육과정 연계 → <b>동기·탐구·성장 3공식 세특 작성</b>
</div>
""", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔍 논문 검색",
        "📝 학년별 요약",
        "🎯 교육과정 연계",
        "✏️ 세특 작성",
        "🧩 블록 빌더",
    ])
    with tab1:
        search.render()
    with tab2:
        summary.render()
    with tab3:
        curriculum.render()
    with tab4:
        setech.render()
    with tab5:
        prompt_builder.render()
