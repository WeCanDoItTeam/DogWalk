import streamlit as st
import mysql.connector
from mysql.connector import ClientFlag

# @st.cache_resource
def get_connection():
    """streamlit/secrets.toml로부터 인증 정보를 가져와서 MariaDB 서버에 연결"""
    conn = mysql.connector.connect(**st.secrets["mariadb"],
                                   client_flags=[ClientFlag.MULTI_STATEMENTS])
    conn.ping(reconnect=True)
    return conn