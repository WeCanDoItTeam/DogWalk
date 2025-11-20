import streamlit as st
import mysql.connector
from dbmanager import get_connection

# 사용자 인증 함수
def verify_user_credentials(user_id: str, user_passwd: str) -> bool:
    conn = get_connection() # DB 연결
    cursor = conn.cursor(dictionary=True) 
    # SQL 쿼리 동작 (사용자 아이디에 해당하는 해시된 비밀번호 조회) --> user_id가 %s에 대입
    cursor.execute("SELECT user_id FROM users WHERE user_id = %s AND user_passwd = %s", (user_id,user_passwd))
    result = cursor.fetchone() # {'user_id': 'user_id'} ==> 못 찾으면 None 반환
    # DB 연결 종료
    cursor.close()
    conn.close()
    
    return result is not None

def call_dog_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT dog_id from dogs WHERE user_id = %s",
                   (user_id,))
        result = cursor.fetchone()
        return result[0] if result else None
    except mysql.connector.Error as e:
        st.error(f"백신 이름 조회 중 오류가 발생했습니다: {e}")
        return []
    finally:
        cursor.close()
        conn.close()

def login_window():
    # 보더콜리 이미지와 LOGIN 글씨 표시 (이미지는 차후 수정 또는 배제 가능)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        st.image("assets/보더콜리.jpg", width=200)
        st.title("LOGIN")
    
    # 세션 상태가 초기화되지 않았으면 기본값 설정
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'dog_id' not in st.session_state: # Maria DB 접근을 위한 dog_id도 세션에 저장
        st.session_state.dog_id = None

    # 🔥 Form을 사용하여 Enter로 로그인 가능하도록 변경
    with st.form("login_form", clear_on_submit=False):
        user_id = st.text_input("아이디 입력", placeholder="사용자 아이디", label_visibility="hidden")
        user_passwd = st.text_input("비밀번호 입력", placeholder="비밀번호", type="password", label_visibility="hidden")

        submitted = st.form_submit_button("다음")  # 엔터키 입력도 이 버튼으로 연결됨
    
    # 차후 클릭할 수 있게 기능 추가 예정
    st.write("<b>비밀번호를 잊으셨나요?</b>", unsafe_allow_html=True)

    if submitted:  # Enter 또는 '다음' 버튼 누름
        if not user_id or not user_passwd:
            st.error("아이디와 비밀번호를 모두 입력해주세요.")
        elif verify_user_credentials(user_id, user_passwd):
            st.session_state.user_id = user_id
            st.session_state.dog_id = call_dog_id(user_id)
            st.session_state.logged_in = True
            st.session_state.page = "dogtrail"
            st.rerun()
        else:
            st.error("아이디 또는 비밀번호가 잘못되었습니다.")
    
    # "계정을 만드세요!" 버튼 클릭시 register_user 화면으로
    col1, col2 = st.columns(2)
    with col1:
        st.write("등록하지 않으셨나요?")
    with col2: 
        if st.button("계정을 만드세요!"):
            st.session_state.page = 'register_user'