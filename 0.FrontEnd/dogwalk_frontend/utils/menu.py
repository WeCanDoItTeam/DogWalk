import streamlit as st
import mysql.connector
from dbmanager import get_connection
from mysql.connector import ClientFlag
from streamlit.runtime.uploaded_file_manager import UploadedFile
import os
from datetime import datetime
from st_bridge import bridge, html
from PIL import Image, ImageOps
import io
import base64

def get_dogInfoList():
    """ 강아지의 모든정보 조회 """
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
        return []
    
    cursor = conn.cursor()

    try:
        print("세션 dog_id:", st.session_state.get('dog_id'))
        dog_id = st.session_state.get('dog_id')
        petInfo_sql = """
            SELECT 
                (CASE a.years WHEN 0 THEN CONCAT(a.months,'개월')
                            ELSE CONCAT(a.years,'년 ', a.months,'개월') END) AS age,
                (CASE WHEN a.is_neutered = '1' THEN '중성화' ELSE '중성화 안함' END) AS is_neutered,
                cc.code_nm AS breed,a.all_months,
                name, weight, img_path,
                gender,
                (case gender when 'Male' then '남아'
                else '여아' end) gender_nm
            FROM (
                SELECT 
                    TIMESTAMPDIFF(YEAR, birthdate, CURDATE()) AS years,
                    TIMESTAMPDIFF(MONTH, birthdate, CURDATE()) % 12 AS months,
                    TIMESTAMPDIFF(MONTH, birthdate, CURDATE()) AS all_months,
                    d.*
                FROM dogs d
            ) a
            LEFT JOIN comm_code cc ON a.breed = cc.code_id AND cc.code_cd = 'breed'
            WHERE dog_id = %s;

            SELECT 
                ROW_NUMBER() OVER () AS rn,
                cc.code_nm,
                vr.injection_date
            FROM vaccination_records vr
            LEFT JOIN comm_code cc ON vr.vaccine_id = cc.code_id AND cc.code_cd = 'vaccines'
            WHERE dog_id = %s
            ORDER BY cc.code_id;
        """
        results = cursor.execute(petInfo_sql, (dog_id, dog_id), multi=True)
        all_results = []
        for result in results:
            rows = result.fetchall()
            if rows:
                columns = result.column_names
                dict_rows = [dict(zip(columns, row)) for row in rows]
                all_results.append(dict_rows)

        final_result = {
            "petInfo": all_results[0][0] if len(all_results) > 0 and all_results[0] else {},
            "vaccinations": all_results[1] if len(all_results) > 1 else []
        }

        return final_result

    except Exception as e:
        print("오류:", e)
    except mysql.connector.Error as e:
        st.error(f"성격 특성 조회 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()

def save_image(uploaded_file: UploadedFile):
    new_name = f"assets/dog_{datetime.now().strftime('%Y%m%d_%H%M%S')}.webp"
    print(new_name)
    base_width=800
    ori_image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(ori_image)
    width, height = image.size
    print(width)
    if width > base_width :
        w_percent = base_width/image.size[0]
        height = int(float(image.size[1])*w_percent)
        width = base_width
        img_resized = image.resize((width, height), Image.LANCZOS) 
    webp_buffer = io.BytesIO()
    image.save(webp_buffer,format="WEBP", quality=80)
    webp_buffer.seek(0)
    print(new_name)
    with open(f"{new_name}","wb") as f:
        f.write(webp_buffer.getvalue())
    return new_name
# ---------------------------
# 이미지 Base64 변환
# ---------------------------
@st.cache_data(show_spinner=False)
def image_to_base64(image_path_or_bytes):
    if isinstance(image_path_or_bytes, bytes):
        b64_img = base64.b64encode(image_path_or_bytes).decode()
    else:
        with open(image_path_or_bytes, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode()
    return b64_img

def set_image_path(save_path, uploaded_file: UploadedFile):
    dog_id = st.session_state.get('dog_id')
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """update dogs set img_path=%s WHERE dog_id = %s""",
            (save_path,dog_id)
        )

        conn.commit()
        return save_path
    
    except mysql.connector.Error as e:
        st.error(f"데이터베이스 오류: {e}")
        conn.rollback() # 작업 취소
        return None
    except Exception as e:
        st.error(f"예상치 못한 오류: {e}")
        conn.rollback()
        return None
    finally:
        cursor.close()
        conn.close()

# ---------------------------
# 하단 고정 아이콘
# ---------------------------
def show_bottom_icons():
    return"""
        <style>
            .bottom-nav {
                position: fixed;
                bottom: 20px;
                left: 50%;
                transform: translateX(-50%);
                display: flex;
                gap: 40px;
                padding: 12px 25px;
                background: rgba(255, 255, 255, 0.85);
                backdrop-filter: blur(8px);
                border-radius: 20px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.15);
                z-index: 2147483647
            }

            .nav-btn {
                cursor: pointer;
                font-size: 28px;
                border: none;
                background: none;
                padding: 8px 10px;
                border-radius: 12px;
                transition: transform 0.15s ease, background 0.2s ease;
            }

            .nav-btn:hover {
                transform: scale(1.2);
                background: rgba(0, 0, 0, 0.07);
            }

            .nav-btn:active {
                transform: scale(0.9);
            }

            .nav-selected {
                background: rgba(0, 0, 0, 0.15);
                transform: scale(1.15);
            }
        </style>

        <div class="bottom-nav">
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'menu')">
                <img src="https://img.icons8.com/?size=96&id=16015&format=png" width="32" height="32" alt="Dog">
            </button>
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'dogtrail')">
                <img src="https://img.icons8.com/?size=96&id=gYAzXGGAG9WE&format=png" width="32" height="32" alt="dogtrail">
            </button>
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'map_poi')">
                <img src="https://img.icons8.com/?size=96&id=107436&format=png" width="32" height="32" alt="Place">
            </button>
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'chatbot')">
                <img src="https://img.icons8.com/?size=96&id=FBwHEMTPIsAn&format=png" width="32" height="32" alt="chatbot">
            </button>
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'logout')">
                <img src="https://img.icons8.com/?size=96&id=HqVUJDljsIvX&format=png" width="32" height="32" alt="logout">
            </button>
        </div>
        """

def change_page_button():
    if "last_bridge_value" not in st.session_state:
        st.session_state.last_bridge_value = None
    if "ignore_next_bridge" not in st.session_state:
        st.session_state.ignore_next_bridge = True

    # 브리지 이벤트 읽기
    incoming = bridge("my-bridge", default=None)

    # 1) ignore 플래그가 켜져있으면 → 이번 rerun에서는 bridge 값을 무시
    if st.session_state.ignore_next_bridge:
        incoming = None
        st.session_state.ignore_next_bridge = False  # 다음부터는 다시 정상 수신

    # 2) bridge에서 새 값이 들어온 경우
    if incoming is not None and incoming != st.session_state.last_bridge_value:
        st.session_state.ignore_next_bridge = True
        st.session_state.last_bridge_value = incoming
        
        if incoming == "menu" \
        or incoming == "dogtrail" \
        or incoming == "map_poi" \
        or incoming == "login" \
        or incoming == "chatbot":
            if incoming is not st.session_state.page:
                st.session_state.page = incoming
                st.rerun()
        elif incoming == "logout":
            st.session_state.clear()
            st.session_state.page = "login"
            st.rerun()
    html(show_bottom_icons(), key="bottom_nav") 
def set_btn_css():
    html(
        f"""
        <style>
        .stButton > button:first-child {{
         
            background: #27ae60 !important;
            color: white !important;
        }}
        .stButton > button:first-child:hover {{
            background: #2ecc71 !important;  /* 또는 원하는 hover 색상 */
            color: white !important;
            cursor: pointer;
        }}
      
        </style>
    """)
