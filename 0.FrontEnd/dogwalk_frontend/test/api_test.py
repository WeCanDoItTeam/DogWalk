import streamlit as st
from backend.main import *
from backend.func.dataclass import *
from backend.func.cons import *

st.set_page_config(page_title="API 호출 예제", layout="wide")
st.title("API 호출 예제")

# 산책 경로 추천 LLM API
dog_info = DogInfoData(age=1,
                       breed="푸들",
                       gender="Male",
                       weight=6.1)
user_pos = UserPosData(user_lat=37.3672, user_lon=127.1085)
data = CourseRcommendRequest(dog_info=dog_info, user_pos=user_pos)
# result = api_course_recommend(data)
# st.write(f"result : {result}")

# result : 반환형 (POIRecommendationData)
# {
#   "radius": 2.0,
#   "poi": [
#     {
#       "category": "walk",
#       "place_nm": "금곡공원",
#       "latitude": 37.356903,
#       "longitude": 127.109201,
#       "land_address": "경기도 성남시 분당구 정자동 183-1",
#       "cours_dc": "", # 경로가 있는 산책로일 시 값이 들어옴
#       "poi_title": "산책하기 좋은 곳, 금곡공원"
#     },
#     ... (총 3개)
#   ]
# }


# POI 플레이스 호출 API
user_pos = UserPosData(user_lat=37.3672, user_lon=127.1085)
data = POIPlaceViewRequest(category= POI_WALK, radius= 2.0, user_pos=user_pos)
# result = poi_placeview(data)
# st.write(f"result : {result}")

# result : 반환형 (POIData_List)
# {poi=[
#   {
#     "category": "walk",
#     "place_nm": "금곡공원",
#     "latitude": 37.356903,
#     "longitude": 127.109201,
#     "land_address": "경기도 성남시 분당구 정자동 183-1",
#     "cours_dc": "",
#     "poi_title": null
#   },
#   ...(이하 동일 구조, 전체 데이터 유지됨)
# ]}


# 챗봇 API (메모리 + RAG)
user_input = "강아지가 먹으면 안 되는 음식이 뭔가요? 양파 먹었는데 괜찮나요?"
# result = api_chatbot(user_input)
# st.write(f"result : {result}")

# result : 반환형 (str)
# {
#      "강아지는 양파를 섭취해선 안 됩니다. ...(생략)"
# }

dog_info = DogInfoData(age=9,
                       breed="푸들",
                       gender="Male",
                       weight=6.11)
result = api_feed_recommend(dog_info)
st.write(f"result : {result}")

# result : 반환형 (FeedRecommendationData)
# class FeedData(BaseModel):
#     title: str = Field(description="제품명")
#     description: str = Field(description="제품 설명")
#     price: int = Field(description="가격")
#     link: str = Field(description="출처 링크")
#     image: str = Field(description="썸네일 이미지")

# class (BaseModel):
#     feeds: List[FeedData] = Field(description="사료 추천 리스트")   
#     snacks: List[FeedData] = Field(description="간식 추천 리스트")