import streamlit as st
import random
import base64
from pathlib import Path

GERMAN_DIR = Path("German")
NON_GERMAN_DIR = Path("NonGerman")
Q1_GERMAN = 2
Q1_NON_GERMAN = 2
Q2_GERMAN = 2
Q2_NON_GERMAN = 2
COLS = 2

st.set_page_config(
    page_title="독일인 찾기 퀴즈",
    page_icon="🇩🇪",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    #MainMenu, footer, header { visibility: hidden; }
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 0.8rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        max-width: 100% !important;
    }
    /* Tighten vertical gaps */
    div[data-testid="stVerticalBlock"] { gap: 0.9rem !important; }
    div[data-testid="stHorizontalBlock"] { gap: 0.4rem !important; }
    /* Hide marker elements entirely */
    div[data-testid="element-container"]:has(.quiz-marker) {
        display: none !important;
    }
    .page-title {
        text-align: center;
        font-size: clamp(1.8em, 3vw, 2.8em);
        font-weight: 900;
        margin: 0.1em 0;
        line-height: 1.1;
    }
    .flag-bar {
        height: 10px;
        background: linear-gradient(to right, #000 33.3%, #DD0000 33.3% 66.6%, #FFCE00 66.6%);
        border-radius: 5px;
        margin: 0.3em auto 0.4em;
        max-width: 260px;
    }
    .instruction-card {
        background: linear-gradient(135deg, #FFCE00, #FFA500);
        color: #222;
        font-size: clamp(0.9em, 1.6vw, 1.15em);
        font-weight: 700;
        padding: 9px 18px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 3px 10px rgba(0,0,0,0.18);
        margin: 0.2em 0;
    }
    .counter-text {
        text-align: center;
        font-size: 0.9em;
        margin: 0.15em 0;
    }
</style>
""", unsafe_allow_html=True)


def load_b64(path: str) -> tuple:
    ext = "jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "png"
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode(), ext


def init_state():
    defaults = {
        "screen": "start",
        "score": 0,
        "q1_score": 0,
        "q2_score": 0,
        "quiz1_photos": [],
        "quiz2_photos": [],
        "sel1": set(),
        "sel2": set(),
        "fb_photos": [],
        "fb_sel": set(),
        "fb_correct": set(),
        "fb_next": "quiz2",
        "fb_quiz_num": 1,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def prepare_quizzes():
    german = list(GERMAN_DIR.glob("*.png")) + list(GERMAN_DIR.glob("*.jpg"))
    non_german = list(NON_GERMAN_DIR.glob("*.png")) + list(NON_GERMAN_DIR.glob("*.jpg"))

    g1 = random.sample(german, min(Q1_GERMAN, len(german)))
    n1 = random.sample(non_german, min(Q1_NON_GERMAN, len(non_german)))
    q1 = [(str(p), True) for p in g1] + [(str(p), False) for p in n1]
    random.shuffle(q1)
    st.session_state.quiz1_photos = q1

    german_remaining = [p for p in german if p not in g1]
    non_german_remaining = [p for p in non_german if p not in n1]
    g2 = random.sample(german_remaining, min(Q2_GERMAN, len(german_remaining)))
    n2 = random.sample(non_german_remaining, min(Q2_NON_GERMAN, len(non_german_remaining)))
    q2 = [(str(p), True) for p in g2] + [(str(p), False) for p in n2]
    random.shuffle(q2)
    st.session_state.quiz2_photos = q2


def photo_grid(photos: list, sel_key: str):
    # Inject all photo-button CSS in one block
    css = ["<style>"]
    for idx, (path, _) in enumerate(photos):
        is_sel = idx in st.session_state[sel_key]
        marker = f"pm_{sel_key}_{idx}"
        b64, ext = load_b64(path)

        if is_sel:
            border = "5px solid #28a745"
            shadow = "0 0 18px rgba(40,167,69,0.55)"
            bg = (
                f"linear-gradient(rgba(40,167,69,0.22),rgba(40,167,69,0.22)),"
                f"url('data:image/{ext};base64,{b64}')"
            )
        else:
            border = "3px solid #ddd"
            shadow = "0 2px 6px rgba(0,0,0,0.08)"
            bg = f"url('data:image/{ext};base64,{b64}')"

        # Scope to stVerticalBlock inside stHorizontalBlock to avoid
        # accidentally styling the submit button in the outer layout
        css.append(f"""
        div[data-testid="stHorizontalBlock"]
        div[data-testid="stVerticalBlock"]:has(.{marker}) button {{
            background-image: {bg} !important;
            background-size: contain !important;
            background-position: center !important;
            background-repeat: no-repeat !important;
            background-color: transparent !important;
            height: 36vh !important;
            min-height: 160px !important;
            border: {border} !important;
            border-radius: 14px !important;
            color: transparent !important;
            font-size: 0 !important;
            cursor: pointer !important;
            padding: 0 !important;
            box-shadow: {shadow} !important;
            width: 100% !important;
            transition: transform 0.1s !important;
        }}
        div[data-testid="stHorizontalBlock"]
        div[data-testid="stVerticalBlock"]:has(.{marker}) button:hover {{
            transform: scale(1.025) !important;
            opacity: 0.9 !important;
        }}
        """)
    css.append("</style>")
    st.markdown("".join(css), unsafe_allow_html=True)

    # Render grid rows
    for row_start in range(0, len(photos), COLS):
        batch = photos[row_start: row_start + COLS]
        cols = st.columns(COLS)
        for i, (path, _) in enumerate(batch):
            idx = row_start + i
            is_sel = idx in st.session_state[sel_key]
            marker = f"pm_{sel_key}_{idx}"
            with cols[i]:
                # Hidden marker used by CSS :has() selector
                st.markdown(
                    f'<div class="quiz-marker {marker}"></div>',
                    unsafe_allow_html=True,
                )
                if st.button(" ", key=f"{sel_key}_{idx}", use_container_width=True):
                    if is_sel:
                        st.session_state[sel_key] = st.session_state[sel_key] - {idx}
                    else:
                        st.session_state[sel_key] = st.session_state[sel_key] | {idx}
                    st.rerun()


def feedback_grid(photos: list, sel: set, correct: set):
    html = [f'<div style="display:grid;grid-template-columns:repeat({COLS},1fr);gap:0.4rem;margin:0;">']
    for idx, (path, _) in enumerate(photos):
        b64, ext = load_b64(path)
        is_sel = idx in sel
        is_ans = idx in correct

        if is_sel and is_ans:
            border, overlay, badge = "4px solid #28a745", "rgba(40,167,69,0.18)", "✓"
            badge_color = "#28a745"
        elif is_sel and not is_ans:
            border, overlay, badge = "4px solid #DC3545", "rgba(220,53,69,0.18)", "✗"
            badge_color = "#DC3545"
        elif not is_sel and is_ans:
            border, overlay, badge = "4px solid #FFA500", "rgba(255,165,0,0.18)", "!"
            badge_color = "#FFA500"
        else:
            border, overlay, badge = "2px solid #ddd", "transparent", ""
            badge_color = "transparent"

        html.append(
            f'<div style="position:relative;border:{border};border-radius:14px;overflow:hidden;">'
            f'<img src="data:image/{ext};base64,{b64}" '
            f'style="width:100%;height:36vh;min-height:160px;object-fit:contain;display:block;background:#fff;" />'
            f'<div style="position:absolute;inset:0;background:{overlay};pointer-events:none;"></div>'
            f'<div style="position:absolute;top:5px;right:8px;font-size:1.5em;font-weight:900;'
            f'color:{badge_color};text-shadow:0 1px 4px rgba(0,0,0,0.25);">{badge}</div>'
            f'</div>'
        )
    html.append('</div>')
    st.markdown(''.join(html), unsafe_allow_html=True)


def feedback_screen():
    photos = st.session_state.fb_photos
    sel = st.session_state.fb_sel
    correct = st.session_state.fb_correct
    next_screen = st.session_state.fb_next
    quiz_num = st.session_state.fb_quiz_num

    n_hit = len(sel & correct)
    n_total = len(correct)
    got_all = (sel == correct)

    st.markdown(
        f'<p style="text-align:center;color:#aaa;font-size:0.8em;margin:0 0 0.1em;">'
        f"문제 {quiz_num} / 2 — 결과</p>",
        unsafe_allow_html=True,
    )

    if got_all:
        card_bg = "linear-gradient(135deg,#28a745,#20c05a)"
        result_text = f"🎉 완벽! {n_total}명을 모두 맞췄어요! (+2점)"
    else:
        card_bg = "linear-gradient(135deg,#FF6B6B,#DC3545)"
        result_text = f"😅 {n_total}명 중 <b>{n_hit}명</b> 맞췄어요 (+0점)"

    st.markdown(
        f'<div class="instruction-card" style="background:{card_bg};color:white;">'
        f'{result_text}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p style="text-align:center;font-size:0.82em;color:#888;margin:0.1em 0;">'
        '<span style="color:#28a745;font-weight:700;">✓ 정답</span> &nbsp;'
        '<span style="color:#DC3545;font-weight:700;">✗ 오답</span> &nbsp;'
        '<span style="color:#FFA500;font-weight:700;">! 놓친 정답</span>'
        '</p>',
        unsafe_allow_html=True,
    )

    feedback_grid(photos, sel, correct)

    _, col, _ = st.columns([1, 2, 1])
    with col:
        label = "다음 문제 →" if next_screen == "quiz2" else "최종 결과 보기 🏆"
        if st.button(label, use_container_width=True, type="primary"):
            st.session_state.screen = next_screen
            st.rerun()


def reset_all():
    st.session_state.score = 0
    st.session_state.q1_score = 0
    st.session_state.q2_score = 0
    st.session_state.sel1 = set()
    st.session_state.sel2 = set()


def start_screen():
    st.markdown('<div class="page-title">🇩🇪 독일인 찾기 퀴즈</div>', unsafe_allow_html=True)
    st.markdown('<div class="flag-bar"></div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align:center;font-size:1.1em;color:#555;margin:0.5em 0 1.2em;line-height:1.6;">'
        "사진 속 독일인을 얼마나 잘 알아볼 수 있을까요?<br>"
        "총 2문제, 최대 <b>4점</b>에 도전하세요!"
        "</p>",
        unsafe_allow_html=True,
    )
    _, col, _ = st.columns([1, 2, 1])
    with col:
        if st.button("시작하기 🚀", use_container_width=True, type="primary"):
            reset_all()
            prepare_quizzes()
            st.session_state.screen = "quiz1"
            st.rerun()


def quiz_screen(quiz_num: int, photos: list, sel_key: str, find_german: bool):
    target_count = sum(1 for _, g in photos if g == find_german)
    noun = "독일인" if find_german else "독일인이 아닌 사람"

    st.markdown(
        f'<p style="text-align:center;color:#aaa;font-size:0.8em;margin:0 0 0.1em;">'
        f"문제 {quiz_num} / 2</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="instruction-card">'
        f"🔍 {len(photos)}명 중 <b>{noun} {target_count}명</b>을 찾아서 사진을 누르세요!"
        f"</div>",
        unsafe_allow_html=True,
    )

    photo_grid(photos, sel_key)

    n_sel = len(st.session_state[sel_key])
    dot_color = "#28a745" if n_sel == target_count else "#aaa"
    st.markdown(
        f'<p class="counter-text" style="color:{dot_color};">'
        f"{n_sel} / {target_count}명 선택됨</p>",
        unsafe_allow_html=True,
    )

    _, col, _ = st.columns([1, 2, 1])
    with col:
        if st.button("정답 확인 ✔️", use_container_width=True, type="primary"):
            correct = {i for i, (_, g) in enumerate(photos) if g == find_german}
            if st.session_state[sel_key] == correct:
                if quiz_num == 1:
                    st.session_state.q1_score = 2
                else:
                    st.session_state.q2_score = 2
                st.session_state.score += 2
            st.session_state.fb_photos = photos
            st.session_state.fb_sel = set(st.session_state[sel_key])
            st.session_state.fb_correct = correct
            st.session_state.fb_next = "quiz2" if quiz_num == 1 else "result"
            st.session_state.fb_quiz_num = quiz_num
            st.session_state.screen = "feedback"
            st.rerun()


def result_screen():
    total = st.session_state.score
    q1 = st.session_state.q1_score
    q2 = st.session_state.q2_score

    st.markdown('<div class="page-title">최종 결과</div>', unsafe_allow_html=True)
    st.markdown('<div class="flag-bar"></div>', unsafe_allow_html=True)

    if total == 4:
        color, emoji, msg = "#28a745", "🎉", "모두 맞히셨네요!"
    elif total == 2:
        color, emoji, msg = "#FFA500", "👍", "절반 맞히셨어요!"
    else:
        color, emoji, msg = "#DD0000", "🤔", "많이 어려우셨죠?"

    st.markdown(
        f'<div style="text-align:center;background:{color}12;border:3px solid {color};'
        f'border-radius:20px;padding:1.6em 2em;margin:0.8em auto;max-width:480px;">'
        f'<div style="font-size:5em;font-weight:900;color:{color};line-height:1;">{total} / 4</div>'
        f'<div style="font-size:1.35em;font-weight:600;margin-top:0.4em;">{emoji} {msg}</div>'
        f'<div style="margin-top:0.8em;font-size:1em;color:#666;">'
        f"문제 1: <b>{q1}/2점</b> &nbsp;|&nbsp; 문제 2: <b>{q2}/2점</b></div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div style="background:#f8f8f8;border-left:4px solid #FFCE00;border-radius:10px;'
        'padding:1em 1.4em;margin:0.8em auto;max-width:700px;font-size:0.95em;color:#444;line-height:1.7;">'
        '🌍 <b>알고 계셨나요?</b><br>'
        '독일은 다양한 배경과 문화를 가진 사람들이 함께 사는 다문화 국가예요.<br>'
        '외모만으로 국적을 판단하기는 어렵답니다. 이번 퀴즈가 그 점을 느끼는 계기가 되었으면 해요!'
        '</div>',
        unsafe_allow_html=True,
    )

    _, col, _ = st.columns([1, 2, 1])
    with col:
        if st.button("🔄 다시 시작", use_container_width=True, type="primary"):
            reset_all()
            st.session_state.screen = "start"
            st.rerun()


init_state()

screen = st.session_state.screen
if screen == "start":
    start_screen()
elif screen == "quiz1":
    quiz_screen(1, st.session_state.quiz1_photos, "sel1", True)
elif screen == "quiz2":
    quiz_screen(2, st.session_state.quiz2_photos, "sel2", False)
elif screen == "feedback":
    feedback_screen()
elif screen == "result":
    result_screen()