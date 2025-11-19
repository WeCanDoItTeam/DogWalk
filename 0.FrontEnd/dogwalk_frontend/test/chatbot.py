# import streamlit as st
# from backend.main import api_chatbot
# import threading
# import time

# st.set_page_config(page_title="반려견 ChatBot", layout="wide")
# st.title("반려견 ChatBot")

# # 세션 고정
# SESSION_ID = "streamlit-session"

# if "chat_history" not in st.session_state:
#     st.session_state["chat_history"] = []  # (user, bot) 튜플

# # 이전 채팅 내역 출력
# for user_msg, bot_msg in st.session_state["chat_history"]:
#     st.chat_message("user").write(user_msg)
#     st.chat_message("assistant").write(bot_msg)

# # 사용자 입력
# if prompt_text := st.chat_input("질문을 입력하세요..."):
#     # 사용자 메시지 즉시 출력
#     st.chat_message("user").write(prompt_text)
    
#     # 세션 상태에 우선 저장 (답변은 빈 문자열)
#     st.session_state["chat_history"].append((prompt_text, ""))
    
#     placeholder = st.empty() # 로딩 placeholder

#     # 답변을 담을 dict (쓰레드 공유용)
#     response = {"answer": None}

#     # 백그라운드 LLM 호출 함수
#     def fetch_answer():
#         response["answer"] = api_chatbot(prompt_text)

#     # 쓰레드 시작
#     thread = threading.Thread(target=fetch_answer)
#     thread.start()

#     # 로딩 애니메이션
#     dots = ""
#     while thread.is_alive():
#         dots = "." * (int(time.time() * 2) % 3 + 1)  # 1~3개 점 반복
#         placeholder.markdown(f"⏳ 답변 생성 중{dots}")
#         time.sleep(0.3)  # 0.3초 간격으로 점 갱신

#     # 답변 도착 후 로딩 메시지 제거
#     placeholder.empty()
    
#     # 세션 상태 업데이트 (빈 문자열 -> 실제 답변)
#     st.session_state["chat_history"][-1] = (prompt_text, response["answer"])
    
#     # 답변 출력
#     st.chat_message("assistant").write(response["answer"])

import streamlit as st
from backend.main import api_chatbot
import threading
import time

st.set_page_config(page_title="반려견 ChatBot", layout="wide")
st.title("🐶 Dog-GPT 🐾")
st.text("반려견에 대해 궁금한 것을 알려주는 손 안의 수의사!")

SESSION_ID = "streamlit-session"

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# 이전 채팅 내역 출력
for user_msg, bot_msg in st.session_state["chat_history"]:
    # 사용자 메시지 (오른쪽 고정)
    st.markdown(f"""
        <div style="display:flex; justify-content:flex-end; margin:5px 0;">
            <div style="background-color:#DCF8C6; padding:10px; border-radius:10px; max-width:70%; display:flex; align-items:flex-start; justify-content:flex-end; position:relative;">
                <span>{user_msg}</span>
                <span style="margin-left:8px;">🧑‍💻</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # 챗봇 메시지 (좌측 상단에 아이콘 고정)
    st.markdown(f"""
        <div style="display:flex; justify-content:flex-start; margin:5px 0;">
            <div style="background-color:#F1F0F0; padding:15px 10px 10px 35px; border-radius:10px; max-width:70%; position:relative;">
                <span style="position:absolute; top:5px; left:5px;">🐶</span>
                <span>{bot_msg}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

# 사용자 입력
if prompt_text := st.chat_input("질문을 입력하세요..."):
    # 사용자 메시지 즉시 출력
    st.markdown(f"""
        <div style="display:flex; justify-content:flex-end; margin:5px 0;">
            <div style="background-color:#DCF8C6; padding:10px; border-radius:10px; max-width:70%; display:flex; align-items:flex-start; justify-content:flex-end; position:relative;">
                <span>{prompt_text}</span>
                <span style="margin-left:8px;">🧑‍💻</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 세션 상태에 우선 저장
    st.session_state["chat_history"].append((prompt_text, ""))

    placeholder = st.empty()
    response = {"answer": None}

    # LLM 호출 쓰레드
    def fetch_answer():
        response["answer"] = api_chatbot(prompt_text)

    thread = threading.Thread(target=fetch_answer)
    thread.start()

    # 로딩 애니메이션
    while thread.is_alive():
        dots = "." * (int(time.time() * 2) % 3 + 1)
        placeholder.markdown(f"""
            <div style="display:flex; justify-content:flex-start; margin:5px 0;">
                <div style="background-color:#F1F0F0; padding:15px 10px 10px 35px; border-radius:10px; max-width:70%; position:relative; font-style:italic; color:#999;">
                    <span style="position:absolute; top:5px; left:5px;">🐶</span>
                    <span>⏳ 답변 생성 중{dots}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
        time.sleep(0.3)

    placeholder.empty()

    # 답변 출력
    st.markdown(f"""
        <div style="display:flex; justify-content:flex-start; margin:5px 0;">
            <div style="background-color:#F1F0F0; padding:15px 10px 10px 35px; border-radius:10px; max-width:70%; position:relative;">
                <span style="position:absolute; top:5px; left:5px;">🐶</span>
                <span>{response['answer']}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 세션 상태 업데이트
    st.session_state["chat_history"][-1] = (prompt_text, response["answer"])


