import streamlit as st
import mysql.connector
from dbmanager import get_connection
from mysql.connector import ClientFlag
from streamlit.runtime.uploaded_file_manager import UploadedFile
import os
from datetime import datetime

def get_dogInfoList():
    print(":::::::::::::::::::::::::")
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
                (CASE WHEN a.is_neutered = 'Y' THEN '중성화' ELSE '중성화 안함' END) AS is_neutered,
                cc.code_nm AS breed,
                name, gender, weight, img_path
            FROM (
                SELECT 
                    TIMESTAMPDIFF(YEAR, birthdate, CURDATE()) AS years,
                    TIMESTAMPDIFF(MONTH, birthdate, CURDATE()) % 12 AS months,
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
    