import mysql.connector
from dbmanager import get_connection
from st_bridge import bridge, html
import base64
import streamlit as st

# 사용자 인증 함수
def verify_user_credentials(user_id: str, user_passwd: str) -> bool:
    conn = get_connection() # DB 연결
    cursor = conn.cursor(dictionary=True) 
    try:
        # SQL 쿼리 동작 (사용자 아이디에 해당하는 해시된 비밀번호 조회) --> user_id가 %s에 대입
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s AND user_passwd = %s", (user_id,user_passwd))
        result = cursor.fetchone() # {'user_id': 'user_id'} ==> 못 찾으면 None 반환
        return result is not None
    except  mysql.connector.connect as e:
        return False
    finally:    
        cursor.close()
        conn.close()
    
def call_dog_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT dog_id from dogs WHERE user_id = %s",
                   (user_id,))
        result = cursor.fetchone()
        return result[0] if result else None
    except mysql.connector.Error as e:
        return False
    finally:
        cursor.close()
        conn.close()

@st.cache_data(show_spinner=False)
def set_background():
    with open("assets/hero-poodles-illustrator2.webp", "rb") as img_file:
        b64_str = base64.b64encode(img_file.read()).decode()
        BACKGROUND_IMAGE_URL =  f"data:image/webp;base64,{b64_str}"
        return BACKGROUND_IMAGE_URL
def set_css(BACKGROUND_IMAGE_URL):
    html(
        f"""
        <style>
        .stApp > div:first-child {{
            position: relative;
            z-index: 0;
        }}
        .stApp > div:first-child::before {{
            content: "";
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background-image: url({BACKGROUND_IMAGE_URL});
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
            opacity: 0.3;
            z-index: -1;
            pointer-events: none;
        }}
        /* 입력창 아이콘 정렬 */
        .input-icon {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

       
        .login-title {{
            font-size: 28px;
            font-weight: 800;
            text-align: center;
            margin-top: 10px;
            margin-bottom: 8px;
        }}

        .login-sub {{
            text-align: center;
            margin-bottom: 35px;
            color: #666;
            font-size: 14px;
        }}

        .stButton > button:first-child {{
            width: 100%;
            height: 35px;
            padding: 13px;
            border-radius: 8px;
            background: #27ae60 !important;
            color: white !important;
            font-size: 16px;
            font-weight: 600;
            border: none;
        }}
        .stButton > button:first-child:hover {{
            background: #2ecc71 !important;  /* 또는 원하는 hover 색상 */
            color: white !important;
            cursor: pointer;
        }}
      
        </style>
    """)
