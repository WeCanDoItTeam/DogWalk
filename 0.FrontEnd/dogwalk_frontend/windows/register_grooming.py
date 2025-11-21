import streamlit as st
import pandas as pd
from datetime import date
from utils.grooming import *

def register_grooming():
    st.markdown('<h2>🐶 미용 정보 등록</h2>', unsafe_allow_html=True)
    st.markdown("---")
    data = getCodeList("grooming")
    
    service_type = st.selectbox(
        "미용 종류", 
        list(data[1].values()), 
        key="reg_service_type"
    )
    
    description = st.text_area(
        "설명",
        value="",  # 빈 값
        height=150,
        key="reg_desc_create"
        ,max_chars=100
    )
    
    visit_date = st.date_input(
        "미용 일자",
        value=date.today(),
        key="reg_date_create"
    )
    
    col1, col2 = st.columns([0.1, 0.1]) # 좁은 컬럼 사용
    # col1, col2, col_spacer = st.columns([0.2, 0.2, 1.6])
    with col1:
        if st.button("등록하기", key="reg_btn_save"):
            selected_key = [k for k, v in data[1].items() if v ==service_type]
            onCreate(selected_key, description, visit_date)
            st.session_state.page = 'list_grooming'
            st.rerun()
    with col2:
        if st.button("돌아가기", key="reg_btn_back"):
            st.session_state.page = 'list_grooming'
            st.rerun()

if __name__ == "__main__":
    register_grooming()            