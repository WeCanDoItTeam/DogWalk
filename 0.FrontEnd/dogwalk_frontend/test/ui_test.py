import streamlit as st
from utils.menu import *
from st_bridge import bridge, html
from utils.menu import image_to_base64

st.set_page_config(page_title="회원가입", layout="centered")

# Base64 변환
bg_img = image_to_base64("assets/ui/register_background.jpg")

# HTML + CSS + JS 삽입
html(
    f"""
<style>
    [data-testid="stAppViewContainer"] {{
        background-image: url("data:image/jpg;base64,{bg_img}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        margin: 0;
        padding: 0;
        font-family: 'Arial', sans-serif;
    }}

    .card {{
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, 20%);
        width: 360px;
        padding: 40px 30px;
        background: rgba(255,255,255,0.6);
        border-radius: 24px;
        backdrop-filter: blur(5px);
        -webkit-backdrop-filter: blur(5px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.15);
    }}

    .card h2 {{
        text-align: center;
        color: #2ecc71;
        margin-bottom: 30px;
    }}

    .card input {{
        width: 100%;
        padding: 14px;
        margin-bottom: 16px;
        border-radius: 12px;
        border: 1px solid #ddd;
        font-size: 16px;
        box-sizing: border-box;
    }}

    .card button {{
        width: 100%;
        padding: 14px;
        font-size: 16px;
        border: none;
        border-radius: 12px;
        background-color: #2ecc71;
        color: white;
        cursor: pointer;
        transition: all 0.2s ease;
    }}

    .card button:hover {{
        background-color: #27ae60;
    }}

    .error {{
        color: red;
        font-size: 14px;
        margin-bottom: 12px;
    }}
</style>

<div class="card">
    <h2>회원가입</h2>

    <div id="error-msg" class="error"></div>

    <input type="text" id="user_id" placeholder="아이디">
    <input type="password" id="pw" placeholder="비밀번호">
    <input type="password" id="pw2" placeholder="비밀번호 확인">
    <button onclick="register()">다음</button>
</div>

<script>
function register() {{
    const userId = document.getElementById('user_id').value.trim();
    const pw = document.getElementById('pw').value;
    const pw2 = document.getElementById('pw2').value;
    const errorMsg = document.getElementById('error-msg');

    errorMsg.textContent = '';

    if (!userId || !pw || !pw2) {{
        errorMsg.textContent = '모든 항목을 입력해주세요.';
        return;
    }}

    if (pw !== pw2) {{
        errorMsg.textContent = '비밀번호가 일치하지 않습니다.';
        return;
    }}

    if (userId.length > 20 || pw.length > 20) {{
        errorMsg.textContent = '아이디와 비밀번호는 20자 이내로 입력해야 합니다.';
        return;
    }}
}}
</script>
"""
)
