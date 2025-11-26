import streamlit as st
from dbmanager import get_connection
from utils.login import MAX_LENGTH, PASSWORD_REGEX

import re # 정규 표현식 사용을 위해 re 모듈을 추가합니다.

# [추가] 아이디 허용 문자 정의 (영문 대소문자 & 숫자 만 허용)
ID_REGEX = re.compile(r'^[a-zA-Z0-9]+$') 

def register_new_user(user_id: str, user_passwd: str) -> bool:
    try:
        conn = get_connection() # DB 연결
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
        if cursor.fetchone():
            st.error("이미 존재하는 아이디입니다.")
            cursor.close()
            conn.close()
            return False
        cursor.execute("INSERT INTO users (user_id, user_passwd) VALUES (%s, %s)",
                       (user_id, user_passwd))
        conn.commit() # DB에 저장
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        st.error(f"회원가입 중 오류가 발생했습니다. {str(e)}")
        return False

def register_user_window():
    st.title("회원가입")
    
    # 세션 상태에서 임시 사용자 ID를 저장할 공간 확보
    # 강아지 정보까지 받고 user_id가 생성되게 구현
    if 'temp_user_id' not in st.session_state:
        st.session_state.temp_user_id = None

 # 이메일 입력
    new_user_id = st.text_input(label="필수*", placeholder=f"아이디 (최대 {MAX_LENGTH}자, 영문 및 숫자)", max_chars=MAX_LENGTH)
    new_user_passwd = st.text_input(label="필수*", placeholder=f"비밀번호 (최대 {MAX_LENGTH}자, 영문/숫자/$,%,*만 가능)", type="password", max_chars=MAX_LENGTH)
    confirm_passwd = st.text_input(label="필수*", placeholder="비밀번호 확인", type="password", max_chars=MAX_LENGTH) # 비밀번호 확인도 동일한 길이 제한 적용
   
    # new_user_id = st.text_input(label="필수*", placeholder="아이디")
    # new_user_passwd = st.text_input(label="필수*", placeholder="비밀번호", type="password")
    # confirm_passwd = st.text_input(label="필수*", placeholder="비밀번호 확인", type="password")

    if st.button("다음", key="final_user_register"):

         # 1. 빈 값 확인
        if not new_user_id or not new_user_passwd or not confirm_passwd:
            st.error("모든 필수 입력 항목을 채워주세요.")
            return

        # 2. ID/Password 길이 검사 (MAX_LENGTH = 20 사용)
        if len(new_user_id) > MAX_LENGTH:
             st.error(f"🚨 아이디는 최대 {MAX_LENGTH}자까지만 허용됩니다. (현재: {len(new_user_id)}자)")
             return
        
        # 아이디 문자 제한 검사 (영문 대소문자만 허용)
        if not ID_REGEX.match(new_user_id):
            st.error("📛 아이디는 영문 대소문자만 포함해야 합니다.")
            return
        
        if len(new_user_passwd) > MAX_LENGTH:
             st.error(f"🚨 비밀번호는 최대 {MAX_LENGTH}자까지만 허용됩니다. (현재: {len(new_user_passwd)}자)")
             return

        # 3. 비밀번호 문자 제한 검사 (PASSWORD_REGEX 사용)
        if not PASSWORD_REGEX.match(new_user_passwd):
            st.error("🔒 비밀번호는 영문(대소문자), 숫자, 그리고 특수문자 ($, %, *)만 포함해야 합니다.")
            return

        # 4. 비밀번호 일치 확인
        if new_user_passwd != confirm_passwd:
            st.error("비밀번호가 일치하지 않습니다.")
            return
            
        # 5. 모든 유효성 검사 통과 후 등록 시도
        if register_new_user(new_user_id, new_user_passwd):
            # 사용자 등록 성공 후, 강아지 등록 창으로 넘어가기 위해 세션에 ID 저장
            st.session_state.temp_user_id = new_user_id
            st.session_state.page = 'register_dog' # 3. 성공 시 "강아지 정보등록" window로 전환
            st.rerun()
            
        # if not new_user_id or not new_user_passwd:
        #     st.error("아이디와 비밀번호를 입력해주세요.")
        # elif len(new_user_id) > 20 or len(new_user_passwd) > 20:
        #     st.error("아이디와 비밀번호는 20자 이내로 입력해야 합니다.")
        # elif new_user_passwd != confirm_passwd:
        #     st.error("비밀번호가 일치하지 않습니다.")
        # else:
        #     if register_new_user(new_user_id, new_user_passwd):
        #         # 사용자 등록 성공 후, 강아지 등록 창으로 넘어가기 위해 세션에 ID 저장
        #         st.session_state.temp_user_id = new_user_id
        #         st.session_state.page = 'register_dog' # 3. 성공 시 "강아지 정보등록" window로 전환
        #         st.rerun()
            
    if st.button("뒤로가기", key="back_to_login_from_register"):
        st.session_state.page = 'login'
        st.rerun()
