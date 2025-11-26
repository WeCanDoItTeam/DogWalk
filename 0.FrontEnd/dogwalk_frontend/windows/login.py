import streamlit as st
from utils.login import *
# ===========================
# 2) 로그인 페이지 UI
# ===========================
def login_window():
    url= set_background()
    set_css(url)
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'dog_id' not in st.session_state: # Maria DB 접근을 위한 dog_id도 세션에 저장
        st.session_state.dog_id = None


    st.markdown('<div style="width: 150px;">', unsafe_allow_html=True)
    left, center ,right  = st.columns([1.2, 1, 1.2])
    with left:
        pass
    with center:
        # st.image("assets/logo_paw.png", width=65)  # 원하는 로고로 교체
        # st.markdown('<div class="login-title">로그인</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <link href="https://fonts.googleapis.com/css2?family=Single+Day&display=swap" rel="stylesheet">
            <div style="text-align:center; margin-top:20px;">
                <h1 style="font-family: 'Single Day', cursive; font-size:42px; margin:0;">
                    구마야 산책가자
                </h1>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown('<div class="login-sub">강아지와의 산책을 시작하세요</div>', unsafe_allow_html=True)

        # 아이디 입력
        user_id = st.text_input(label="필수*",placeholder="사용자 아이디", max_chars=MAX_LENGTH)

        # 비밀번호 입력
        user_passwd =st.text_input(label="필수*", placeholder="비밀번호", type="password",  max_chars=MAX_LENGTH)

        cen_col1, cen_col2 = st.columns([1, 1])
        placeholder = st.empty()
        with cen_col1:
            # 로그인 버튼
            if st.button("로그인하기", key="login_btn", type="primary"):
                if not user_id and not user_passwd : # ID나 비밀번호가 비어있는 경우
                    placeholder.error("아이디와 비밀번호를 모두 입력해주세요.")
                elif not user_id:
                    placeholder.error("아이디를 입력해주세요.")
                elif not user_passwd:
                    placeholder.error("비밀번호를 입력해주세요.")
                elif verify_user_credentials(user_id, user_passwd):
                    st.session_state.user_id = user_id
                    st.session_state.dog_id = call_dog_id(user_id)
                    st.session_state.logged_in = True
                    st.session_state.page = "menu"
                    st.rerun()
                else:
                    placeholder.error("아이디 또는 비밀번호가 잘못되었습니다.")  
            
        with cen_col2:
            st.markdown("<div style='text-align:right;'><a href='#'>비밀번호 찾기</a></div>", unsafe_allow_html=True)       
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("등록하지 않으셨나요?")
        with col2: 
            if st.button("계정을 만드세요!"):
                st.session_state.page = 'register_user'
    with right:
        pass
# 메인 실행
if __name__ == "__main__":
    login_window()