import streamlit as st
from PIL import Image
import os
import streamlit.components.v1 as components
from utils.menu import *# get_dogInfoList, set_image_path, show_bottom_icons
from backend.func import dataclass
from backend.llm_feed import DogInfoData,feed_recommend
# from login_copy import image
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
        html += f"<tr><td style='background-color: #007bff1f;font-weight: bold;'>{title}</td><td>{value}</td></tr>"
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
                <th style="background-color: #007bff1f">순번</th>
                <th style="background-color: #007bff1f">백신명</th>
                <th style="background-color: #007bff1f">접종일</th>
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
def AI_recommend_snack(petInfo):
    dataInfo = DogInfoData(
        age=int(petInfo.get("all_months")),
        breed= str(petInfo.get("breed")),
        gender= str(petInfo.get("gender")),
        weight= float(petInfo.get("weight")))
    
    data = feed_recommend(dataInfo)

    # 추천 사료 / 간식 리스트 준비
    arFeed = [feed for feed in data.feeds]
    arSnack = [snack for snack in data.snacks]

    print(arFeed)

    # HTML 테이블 시작
    html = """
    <h3>🐾 AI추천 간식</h3>
    <table border="1" cellspacing="0" cellpadding="5">
        <thead>
            <tr>
                <th style="background-color: #007bff1f">추천사료</th>
                <th style="background-color: #007bff1f">추천간식</th>
            </tr>
        </thead>
        <tbody>
    """

    # 각 row 추가
    for feed_item, snack_item in zip(arFeed, arSnack):
        html += f"""
            <tr>
                <td type="vertical-align: top;">
                    <strong>{feed_item.title}</strong><br>
                    <div style="text-align:left">{feed_item.description}</div>
                </td>
                <td type="vertical-align: top;">
                    <strong>{snack_item.title}</strong><br>
                    <div style="text-align:left">{snack_item.description}</div>
                </td>
            </tr>
        """

    # 테이블 닫기
    html += """
        </tbody>
    </table>
    """
    return html
# ---------------------------
# UI 작성
# ---------------------------
def write_UI(petData):
    petInfo = petData["petInfo"]
    vaccins = petData["vaccinations"]
    image_path = petInfo.get("img_path", "")

    if not image_path or not os.path.exists(image_path):
        image_path = "assets/dog_logo.png"
    
        # 파일 업로더 (숨김)
    uploaded_file = st.file_uploader("이미지 업로드", type=["jpg","jpeg","png"], key="fileUploader", label_visibility="hidden")
    if uploaded_file:
        image_path = save_image(uploaded_file)
        set_image_path(image_path,uploaded_file)

    # 표시할 이미지 결정
    img_bytes =  open(image_path, "rb").read()
    b64_img = image_to_base64(img_bytes)
   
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
                border: 2px solid #08376970;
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
    </body>
    </html>
    """
    container = st.empty()
    container.html(html + show_bottom_icons())

    if "recommend_snack" not in st.session_state:
        st.session_state.recommend_snack = None

    if st.session_state.recommend_snack is None:
        st.session_state.recommend_snack = AI_recommend_snack(petInfo)

    update_html = html + st.session_state.recommend_snack
    container.html(update_html)


# ---------------------------
# 메인 실행
# ---------------------------
def menu_window():
    st.set_page_config(layout="wide")
    set_btn_css()

    if st.session_state.get("is_mobile", True): 
        c1, c2 = st.columns(2)
        with c1:
            if st.button("정보변경", use_container_width=True):
                st.session_state.page = 'update_dog'
                st.rerun()
        with c2:
            if st.button("미용등록", use_container_width=True):
                st.session_state.page = 'list_grooming'
                st.rerun()
        
        c3, c4 = st.columns(2)
        with c4:
            if st.button("로그아웃", use_container_width=True):
                st.session_state.clear()
                st.session_state.page = 'login'
                st.rerun()
    else:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("정보변경"):
                st.session_state.page = 'update_dog'
                st.rerun()

        with col2:
            if st.button("미용등록"):
                st.session_state.page = 'list_grooming'
                st.rerun()

        with col4:
            if st.button("로그아웃"):
                st.session_state.clear()
                st.session_state.page = 'login'
                st.rerun()

    st.title("🐶 강아지정보조회")
    petData = get_dogInfoList()
    # print(petData)
    write_UI(petData)
if __name__ == "__main__":
    menu_window()
