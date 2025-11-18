from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from backend.func.dataclass import *
from backend.func.openai_llm import *
from langchain.agents import create_agent
import os
import requests
from typing import List, Dict, Any
import json

from langchain.tools import tool
import re
class AIMessage:
    def __init__(self, content: Any, additional_kwargs: Optional[Dict] = None, response_metadata: Optional[Dict] = None):
        self.content = content  # 실제 메시지 내용 (dict 형태 가능)
        self.additional_kwargs = additional_kwargs or {}
        self.response_metadata = response_metadata or {}

@tool
def naver_search(query: str, display: int = 5) -> List[Dict]:
    """
    네이버 쇼핑 API를 이용해 강아지 사료/간식 정보를 검색합니다.
    - query: 검색할 키워드
    - display: 반환할 최대 결과 수
    반환값: dict 리스트(title, url, price)
    """
    url = "https://openapi.naver.com/v1/search/shop.json"
    
    headers = {
        "X-Naver-Client-Id": os.getenv("NAVER_CLIENT_ID"),
        "X-Naver-Client-Secret": os.getenv("NAVER_CLIENT_SECRET")
    }
    
    params = {
        "query": query,
        "display": display
    }

    response = requests.get(url, headers=headers, params=params)
    data = response.json()

    if "items" not in data:
        return []
    
    # 필요한 정보만 정제해서 반환
    results = []
    for item in data["items"]:
        results.append({
            "title": item["title"].replace("<b>", "").replace("</b>", ""),
            "link": item["link"],
            "price": item.get("lprice", None)
        })

    return results

tools = [naver_search]

def feed_recommend(dog_info: DogInfoData):
    parser = PydanticOutputParser(pydantic_object=FeedRecommendationData)

    prompt_template = """
    당신은 반려견 영양 전문가입니다.
    제공된 강아지 정보를 참고하여 사료와 간식을 추천하세요.

    강아지 정보:
    - 견종: {breed}
    - 나이: {age}개월
    - 성별: {gender}
    - 몸무게: {weight}kg

    추천 기준:
    - 견종별 특성 및 치아 발달
    - 연령별 식단 적합도
    - 비만 위험 고려

    검색 도구(naver_shop_search)를 적극적으로 사용하여:
    - 제품명 정확성 검증
    - 가격대 비교
    - 평점 및 키워드 확인

    출력 형식:
    - feeds와 snacks 각각 최소 3개씩
    - 각 항목에 아래 정보를 포함
    - name: 제품의 정확한 이름
    - description: 제품 특징, 영양 성분, 어떤 강아지에게 적합한지 전문적으로 설명
    - price: Naver 쇼핑 가격
    - link: 상품 URL

    예시:
    {{
        "feeds": [
            {{
                "name": "로얄캐닌 푸들 어덜트 3kg",
                "description": "소형견 푸들을 위한 고단백 사료. 소화가 용이하며 털 건강과 면역력 강화에 도움을 줍니다. 활동량이 많은 성견에게 적합합니다.",
                "price": "42800",
                "link": "https://smartstore.naver.com/main/products/3448116638"
            }},
            ...
        ],
        "snacks": [
            {{
                "name": "테비사사미 강아지간식 1kg",
                "description": "부드러운 닭가슴살 기반 간식으로, 성장기 강아지나 소화가 예민한 반려견에게 적합. 단백질 함량이 높아 근육 발달에 도움.",
                "price": "9390",
                "link": "https://www.hmall.com/md/pda/itemPtc?ReferCode=429&slitmCd=2217016140&utm_source=naver&utm_medium=cps_pcs&utm_campaign=sale"
            }},
            ...
        ]
    }}
    """

    system_prompt = prompt_template.format(
    breed=dog_info.breed,
    age=dog_info.age,
    gender=dog_info.gender,
    weight=dog_info.weight
    )

    agent = create_agent(model=llm_low,tools=tools,system_prompt=system_prompt)

    result = agent.invoke(dog_info.model_dump())

    # messages에서 마지막 AIMessage 찾기
    ai_message = None
    for msg in result.get("messages", []):

        try:
            if msg.content \
                and "feeds" in msg.content \
                and "snacks" in msg.content:
                ai_message = json.loads(msg.content.strip("```json\n").strip("```"))
        except:
            continue
        
    feeds = ai_message["feeds"] if ai_message else []
    snacks = ai_message["snacks"] if ai_message else []

    return FeedRecommendationData(feeds=feeds,snacks=snacks)

