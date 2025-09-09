import requests
import datetime
import pytz
import re
import streamlit as st
from streamlit_autorefresh import st_autorefresh  # 실시간 갱신용

# ==============================
# 페이지 기본 설정
# ==============================
st.set_page_config(page_title="상암고 급식", page_icon="🍴", layout="centered")

# ==============================
# 날짜 계산 함수
# ==============================
def 날짜_계산(일수차이=0):
    kst = pytz.timezone("Asia/Seoul")
    오늘 = datetime.datetime.now(kst) + datetime.timedelta(days=일수차이)
    return 오늘.strftime("%Y%m%d")  # YYYYMMDD 형식

# ==============================
# 급식 가져오기 함수
# ==============================
def 급식_불러오기(날짜):
    url = (
        "https://open.neis.go.kr/hub/mealServiceDietInfo"
        "?ATPT_OFCDC_SC_CODE=B10"
        "&SD_SCHUL_CODE=7010806"
        "&Type=json"
        f"&MLSV_YMD={날짜}"
    )
    try:
        data = requests.get(url).json()
        rows = data["mealServiceDietInfo"][1]["row"]

        메뉴 = []
        for row in rows:
            dish_str = row["DDISH_NM"]
            클린 = dish_str.replace("<br/>", "\n")
            클린 = re.sub(r"\d", "", 클린).translate(str.maketrans("", "", "()."))
            칼로리 = row.get("CAL_INFO", "정보 없음")
            메뉴.append((row["MMEAL_SC_NM"], 클린, 칼로리))
        return 메뉴
    except Exception:
        return None

# ==============================
# 디지털 시계 & 급식까지 남은 시간
# ==============================
def 디지털_시계():
    kst = pytz.timezone("Asia/Seoul")
    now = datetime.datetime.now(kst)

    # 현재 시간 (검정색)
    st.markdown(
        f"<h1 style='text-align: center; font-size: 48px; color: black;'>{now.strftime('%H:%M:%S')}</h1>",
        unsafe_allow_html=True,
    )

    # 급식 시간 (중식 12:10)
    급식시간 = datetime.time(12, 10)
    목표시간 = datetime.datetime.combine(now.date(), 급식시간).replace(tzinfo=kst)

    if 목표시간 > now:
        남은 = 목표시간 - now
        시간, 초 = divmod(남은.seconds, 3600)
        분, 초 = divmod(초, 60)
        남은시간메시지 = f"⏳ 점심 급식까지 {시간}시간 {분}분 {초}초 남음"
    else:
        남은시간메시지 = "오늘 급식은 모두 종료되었습니다."

    # 남은 시간 (빨간색)
    st.markdown(
        f"<h3 style='text-align: center; color: red;'>{남은시간메시지}</h3>",
        unsafe_allow_html=True,
    )

# ==============================
# 세션 상태 초기화 (버튼 상태 유지)
# ==============================
if "show_today" not in st.session_state:
    st.session_state.show_today = False
if "show_tomorrow" not in st.session_state:
    st.session_state.show_tomorrow = False

# ==============================
# 상단 시계 (1초마다 갱신)
# ==============================
st_autorefresh(interval=1000, key="clock_refresh")
디지털_시계()

# ==============================
# UI: 급식 조회 버튼
# ==============================
st.title("🍱 상암고 급식 조회")
col1, col2 = st.columns(2)

if col1.button("📅 오늘 급식 보기"):
    st.session_state.show_today = not st.session_state.show_today  # 토글
if col2.button("📅 내일 급식 보기"):
    st.session_state.show_tomorrow = not st.session_state.show_tomorrow  # 토글

# ==============================
# 오늘 급식
# ==============================
if st.session_state.show_today:
    날짜 = 날짜_계산(0)
    st.subheader(f"📅 오늘 ({날짜}) 급식")
    메뉴 = 급식_불러오기(날짜)
    if 메뉴:
        for 식사명, 식단, 칼로리 in 메뉴:
            with st.expander(f"🍽️ {식사명}", expanded=True):
                st.write(식단)
                st.info(f"🔥 칼로리: {칼로리}")
    else:
        st.warning("오늘은 급식 정보가 없습니다.")

# ==============================
# 내일 급식
# ==============================
if st.session_state.show_tomorrow:
    날짜 = 날짜_계산(1)
    st.subheader(f"📅 내일 ({날짜}) 급식")
    메뉴 = 급식_불러오기(날짜)
    if 메뉴:
        for 식사명, 식단, 칼로리 in 메뉴:
            with st.expander(f"🍽️ {식사명}", expanded=True):
                st.write(식단)
                st.info(f"🔥 칼로리: {칼로리}")
    else:
        st.warning("내일은 급식 정보가 없습니다.")

# ==============================
# 선택 날짜 급식 확인
# ==============================
st.markdown("---")
st.subheader("📆 원하는 날짜 급식 확인하기")
선택날짜 = st.date_input("날짜를 선택하세요", datetime.date.today())

if 선택날짜:
    날짜 = 선택날짜.strftime("%Y%m%d")
    st.write(f"선택한 날짜: {선택날짜.strftime('%Y-%m-%d')}")
    메뉴 = 급식_불러오기(날짜)
    if 메뉴:
        for 식사명, 식단, 칼로리 in 메뉴:
            with st.expander(f"🍽️ {식사명}", expanded=True):
                st.write(식단)
                st.info(f"🔥 칼로리: {칼로리}")
    else:
        st.error("선택한 날짜에는 급식 정보가 없습니다.")
import random
import streamlit as st

st.markdown("---")
st.subheader("🥎 급식 시간까지 기다리기 지루하다면?? 숫자 야구 게임 한 판 해요")

# 세션 상태 초기화
if "숫자야구_숫자" not in st.session_state:
    st.session_state.숫자야구_숫자 = random.sample(range(1,10), 4)  # 1~9, 중복 X
    st.session_state.숫자야구_시도 = 0
    st.session_state.숫자야구_결과 = []
    st.session_state.숫자야구_게임종료 = False

# 게임 입력
if not st.session_state.숫자야구_게임종료:
    입력값 = st.text_input("4자리 숫자를 입력하세요 (예: 5271)", max_chars=4, key="숫자야구_input")

    if st.button("확인"):
        # 입력 체크
        if len(입력값) != 4 or not 입력값.isdigit() or "0" in 입력값 or len(set(입력값)) != 4:
            st.warning("1~9 사이의 서로 다른 숫자 4자리로 입력해주세요.")
        else:
            st.session_state.숫자야구_시도 += 1
            guess = [int(d) for d in 입력값]
            strike = sum([guess[i] == st.session_state.숫자야구_숫자[i] for i in range(4)])
            ball = sum([g in st.session_state.숫자야구_숫자 for g in guess]) - strike
            # 결과 기록
            st.session_state.숫자야구_결과.append(f"{입력값} → {strike}S {ball}B")

            # 성공/실패 판단
            if strike == 4:
                st.session_state.숫자야구_게임종료 = True
            elif st.session_state.숫자야구_시도 >= 10:
                st.session_state.숫자야구_게임종료 = True

# 결과 항상 표시
st.markdown("### 🔢 시도 기록")
for r in st.session_state.숫자야구_결과:
    st.write(r)

# 성공/실패 메시지
if st.session_state.숫자야구_게임종료:
    if st.session_state.숫자야구_결과[-1].split("→")[1].strip() == "4S 0B":
        st.success(f"🎉 대단해요! {st.session_state.숫자야구_숫자}를 {st.session_state.숫자야구_시도}번만에 맞췄습니다!")
    else:
        st.error(f"💔 아쉽네요… 정답은 {st.session_state.숫자야구_숫자}였습니다.")

    if st.button("게임 다시하기"):
        st.session_state.숫자야구_숫자 = random.sample(range(1,10), 4)
        st.session_state.숫자야구_시도 = 0
        st.session_state.숫자야구_결과 = []
        st.session_state.숫자야구_게임종료 = False
