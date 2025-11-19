import streamlit as st
from st_bridge import bridge, html


def aaa():
    ignore_next_bridge = True

    # 브리지 이벤트 읽기
    incoming = bridge("my-bridge", default=None)

    if incoming is not None and ignore_next_bridge:
        ignore_next_bridge = False

        print(f"JS에서 새 이벤트 도착 → {incoming}")
        if incoming == "map_poi":
            st.session_state.page = "map_poi"
        elif incoming == "chatbot":
            st.session_state.page = "chatbot"
        print("rerun!!")
        st.rerun()

    html("""
        <style>
            .bottom-icons {
                position: fixed;
                bottom: 20px;
                left: 50%;
                transform: translateX(-50%);
                display: flex;
                gap: 30px;
                justify-content: center;
                align-items: center;
                z-index: 9999;
            }
            .bottom-icons span {
                cursor: pointer;
                font-size: 28px;
            }
        </style>
        <div class="bottom-icons">
            <button onClick="window.top.stBridges.send('my-bridge', 'map_poi')">🐦</button>
            <button onClick="window.top.stBridges.send('my-bridge', 'chatbot')">🐶</button>
        </div>
    """)

aaa()