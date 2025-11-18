import streamlit as st
from backend.main import api_chatbot

st.set_page_config(page_title="반려견 ChatBot", layout="wide")
st.title("반려견 ChatBot")

# 세션 고정
SESSION_ID = "streamlit-session"

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []  # (user, bot) 튜플

# 채팅 내역 출력
for user_msg, bot_msg in st.session_state["chat_history"]:
    st.chat_message("user").write(user_msg)
    st.chat_message("assistant").write(bot_msg)

# 사용자 입력
if prompt_text := st.chat_input("질문을 입력하세요..."):
    # **사용자 메시지 즉시 출력**
    st.chat_message("user").write(prompt_text)
    
    # 세션 상태에 우선 저장 (답변은 빈 문자열)
    st.session_state["chat_history"].append((prompt_text, ""))

    # LLM 호출 (답변 가져오기)
    answer = api_chatbot(prompt_text)

    # 세션 상태 업데이트 (빈 문자열 -> LLM 답변)
    st.session_state["chat_history"][-1] = (prompt_text, answer)

    # **LLM 답변 출력**
    st.chat_message("assistant").write(answer)
