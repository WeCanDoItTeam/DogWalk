import streamlit as st
from PIL import Image
import base64
import os
import streamlit.components.v1 as components
from utils.menu import get_dogInfoList, set_image_path
# ---------------------------
# 하단 고정 아이콘
# ---------------------------
def show_bottom_icons():
    clicked = components.html(
        """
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
            text-decoration: none;
            color: #666;
            font-size: 28px;
            transition: color 0.2s;
        }
        .bottom-icons span:hover { color: #4CAF50; }
        </style>

        <div class="bottom-icons">
            <span onclick="sendToStreamlit('github')">🐙</span>
            <span onclick="sendToStreamlit('map_poi')">🐦</span>
            <span onclick="sendToStreamlit('idea')">💡</span>
        </div>

        <script>
        function sendToStreamlit(value) {
            // Streamlit 프런트엔드의 이벤트 리스너로 메시지 전달
            const streamlitMessage = { type: 'streamlit:sendValue', value: value };
            window.parent.postMessage(streamlitMessage, '*');
        }
        </script>
        """,
        height=100,
    )
    # Streamlit에서 JavaScript message 받기
    message = st.session_state.get("_js_message")

    # JS에서 값을 전달하면 이 부분이 실행됨
    if message == "map_poi":
        st.session_state.page = "map_poi"
        st.rerun()
    elif message == "github":
        st.session_state.page = "github"
        st.rerun()
    elif message == "idea":
        st.session_state.page = "idea"
        st.rerun()

# ---------------------------
# 강아지 정보 테이블
# ---------------------------
def build_pet_info_table(petInfo: dict) -> str:
    rows = [
        ("이름", petInfo.get("name", "")),
        ("나이", petInfo.get("age", "")),
        ("견종", petInfo.get("breed", "")),
        ("성별", petInfo.get("gender", "")),
        ("몸무게", petInfo.get("weight", "")),
        ("중성화 여부", petInfo.get("is_neutered", "")),
    ]
    html = "<h3>🐕 강아지 정보</h3><table>"
    for title, value in rows:
        html += f"<tr><td>{title}</td><td>{value}</td></tr>"
    html += "</table>"
    return html

# ---------------------------
# 백신 정보 테이블
# ---------------------------
def build_vaccine_table(vaccins: list) -> str:
    html = """
        <h3>💉 백신 정보</h3>
        <table>
            <tr>
                <th>순번</th>
                <th>백신명</th>
                <th>접종일</th>
            </tr>
    """
    for v in vaccins:
        html += f"""
            <tr>
                <td>{v.get("rn","")}</td>
                <td>{v.get("code_nm","")}</td>
                <td>{v.get("injection_date","")}</td>
            </tr>
        """
    html += "</table>"
    return html
# ---------------------------
# AI 추천 간식 정보 테이블
# ---------------------------
def AI_recommend_snack():
    html = """
        <h3>🐾 AI추천 간식</h3>
        <table>
            <tr>
                <th>순번</th>
                <th>추천사료</th>
                <th>추천간식</th>
            </tr>
    """
    html += "</table>"
    return html
# ---------------------------
# 이미지 Base64 변환
# ---------------------------
def image_to_base64(image_path_or_bytes):
    if isinstance(image_path_or_bytes, bytes):
        b64_img = base64.b64encode(image_path_or_bytes).decode()
    else:
        with open(image_path_or_bytes, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode()
    return b64_img

# ---------------------------
# UI 작성
# ---------------------------
def write_UI(petData):
    petInfo = petData["petInfo"]
    vaccins = petData["vaccinations"]
    image_path = petInfo.get("img_path", "")
    b64_img=""
    if not image_path:
        image_path = "assets/dog_logo.png"

    print("이미지 경로:", image_path)
    # 파일 업로더 (숨김)
    uploaded_file = st.file_uploader("이미지 업로드", type=["jpg","jpeg","png"], key="fileUploader", label_visibility="hidden")
    if uploaded_file:
        image_path = set_image_path(uploaded_file)

    # 표시할 이미지 결정
    img_bytes =  open(image_path, "rb").read()
    b64_img = image_to_base64(img_bytes)


    # if uploaded_file:
    #     b64_img = uploaded_file.read()
    #     print("업로드된 파일:", uploaded_file.name)

    # # 표시할 이미지 결정
    # img_bytes = b64_img or open(image_path, "rb").read()
    # if b64_img:
    #     print(uploaded_file)
    #     set_image_path(uploaded_file)
    #     print("이미지 저장 완료")
    # b64_img = image_to_base64(img_bytes)
    

    # HTML 조립
    html = f"""
    <html>
    <head>
        <style>
            table {{
                border-collapse: collapse;
                width: 100%;
                margin-top: 15px;
            }}
            th, td {{
                border: 1px solid #000;
                padding: 10px;
                text-align: center;
            }}
            h3 {{ margin-top: 20px; }}
            .circle-image {{
                width: 150px;
                height: 150px;
                object-fit: cover;
                border-radius: 50%;
                border: 2px solid #444;
                display: block;
                margin: 0 auto;
                cursor: pointer;
            }}
            div.stFileUploader > label {{
                font-size: 20px;        /* 글자 크기 */
                height: 20px;           /* 버튼 높이 */
                width: 30px;           /* 버튼 너비 */
                line-height: 60px;      /* 텍스트 세로 정렬 */
            }}
            div.stFileUploader > label > input {{
                height: 60px;
                width: 100px;
            }}

        </style>
    </head>
    <body>
        <!-- 이미지 클릭 -->
        <label for="fileUploader">
            <img src="data:image/jpeg;base64,{b64_img}" class="circle-image" title="클릭하면 이미지 변경"/>
        </label>

        <!-- 강아지 정보 -->
        {build_pet_info_table(petInfo)}

        <!-- 백신 정보 -->
        {build_vaccine_table(vaccins)}

        <!-- AI추천 간식 정보 -->
        {AI_recommend_snack()}
    </body>
    </html>
    """
    components.html(html, height=1200, scrolling=True)
    show_bottom_icons()

# ---------------------------
# 메인 실행
# ---------------------------
def menu_window():
    if st.button("정보변경"):
        st.session_state.page = 'update_dog'
        st.rerun()
    st.title("🐶 강아지정보조회")
    petData = get_dogInfoList()
    # print(petData)
    write_UI(petData)

if __name__ == "__main__":
    menu_window()
