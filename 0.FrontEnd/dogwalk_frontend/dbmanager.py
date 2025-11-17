import streamlit as st
import mysql.connector
from mysql.connector import ClientFlag
def get_connection():
    """Connect to MariaDB using credentials from .streamlit/secrets.toml"""
    return mysql.connector.connect(**st.secrets["mariadb"]
                                   ,client_flags=[ClientFlag.MULTI_STATEMENTS]) # dict unpack