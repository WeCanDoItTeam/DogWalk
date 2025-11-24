import streamlit as st
import mysql.connector
from dbmanager import get_connection
import pandas as pd
from datetime import datetime
import ast

@st.cache_data(ttl=1800)
def getCodeList(code_cd):
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
        return []
    
    cursor = conn.cursor(dictionary=True)

    try:
        get_sql = """
            select code_id, code_nm
            from comm_code
            where code_cd=%s
        """
        cursor.execute(get_sql, (code_cd,))
        data = cursor.fetchall()
        rtnCode=[]
        codeList = []
        codeMapList = {}
        
        for item in data:
            codeList.append(item["code_nm"])
            codeMapList[item["code_id"]] = item["code_nm"]
        rtnCode.append(codeList)
        rtnCode.append(codeMapList)

        print(codeList)
        return rtnCode
    except Exception as e:
        print("오류:", e)
    except mysql.connector.Error as e:
        st.error(f"조회 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()


def getList():
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
        return []
    
    cursor = conn.cursor()

    try:
        print("세션 dog_id:", st.session_state.get('dog_id'))
        dog_id = st.session_state.get('dog_id')
        user_id = st.session_state.get('user_id')
        get_sql = """
            select id
            ,row_number() over(order by id desc) rn
            ,b.code_nm service_type,description 
            ,to_char(visit_date,'yyyy-mm-dd') visit_date
            ,to_char(created_at,'yyyy-mm-dd') created_date
            ,service_type service_id  
            from grooming g
            left outer join comm_code b on  g.service_type=b.code_id and b.code_cd='grooming'
            where user_id=%s and dog_id=%s
            order by id desc
        """
        cursor.execute(get_sql, (user_id, dog_id))
        # 컬럼명 가져오기
        # columns = [desc[0] for desc in cursor.description]
        columns=['아이디','순번','미용종류','상세설명','방문일','등록일','미용코드']
        # 결과 가져오기
        rows = cursor.fetchall()
        # DataFrame 생성
        df = pd.DataFrame(rows, columns=columns)
        print("df:",df)
        return df

    except Exception as e:
        print("오류:", e)
    except mysql.connector.Error as e:
        st.error(f"조회 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()


def onCreate(service_type,description,visit_date):
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
        return []
    
    cursor = conn.cursor()
    try:
        print("onCreate_dog_id:", st.session_state.get('dog_id'))
        print("user_id:", st.session_state.get('user_id'))
        print("service_type:",  str(int(service_type[0])).zfill(2) )
        print("description:", description)
        print("visit_date:", visit_date)
        dog_id = st.session_state.get('dog_id')
        user_id = st.session_state.get('user_id')
        get_sql = """
            insert into grooming(user_id,dog_id,service_type,description,visit_date) values(%s,%s,%s,%s,%s)
        """
        cursor.execute(get_sql, (user_id, dog_id,str(int(service_type[0])).zfill(2) ,description,visit_date))
        conn.commit()
        inserted_id = cursor.lastrowid  # 방금 삽입된 행의 AUTO_INCREMENT 키 값을 가져옴
        print("Inserted ID:", inserted_id)
        return inserted_id
    except Exception as e:
        print("create 오류:", e)
    except mysql.connector.Error as e:
        st.error(f"저장 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()


def getRead():
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
        return []
    
    cursor = conn.cursor(dictionary=True)

    try:
        print("read 세션 dog_id:", st.session_state.get('dog_id'))
        dog_id = st.session_state.get('dog_id')
        user_id = st.session_state.get('user_id')
        grooming_id = st.session_state.get('grooming_id')
        
        print("read grooming_id!!!!!!!!!!!",grooming_id)
        get_sql = """
            select id,b.code_nm service_type,description 
            ,to_char(visit_date,'yyyy-mm-dd') visit_date
            ,to_char(created_at,'yyyy-mm-dd') created_date
            ,service_type service_id  
            from grooming g
            left outer join comm_code b on  g.service_type=b.code_id and b.code_cd='grooming'
            where user_id=%s and dog_id=%s and id=%s
        """
        cursor.execute(get_sql, (user_id, int(dog_id),int(grooming_id)))
        data = cursor.fetchall()
        return data
    except Exception as e:
        print("오류:", e)
    except mysql.connector.Error as e:
        st.error(f"저장 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()


def onUpdate(service_type,description,visit_date):
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
    print("onUpdate!~~~~~~~~~~~~~~~~~~~~~~")
    print(service_type,description,visit_date )
    cursor = conn.cursor()

    try:
        print("세션 dog_id:", st.session_state.get('dog_id'))
        dog_id = st.session_state.get('dog_id')
        user_id = st.session_state.get('user_id')
        grooming_id = st.session_state.get('grooming_id')
        print("user_id:", user_id)
        print("dog_id:", dog_id)
        print("grooming_id:", grooming_id)
        get_sql = """
            update grooming set 
             service_type=%s
            ,description=%s
            ,visit_date=%s
            where user_id=%s and dog_id=%s and id=%s
        """
        cursor.execute(get_sql, (str(service_type),description,visit_date,user_id, str(dog_id),str(grooming_id)))
        conn.commit()
    except Exception as e:
        print("오류:", e)
    except mysql.connector.Error as e:
        st.error(f"저장 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()


def onDelete(id):
    conn = get_connection()
    if not conn: 
        st.error("데이터베이스 연결에 실패했습니다.")
        return []
    
    cursor = conn.cursor()

    try:
        print("세션 dog_id:", st.session_state.get('dog_id'))
        dog_id = st.session_state.get('dog_id')
        user_id = st.session_state.get('user_id')
        get_sql = """
            delete from grooming where user_id=%s and dog_id=%s and id=%s
        """
        cursor.execute(get_sql, (user_id, dog_id,id))
        conn.commit()
    except Exception as e:
        print("오류:", e)
    except mysql.connector.Error as e:
        st.error(f"저장 중 오류가 발생했습니다: {e}")
    finally:
        cursor.close()
        conn.close()



# insert into grooming(dog_id,user_id,service_type,description,visit_date) values(1,'dogAdmin','01','test',NOW())

# select id,b.code_nm service_type,description 
# ,to_char(visit_date,'yyyy-mm-dd') visit_date
# ,to_char(created_at,'yyyy-mm-dd') created_date  
# from grooming g
# left outer join comm_code b on  g.service_type=b.code_id and b.code_cd='grooming'
# where user_id= and dog_id= and id=;


# select id, service_type,description 
# ,to_char(visit_date,'yyyy-mm-dd') visit_date
# ,to_char(created_at,'yyyy-mm-dd') created_date  
# from grooming 
# where user_id= and dog_id= and id=;

#update grooming set service_type=''
# ,description=''
# ,visit_date=''
# where user_id= and dog_id= and id=;

#delete from grooming where user_id= and dog_id= and id=;