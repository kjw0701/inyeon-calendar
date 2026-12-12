"""Streamlit Community Cloud entry point."""
import os
from datetime import date
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from reading import calculate, interpret, today_korea

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="인연력 · 나의 다음 인연", page_icon="✳", layout="centered")


def setting(name, default=""):
    try:
        return str(st.secrets.get(name, os.getenv(name, default))).strip()
    except st.errors.StreamlitSecretNotFoundError:
        return os.getenv(name, default).strip()


st.html("""
<style>
.stApp{background:#fafafa;color:#171717}
.block-container{max-width:1050px;padding-top:2rem}
h1,h2,h3{letter-spacing:-.05em}
.hero{border:1px solid #e5e5e5;border-radius:14px;padding:42px;margin:20px 0 28px;
background:radial-gradient(ellipse at 94% 85%,#ffd6b0,transparent 42%),
radial-gradient(ellipse at 86% 40%,#ecc1f4,transparent 40%),
radial-gradient(ellipse at 60% 80%,#bde5ff,transparent 42%),white}
.hero h1{font-size:48px;line-height:1.2;margin:16px 0}
.hero p{color:#555}.eyebrow{font:11px monospace;color:#666}
[data-testid="stForm"]{background:white;border:1px solid #e5e5e5;border-radius:12px;padding:26px}
@media(max-width:600px){.hero{padding:24px}.hero h1{font-size:34px}}
</style>
<div style="font-size:24px;font-weight:700">✳ 인연력</div>
<div class="hero"><div class="eyebrow">THE RELATIONSHIP ALMANAC</div>
<h1>나의 다음 인연은<br>언제 찾아올까요?</h1>
<p>태어난 날의 기운으로 읽어보는<br>다가올 만남의 시기와 그 사람의 분위기.</p></div>
""")

with st.form("reading"):
    st.subheader("나의 인연 풀이")
    birthday = st.date_input("생년월일 (양력)", value=None, min_value=date(1900, 1, 1),
                             max_value=today_korea(), format="YYYY/MM/DD")
    selection = st.radio("만나고 싶은 인연", ["남자친구", "여자친구"], horizontal=True)
    left, right = st.columns(2)
    with left:
        st.image(str(ROOT / "public/man.png"), width=125, caption="남자친구 예시")
    with right:
        st.image(str(ROOT / "public/woman.png"), width=125, caption="여자친구 예시")
    submitted = st.form_submit_button("인연 풀이 보기 ↗", type="primary", use_container_width=True)

if submitted:
    st.session_state.pop("reading_result", None)
    if birthday is None:
        st.warning("생년월일을 선택해 주세요.")
    else:
        partner = "man" if selection == "남자친구" else "woman"
        try:
            with st.spinner("가까운 인연의 시기를 살펴보고 있어요…"):
                base = calculate(birthday, partner)
                st.session_state.reading_result = interpret(
                    base, setting("GEMINI_API_KEY"), setting("GEMINI_MODEL", "gemini-3.5-flash")
                )
        except ValueError as error:
            st.error(str(error))

if "reading_result" in st.session_state:
    result = st.session_state.reading_result
    with st.container(border=True):
        st.caption(result["source"])
        st.header(result["period"])
        picture, story = st.columns([1, 3])
        with picture:
            st.image(str(ROOT / f"public/{result['partner']}.png"), caption="가상의 예시 인물")
        with story:
            st.subheader("그 사람의 분위기")
            st.write(result["person"])
            st.subheader("만남의 계기")
            st.write(result["scene"])
        st.subheader("이 시기를 고른 이유")
        st.write(result["basis"])
        st.caption(" · ".join(f"{label} {value}" for label, value in zip(["연주", "월주", "일주"], result["chart"])))

with st.expander("인연력 사용설명서", expanded=True):
    st.write("1. 생년월일(양력)을 달력에서 정확히 선택합니다.")
    st.write("2. 만나고 싶은 인연(남자친구 또는 여자친구)을 선택합니다.")
    st.write("3. 인연 풀이 보기 버튼을 누르면 만남의 시기와 상대의 분위기, 만남의 계기를 안내해 드립니다.")
    st.caption("입력값을 바꾼 뒤 버튼을 다시 누르면 새로운 풀이가 표시됩니다.")

with st.expander("인연과 명리(命理) 단상"):
    st.write("“인연(因緣)은 억지로 당겨서 오는 것이 아니라, 각자의 계절과 오행(木·火·土·金·水)의 기운이 맞물릴 때 자연스레 스며드는 것이다.”")
    st.write("명리학에서 사람과 사람의 만남은 서로 다른 기운이 만나 모난 곳을 둥글게 다듬고 부족함을 채워주는 합(合)과 조후(調候)의 과정입니다. 흐르는 세월 속에 각자의 때가 있듯, 나의 일지와 조화를 이루는 달을 살피는 것은 다가올 귀한 인연을 맞이하는 설레는 첫걸음입니다.")
    st.caption("출생 시각은 한국 정오로 가정하며 시주는 사용하지 않습니다. 절기 전환일에는 차이가 있을 수 있습니다. 결과는 재미로 즐기는 명리 해석이며 실제 만남을 보장하지 않습니다.")

st.caption("✳ 인연력")
