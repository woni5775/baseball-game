import streamlit as st
import random

# 페이지 설정 (와이드 모드, 타이틀 아이콘 설정)
st.set_page_config(page_title="독립시행 야구게임", page_icon="⚾", layout="wide")

# -------------------------------------------------------------------------
# 🖼️ 보내주신 야구 일러스트 배경화면 적용 및 가독성 최적화
# -------------------------------------------------------------------------
background_image_url = "https://cdn.newsian.co.kr/news/photo/202601/84995_76370_5245.jpg"

st.markdown(
    f"""
    <style>
    /* 전체 배경화면 설정 (글자가 잘 보이도록 하얀색 반투명 레이어를 위에 겹칩니다) */
    .stApp {{
        background-image: linear-gradient(rgba(255, 255, 255, 0.8), rgba(255, 255, 255, 0.8)), url("{background_image_url}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    
    /* 사이드바 배경 투명도 및 디자인 */
    [data-testid="stSidebar"] {{
        background-color: rgba(240, 242, 246, 0.9) !important;
    }}
    
    /* 카드 컨테이너(테두리 박스) 내부를 하얀색 반투명으로 만들어 배경과 글씨를 분리 */
    div[data-testid="stVerticalBlock"] > div[style*="border"] {{
        background-color: rgba(255, 255, 255, 0.9) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05) !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# -------------------------------------------------------------------------
# 1. 데이터 초기화
# -------------------------------------------------------------------------
if "scores" not in st.session_state:
    st.session_state.scores = [0, 0, 0, 0]

if "current_team" not in st.session_state:
    st.session_state.current_team = 1

if "outs" not in st.session_state:
    st.session_state.outs = 0

if "base1" not in st.session_state:
    st.session_state.base1 = False
if "base2" not in st.session_state:
    st.session_state.base2 = False
if "base3" not in st.session_state:
    st.session_state.base3 = False

if "inning" not in st.session_state:
    st.session_state.inning = 1

if "game_over" not in st.session_state:
    st.session_state.game_over = False

team_idx = st.session_state.current_team - 1

# -------------------------------------------------------------------------
# 2. 6인의 투수 데이터 설정
# -------------------------------------------------------------------------
pitchers = {
    "🔥 파이어볼러 (강속구 투수)": {
        "desc": "강력한 구위로 삼진(40%)을 잘 잡지만, 맞으면 홈런(10%)이 될 확률이 높습니다.",
        "outcomes": ["안타", "2루타", "3루타", "홈런", "볼넷", "삼진", "뜬공", "땅볼"],
        "weights":  [15,     5,      2,      10,     8,     40,    10,    10]
    },
    "📉 싱커볼러 (땅볼 유도마)": {
        "desc": "장타를 거의 안 맞습니다(홈런 1%). 대신 공이 낮게 깔려 땅볼 아웃(45%) 확률이 매우 높습니다.",
        "outcomes": ["안타", "2루타", "3루타", "홈런", "볼넷", "삼진", "뜬공", "땅볼"],
        "weights":  [18,     4,      0,      1,      12,    10,    10,    45]
    },
    "🎲 제구불안 똥볼러 (도아니면 모)": {
        "desc": "스트라이크를 못 던져서 볼넷(35%)을 퍼주거나, 들이받다 홈런(15%)을 맞지만 의외로 안타는 적게 맞습니다.",
        "outcomes": ["안타", "2루타", "3루타", "홈런", "볼넷", "삼진", "뜬공", "땅볼"],
        "weights":  [10,     3,      0,      15,     35,    17,    10,    10]
    },
    "🛸 베테랑 너클볼러 (마구 투수)": {
        "desc": "공이 어디로 튈지 모릅니다! 뜬공 아웃(40%)이 많거나, 뽀록 안타(25%)를 자주 허용합니다.",
        "outcomes": ["안타", "2루타", "3루타", "홈런", "볼넷", "삼진", "뜬공", "땅볼"],
        "weights":  [25,     5,      2,      3,      10,    5,     40,    10]
    },
    "🏹 제구의 달인 (컴퓨터 서브)": {
        "desc": "볼넷(2%)을 절대 안 줍니다! 정면 승부를 하기 때문에 안타(30%)나 장타를 맞을 확률이 다소 높습니다.",
        "outcomes": ["안타", "2루타", "3루타", "홈런", "볼넷", "삼진", "뜬공", "땅볼"],
        "weights":  [30,     8,      3,      5,      2,     20,    16,    16]
    },
    "🃏 의문의 왼손 신인 (지옥에서 온 좌완)": {
        "desc": "삼진(30%) 아니면 안타(30%)! 극단적인 모 아니면 도 스타일의 신인 투수입니다.",
        "outcomes": ["안타", "2루타", "3루타", "홈런", "볼넷", "삼진", "뜬공", "땅볼"],
        "weights":  [30,     5,      1,      4,      10,    30,    10,    10]
    }
}

# -------------------------------------------------------------------------
# 3. 게임 종료 판정 (9회 종료 시)
# -------------------------------------------------------------------------
if st.session_state.inning > 9:
    st.session_state.game_over = True

if st.session_state.game_over:
    st.balloons()
    st.title("🏆 게임 종료! 최종 결과")
    max_score = max(st.session_state.scores)
    winners = [f"{i+1}조" for i, score in enumerate(st.session_state.scores) if score == max_score]
    
    for i in range(4):
        st.write(f"📊 {i+1}조 : {st.session_state.scores[i]}점")
    st.write("----------------------")
    st.success(f"🎉 축하합니다! 최종 우승: {', '.join(winners)} ({max_score}점)")
    
    if st.button("🔄 게임 다시 시작하기"):
        st.session_state.clear()
        st.rerun()
    st.stop()

# -------------------------------------------------------------------------
# 4. 사이드바 실시간 전체 스코어보드 배치
# -------------------------------------------------------------------------
with st.sidebar:
    st.title("📊 경기 스코어보드")
    st.write(f"🏟️ **현재 이닝** : {st.session_state.inning}회 / 9회")
    st.markdown("---")
    for i in range(4):
        if i == team_idx:
            st.info(f"👉 **{i+1}조 (공격중) : {st.session_state.scores[i]}점**")
        else:
            st.write(f"⚪ {i+1}조 : {st.session_state.scores[i]}점")
    st.markdown("---")
    if st.button("🔄 전체 초기화"):
        st.session_state.clear()
        st.rerun()

# -------------------------------------------------------------------------
# 5. 메인 본문 화면 (전광판 컨셉 스타일)
# -------------------------------------------------------------------------
st.title("⚾ 대규모 독립시행 야구 배틀")
st.write("상대할 투수의 확률을 분석하고 전략적으로 타격하세요!")

left_col, right_col = st.columns([1.2, 1])

with left_col:
    # 1. 투수 선택 카드 박스
    with st.container(border=True):
        st.subheader("🎯 상대 투수 대진표")
        selected_pitcher = st.selectbox(
            f"현재 타석: {st.session_state.current_team}조 ➡️ 어떤 투수를 상대하시겠습니까?",
            list(pitchers.keys())
        )
        st.info(f"💡 **투수 성향 및 가중치 정보**\n\n {pitchers[selected_pitcher]['desc']}")

    st.write("") 
    
    # 2. 타격 버튼 배치
    st.subheader("🔥 타석 플레이")
    if st.button("⚾ 깡! 타격하기", use_container_width=True, type="primary"):
        pitcher_data = pitchers[selected_pitcher]
        result = random.choices(
            pitcher_data["outcomes"],
            weights=pitcher_data["weights"],
            k=1
        )[0]
        
        st.toast(f"⚾ 타격 결과: {result}!", icon="🎯")
        st.session_state.last_result = result

        # --- 야구 득점 및 진루 로직 ---
        if result == "홈런":
            runs = 1 + int(st.session_state.base1) + int(st.session_state.base2) + int(st.session_state.base3)
            st.session_state.scores[team_idx] += runs
            st.balloons()
            st.session_state.base1 = st.session_state.base2 = st.session_state.base3 = False

        elif result == "안타":
            if st.session_state.base3:
                st.session_state.scores[team_idx] += 1
            st.session_state.base3 = st.session_state.base2
            st.session_state.base2 = st.session_state.base1
            st.session_state.base1 = True

        elif result == "2루타":
            runs = int(st.session_state.base2) + int(st.session_state.base3)
            st.session_state.scores[team_idx] += runs
            st.session_state.base3 = st.session_state.base1
            st.session_state.base2 = True
            st.session_state.base1 = False

        elif result == "3루타":
            runs = int(st.session_state.base1) + int(st.session_state.base2) + int(st.session_state.base3)
            st.session_state.scores[team_idx] += runs
            st.session_state.base3 = True
            st.session_state.base2 = False
            st.session_state.base1 = False

        elif result == "볼넷":
            if st.session_state.base1 and st.session_state.base2 and st.session_state.base3:
                st.session_state.scores[team_idx] += 1
            elif st.session_state.base1 and st.session_state.base2:
                st.session_state.base3 = True
            elif st.session_state.base1:
                st.session_state.base2 = True
            st.session_state.push_b1 = True
            st.session_state.base1 = True

        elif result in ["삼진", "뜬공", "땅볼"]:
            st.session_state.outs += 1

        # --- 3아웃 교대 ---
        if st.session_state.outs >= 3:
            st.error(f"🚨 3아웃! {st.session_state.current_team}조 이닝이 종료됩니다.")
            st.session_state.current_team += 1
            if st.session_state.current_team > 4:
                st.session_state.current_team = 1
                st.session_state.inning += 1
            
            st.session_state.outs = 0
            st.session_state.base1 = False
            st.session_state.base2 = False
            st.session_state.base3 = False

        st.rerun()

    # 직전 결과 강조
    if "last_result" in st.session_state:
        st.markdown(f"### 📢 직전 타석 결과 : ` {st.session_state.last_result} `")

with right_col:
    # 실시간 구장 상황 전광판
    with st.container(border=True):
        st.subheader("🏟️ 전광판 상황판")
        
        c1, c2 = st.columns(2)
        c1.metric(label="현재 공격", value=f"{st.session_state.current_team}조")
        
        out_emojis = "🔴" * st.session_state.outs + "⚪" * (3 - st.session_state.outs)
        c2.metric(label="아웃 카운트", value=out_emojis)
        
        st.markdown("---")
        
        st.markdown("#### 🏃 주자가 위치한 베이스")
        st.write(f"**[ 2루 ]** &nbsp;&nbsp;&nbsp;&nbsp; {'🟩 주자있음' if st.session_state.base2 else '⬛ 비어있음'}")
        st.write(f"**[ 3루 ]** {'🟩' if st.session_state.base3 else '⬛'} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; {'🟩' if st.session_state.base1 else '⬛'} **[ 1루 ]**")