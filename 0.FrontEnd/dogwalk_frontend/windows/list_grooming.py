from st_aggrid import AgGrid, GridUpdateMode
from st_aggrid.grid_options_builder import GridOptionsBuilder
import streamlit as st
import pandas as pd
from datetime import date
from utils.grooming import *

def list_grooming():
    st.title("🐶 미용 내용 리스트")
    st.markdown("---")
    df = getList()
    gb = GridOptionsBuilder.from_dataframe(df)
    gb.configure_selection(selection_mode="single", use_checkbox=False)
    gb.configure_grid_options(domLayout="normal")
    gb.configure_column("미용코드", hide=True)
    gb.configure_column("아이디", hide=True)
    gb.configure_column("순번", width=100, minWidth=100, maxWidth=300)
    gb.configure_column("미용종류", width=100, minWidth=100, maxWidth=300)
    gb.configure_column("방문일", width=100, minWidth=100, maxWidth=300)
    gb.configure_column("등록일", width=100, minWidth=100, maxWidth=300)
    grid_options = gb.build()
    grid_options["localeText"] = {"noRowsToShow": "데이터가 없습니다."}
    grid_response = AgGrid(
        df,
        gridOptions=grid_options,
        update_mode=GridUpdateMode.SELECTION_CHANGED,
        height=380,
        fit_columns_on_grid_load=True,
        key="list_grid",
        reload_data=True
    )
    
    # 신규 등록 버튼
    if st.button("신규 등록", key="list_btn_create"):
        st.session_state.page = 'register_grooming'
        st.rerun()
    if st.button("돌아가기", key="list_btn_return"):
        st.session_state.page = 'menu'
        st.rerun()
    # 선택된 행 처리
    selected = grid_response.get("selected_rows", [])
    print(selected)
    if selected is not None :
        grooming_id = selected.iloc[0, 0]
        st.session_state.grooming_id = grooming_id
        st.session_state.page = 'read_grooming'
        st.rerun()
if __name__ == "__main__":
    list_grooming()