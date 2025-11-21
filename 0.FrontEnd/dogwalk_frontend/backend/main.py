from backend.llm_course import course_recommend
from backend.poi_getter import poi_placeview
from backend.rag_data import get_dog_disease_recommendation
from backend.llm_feed import feed_recommend
from backend.func.dataclass import *

#=========== [ 요청 메서드 ] =============

# 산책 경로 추천 LLM API
def api_course_recommend(request: CourseRcommendRequest):
    return course_recommend(request)

# POI 플레이스 호출 API
def api_poi_placeview(request:POIPlaceViewRequest):
    return poi_placeview(request)

# 챗봇 API
def api_chatbot(request: str, doginfo):
    return get_dog_disease_recommendation(request, doginfo)

# 사료간식 추천 API
def api_feed_recommend(request:DogInfoData):
    return feed_recommend(request)
