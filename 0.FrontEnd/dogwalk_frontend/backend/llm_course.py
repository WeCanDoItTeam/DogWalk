import json
import time

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, PydanticOutputParser
from backend.func.cons import *
from backend.func.dataclass import *
from backend.func.openai_llm import *
from backend.func.redis_connect import *

def course_recommend(request: CourseRcommendRequest):
    walk = walk_recommend(request.dog_info)
    poi = poi_recommend(walk, request.user_pos)
    result = title_recommend(poi)
    return result

# 1. LLM 산책 시간과 강도 설정
# 입력: 강아지 정보(json), 사용자 위치(위도,경도)
# 출력: 추천 산책 시간, 강도(1~3)
def walk_recommend(dog_info: DogInfoData):
    prompt_template = """
    당신은 강아지 훈련사입니다.
    다음 강아지 정보를 참고하여 권장 산책 시간과 강도를 추천해주세요.
    - 강아지 종류: {breed}
    - 나이: {age}개월
    - 성별: {gender} (0=수컷, 1=암컷)
    - 몸무게: {weight}kg 
    
    intensity 기준:
    - 견종 평균 몸무게와 비교, 비만 시 활동량 낮춤
    1 = 활동량 적음 (<20분) 
    2 = 활동량 중간 (<60분)
    3 = 활동량 많음 (60분<)
    위를 기준으로 intensity 설정하세요.
    
    출력은 반드시 JSON 형식으로, duration_min(분), intensity(1~3)만 포함하세요.
    {{
        "duration_min": int,
        "intensity": int
    }}
    """
    prompt = ChatPromptTemplate.from_template(prompt_template)
    parser = PydanticOutputParser(pydantic_object=WalkRecommendationData)

    chain = prompt | llm_low | parser

    input_data = dog_info.model_dump()
    result = chain.invoke(input_data)
    print("1. walk_recommend : ", result)
    return result

# 2. 산책시간 기반 반경 계산 (시속 사람기준 0.4)
# - 사용자 위도경도 기준 반경으로 해당 범위 계산 
# - 해당 강도 이하 난이도 찾도록 검색
# - Redis에서 해당되는 범위 POI가져오기
# - llm 선별
# 입력: 추천 산책 시간(분), 강도(1~3)
# 출력: POI N개
def poi_recommend(walk_data:WalkRecommendationData, user_pos:UserPosData):
    max_level = walk_data.intensity # 산책 강도
    speed_kmh = 4 # 속도 (성인 기준 평균 속도 4km/h)
    radius = min(2,speed_kmh * (walk_data.duration_min / 60)) # 최대 이동 거리 계산 (최대 반경 2km 제한)
    
    categories = [GEO_WALK, GEO_CULTURE, GEO_EAT]
    filtered_values = []

    try:
        r = get_redis()

        for cat in categories:
            nearby = r.georadius(cat, user_pos.user_lon, user_pos.user_lat, radius, unit="km")
            if nearby:
                filtered_values.extend([r.hgetall(v) for v in nearby if int(r.hgetall(v).get('lvl', 99)) <= max_level])

    except redis.ConnectionError as e:
        print("Redis 서버 연결 실패:", e)
        # 필요 시 fallback 처리
    except redis.TimeoutError as e:
        print("Redis 명령 수행 중 타임아웃 발생:", e)
        # 재시도 또는 fallback 처리
    except Exception as e:
        print("Redis 처리 중 기타 예외:", e)

    prompt_template = """
    당신은 반려견과 함께 산책 겸 나들이를 계획하는 사람입니다.
    각 장소는 카테고리(category), 이름(place_nm), 난이도(lvl) 등의 정보를 포함합니다.

    목표: 아래 조건을 고려하여 반려견과 함께 가기 좋은 장소 3곳을 선택하세요.
    - lvl 값이 낮을수록 초보자에게 쉬운 코스입니다.
    - category 값이 다양할수록 좋습니다 (walk, culture, eat 등).

    출력에는 반드시 아래 필드만 포함하세요:
    - category
    - place_nm
    - latitude
    - longitude
    - land_address
    - cours_dc

    입력 데이터 (JSON 리스트 형식): {filtered_values}

    출력은 반드시 JSON 형식으로, 데이터를 변경하지 않고, 선택한 3개의 장소를 아래 구조로 반환하세요:
    {{ 'poi':
        [
            {{
                "category": str,
                "place_nm": str,
                "latitude": float,
                "longitude": float,
                "land_address": str,
                "cours_dc": str
            }},
            ...
        ]
    }}
    """
    prompt = ChatPromptTemplate.from_template(prompt_template)
    parser = PydanticOutputParser(pydantic_object=POIData_List)

    chain = prompt | llm_low | parser
    input_data = {"filtered_values": filtered_values}
    poi_recommendation = chain.invoke(input_data)
    
    result = POIRecommendationData(radius=radius, poi=poi_recommendation.poi)
    print("2. poi_recommend : ", result)
    return result

# 3. POI에 대한 짧은 제목
# 입력: POI N개
# 출력: 반경, {POI, 각 소개글}
def title_recommend(poi_data:POIRecommendationData):
    prompt_template = """
        당신은 반려견과 함께 나들이할 장소를 소개하는 작가입니다.
        아래는 장소 정보 데이터입니다.
        각 장소의 'place_nm', 'category', 그리고 'cours_dc'(있을 경우)를 참고하여
        짧고 자연스러운 소개 문장(poi_title)을 작성하세요.

        **주의**:
        - 'place_nm'은 **출력 문장에서 반드시 제외**해야 합니다. 

        - 문체: 따뜻하고 자연스럽게
        - 길이: 1문장 (15자 내외)
        - 예시:
            - "도심 속 반려견 산책 명소"
            - "완만한 코스로 편히 걷는 산책길"

        입력 데이터(JSON 리스트): {poi_data}

        **출력 형식** (JSON 문자열 리스트), 반드시 아래 구조로 반환하세요:
        [
            "도심 속 반려견 산책 명소",
            "문화 공연을 즐길 수 있는 핫플",
            "휴식하기 좋은 펫프렌들리 카페"
        ]
    """

    prompt = ChatPromptTemplate.from_template(prompt_template)
    parser = StrOutputParser()

    chain = prompt | llm_high | parser

    input_data = {"poi_data": json.dumps([{"category": p.category, "place_nm": p.place_nm} for p in poi_data.poi])}
    title_list = json.loads(chain.invoke(input_data))

    for base, new_title in zip(poi_data.poi, title_list):
        base.poi_title = new_title  # title만 업데이트
    
    print("3. title_recommend : ", poi_data)
    return poi_data # 제목만 업데이트 해서 반환


#=========== [ 테스트 코드 (차후 삭제) ] =============

# start = time.time()
# print("🚀 실행 시작")

# dog = DogInfoData(age=3, breed="보더콜리",gender=0,weight=4.2)
# user = UserPosData(user_lat=37.2498756, user_lon=127.0080277)
# data = CourseRcommendRequest(dog_info=dog, user_pos=user)
# result = course_recommend(data)

# poi = POIPLaceViewRequest(category=POI_CULTURE, radius=2, user_pos=UserPosData(user_lat=37.2498756, user_lon=127.1180277))
# result = poi_placeview(poi)

# print("## result : ", result)

# end = time.time()
# print(f"✅ 실행 완료 (총 {end - start:.2f}초 소요)")
