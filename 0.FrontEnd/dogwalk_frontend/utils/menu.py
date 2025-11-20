import streamlit as st
import mysql.connector
from dbmanager import get_connection
from mysql.connector import ClientFlag
from streamlit.runtime.uploaded_file_manager import UploadedFile
import os
import base64
from datetime import datetime
from st_bridge import bridge, html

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
                (case gender when 'Male' then '0'
                else '1' end) gender,
                (case gender when 'Male' then '수컷'
                else '암컷' end) gender_nm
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


def set_image_path(uploaded_file: UploadedFile):
    dog_id = st.session_state.get('dog_id')
    ext = os.path.splitext(uploaded_file.name)[1]
    new_name = f"dog_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
    
    save_path = os.path.join("assets/", new_name)
    # 서버에 저장
    file_bytes = uploaded_file.read()
    with open(save_path, "wb") as f:
        f.write(file_bytes)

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
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'menu')">
                <img src="https://img.icons8.com/?size=96&id=gYAzXGGAG9WE&format=png" width="32" height="32" alt="Course">
            </button>
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'map_poi')">
                <img src="https://img.icons8.com/?size=96&id=107436&format=png" width="32" height="32" alt="Place">
            </button>
            <button class="nav-btn" onClick="window.top.stBridges.send('my-bridge', 'chatbot')">
                <img src="https://img.icons8.com/?size=96&id=FBwHEMTPIsAn&format=png" width="32" height="32" alt="Place">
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
        or incoming == "map_poi" \
        or incoming == "chatbot":
            if incoming is not st.session_state.page:
                st.session_state.page = incoming
                st.rerun()

    html(show_bottom_icons(), key="bottom_nav") 

    

def image_to_base64(path: str) -> str:
    """
    프로젝트 내부 경로의 이미지를 Base64 문자열로 변환해 반환한다.

    :param path: 이미지 파일 경로 (예: "assets/bg.png")
    :return: Base64 인코딩된 문자열
    """
    try:
        with open(path, "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode()
        return encoded
    except Exception as e:
        raise Exception(f"이미지 Base64 변환 중 오류 발생: {e}")

