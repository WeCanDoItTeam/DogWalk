import streamlit as st
import mysql.connector
from dbmanager import get_connection
from typing import Optional, Dict, Any, List, Tuple, Set
from datetime import date, timedelta
from utils.breed import get_breed_name
from utils.dog_details import register_dog_and_details
from decimal import Decimal

def get_dog_info(user_id: str, dog_id: int) -> Optional[Dict[str, Any]]:
    """
    MariaDB의 dogs 테이블에서 user_id와 dog_id를 이용해 반려견 정보를 조회합니다.

    :param user_id: 조회할 사용자의 ID (VARCHAR)
    :param dog_id: 조회할 반려견의 ID (INT)
    :return: 조회된 반려견 정보가 담긴 딕셔너리 또는 정보가 없을 경우 None
    """
 
    conn = None

    try:
        conn = get_connection() # DB 연결
        cursor = conn.cursor(dictionary=True) # dictionary=True로 설정하면 결과를 딕셔너리 형태로 받음
        
        # SQL 쿼리 작성 (매개변수화된 쿼리 사용)
        query = """
        SELECT 
            user_id, dog_id, name, birthdate, gender, breed, weight, is_neutered
        FROM 
            dogs
        WHERE 
            user_id = %s AND dog_id = %s;
        """
        
        # 쿼리 실행
        # 튜플 형태로 매개변수를 전달하여 SQL 인젝션 공격을 방지합니다.
        cursor.execute(query, (user_id, dog_id))

        # 5. 결과 가져오기
        # 하나의 행만 가져오므로 fetchone() 사용
        dog_info = cursor.fetchone() 
        
        return dog_info

    except conn.Error as err:
        print(f"데이터베이스 오류 발생: {err}")
        return None
        
    finally:
        # 6. 연결 닫기
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def update_dog_info(user_id: str, dog_id: int, dog_data: Dict[str, Any]) -> bool:
    """
    MariaDB의 dogs 테이블에서 특정 user_id와 dog_id를 키로 사용하여 반려견 정보를 업데이트합니다.

    :param user_id: 업데이트할 사용자의 ID (VARCHAR)
    :param dog_id: 업데이트할 반려견의 ID (INT)
    :param dog_data: 업데이트할 정보가 담긴 딕셔너리
    :return: 업데이트 성공 시 True, 실패 시 False
    """
    conn = None
    try:
        conn = get_connection() # DB 연결
        cursor = conn.cursor(dictionary=True) # dictionary=True로 설정하면 결과를 딕셔너리 형태로 받음
       
        # 2. 업데이트할 컬럼 이름과 값을 추출하고 쿼리 생성
        
        # 'weight'는 Decimal 타입으로 변환하거나 float 그대로 사용해야 합니다.
        # DB의 DECIMAL 타입에 맞추기 위해 float을 Decimal로 변환하는 것이 안전할 수 있습니다.
        if 'weight' in dog_data and isinstance(dog_data['weight'], float):
             dog_data['weight'] = Decimal(str(dog_data['weight']))
        
        # 딕셔너리의 키와 값을 SQL UPDATE 구문에 맞게 분리
        set_clauses = []
        values = []
        
        # dog_data의 모든 항목을 쿼리에 추가
        for key, value in dog_data.items():
            # 컬럼 이름과 플레이스홀더(%s)를 SET 절에 추가
            set_clauses.append(f"{key} = %s")
            values.append(value)

        # WHERE 절에 사용할 키 값 추가
        values.append(user_id)
        values.append(dog_id)

        # 3. 최종 SQL 쿼리 작성
        set_sql = ", ".join(set_clauses)
        query = f"""
        UPDATE dogs
        SET {set_sql}
        WHERE user_id = %s AND dog_id = %s;
        """
        
        # 4. 쿼리 실행 (튜플로 변환된 값들을 전달)
        cursor.execute(query, tuple(values))

        # 5. 변경사항을 커밋하고 결과 반환
        conn.commit()
        return cursor.rowcount > 0 # 업데이트된 행의 수가 1 이상이면 True 반환

    except conn.Error as err:
        print(f"데이터베이스 업데이트 오류 발생: {err}")
        # 오류 발생 시 롤백 (선택 사항)
        if conn and conn.is_connected():
            conn.rollback()
        return False
        
    finally:
        # 6. 연결 닫기
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def get_dog_vaccination_records(dog_id: int) -> Optional[List[Dict[str, Any]]]:
    """
    MariaDB의 vaccine 테이블에서 특정 dog_id의 모든 접종 기록을 조회합니다.

    :param dog_id: 접종 기록을 조회할 반려견의 ID (INT)
    :return: 접종 기록(vaccine_id, injection_date) 딕셔너리 리스트, 
             또는 오류 발생/기록 없을 시 None
    """
    
    conn = None

    try:
        conn = get_connection() # DB 연결
        cursor = conn.cursor(dictionary=True) # dictionary=True로 설정하면 결과를 딕셔너리 형태로 받음
                
        # 3. SQL 쿼리 작성
        # dog_id를 기준으로 vaccine_id와 injection_date를 선택합니다.
        query = """
        SELECT 
            vaccine_id, injection_date
        FROM 
            vaccination_records
        WHERE 
            dog_id = %s
        ORDER BY
            injection_date DESC; -- 최신 접종일 순으로 정렬 (선택 사항)
        """
        
        # 4. 쿼리 실행 (매개변수화된 쿼리)
        cursor.execute(query, (dog_id,)) # dog_id는 튜플 형태로 전달해야 합니다.

        # 5. 결과 가져오기
        # 해당 dog_id에 대한 모든 행을 가져오므로 fetchall() 사용
        vaccine_records = cursor.fetchall() 
        
        # 결과가 비어있으면 빈 리스트 []를 반환
        return vaccine_records

    except conn.Error as err:
        print(f"데이터베이스 오류 발생: {err}")
        return None
        
    finally:
        # 6. 연결 닫기
        if conn and conn.is_connected():
            cursor.close()
            conn.close()


def get_all_vaccines() -> Optional[List[Dict[str, Any]]]:
    """
    comm_code 테이블에서 모든 백신 목록(code_id, code_nm)을 조회합니다.
    """
    conn = None
    try:
        conn = get_connection() # DB 연결
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT code_id AS id, code_nm AS name FROM comm_code WHERE code_cd = 'vaccines';"
        cursor.execute(query)
        
        return cursor.fetchall()
    
    except conn.Error as err:
        print(f"백신 목록 조회 오류: {err}")
        return None
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def display_vaccination_inputs(all_vaccines: List[Dict[str, Any]], existing_records: List[Dict[str, Any]], dog_birthdate: date) -> Tuple[Dict[int, date], Dict[int, date]]:
    
    # 1. 기존 기록을 {vaccine_id(int): injection_date(date)} 딕셔너리로 변환
    #    DB에서 가져온 vaccine_id는 int 타입, injection_date는 date 객체여야 합니다.
    existing_map = {
        record['vaccine_id']: record['injection_date']
        for record in existing_records if existing_records is not None
    }
    
    # 최종적으로 저장될 기록: {vaccine_id: injection_date}
    vaccination_records = {}

    st.subheader("💉 접종 기록")
    
    for vaccine in all_vaccines:
        vaccine_id = int(vaccine['id']) # comm_code의 code_id는 vaccine_id와 동일 (int로 변환)
        vaccine_name = vaccine['name']
        
        # 2. 기존 접종 여부와 날짜 확인
        is_recorded = vaccine_id in existing_map
        # 기존 기록이 있으면 해당 날짜, 없으면 오늘 날짜를 초기값으로 설정
        initial_date = existing_map.get(vaccine_id, date.today()) 

        col_v, col_d = st.columns([1, 1])
        
        with col_v:
            # 3. 기존 기록이 있으면 체크된 상태로 시작
            is_checked = st.checkbox(
                vaccine_name, 
                value=is_recorded, 
                key=f"vac_check_{vaccine_id}"
            )
            
        with col_d:
            if is_checked:
                # 4. 체크된 경우에만 날짜 입력 위젯 표시
                injection_date = st.date_input(
                    "접종일", 
                    value=initial_date, # <--- 기존 기록 날짜를 초기값으로 사용
                    min_value = dog_birthdate,
                    max_value=date.today(), 
                    key=f"vac_date_{vaccine_id}",
                    label_visibility="collapsed"
                )
                # 5. 최종 딕셔너리에 저장
                vaccination_records[vaccine_id] = injection_date

    return vaccination_records, existing_map

def process_vaccine_updates(dog_id: int, user_records: Dict[int, date], old_records_map: Dict[int, date]) -> bool:
    
    conn = None

    try:
        conn = get_connection() # DB 연결
        cursor = conn.cursor()
        
        # 1. 기존/신규 ID 집합 준비
        old_ids = set(old_records_map.keys())
        new_ids = set(user_records.keys())
        
        # 2. 업데이트 (UPDATE): 기존에도 있었고, 날짜가 변경된 경우
        ids_to_update = old_ids.intersection(new_ids)
        
        for vac_id in ids_to_update:
            # 기존 날짜와 현재 날짜가 다를 때만 업데이트
            if user_records[vac_id] != old_records_map[vac_id]:
                update_query = "UPDATE vaccination_records SET injection_date = %s WHERE dog_id = %s AND vaccine_id = %s;"
                cursor.execute(update_query, (user_records[vac_id], dog_id, vac_id))
        
        # 3. 신규 삽입 (INSERT): 기존에는 없었지만, 현재 새로 선택된 경우
        ids_to_insert = new_ids.difference(old_ids)
        if ids_to_insert:
            insert_query = "INSERT INTO vaccination_records (dog_id, vaccine_id, injection_date) VALUES (%s, %s, %s);"
            insert_values = [
                (dog_id, vac_id, user_records[vac_id]) 
                for vac_id in ids_to_insert
            ]
            cursor.executemany(insert_query, insert_values) 

        # 4. 삭제 (DELETE): 기존에는 있었지만, 현재 체크가 해제된 경우
        ids_to_delete = old_ids.difference(new_ids)
        if ids_to_delete:
            # IN 구문을 사용해 한 번에 여러 항목 삭제
            placeholders = ', '.join(['%s'] * len(ids_to_delete))
            delete_query = f"DELETE FROM vaccination_records WHERE dog_id = %s AND vaccine_id IN ({placeholders});"
            delete_values = [dog_id] + list(ids_to_delete)
            cursor.execute(delete_query, tuple(delete_values))
        
        conn.commit()
        return True

    except conn.Error as err:
        print(f"데이터베이스 처리 오류 발생: {err}")
        if conn and conn.is_connected():
            conn.rollback()
        return False
        
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def get_all_personalities() -> Optional[List[str]]:
    """
    comm_code 테이블에서 모든 성격 특성 목록(code_nm)을 조회합니다.
    UI 옵션으로 사용하기 위해 리스트<str> 형태로 반환합니다.
    """
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # code_nm만 조회하여 리스트로 반환
        query = "SELECT code_nm FROM comm_code WHERE code_cd = 'personalities' ORDER BY code_id;"
        cursor.execute(query)
        
        # (성격 이름) 튜플 리스트를 단일 리스트로 평탄화
        return [row[0] for row in cursor.fetchall()]
        
    except mysql.connector.Error as err:
        print(f"성격 목록 조회 오류: {err}")
        return None
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def get_dog_personalities_records(dog_id: int) -> Set[str]:
    """
    특정 반려견의 기존 성격 ID(personality_id) 목록을 조회합니다.
    
    :param dog_id: 반려견 ID
    :return: 기존에 등록된 성격 ID(char)들의 집합(Set)
    """
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        query = "SELECT personality_id FROM dog_personalities WHERE dog_id = %s;"
        cursor.execute(query, (dog_id,))
        
        # ID 집합(Set) 형태로 반환 (빠른 비교를 위함)
        return {row[0] for row in cursor.fetchall()}
        
    except mysql.connector.Error as err:
        print(f"기존 성격 기록 조회 오류: {err}")
        return set() # 오류 발생 시 빈 집합 반환
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def display_personalities_input(dog_id: int):
    """
    성격 특성 멀티셀렉트 UI를 표시하고 초기값을 설정합니다.
    
    :param dog_id: 반려견 ID
    :return: 사용자가 선택한 성격 이름 리스트, 기존 성격 ID 집합
    """
    
    # 1. 옵션 및 기존 기록 조회
    all_personality_names = get_all_personalities() # 예: ['활발함', '차분함', '겁쟁이']
    if not all_personality_names:
        st.error("성격 특성 목록을 불러올 수 없습니다.")
        return [], set()

    # 2. 기존 성격 ID 목록 조회
    existing_personality_ids = get_dog_personalities_records(dog_id) # 예: {'1', '3'}

    # 3. ID를 이름으로 매핑 (UI 초기값 설정을 위해)
    #    -> code_nm (이름)을 찾기 위해 code_id (ID)와의 매핑이 필요합니다.
    
    # 임시: ID-이름 매핑을 위해 DB에서 code_id와 code_nm을 다시 조회해야 합니다.
    # 효율성을 위해 get_all_personalities()를 수정하여 Dict[ID: Name] 형태로 가져오는 것이 좋습니다.
    # 여기서는 간단히 ID-이름 맵을 함수 내에서 재조회한다고 가정합니다.
    
    # 🚨 주의: 아래 get_personality_map() 함수는 예시이며, 실제 DB 조회 함수로 대체해야 합니다.
    personality_name_to_id_map = get_personality_map_name_to_id() # {'활발함': '1', '차분함': '2', ...}
    
    # 4. 멀티셀렉트 초기값 설정
    initial_selection_names = []
    
    for name, id_ in personality_name_to_id_map.items():
        if id_ in existing_personality_ids:
            initial_selection_names.append(name)
            
    st.subheader("🐕 성격 특성")
    
    selected_personalities_names = st.multiselect(
        "강아지의 성격을 선택해 주세요",
        options=all_personality_names,
        default=initial_selection_names, # <--- 기존 기록을 초기값으로 설정
        key=f"dog_personalities_select_{dog_id}"
    )
    
    # DB 업데이트 함수에서 사용할 수 있도록 기존 ID 집합도 반환
    return selected_personalities_names, existing_personality_ids


def process_personalities_updates(dog_id: int, selected_names: List[str], existing_ids: Set[str]) -> bool:
    """
    사용자가 선택한 성격 특성을 기존 기록과 비교하여 dog_personalities 테이블에 반영합니다.
    
    :param dog_id: 반려견 ID
    :param selected_names: 사용자가 멀티셀렉트로 선택한 성격 이름 리스트
    :param existing_ids: DB에 기존에 등록되어 있던 성격 ID 집합
    :return: 처리 성공 여부
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # 1. 이름 -> ID 변환 맵 재구성 (가정: get_personality_map_name_to_id()가 ID를 가져옴)
        name_to_id_map = get_personality_map_name_to_id()
        
        # 2. 현재 UI에서 선택된 성격 ID 집합 계산
        current_selected_ids = {name_to_id_map[name] for name in selected_names if name in name_to_id_map}
        
        # 3. [DELETE] 기존에는 있었지만, 현재 선택 목록에서 빠진 성격 (삭제 대상)
        ids_to_delete = existing_ids.difference(current_selected_ids)
        if ids_to_delete:
            placeholders = ', '.join(['%s'] * len(ids_to_delete))
            delete_query = f"DELETE FROM dog_personalities WHERE dog_id = %s AND personality_id IN ({placeholders});"
            delete_values = [dog_id] + list(ids_to_delete)
            cursor.execute(delete_query, tuple(delete_values))

        # 4. [INSERT] 현재 새로 선택되었지만, 기존 기록에는 없던 성격 (추가 대상)
        ids_to_insert = current_selected_ids.difference(existing_ids)
        if ids_to_insert:
            insert_query = "INSERT INTO dog_personalities (dog_id, personality_id) VALUES (%s, %s);"
            insert_values = [(dog_id, p_id) for p_id in ids_to_insert]
            cursor.executemany(insert_query, insert_values)

        conn.commit()
        return True

    except mysql.connector.Error as err:
        print(f"성격 특성 업데이트 오류 발생: {err}")
        if conn and conn.is_connected():
            conn.rollback()
        return False
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# ----------------------------------------------------------------------
# 🚨 유틸리티 함수 (실제 환경에 맞게 구현 필요) 🚨
# ----------------------------------------------------------------------
def get_personality_map_name_to_id() -> Dict[str, str]:
    """
    성격 이름(Name)을 성격 ID(ID)로 매핑하는 딕셔너리를 반환합니다.
    (실제로는 get_all_personalities를 수정하거나 다른 DB 함수를 호출해야 함)
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        query = "SELECT code_nm, code_id FROM comm_code WHERE code_cd = 'personalities';"
        cursor.execute(query)
        # {code_nm: code_id} 형태로 딕셔너리 생성
        return {row[0]: row[1] for row in cursor.fetchall()}
    except Exception as e:
        print(f"매핑 로드 오류: {e}")
        return {}
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def update_dog_window() :
    
    target_user_id = st.session_state.user_id
    target_dog_id = st.session_state.dog_id

    dog_info  = get_dog_info(target_user_id, target_dog_id)
    if dog_info is None:
        st.error("❌ 반려견 정보를 불러올 수 없습니다.")
        if st.button("강아지 정보 등록", key='back_to_dog_register'):
             st.session_state.temp_user_id = target_user_id
             st.session_state.page = 'register_dog'
             st.rerun()
        return
    
    # if dog_info:
    #     print("--- 조회 성공 ---")
    #     print(f"사용자 ID: {dog_info['user_id']}")
    #     print(f"강아지 이름: {dog_info['name']}")
    #     print(f"생년월일: {dog_info['birthdate']}")
    #     print(f"성별: {dog_info['gender']}")
    #     print(f"견종: {dog_info['breed']}")
    #     print(f"체중: {dog_info['weight']}")
    #     print(f"중성화: {dog_info['is_neutered']}")
    # else:
    #     print(f"--- 조회 실패 ---")
    #     print(f"user_id '{target_user_id}'와 dog_id '{target_dog_id}'에 해당하는 정보가 없습니다.")

    st.title("🐶 강아지 정보 변경")
    dog_name = st.text_input("강아지 이름", value = dog_info['name'], key="dog_name", max_chars=50)
    dog_birthdate = st.date_input("생일", value=dog_info['birthdate'], 
                                  min_value=date.today() - timedelta(days=36*365), 
                                  max_value=date.today(),
                                  format="YYYY/MM/DD", 
                                  key="dog_birthdate")
    
    # 성별 처리
    if dog_info['gender'] == 'Male':
        g_index=0
    elif dog_info['gender'] == 'Female':
        g_index=1
    else:
        g_index=2
    #dog_gender = st.selectbox("성별", ['Male', 'Female', 'Unknown'],index=g_index, key="dog_gender")
    dog_gender = st.selectbox("성별", ['Male', 'Female'],index=g_index, key="dog_gender")

    # 견종 처리
    breed_dict = get_breed_name()
    breed_names = list(breed_dict.keys())
    dog_breed = st.selectbox(
        "견종",
        options=breed_names,
        index= (int(dog_info['breed'])-1),   # index는 0부터 시작, breed #는 1부터 시작
        key="dog_breeds_select")
    dog_breed = breed_dict.get(dog_breed)

    # 몸무게 처리       
    dog_weight = st.number_input("몸무게 (kg)", min_value=0.1, max_value=100.0, value = float(dog_info['weight']), step=0.1, key="dog_weight")
    print("성공적인 입력정보")
    
    # 중성화 처리
    if int(dog_info['is_neutered']) == 0:    # DB에 Char로 구현 INT로 변환 INDEX 구현
        n_index=0
    else:
        n_index=1
    
    neutered_options = {False: '아니오', True: '예'}
    is_neutered_label = st.radio("중성화 여부", options=list(neutered_options.values()), index=n_index, key="dog_neutered_radio")
    is_neutered_value = [k for k, v in neutered_options.items() if v == is_neutered_label][0]
    
    
    # 백신 접종일자 변경 ##
    all_vaccines = get_all_vaccines()
    existing_records = get_dog_vaccination_records(target_dog_id)
     
    if all_vaccines and existing_records is not None:
        user_records, old_records_map = display_vaccination_inputs(all_vaccines, existing_records,dog_birthdate)
     

    ## 성격 변경 ##
    all_personalities = get_all_personalities() 
    selected_personalities_names, existing_personality_ids = display_personalities_input(target_dog_id)

    
    if st.button("변경 등록", key="update_dog_register"):
        if not dog_name or not dog_breed or dog_weight <= 0 or not dog_birthdate or not dog_gender:
            st.error("강아지 기본 정보를 모두 올바르게 입력해주세요.")
            return
        
        dog_data = {
            'name': dog_name,
            'birthdate': dog_birthdate,
            'gender': dog_gender,
            'breed': dog_breed,
            'weight': dog_weight,
            'is_neutered': is_neutered_value
        }

        # 기초정보 변경
        result = update_dog_info(target_user_id, target_dog_id, dog_data)
        # 백신정보 변경
        v_result = process_vaccine_updates(target_dog_id, user_records, old_records_map)
        # 성격정보 변경
        p_result = process_personalities_updates(
                target_dog_id, 
                selected_personalities_names, 
                existing_personality_ids
            )

        if result or v_result or p_result:
            # 5. 성공 시 세션 상태 업데이트 및 메뉴로 전환
            # st.session_state.logged_in = True
            # st.session_state.user_id = target_user_id # 신규 등록의 경우 temp_user_id를 user_id로 확정
            # st.session_state.dog_id = target_dog_id
            # st.session_state.temp_user_id = None # 임시 ID 초기화
            st.session_state.page = 'menu'
            st.success("강아지 정보 변경이 완료되었습니다!")
            st.rerun()
        else:
            st.error("강아지 정보 변경 중 오류가 발생했습니다. 다시 시도해주세요.")

    if st.button("뒤로가기", key='back_to_register_user'):
        st.session_state.page = 'menu'
        st.rerun()