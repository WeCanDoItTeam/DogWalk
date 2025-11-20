import streamlit as st
from PIL import Image
import io
import base64

st.set_page_config(layout="wide")

# 1️⃣ 전체 페이지 배경색 연노랑
st.markdown("""
    <style>
    .stApp {
        background-color: #FFFFE0;
    }
    </style>
""", unsafe_allow_html=True)

# 2️⃣ 이미지 불러오기
dog_img = Image.open("assets/dog_logo.png").convert("RGBA")
mask_img = Image.open("assets/ui/Mask Group_trs.png").convert("L")

# 3️⃣ 마스크 적용
mask_width, mask_height = mask_img.size
dog_width, dog_height = dog_img.size

# 폭에 맞춰 비율 유지
new_height = int(dog_height * (mask_width / dog_width))
dog_resized = dog_img.resize((mask_width, new_height))

# 높이 맞추기
if new_height > mask_height:
    top = (new_height - mask_height) // 2
    dog_resized = dog_resized.crop((0, top, mask_width, top + mask_height))
elif new_height < mask_height:
    canvas = Image.new("RGBA", (mask_width, mask_height), (0, 0, 0, 0))
    top = (mask_height - new_height) // 2
    canvas.paste(dog_resized, (0, top))
    dog_resized = canvas

# 4️⃣ 투명 부분을 연노랑으로 채움
bg = Image.new("RGBA", dog_resized.size, (255, 255, 224, 255))  # 연노랑
header_img = Image.composite(dog_resized, bg, mask_img)

# 5️⃣ base64 변환
buffered = io.BytesIO()
header_img.save(buffered, format="PNG")
img_str = base64.b64encode(buffered.getvalue()).decode()

st.markdown("""
    <style>
        .top-header-img {
            position: fixed;
            top: 0;
            width: 100%;
            display: flex;
            justify-content: center;
            align-items: center;
            margin: 0;  /* 상하 여백 */
        }
        .top-header-img img {
            width: 80%;       /* 화면폭 80% */
            height: auto;
            display: block;
        }
    </style>
""", unsafe_allow_html=True)

# 7️⃣ HTML로 출력
st.markdown(f"""
    <div class="top-header-img">
        <img src="data:image/png;base64,{img_str}" />
    </div>
""", unsafe_allow_html=True)
