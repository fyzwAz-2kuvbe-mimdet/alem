"""블록 빌더 탭 — HTML5 드래그 앤 드롭."""
from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

from ui.components.block_builder import get_dnd_html

# JS 싱크 타겟 식별자
_SYNC_PH = "조립된 프롬프트 __DND_SYNC__"


def render() -> None:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#5f6368,#202124);border-radius:12px;
    padding:14px 18px;margin-bottom:14px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">🧩 블록 프롬프트 빌더</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        왼쪽 블록을 오른쪽 캔버스로 드래그 → 빈칸을 채우면 세특 프롬프트가 완성됩니다
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── DnD 컴포넌트 (팔레트 + 캔버스 + 미리보기 모두 내장) ──────────────────
    components.html(get_dnd_html(), height=600, scrolling=False)

    # ── 싱크 텍스트 에어리어 (JS가 자동으로 채움) ────────────────────────────
    st.markdown("### 📋 조립된 프롬프트")
    st.caption("블록 빌더에서 빈칸을 채우면 아래에 자동으로 반영됩니다.")

    assembled = st.text_area(
        "조립된 프롬프트",
        placeholder=_SYNC_PH,
        key="dnd_assembled",
        height=110,
        label_visibility="collapsed",
        help="블록 빌더 조립 결과가 자동으로 채워집니다. 직접 수정도 가능합니다.",
    )

    st.divider()

    # ── Gemini 전송 ───────────────────────────────────────────────────────────
    st.markdown("### 🤖 Gemini에게 세특 초안 요청")

    extra = st.text_area(
        "추가 지시사항 (선택)",
        placeholder="예: 500자 이내로 작성해 줘 / 과학 교과 중심으로 서술해 줘",
        height=68,
        key="builder_extra",
    )

    disabled = not bool(assembled and assembled.strip()
                        and "__DND_SYNC__" not in assembled)

    if st.button(
        "✨ Gemini에게 세특 초안 요청",
        type="primary",
        use_container_width=True,
        key="btn_builder_send",
        disabled=disabled,
    ):
        full_prompt = assembled.strip()
        if extra.strip():
            full_prompt += f"\n\n[추가 지시사항]\n{extra.strip()}"

        from app.utils.retry import is_daily_quota_error
        try:
            with st.spinner("Gemini가 세특 초안을 작성 중입니다..."):
                from app.core.config import settings
                from google import genai
                from google.genai import types

                client = genai.Client(api_key=settings.google_ai_api_key)
                response = client.models.generate_content(
                    model=settings.gemini_model,
                    contents="다음 내용을 바탕으로 세특 초안을 작성해 주세요:\n\n" + full_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "당신은 고등학교 세특(세부능력 및 특기사항) 작성 전문가입니다.\n"
                            "합격하는 세특의 3공식을 반드시 따르세요:\n"
                            "① 동기(Why): 교과 수업 중 어떤 지점에서 호기심이 생겼는가 — 출발점\n"
                            "② 탐구 과정(How): 어떤 주도적 행동을 했는가 (논문탐색·실험·창작 등)\n"
                            "③ 성장 및 변화(What's next): 어려움 극복, 생각 확장, 후속 탐구 계획\n\n"
                            "교사 관찰자 시점 서술형으로 작성하세요. 학생 1인칭 금지.\n"
                            "500~700자 사이로 작성하세요. JSON 없이 텍스트로만 출력하세요."
                        ),
                        temperature=0.7,
                    ),
                )
                st.session_state["builder_response"] = response.text
        except Exception as e:
            if is_daily_quota_error(e):
                st.error("일일 API 사용량을 초과했습니다. 내일 다시 시도해 주세요.")
            else:
                st.error(f"오류: {e}")

    # ── 응답 출력 ─────────────────────────────────────────────────────────────
    response_text: str = st.session_state.get("builder_response", "")
    if response_text:
        st.divider()
        st.markdown("### ✅ Gemini 세특 초안")
        char_count = len(response_text.replace(" ", "").replace("\n", ""))
        color = "#34a853" if 500 <= char_count <= 700 else "#f9a825"
        st.markdown(
            f'<div style="text-align:right;font-size:.82rem;color:{color};margin-bottom:6px;">'
            f'글자 수(공백 제외): <b>{char_count}자</b></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div style="background:#fff;border:1.5px solid #e8eaed;border-radius:10px;'
            f'padding:16px 18px;font-size:.93rem;line-height:1.85;color:#202124;'
            f'white-space:pre-wrap;">{response_text}</div>',
            unsafe_allow_html=True,
        )

        col_dl, col_clr = st.columns(2)
        with col_dl:
            st.download_button(
                "⬇️ 세특 초안 저장",
                response_text,
                file_name="세특초안_블록빌더.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with col_clr:
            if st.button("🗑️ 초안 지우기", use_container_width=True, key="btn_clr_resp"):
                st.session_state["builder_response"] = ""
                st.rerun()
