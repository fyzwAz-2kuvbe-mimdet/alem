"""대화 분석 탭 — 직접 입력 / 카톡 TXT 업로드 → Gemini 분석."""
from __future__ import annotations

import base64
import re
import streamlit as st
import streamlit.components.v1 as components

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  ★ 개발자 편집 구역 ★                                                        ║
# ║  각 분석 유형의 prompt 를 수정하면 Gemini 에 전달하는 분석 지시사항이 바뀝니다 ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
ANALYSIS_DEFS: list[dict] = [
    {
        "id": "romance", "icon": "💕", "label": "연애상담",
        "desc": "감정 표현·애정도·관계 패턴 분석",
        "color": "#e91e63", "bg": "#fce4ec", "border": "#f48fb1",
        "prompt": """다음 대화를 연애 상담 관점에서 심층 분석해주세요.
분석 항목:
1. **감정 표현 패턴** — 각 화자별 (대화 내 실제 발언 인용)
2. **애정도·관심도 수준** — 0~10점, 점수 근거 설명
3. **관계 현재 상태 진단** — 친밀도, 긴장도, 문제 징후
4. **소통 문제 패턴** — 개선이 필요한 부분
5. **구체적 연애 조언** 3가지 — 실행 가능한 방법 포함
따뜻하고 공감적인 톤으로 한국어로 작성해주세요.""",
    },
    {
        "id": "friendship", "icon": "👥", "label": "친구 관계 상담",
        "desc": "우정 깊이·갈등 요소·관계 방향 분석",
        "color": "#1a73e8", "bg": "#e8f0fe", "border": "#aecbfa",
        "prompt": """다음 대화를 친구 관계 상담 관점에서 분석해주세요.
분석 항목:
1. **친밀도·우정 깊이** — 0~10점, 근거 제시
2. **잠재적 갈등 요소** — 대화 내 긴장 신호
3. **각 화자의 관계 내 역할** — 주도형/반응형 등
4. **소통 방식 분석** — 긍정적 패턴 & 개선 필요 패턴
5. **관계 개선 조언** 3가지
솔직하고 실용적인 톤으로 한국어로 작성해주세요.""",
    },
    {
        "id": "mbti", "icon": "🧠", "label": "MBTI 분석",
        "desc": "대화 패턴으로 추정하는 MBTI 유형",
        "color": "#7c4dff", "bg": "#f3e5f5", "border": "#d0b8ef",
        "prompt": """다음 대화를 분석하여 각 화자의 MBTI 유형을 추정해주세요.
분석 항목:
1. **각 화자별 추정 MBTI** — 4글자 유형 + 신뢰도 %
2. **E/I 판단** — 외향/내향, 대화 내 구체적 증거 인용
3. **T/F 판단** — 사고/감정, 대화 내 구체적 증거 인용
4. **J/P 판단** — 판단/인식, 대화 내 구체적 증거 인용
5. **두 유형의 궁합** 및 소통 팁
※ 짧은 대화는 정확도가 제한될 수 있음을 반드시 명시해주세요.""",
    },
    {
        "id": "social", "icon": "🌐", "label": "사회성 점수",
        "desc": "공감·경청·감정표현 수치화 분석",
        "color": "#00897b", "bg": "#e0f2f1", "border": "#a0d4ce",
        "prompt": """다음 대화를 분석하여 각 화자의 사회성을 수치화해주세요.
평가 항목 (각 0~10점):
- 공감 능력: 상대 감정 이해·반영 정도
- 경청 능력: 상대 말에 반응하는 방식
- 감정 표현: 자신의 감정을 적절히 표현하는 정도
- 갈등 관리: 갈등 상황 대처 방식
- 관계 유지: 대화를 이어가려는 노력
각 화자별 **항목 점수 / 총점(50점 만점) / 강점 & 개선점**을 표로 제시하고, 종합 평가를 작성해주세요.
객관적이고 건설적인 톤으로 한국어로 작성해주세요.""",
    },
]
ANALYSIS_BY_ID = {a["id"]: a for a in ANALYSIS_DEFS}

_PART_COLORS = ["#1a73e8", "#e91e63", "#34a853", "#f9a825", "#7c4dff", "#00897b", "#ea4335", "#ff6d00"]

_BG_PRESETS = [
    ("#b2c8e4", "카카오 블루"), ("#c8e6c9", "민트 그린"),
    ("#ffe0b2", "피치"),        ("#fce4ec", "핑크"),
    ("#f3e5f5", "라벤더"),      ("#fffde7", "옐로우"),
    ("#ffffff", "화이트"),      ("#263238", "다크"),
]

_EMOJIS = [
    "😊","😎","🥰","😄","🙂","😀","🤗","😏","🤔","😌",
    "👩","👨","🧑","👧","👦","🐱","🐶","🐻","🦊","🐼",
    "🌟","🎯","🎨","🎵","🌈","🦋","🌸","⚡","🔥","💎",
]


# ── 세션 초기화 ───────────────────────────────────────────────────────────────
def _init():
    defs: dict = {
        "convo_messages":      [],
        "convo_parts":         [{"name": "나", "color": _PART_COLORS[0], "emoji": "😊"}],
        "convo_results":       {},
        "convo_selected":      set(),
        "convo_extra_prompts": {},
        "convo_bg_color":      "#b2c8e4",
        "convo_bg_img_b64":    None,
        "convo_bg_img_mime":   "image/jpeg",
        "convo_msg_ctr":       0,
    }
    for k, v in defs.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── 유틸 ─────────────────────────────────────────────────────────────────────
def _parse_kakao(content: str) -> list[dict]:
    pat = re.compile(r'^\[(.+?)\] \[(?:오전|오후) \d{1,2}:\d{2}\] (.+)')
    return [
        {"speaker": m.group(1).strip(), "emoji": "💬", "text": m.group(2).strip()}
        for line in content.splitlines()
        if (m := pat.match(line.strip()))
    ]


def _conv_text(messages: list) -> str:
    return "\n".join(f"[{m.get('emoji','')} {m['speaker']}]: {m['text']}" for m in messages)


def _part_map() -> dict:
    return {p["name"]: p["color"] for p in st.session_state.convo_parts}


# ── 채팅 HTML ─────────────────────────────────────────────────────────────────
def _chat_html(messages: list, part_map: dict,
               bg_color: str = "#b2c8e4",
               bg_img_b64: str | None = None,
               bg_img_mime: str = "image/jpeg") -> str:
    if bg_img_b64:
        bg_css = (f"background-image:url('data:{bg_img_mime};base64,{bg_img_b64}');"
                  "background-size:cover;background-position:center;")
    else:
        bg_css = f"background:{bg_color};"

    # text color for dark backgrounds
    is_dark = bg_color in ("#263238", "#212121", "#37474f")
    ts = "#ffffff" if is_dark else "#202124"

    bubbles = ""
    for msg in messages:
        spk   = msg["speaker"]
        emoji = msg.get("emoji", "")
        text  = msg["text"].replace("<", "&lt;").replace(">", "&gt;")
        color = part_map.get(spk, "#5f6368")
        is_me = (spk == "나")

        if is_me:
            bubbles += f"""
<div style="display:flex;flex-direction:column;align-items:flex-end;margin-bottom:10px;">
  <div style="font-size:.69rem;color:{'#ccc' if is_dark else '#9aa0a6'};margin-bottom:2px;">{emoji} {spk}</div>
  <div style="background:{color};color:#fff;border-radius:18px 4px 18px 18px;
              padding:9px 14px;max-width:74%;font-size:.88rem;line-height:1.55;
              box-shadow:0 1px 4px rgba(0,0,0,.18);">{text}</div>
</div>"""
        else:
            bubbles += f"""
<div style="display:flex;flex-direction:column;align-items:flex-start;margin-bottom:10px;">
  <div style="font-size:.69rem;color:{color};font-weight:600;margin-bottom:2px;">{emoji} {spk}</div>
  <div style="background:{'rgba(255,255,255,.18)' if is_dark else '#fff'};
              color:{'#fff' if is_dark else '#202124'};
              border-radius:4px 18px 18px 18px;
              padding:9px 14px;max-width:74%;font-size:.88rem;line-height:1.55;
              box-shadow:0 1px 3px rgba(0,0,0,.10);">{text}</div>
</div>"""

    if not bubbles:
        bubbles = f'<div style="text-align:center;color:{"rgba(255,255,255,.5)" if is_dark else "#9aa0a6"};padding:28px;font-size:.84rem;">아직 대화가 없습니다.<br><span style="font-size:.75rem;">아래 입력창에서 메시지를 보내보세요</span></div>'

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
  body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
       {bg_css}margin:0;padding:10px;min-height:100%;}}
  .wrap{{border-radius:12px;padding:10px;}}
</style></head>
<body><div class="wrap">{bubbles}</div></body></html>"""


# ── 배경 설정 UI ──────────────────────────────────────────────────────────────
def _render_bg_settings():
    with st.expander("🎨 채팅 배경 설정", expanded=False):
        st.markdown("**색상 팔레트**")

        cols = st.columns(4)
        for i, (color, name) in enumerate(_BG_PRESETS):
            with cols[i % 4]:
                active = (
                    st.session_state.convo_bg_color == color
                    and not st.session_state.convo_bg_img_b64
                )
                # colored square indicator
                sq = f'<span style="display:inline-block;width:12px;height:12px;background:{color};border-radius:3px;border:1px solid #dadce0;margin-right:4px;vertical-align:middle;"></span>'
                st.markdown(sq + ("✓ " if active else ""), unsafe_allow_html=True)
                if st.button(name, key=f"bg_{i}", use_container_width=True,
                             type="primary" if active else "secondary"):
                    st.session_state.convo_bg_color = color
                    st.session_state.convo_bg_img_b64 = None
                    st.rerun()

        st.divider()
        col_picker, col_upload = st.columns(2)
        with col_picker:
            st.markdown("**커스텀 색상**")
            custom = st.color_picker(
                "직접 선택",
                value=st.session_state.convo_bg_color
                if not st.session_state.convo_bg_img_b64 else "#b2c8e4",
                key="bg_custom_picker",
                label_visibility="collapsed",
            )
            if st.button("이 색상 적용", key="apply_custom_color"):
                st.session_state.convo_bg_color = custom
                st.session_state.convo_bg_img_b64 = None
                st.rerun()

        with col_upload:
            st.markdown("**배경 이미지 업로드**")
            img_file = st.file_uploader(
                "JPG/PNG",
                type=["jpg", "jpeg", "png"],
                key="bg_img_upload",
                label_visibility="collapsed",
            )
            if img_file is not None:
                mime = "image/png" if img_file.name.lower().endswith(".png") else "image/jpeg"
                st.session_state.convo_bg_img_b64 = base64.b64encode(img_file.read()).decode()
                st.session_state.convo_bg_img_mime = mime
                st.rerun()
            if st.session_state.convo_bg_img_b64:
                if st.button("이미지 제거", key="rm_bg_img"):
                    st.session_state.convo_bg_img_b64 = None
                    st.rerun()


# ── 참여자 관리 UI ────────────────────────────────────────────────────────────
def _render_participant_mgmt():
    with st.expander("👥 참여자 관리", expanded=False):
        parts = st.session_state.convo_parts

        st.markdown("**현재 참여자**")
        for p in parts:
            st.markdown(
                f'<span style="background:{p["color"]};color:#fff;border-radius:20px;'
                f'padding:3px 11px;font-size:.8rem;font-weight:500;margin-right:4px;">'
                f'{p["emoji"]} {p["name"]}</span>',
                unsafe_allow_html=True,
            )

        st.markdown("**참여자 추가**")
        col_nm, col_em, col_btn = st.columns([3, 2, 1])
        with col_nm:
            new_name = st.text_input("이름", placeholder="예: 친구A", key="new_part_nm",
                                     label_visibility="collapsed")
        with col_em:
            new_emoji = st.selectbox("이모지", _EMOJIS, key="new_part_emoji",
                                     label_visibility="collapsed")
        with col_btn:
            if st.button("추가", key="btn_add_part", use_container_width=True):
                existing_names = {p["name"] for p in parts}
                if new_name.strip() and new_name.strip() not in existing_names:
                    idx = len(parts) % len(_PART_COLORS)
                    parts.append({
                        "name":  new_name.strip(),
                        "color": _PART_COLORS[idx],
                        "emoji": new_emoji,
                    })
                    st.rerun()

        st.markdown("**이모지 변경**")
        part_names = [p["name"] for p in parts]
        col_sel, col_emo, col_chg = st.columns([3, 2, 1])
        with col_sel:
            chg_name = st.selectbox("변경할 참여자", part_names, key="chg_part_sel",
                                    label_visibility="collapsed")
        with col_emo:
            chg_emoji = st.selectbox("새 이모지", _EMOJIS, key="chg_part_emoji",
                                     label_visibility="collapsed")
        with col_chg:
            if st.button("변경", key="btn_chg_emoji", use_container_width=True):
                for p in parts:
                    if p["name"] == chg_name:
                        p["emoji"] = chg_emoji
                st.rerun()

        if len(parts) > 1:
            st.markdown("**참여자 삭제**")
            removable = [p["name"] for p in parts if p["name"] != "나"]
            if removable:
                col_rm, col_rmbtn = st.columns([4, 1])
                with col_rm:
                    rm = st.selectbox("삭제할 참여자", removable, key="rm_part_sel",
                                      label_visibility="collapsed")
                with col_rmbtn:
                    if st.button("삭제", key="btn_rm_part", use_container_width=True):
                        st.session_state.convo_parts = [p for p in parts if p["name"] != rm]
                        st.rerun()


# ── 직접 입력 UI ──────────────────────────────────────────────────────────────
def _render_manual():
    parts = st.session_state.convo_parts
    msgs  = st.session_state.convo_messages

    # 배경 설정
    _render_bg_settings()

    # 채팅 버블
    bubble_h = max(200, min(46 * len(msgs) + 70, 440))
    components.html(
        _chat_html(
            msgs, _part_map(),
            st.session_state.convo_bg_color,
            st.session_state.convo_bg_img_b64,
            st.session_state.convo_bg_img_mime,
        ),
        height=bubble_h,
        scrolling=True,
    )

    # ── 참여자별 입력창 ────────────────────────────────────────────────────────
    st.markdown("---")
    n = len(parts)
    input_cols = st.columns(n)
    ctr = st.session_state.convo_msg_ctr

    for i, part in enumerate(parts):
        with input_cols[i]:
            # 컬러 헤더
            st.markdown(
                f'<div style="background:{part["color"]};color:#fff;border-radius:8px;'
                f'padding:5px 10px;text-align:center;font-size:.85rem;font-weight:600;'
                f'margin-bottom:6px;">{part["emoji"]} {part["name"]}</div>',
                unsafe_allow_html=True,
            )
            # 텍스트 입력
            msg_val = st.text_input(
                "msg",
                placeholder="메시지 입력 후 전송 또는 Enter",
                key=f"minp_{i}_{ctr}",
                label_visibility="collapsed",
            )
            if st.button("전송", key=f"msend_{i}_{ctr}", use_container_width=True):
                if msg_val.strip():
                    st.session_state.convo_messages.append({
                        "speaker": part["name"],
                        "emoji":   part["emoji"],
                        "text":    msg_val.strip(),
                    })
                    st.session_state.convo_msg_ctr += 1
                    st.rerun()

    # 초기화
    st.markdown("---")
    col_clear, col_info = st.columns([1, 3])
    with col_clear:
        if st.button("🗑️ 대화 초기화", use_container_width=True, key="btn_clr_msgs"):
            st.session_state.convo_messages = []
            st.rerun()
    with col_info:
        st.caption(f"총 {len(msgs)}개 메시지 · 참여자 {len(parts)}명")

    # 참여자 관리
    _render_participant_mgmt()


# ── 파일 업로드 UI ────────────────────────────────────────────────────────────
def _render_upload():
    uploaded = st.file_uploader(
        "카카오톡 내보내기 TXT 파일을 업로드하세요",
        type=["txt"],
        key="kakao_txt",
    )
    if not uploaded:
        st.info("카카오톡 앱 → 채팅방 → 우측 상단 메뉴 → 대화 내보내기 → 텍스트 파일")
        return

    try:
        content = uploaded.read().decode("utf-8", errors="ignore")
    except Exception as e:
        st.error(f"파일 읽기 오류: {e}")
        return

    parsed = _parse_kakao(content)
    if not parsed:
        st.warning("메시지를 파싱할 수 없습니다. 카카오톡 TXT 형식인지 확인해 주세요.")
        st.code(content[:300], language=None)
        return

    speakers = list(dict.fromkeys(m["speaker"] for m in parsed))
    pm = {sp: _PART_COLORS[i % len(_PART_COLORS)] for i, sp in enumerate(speakers)}

    st.success(f"✅ {len(parsed)}개 메시지 파싱 완료 — 참여자: {', '.join(speakers)}")

    preview = parsed[:30]
    bubble_h = max(180, min(46 * len(preview) + 60, 380))
    components.html(_chat_html(preview, pm), height=bubble_h, scrolling=True)
    if len(parsed) > 30:
        st.caption(f"미리보기: 처음 30개 / 전체 {len(parsed)}개")

    if st.button("✅ 이 대화 사용하기", type="primary", use_container_width=True):
        st.session_state.convo_messages = parsed
        st.session_state.convo_parts = [
            {"name": sp, "color": pm[sp], "emoji": "💬"}
            for sp in speakers
        ]
        st.success("대화가 로드되었습니다. **🔍 대화 분석** 탭으로 이동하세요.")


# ── 대화 분석 탭 ───────────────────────────────────────────────────────────────
def _render_analysis():
    msgs = st.session_state.convo_messages
    if not msgs:
        st.info("먼저 **💬 대화 입력** 탭에서 대화를 입력하거나 파일을 업로드해 주세요.")
        return

    speakers = list(dict.fromkeys(m["speaker"] for m in msgs))
    c1, c2, c3 = st.columns(3)
    c1.metric("총 메시지", len(msgs))
    c2.metric("참여자 수", len(speakers))
    c3.metric("참여자", " · ".join(speakers[:3]) + ("…" if len(speakers) > 3 else ""))

    st.divider()
    st.markdown("**분석 유형 선택** (복수 선택 가능)")

    selected: set = st.session_state.convo_selected
    gcols = st.columns(2)
    for i, ad in enumerate(ANALYSIS_DEFS):
        with gcols[i % 2]:
            is_on = ad["id"] in selected
            bw = "3px" if is_on else "1.5px"
            ck = "✅ " if is_on else ""
            st.markdown(f"""
<div style="background:{ad['bg']};border:{bw} solid {ad['border']};
border-radius:12px;padding:11px 14px;margin-bottom:4px;
{'box-shadow:0 2px 10px rgba(0,0,0,.10);' if is_on else ''}">
  <span style="font-size:1.05rem;">{ad['icon']}</span>
  <span style="color:{ad['color']};font-weight:700;font-size:.9rem;margin-left:6px;">
    {ck}{ad['label']}
  </span>
  <div style="color:#3c4043;font-size:.76rem;margin-top:3px;">{ad['desc']}</div>
</div>""", unsafe_allow_html=True)
            if st.button(
                "선택 해제" if is_on else "선택",
                key=f"sel_{ad['id']}",
                use_container_width=True,
                type="primary" if is_on else "secondary",
            ):
                selected.discard(ad["id"]) if is_on else selected.add(ad["id"])
                st.session_state.convo_selected = selected
                st.rerun()

    if not selected:
        st.info("하나 이상의 분석 유형을 선택해 주세요.")
        return

    st.divider()

    # ── 선택된 분석별 추가 지시사항 입력 ──────────────────────────────────────
    st.markdown("**📝 분석별 추가 지시사항** (선택사항)")
    st.caption("각 분석 유형에 원하는 추가 요청을 입력하면 프롬프트에 반영됩니다.")

    extra_prompts = st.session_state.convo_extra_prompts
    for sid in selected:
        if sid not in ANALYSIS_BY_ID:
            continue
        ad = ANALYSIS_BY_ID[sid]
        with st.expander(f"{ad['icon']} {ad['label']} — 추가 지시사항", expanded=False):
            st.markdown(
                f'<div style="background:{ad["bg"]};border-left:3px solid {ad["border"]};'
                f'border-radius:0 6px 6px 0;padding:6px 10px;font-size:.8rem;'
                f'color:#3c4043;margin-bottom:8px;">기본 분석 지시사항에 아래 내용이 추가됩니다.</div>',
                unsafe_allow_html=True,
            )
            extra = st.text_area(
                "추가 지시사항",
                value=extra_prompts.get(sid, ""),
                placeholder=(
                    "예: 한국 문화적 맥락을 고려해서 분석해줘\n"
                    "예: 더 자세하게 설명해줘\n"
                    "예: 특히 갈등 요소에 집중해서 분석해줘"
                ),
                height=90,
                key=f"extra_{sid}",
                label_visibility="collapsed",
            )
            extra_prompts[sid] = extra
    st.session_state.convo_extra_prompts = extra_prompts

    st.divider()

    sel_labels = [ANALYSIS_BY_ID[sid]["label"] for sid in selected if sid in ANALYSIS_BY_ID]
    if st.button(
        f"🔍 {' · '.join(sel_labels)} 분석 시작",
        type="primary",
        use_container_width=True,
        key="btn_analyze",
    ):
        from app.agents.conversation_agent import ConversationAgent
        from app.utils.retry import is_daily_quota_error

        conv_text = _conv_text(msgs)
        agent     = ConversationAgent()
        results   = {}
        sel_list  = [sid for sid in selected if sid in ANALYSIS_BY_ID]
        progress  = st.progress(0, text="분석 준비 중...")

        for idx, sid in enumerate(sel_list):
            ad    = ANALYSIS_BY_ID[sid]
            extra = extra_prompts.get(sid, "").strip()
            prompt = ad["prompt"]
            if extra:
                prompt += f"\n\n[추가 지시사항]\n{extra}"

            progress.progress(idx / len(sel_list), text=f"{ad['label']} 분석 중...")
            try:
                results[sid] = agent.analyze(conv_text, prompt)
            except Exception as e:
                if is_daily_quota_error(e):
                    st.error("일일 API 사용량 초과. 내일 다시 시도해 주세요.")
                    break
                results[sid] = f"⚠️ 분석 실패: {e}"
            progress.progress((idx + 1) / len(sel_list), text=f"{ad['label']} 완료")

        progress.empty()
        st.session_state.convo_results = results
        st.rerun()

    # ── 결과 표시 ─────────────────────────────────────────────────────────────
    results = st.session_state.convo_results
    if not results:
        return

    st.markdown("### 📊 분석 결과")
    for sid, text in results.items():
        if sid not in ANALYSIS_BY_ID:
            continue
        ad = ANALYSIS_BY_ID[sid]
        with st.expander(f"{ad['icon']} {ad['label']}", expanded=True):
            st.markdown(
                f'<div style="background:#fff;border:1.5px solid {ad["border"]};'
                f'border-radius:10px;padding:16px 18px;font-size:.92rem;'
                f'line-height:1.85;color:#202124;white-space:pre-wrap;">{text}</div>',
                unsafe_allow_html=True,
            )
            st.download_button(
                f"⬇️ {ad['label']} 결과 저장", text,
                file_name=f"대화분석_{ad['label']}.txt",
                mime="text/plain", key=f"dl_{sid}",
            )

    if st.button("🗑️ 분석 결과 초기화", key="btn_clr_results"):
        st.session_state.convo_results = {}
        st.rerun()


# ── 메인 진입점 ───────────────────────────────────────────────────────────────
def render() -> None:
    _init()

    st.markdown("""
    <div style="background:linear-gradient(135deg,#e91e63,#7c4dff);border-radius:12px;
    padding:14px 18px;margin-bottom:14px;color:white;">
      <div style="font-size:1.1rem;font-weight:700;">💬 대화 분석</div>
      <div style="font-size:0.82rem;opacity:0.85;margin-top:3px;">
        대화를 입력하면 Gemini가 연애상담·친구관계·MBTI·사회성을 분석합니다
      </div>
    </div>
    """, unsafe_allow_html=True)

    tab_in, tab_ana = st.tabs(["💬 대화 입력", "🔍 대화 분석"])
    with tab_in:
        method = st.radio(
            "입력 방법",
            ["✏️ 직접 입력", "📂 카카오톡 TXT 파일 업로드"],
            horizontal=True,
            key="convo_method",
        )
        st.divider()
        if method == "✏️ 직접 입력":
            _render_manual()
        else:
            _render_upload()
    with tab_ana:
        _render_analysis()
