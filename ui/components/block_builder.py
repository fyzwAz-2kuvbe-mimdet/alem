"""블록 빌더 — HTML5 드래그 앤 드롭 (예시 문장 → 캔버스 인라인 편집)."""
from __future__ import annotations

import json

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  ★ 개발자 편집 구역 ★                                                        ║
# ║                                                                              ║
# ║  template:  {중괄호 안} → 학생 입력 슬롯 / 중괄호 밖 → 고정 문장(수정 불가)  ║
# ║  examples:  각 블록에 5개의 예시 슬롯값 딕셔너리를 작성합니다.               ║
# ║             키 이름은 template 의 {키}와 반드시 일치해야 합니다.             ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

BLOCK_DEFS: list[dict] = [
    # ──────────────────────────────────────────────────────────────────────────
    # ① 동기 블록  ★ template 고정 문장 수정: "수업에서", "을 배우던 중," 등
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "motivation",
        "icon": "💡",
        "label": "동기",
        "desc": "수업에서 호기심이 생긴 계기",
        "color": "#1a73e8",
        "bg": "#e8f0fe",
        "border": "#aecbfa",
        # ↓↓↓ 개발자 편집: 중괄호 밖 텍스트만 수정하세요 ↓↓↓
        "template": "{교과목} 수업에서 {단원/개념}을 배우던 중, {궁금한 점}에 대한 의문이 생겼다.",
        # ↑↑↑ ──────────────────────────────────────────── ↑↑↑
        "slots": [
            {"key": "교과목",    "ph": "예: 생명과학Ⅰ"},
            {"key": "단원/개념", "ph": "예: DNA 복제"},
            {"key": "궁금한 점", "ph": "예: 유전자 편집 기술이 어떻게 작동하는지"},
        ],
        # ↓↓↓ 개발자 편집: 예시 문장 5개 (키 이름은 template 과 일치) ↓↓↓
        "examples": [
            {"교과목": "생명과학Ⅰ",  "단원/개념": "DNA 복제",       "궁금한 점": "유전자 편집 기술이 어떻게 작동하는지"},
            {"교과목": "물리학Ⅱ",    "단원/개념": "파동의 간섭",     "궁금한 점": "음파 차단 기술이 실생활에 어떻게 응용되는지"},
            {"교과목": "화학Ⅰ",      "단원/개념": "산화·환원 반응",  "궁금한 점": "배터리가 전기를 저장하는 원리가 무엇인지"},
            {"교과목": "사회",        "단원/개념": "시장 실패",       "궁금한 점": "환경 규제가 기업 혁신에 어떤 영향을 미치는지"},
            {"교과목": "국어",        "단원/개념": "문학의 사회적 기능", "궁금한 점": "디지털 시대에 문학의 역할이 어떻게 변화하는지"},
        ],
        # ↑↑↑ ──────────────────────────────────────────── ↑↑↑
    },
    # ──────────────────────────────────────────────────────────────────────────
    # ② 논문 탐색 블록  ★ 고정 문장: "관련 논문을 탐색하며,", "을 알게 되었다."
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "paper",
        "icon": "📄",
        "label": "논문 탐색",
        "desc": "검색한 논문에서 얻은 내용",
        "color": "#34a853",
        "bg": "#e6f4ea",
        "border": "#a8d5b5",
        "template": "{논문 주제} 관련 논문을 탐색하며, {핵심 발견}을 알게 되었다.",
        "slots": [
            {"key": "논문 주제", "ph": "예: CRISPR 유전자 편집"},
            {"key": "핵심 발견", "ph": "예: 유전자를 정밀하게 절단·수정할 수 있다는 것"},
        ],
        "examples": [
            {"논문 주제": "CRISPR 유전자 편집",       "핵심 발견": "유전자를 정밀하게 절단·수정할 수 있다는 것"},
            {"논문 주제": "양자 컴퓨팅",              "핵심 발견": "특정 계산 문제를 기존 컴퓨터보다 지수적으로 빠르게 풀 수 있다는 것"},
            {"논문 주제": "기후 변화와 생물 다양성",   "핵심 발견": "기온 1°C 상승이 생태계 균형에 복합적 영향을 준다는 것"},
            {"논문 주제": "AI 언어 모델",             "핵심 발견": "트랜스포머 구조가 자연어 처리를 혁신적으로 개선했다는 것"},
            {"논문 주제": "마이크로플라스틱 오염",     "핵심 발견": "해양 생태계뿐 아니라 인체에도 심각한 영향을 준다는 것"},
        ],
    },
    # ──────────────────────────────────────────────────────────────────────────
    # ③ 탐구 활동 블록  ★ 고정 문장: "을 직접 수행하여", "을 완성하였다."
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "activity",
        "icon": "🔬",
        "label": "탐구 활동",
        "desc": "직접 수행한 탐구·실험·제작",
        "color": "#f9a825",
        "bg": "#fff8e1",
        "border": "#fce8a1",
        "template": "{활동 내용}을 직접 수행하여 {결과/산출물}을 완성하였다.",
        "slots": [
            {"key": "활동 내용",   "ph": "예: 정책 제안서 작성"},
            {"key": "결과/산출물", "ph": "예: 지역 환경 개선 정책안 3가지"},
        ],
        "examples": [
            {"활동 내용": "유전자 편집 관련 정책 제안서 작성",     "결과/산출물": "바이오 윤리 기반 규제 방안 3가지"},
            {"활동 내용": "태양광 패널 각도별 효율 실험",          "결과/산출물": "발전량 데이터 및 최적 설치 각도 보고서"},
            {"활동 내용": "파이썬을 활용한 기후 데이터 시각화",    "결과/산출물": "30년 기온 변화 추이 그래프"},
            {"활동 내용": "지역 환경 오염 실태 설문 조사",         "결과/산출물": "주민 의식 분석 보고서 및 개선안 5가지"},
            {"활동 내용": "역할극·토론을 활용한 사회 문제 탐구",   "결과/산출물": "정책 제안 발표 자료"},
        ],
    },
    # ──────────────────────────────────────────────────────────────────────────
    # ④ 교과 연결 블록  ★ 고정 문장: "이를", "의", "과 연결하여,", "을 파악하였다."
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "connection",
        "icon": "🔗",
        "label": "교과 연결",
        "desc": "교육과정 단원과 연결",
        "color": "#ea4335",
        "bg": "#fce8e6",
        "border": "#f5c0bb",
        "template": "이를 {교과목}의 {단원명}과 연결하여, {연관성}을 파악하였다.",
        "slots": [
            {"key": "교과목", "ph": "예: 생명과학Ⅰ"},
            {"key": "단원명", "ph": "예: 유전과 진화"},
            {"key": "연관성", "ph": "예: 유전자 편집이 유전 질환 치료에 활용될 수 있다는 점"},
        ],
        "examples": [
            {"교과목": "생명과학Ⅰ", "단원명": "유전과 진화",       "연관성": "유전자 편집이 유전 질환 치료에 활용될 수 있다는 점"},
            {"교과목": "물리학Ⅰ",   "단원명": "전기와 자기",       "연관성": "전자기 유도 원리가 발전기 설계에 직접 적용된다는 점"},
            {"교과목": "화학Ⅱ",     "단원명": "반응 속도",         "연관성": "효소 촉매가 생체 내 화학 반응 속도를 조절한다는 점"},
            {"교과목": "경제",       "단원명": "시장과 가격",       "연관성": "탄소 배출권 거래제가 외부 효과를 내부화하는 메커니즘이라는 점"},
            {"교과목": "수학Ⅱ",     "단원명": "미분과 적분",       "연관성": "변화율 개념이 물리 현상의 수학적 모델링에 응용된다는 점"},
        ],
    },
    # ──────────────────────────────────────────────────────────────────────────
    # ⑤ 어려움 극복 블록  ★ 고정 문장: "을 겪었으나,", "으로 이를 해결하였다."
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "difficulty",
        "icon": "⚡",
        "label": "어려움 극복",
        "desc": "탐구 중 겪은 어려움과 극복",
        "color": "#7c4dff",
        "bg": "#f3e5f5",
        "border": "#d0b8ef",
        "template": "{어려운 점}을 겪었으나, {극복 방법}으로 이를 해결하였다.",
        "slots": [
            {"key": "어려운 점", "ph": "예: 논문의 전문 용어를 이해하기 어려웠다"},
            {"key": "극복 방법", "ph": "예: 기초 개념부터 단계적으로 학습하여"},
        ],
        "examples": [
            {"어려운 점": "논문의 전문 용어를 이해하기 어려웠다",           "극복 방법": "기초 개념부터 단계적으로 학습하여"},
            {"어려운 점": "실험 데이터의 오차가 예상보다 크게 나타났다",    "극복 방법": "통제 변인을 재설정하고 실험을 반복하여"},
            {"어려운 점": "관련 국내 자료가 부족하였다",                    "극복 방법": "영문 논문을 번역하고 교사의 도움을 받아"},
            {"어려운 점": "팀원 간 의견 충돌이 발생하였다",                "극복 방법": "역할을 명확히 분담하고 합의 기반 의사결정을 도입하여"},
            {"어려운 점": "코드의 논리적 오류를 찾기 어려웠다",            "극복 방법": "단계별 디버깅과 온라인 커뮤니티 검색을 통해"},
        ],
    },
    # ──────────────────────────────────────────────────────────────────────────
    # ⑥ 성장·확장 블록  ★ 고정 문장: "이 탐구를 통해", "을 깨달았으며, 앞으로", "를 이어갈 계획이다."
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "growth",
        "icon": "🚀",
        "label": "성장·확장",
        "desc": "배운 점과 후속 탐구 목표",
        "color": "#00897b",
        "bg": "#e0f2f1",
        "border": "#a0d4ce",
        "template": "이 탐구를 통해 {배운 점}을 깨달았으며, 앞으로 {후속 목표}를 이어갈 계획이다.",
        "slots": [
            {"key": "배운 점",   "ph": "예: 과학 지식이 사회 문제와 연결된다는 것"},
            {"key": "후속 목표", "ph": "예: 생명윤리 분야를 더 깊이 공부하는 것"},
        ],
        "examples": [
            {"배운 점": "과학 지식이 사회 문제와 직접 연결된다는 것",       "후속 목표": "생명윤리 분야를 더 깊이 탐구하는 것"},
            {"배운 점": "데이터 분석이 사회 현상을 객관적으로 이해하는 도구임", "후속 목표": "통계학과 데이터 사이언스를 체계적으로 공부하는 것"},
            {"배운 점": "작은 지역 문제도 글로벌 이슈와 연결되어 있음",     "후속 목표": "국제 환경 정책 분야에서 기여하는 연구자가 되는 것"},
            {"배운 점": "실패와 오류가 학습의 중요한 과정이라는 것",        "후속 목표": "더 정밀한 실험 설계와 데이터 해석 능력을 키우는 것"},
            {"배운 점": "융합적 사고가 복잡한 문제 해결에 필수적이라는 것", "후속 목표": "다학문 융합 연구를 이어가는 것"},
        ],
    },
    # ──────────────────────────────────────────────────────────────────────────
    # ⑦ 자유 입력  ★ 전체가 학생 입력 (고정 문장 없음)
    # ──────────────────────────────────────────────────────────────────────────
    {
        "id": "free",
        "icon": "✏️",
        "label": "자유 입력",
        "desc": "원하는 문장을 직접 작성",
        "color": "#5f6368",
        "bg": "#f1f3f4",
        "border": "#dadce0",
        "template": "{자유 문장}",
        "slots": [
            {"key": "자유 문장", "ph": "원하는 내용을 직접 입력하세요"},
        ],
        "examples": [
            {"자유 문장": "이 활동을 통해 진로 방향을 명확히 설정할 수 있었다."},
            {"자유 문장": "팀 프로젝트에서 리더십을 발휘하여 팀원들의 의견을 조율하였다."},
            {"자유 문장": "다양한 관점에서 문제를 바라보는 비판적 사고력을 기를 수 있었다."},
            {"자유 문장": "이 탐구 경험은 단순한 학문적 호기심을 실질적 문제 해결 역량으로 이어주었다."},
            {"자유 문장": "앞으로도 이 분야에 대한 지속적인 관심과 탐구를 이어나갈 것이다."},
        ],
    },
]

BLOCK_BY_ID = {b["id"]: b for b in BLOCK_DEFS}

# ── HTML 템플릿 (f-string 아님 → CSS { } 그대로 사용 가능) ────────────────────
_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
*{box-sizing:border-box;margin:0;padding:0;}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
     background:#fff;color:#202124;overflow:hidden;}
.root{display:flex;height:100vh;}

/* ── Palette ── */
.pal{
  width:218px;flex-shrink:0;overflow-y:auto;
  background:#f8f9fa;border-right:1px solid #e8eaed;
  padding:8px 6px 16px;
}
.sec-title{font-size:.65rem;font-weight:700;color:#5f6368;
           text-transform:uppercase;letter-spacing:.07em;
           padding:0 4px;margin-bottom:2px;}
.sec-hint{font-size:.65rem;color:#bdc1c6;padding:0 4px;margin-bottom:8px;}

.pal-sec{margin-bottom:3px;border-radius:8px;overflow:hidden;}
.pal-hdr{
  display:flex;align-items:center;gap:5px;
  padding:6px 8px;cursor:pointer;
  border-radius:8px;border:1.5px solid transparent;
  transition:filter .15s;
}
.pal-hdr:hover{filter:brightness(.95);}
.pal-lbl{font-weight:700;font-size:.82rem;}
.pal-arr{margin-left:auto;font-size:.65rem;color:#9aa0a6;
         transition:transform .2s;}
.pal-sec.open .pal-arr{transform:rotate(180deg);}

.pal-exa{padding:2px 0 4px;display:none;}
.pal-sec.open .pal-exa{display:block;}

.ex-chip{
  display:block;margin:2px 4px;
  padding:5px 7px;border-radius:6px;
  font-size:.73rem;color:#3c4043;line-height:1.4;
  background:#fff;border:1px solid #e8eaed;
  cursor:grab;user-select:none;
  transition:box-shadow .12s,transform .1s;
}
.ex-chip:hover{
  box-shadow:0 2px 8px rgba(0,0,0,.12);
  transform:translateX(3px);
}
.ex-chip.dragging{opacity:.3;}

/* ── Canvas ── */
.cvs{
  flex:1;display:flex;flex-direction:column;
  overflow-y:auto;padding:8px 10px 16px;gap:8px;
  background:#fff;
}
.cvs-title{font-size:.65rem;font-weight:700;color:#5f6368;
           text-transform:uppercase;letter-spacing:.07em;}

.drop-zone{
  border:2px dashed #dadce0;border-radius:11px;
  padding:14px;text-align:center;color:#9aa0a6;
  font-size:.82rem;background:#fafafa;
  transition:all .2s;flex-shrink:0;
}
.cvs.over .drop-zone,
.drop-zone.over{border-color:#1a73e8;background:#e8f0fe;color:#1a73e8;}

/* ── Block cards ── */
.blk{border-radius:10px;border:2px solid;flex-shrink:0;}
.blk-hdr{
  padding:6px 12px;display:flex;align-items:center;gap:5px;
}
.blk-num{color:#9aa0a6;font-size:.7rem;margin-left:auto;}
.del{
  background:none;border:none;cursor:pointer;color:#9aa0a6;
  font-size:.85rem;padding:2px 5px;border-radius:4px;
  transition:all .15s;margin-left:3px;
}
.del:hover{background:#fce8e6;color:#c5221f;}

/* ── Inline body: fixed text + slot inputs ── */
.blk-body{
  padding:8px 14px 12px;
  font-size:.9rem;line-height:2.3;
  word-break:keep-all;
}
.fix{color:#3c4043;} /* 개발자 고정 문장 */

/* 유저 입력 슬롯 */
.si{
  display:inline-block;
  min-width:52px;
  padding:2px 7px;
  border:none;
  border-bottom:2px solid #1a73e8;
  background:#e8f0fe;
  border-radius:4px 4px 0 0;
  font-size:.88rem;color:#1a73e8;font-weight:600;
  outline:none;vertical-align:baseline;
  font-family:inherit;
  transition:background .15s,border-color .15s;
}
.si:focus{background:#d2e3fc;border-bottom-color:#1558d6;}
.si.empty{
  color:#856404;background:#fff8e1;
  border-bottom-color:#f9a825;font-weight:400;
}

/* ── Plain preview ── */
.prev-wrap{flex-shrink:0;margin-top:4px;}
.prev-title{font-size:.65rem;font-weight:700;color:#5f6368;
            text-transform:uppercase;letter-spacing:.07em;margin-bottom:4px;}
.prev-box{
  background:#f8f9fa;border:1.5px solid #e8eaed;border-radius:9px;
  padding:10px 12px;font-size:.86rem;line-height:1.8;
  color:#202124;min-height:44px;
}
.no-blk{color:#9aa0a6;}
</style>
</head>
<body>
<div class="root">

  <!-- ── Palette ── -->
  <div class="pal">
    <div class="sec-title">Block Palette</div>
    <div class="sec-hint">예시 문장을 오른쪽으로 드래그 →</div>
    <div id="pal"></div>
  </div>

  <!-- ── Canvas (전체가 드롭 대상) ── -->
  <div class="cvs" id="cvs">
    <div class="cvs-title">캔버스</div>
    <div id="dz" class="drop-zone">
      <div style="font-size:1.2rem;margin-bottom:3px;">🧩</div>
      왼쪽 예시 문장을 드래그하여 여기에 추가하세요<br>
      <span style="font-size:.75rem;color:#bdc1c6;">
        캔버스 어느 곳에 드롭해도 추가됩니다
      </span>
    </div>
    <div id="blocks"></div>
    <div id="prev-wrap" class="prev-wrap" style="display:none;">
      <div class="prev-title">📋 조립된 프롬프트 — 파란 칸만 수정 가능</div>
      <div id="prev" class="prev-box"></div>
    </div>
  </div>
</div>

<script>
const BLOCKS = __BLOCKS_JSON__;
const BY = {};
BLOCKS.forEach(b => BY[b.id] = b);

let canvas = [];
let drag   = null;   // {block_id, slots}

/* ── util ───────────────────────────────────────────────────────────────────── */
function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

function fill(tmpl, slots){
  let t = tmpl;
  Object.entries(slots).forEach(([k,v]) => { t = t.split('{'+k+'}').join(v||''); });
  return t;
}

function trunc(s, n){ return s.length > n ? s.slice(0,n)+'…' : s; }

function parseTemplate(tmpl){
  const segs=[], re=/\{([^}]+)\}/g;
  let last=0, m;
  while((m=re.exec(tmpl))!==null){
    if(m.index>last) segs.push({type:'fix', text:tmpl.slice(last,m.index)});
    segs.push({type:'slot', key:m[1]});
    last=re.lastIndex;
  }
  if(last<tmpl.length) segs.push({type:'fix', text:tmpl.slice(last)});
  return segs;
}

function autoW(inp){
  const s = inp.value || inp.placeholder || '___';
  let w=0;
  for(const c of s) w += c.charCodeAt(0)>127 ? 1.1 : 0.65;
  inp.style.width = (Math.max(w,3)+1.6)+'em';
}

/* ── Palette ────────────────────────────────────────────────────────────────── */
BLOCKS.forEach(b => {
  const sec = document.createElement('div');
  sec.className = 'pal-sec open';

  // 헤더
  const hdr = document.createElement('div');
  hdr.className = 'pal-hdr';
  hdr.style.background   = b.bg;
  hdr.style.borderColor  = b.border;
  hdr.innerHTML =
    '<span>'+b.icon+'</span>'+
    '<span class="pal-lbl" style="color:'+b.color+'">'+esc(b.label)+'</span>'+
    '<span class="pal-arr">▲</span>';
  hdr.addEventListener('click', () => sec.classList.toggle('open'));
  sec.appendChild(hdr);

  // 예시 문장 5개
  const exa = document.createElement('div');
  exa.className = 'pal-exa';
  (b.examples||[]).forEach(slotVals => {
    const text = trunc(fill(b.template, slotVals), 56);
    const chip = document.createElement('div');
    chip.className  = 'ex-chip';
    chip.textContent = text;
    chip.title       = fill(b.template, slotVals);
    chip.draggable   = true;
    chip.addEventListener('dragstart', e => {
      drag = { block_id: b.id, slots: {...slotVals} };
      chip.classList.add('dragging');
      e.dataTransfer.effectAllowed = 'copy';
    });
    chip.addEventListener('dragend', () => chip.classList.remove('dragging'));
    exa.appendChild(chip);
  });
  sec.appendChild(exa);
  document.getElementById('pal').appendChild(sec);
});

/* ── Drop: 캔버스 전체 영역을 드롭 대상으로 ─────────────────────────────────── */
const cvsEl = document.getElementById('cvs');
cvsEl.addEventListener('dragover', e => {
  e.preventDefault();
  e.dataTransfer.dropEffect = 'copy';
  cvsEl.classList.add('over');
});
cvsEl.addEventListener('dragleave', e => {
  if(!cvsEl.contains(e.relatedTarget)) cvsEl.classList.remove('over');
});
cvsEl.addEventListener('drop', e => {
  e.preventDefault();
  cvsEl.classList.remove('over');
  if(drag){ addBlock(drag.block_id, drag.slots); drag=null; }
});

/* ── Canvas 로직 ─────────────────────────────────────────────────────────────── */
function addBlock(id, slotVals){
  const b = BY[id];
  const slots = {};
  b.slots.forEach(s => slots[s.key] = (slotVals&&slotVals[s.key]!=null) ? slotVals[s.key] : '');
  canvas.push({block_id:id, slots});
  renderBlocks();
}

function delBlock(i){
  canvas.splice(i,1);
  renderBlocks();
  if(!canvas.length) document.getElementById('dz').style.display='';
}

/* ── 블록 카드 렌더링 (인라인 슬롯 입력) ────────────────────────────────────── */
function renderBlocks(){
  const el = document.getElementById('blocks');
  el.innerHTML = '';

  if(!canvas.length){
    document.getElementById('dz').style.display='';
    document.getElementById('prev-wrap').style.display='none';
    syncParent('');
    return;
  }
  document.getElementById('dz').style.display='none';

  canvas.forEach((item,i) => {
    const b   = BY[item.block_id];
    const card = document.createElement('div');
    card.className = 'blk';
    card.style.borderColor = b.border;

    /* 헤더 */
    const hdr = document.createElement('div');
    hdr.className = 'blk-hdr';
    hdr.style.background = b.bg;
    hdr.innerHTML =
      '<span>'+b.icon+'</span>'+
      '<span style="color:'+b.color+';font-weight:700;font-size:.86rem;">'+esc(b.label)+'</span>'+
      '<span class="blk-num">#'+(i+1)+'</span>'+
      '<button class="del" data-i="'+i+'">✕</button>';
    card.appendChild(hdr);

    /* 본문: 고정 텍스트 + 슬롯 입력 인라인 혼합 */
    const body = document.createElement('div');
    body.className = 'blk-body';
    body.style.background = b.bg+'18';

    parseTemplate(b.template).forEach(seg => {
      if(seg.type==='fix'){
        const sp = document.createElement('span');
        sp.className = 'fix';
        sp.textContent = seg.text;
        body.appendChild(sp);
      } else {
        const val = item.slots[seg.key]||'';
        const inp = document.createElement('input');
        inp.type      = 'text';
        inp.className = 'si'+(val?'':' empty');
        inp.value       = val;
        inp.placeholder = '['+seg.key+']';
        inp.dataset.i   = i;
        inp.dataset.k   = seg.key;
        autoW(inp);
        inp.addEventListener('input', function(){
          this.classList.toggle('empty', !this.value);
          canvas[+this.dataset.i].slots[this.dataset.k] = this.value;
          autoW(this);
          updatePreview();
        });
        body.appendChild(inp);
      }
    });
    card.appendChild(body);
    el.appendChild(card);
  });

  /* 삭제 버튼 이벤트 */
  el.querySelectorAll('.del').forEach(btn =>
    btn.addEventListener('click', () => delBlock(+btn.dataset.i))
  );

  updatePreview();
}

/* ── 조립된 프롬프트 평문 미리보기 ──────────────────────────────────────────── */
function updatePreview(){
  const wrap = document.getElementById('prev-wrap');
  const box  = document.getElementById('prev');
  if(!canvas.length){ wrap.style.display='none'; syncParent(''); return; }
  wrap.style.display='';

  const txt = canvas.map(item => {
    const b = BY[item.block_id];
    let t = b.template;
    b.slots.forEach(s => {
      const v=(item.slots[s.key]||'').trim();
      t = t.split('{'+s.key+'}').join(v||'['+s.key+']');
    });
    return t;
  }).join(' ');

  box.textContent = txt;
  syncParent(txt);
}

/* ── Streamlit textarea 싱크 ─────────────────────────────────────────────────── */
function syncParent(text){
  try{
    const tas = window.parent.document.querySelectorAll('textarea');
    for(const ta of tas){
      if(ta.placeholder && ta.placeholder.includes('__DND_SYNC__')){
        const setter = Object.getOwnPropertyDescriptor(
          window.parent.HTMLTextAreaElement.prototype,'value').set;
        setter.call(ta, text);
        ta.dispatchEvent(new Event('input',{bubbles:true}));
        break;
      }
    }
  }catch(_){}
}
</script>
</body>
</html>"""


def get_dnd_html() -> str:
    """DnD HTML 컴포넌트 반환."""
    return _HTML.replace("__BLOCKS_JSON__", json.dumps(BLOCK_DEFS, ensure_ascii=False))


def assemble_prompt(canvas: list) -> str:
    """Python 측 캔버스 → 프롬프트 문자열 (유틸)."""
    sentences = []
    for item in canvas:
        bd = BLOCK_BY_ID.get(item["block_id"])
        if not bd:
            continue
        text = bd["template"]
        for key, val in item["slots"].items():
            text = text.replace(f"{{{key}}}", val.strip() if val.strip() else f"[{key}]")
        sentences.append(text)
    return " ".join(sentences)
