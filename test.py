import streamlit as st
import random

# --- 1. 전역 공유 저장소 설정 (모든 사용자가 공유) ---
# @st.cache_resource를 사용하면 서버가 켜져 있는 동안 모든 접속자가 이 객체를 공유합니다.
@st.cache_resource
def get_shared_db():
    return {} # { "PIN": ["로그1", "로그2"] }

shared_db = get_shared_db()

# --- 2. CSS 스타일 설정 ---
st.markdown("""
    <style>
    div.stButton > button {
        height: 100px !important;
        font-size: 20px !important;
        font-weight: bold !important;
        border-radius: 15px !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- 3. 개인 세션 상태 초기화 ---
if 'mode' not in st.session_state:
    st.session_state.mode = "SELECT"
if 'my_pin' not in st.session_state:
    st.session_state.my_pin = None
if 'linked_pin' not in st.session_state:
    st.session_state.linked_pin = None

# --- 4. 화면 함수들 ---

def home_screen():
    st.title("🏥 의료/건강 케어 서비스")
    st.subheader("사용자 모드를 선택해주세요")
    st.write("---")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("👵 어르신 모드", use_container_width=True):
            # 중복되지 않는 4자리 핀 생성
            pin = str(random.randint(1000, 9999))
            while pin in shared_db: # 혹시 모를 중복 방지
                pin = str(random.randint(1000, 9999))
            
            st.session_state.my_pin = pin
            shared_db[pin] = [] # 전역 DB에 즉시 등록
            st.session_state.mode = "ELDERLY"
            st.rerun()
            
    with col2:
        if st.button("👨‍⚕️ 보호자 모드", use_container_width=True):
            st.session_state.mode = "PROTECTOR"
            st.rerun()

def elderly_screen():
    st.title("👵 어르신 모드")
    pin = st.session_state.my_pin
    
    # [에러 방지] 세션은 유지되는데 서버가 재시작되어 DB에서 핀이 증발한 경우 대비
    if pin not in shared_db:
        shared_db[pin] = []

    st.success(f"보호자에게 알려줄 PIN 번호: **{pin}**")
    st.info("이 화면을 끄지 마세요. 화면을 끄면 연결이 끊길 수 있습니다.")
    st.write("---")
    
    st.subheader("알림 버튼")
    c1, c2, c3 = st.columns(3)
    
    # 버튼 클릭 시 KeyError 방지를 위해 핀 존재 여부 확인 후 append
    if c1.button("버튼 1", use_container_width=True):
        shared_db[pin].append("버튼 1이 눌렸습니다.")
        st.toast("신호 전송 완료!")
    if c2.button("버튼 2", use_container_width=True):
        shared_db[pin].append("버튼 2가 눌렸습니다.")
        st.toast("신호 전송 완료!")
    if c3.button("버튼 3", use_container_width=True):
        shared_db[pin].append("버튼 3이 눌렸습니다.")
        st.toast("신호 전송 완료!")

    if st.button("메인으로", use_container_width=True):
        st.session_state.mode = "SELECT"
        st.rerun()

def protector_screen():
    st.title("👨‍⚕️ 보호자 모드")
    
    if st.session_state.linked_pin is None:
        st.subheader("어르신 기기 연동")
        input_pin = st.text_input("어르신 화면의 PIN 4자리를 입력하세요.", max_chars=4)
        
        if st.button("연동하기", use_container_width=True):
            # 입력된 PIN이 shared_db에 실제로 있는지 확인
            if input_pin in shared_db:
                st.session_state.linked_pin = input_pin
                st.success(f"[{input_pin}]번 어르신과 연결되었습니다!")
                st.rerun()
            else:
                st.error("잘못된 PIN 번호입니다. 어르신 화면에 뜬 번호를 다시 확인해주세요.")
                # 디버깅용: 현재 DB에 등록된 핀 목록 출력 (실제 서비스에선 삭제)
                # st.write(f"현재 등록된 핀 목록: {list(shared_db.keys())}")
    
    else:
        linked_pin = st.session_state.linked_pin
        st.subheader(f"📊 [{linked_pin}]번 활동 모니터링")
        
        # [에러 방지] 연동된 핀의 데이터가 유효한지 확인
        if linked_pin in shared_db:
            logs = shared_db[linked_pin]
            if not logs:
                st.info("아직 수신된 알림이 없습니다.")
            else:
                for log in reversed(logs):
                    st.write(f"🔔 {log}")
        else:
            st.error("어르신과의 연결이 끊어졌습니다.")
            st.session_state.linked_pin = None

        st.write("---")
        if st.button("새로고침", use_container_width=True):
            st.rerun()
        if st.button("연동 해제", use_container_width=True):
            st.session_state.linked_pin = None
            st.rerun()

# --- 5. 실행 로직 ---
if st.session_state.mode == "SELECT":
    home_screen()
elif st.session_state.mode == "ELDERLY":
    elderly_screen()
elif st.session_state.mode == "PROTECTOR":
    protector_screen()
