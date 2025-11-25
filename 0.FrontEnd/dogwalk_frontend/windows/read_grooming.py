import streamlit as st
import pandas as pd
from datetime import date
from utils.grooming import *

def read_grooming():
    st.markdown('<h2>🐶 미용 정보 수정</h2>', unsafe_allow_html=True)
    st.markdown("---")
    code = getCodeList("grooming")
    options = [(k, v) for k, v in code[1].items()]

    df = getRead()
    if df is list and not df.empty:
        st.error("데이터를 불러올 수 없습니다.")
        if st.button("목록으로", key="btn_error_back"):
            st.session_state.page = 'list_grooming'
            st.rerun()
       
    row = df[0]
    try:
        selected_key =row["service_type"]
    except (ValueError, KeyError):
        selected_key = 0
    
    service_type = st.selectbox(
        "미용 종류", 
        options,
        format_func=lambda x: x[1],
        key="edit_service",
        index=options.index((row["service_id"],row["service_type"]))
    )
    selected_key, selected_value = service_type
    description = st.text_area(
        "설명", 
        value=row["description"] if pd.notna(row["description"]) else "", 
        height=150, 
        key="edit_desc",
        max_chars=100
    )
    
    visit_date = st.date_input(
        "미용 일자", 
        value=row["visit_date"], 
        key="edit_date")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("수정하기", key="btn_update"):
            onUpdate(selected_key, description, visit_date)
            st.session_state.page = 'list_grooming'
            st.success("✅ 수정되었습니다!")
            st.rerun()
    with col2:
        if st.button("삭제하기", key="btn_delete"):
            onDelete(row["id"])
            st.session_state.page = 'list_grooming'
            st.rerun()            
    with col3:
        if st.button("돌아가기", key="btn_back_read"):
            st.session_state.page = 'list_grooming'
            st.rerun()


            