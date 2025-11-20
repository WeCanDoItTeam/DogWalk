import streamlit as st

# This import is for demonstration and not recommended for production
from streamlit import _bottom # 핵심 라이브러리

st.title("My App")
st.write("Some content in the main area.")

st.write("This content is placed at the bottom.")
user_input = st.chat_input("Enter your message:")
if user_input:
    st.write(f"You entered: {user_input}")

#===== [ 핵심 코드 ] =======
with _bottom: #이걸 선언하고 안에 마크다운으로 마진(여백) 주기
    st.markdown("<div style='margin: 100px;'></div>", unsafe_allow_html=True) # 여기 마진 조정하기!
#==========================