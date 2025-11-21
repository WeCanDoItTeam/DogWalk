import streamlit as st
from backend.main import api_chatbot
import threading
import time
from streamlit import _bottom 
from utils.menu import show_bottom_icons
from utils.menu import get_dogInfoList

def chatbot_window() :
    st.set_page_config(page_title="반려견 ChatBot", layout="wide")
    st.markdown("""
        <style>
            .sticky-header {
                position: fixed;
                top: 0;
                z-index: 1000;
                width: 100vw; 
                background-color: white;
                padding: 40px 0 10px 0; 
                border-bottom: 1px solid #ddd; /* 경계선 */
            }
            .content-area {
                padding-top: 80px;
            }
        </style>
    """, unsafe_allow_html=True)

    # 상단 고정 영역
    st.markdown("""
    <div class="sticky-header">
        <h1>🐶 Dog-GPT 🐾</h1>
        <p>반려견에 대해 궁금한 것을 알려주는 손 안의 수의사!</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="content-area">', unsafe_allow_html=True)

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
            <script>
                const chatBox = document.getElementById("chat-box");
                if (chatBox) {{
                    chatBox.scrollTop = chatBox.scrollHeight;
                }}
            </script>
        """, unsafe_allow_html=True)

        # 세션 상태에 우선 저장
        st.session_state["chat_history"].append((prompt_text, ""))

        placeholder = st.empty()
        response = {"answer": None}

        dogData = get_dogInfoList()
        doginfo = dogData["petInfo"]
        doginfo["weight"] = float(doginfo["weight"])
        
        # LLM 호출 쓰레드
        def fetch_answer():
            response["answer"] = api_chatbot(prompt_text,doginfo)

        thread = threading.Thread(target=fetch_answer)
        thread.start()

        # 로딩 애니메이션
        while thread.is_alive():
            dots = "." * (int(time.time() * 2) % 3 + 1)
            placeholder.markdown(f"""
                <div style="display:flex; justify-content:flex-start; margin:5px 0;">
                    <div style="background-color:#F1F0F0; padding:15px 10px 10px 35px; border-radius:10px; max-width:70%; position:relative; font-style:italic; color:#999; z-index: 1;">
                        <span style="position:absolute; top:5px; left:5px;">🐶</span>
                        <span>⏳ 답변 생성 중{dots}</span>
                    </div>
                </div>
                {show_bottom_icons()}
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

    with _bottom:
        st.markdown("<div style='margin: 60px;'></div>", unsafe_allow_html=True)

