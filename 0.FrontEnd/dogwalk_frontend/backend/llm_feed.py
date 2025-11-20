import os
import json
import requests
import streamlit as st
from backend.func.dataclass import *
from backend.func.openai_llm import *
from typing import List, Dict
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from langchain_core.messages.tool import ToolMessage


@tool
def naver_search(query: str, display: int = 5) -> List[Dict]:
    """
    네이버 쇼핑 API를 이용해 강아지 사료/간식 정보를 검색합니다.
    - query: 검색할 키워드
    - display: 반환할 최대 결과 수
    반환값: dict 리스트(title, url, price, image)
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
            "price": item.get("lprice", None),
            "image": item.get("image")
        })

    return results

tools = [naver_search]

def feed_recommend(dog_info: DogInfoData):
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

    검색 도구(naver_search)를 사용하여:
    1. 첫 번째 ToolMessage: 반드시 feeds(사료) 관련 검색 결과만 JSON 형식으로 출력
    2. 두 번째 ToolMessage: 반드시 snacks(간식) 관련 검색 결과만 JSON 형식으로 출력

    ToolMessage 출력 형식:
    - ToolMessage 2개로 고정
    - feeds_message 예시:
    [
        {{"title": "강아지 사료 1", "link": "...", "price": 10000, "image": "..."}},
        ...
    ]
    - snacks_message 예시:
    [
        {{"title": "강아지 간식 1", "link": "...", "price": 5000, "image": "..."}},
        ...
    ]

    AIMessage 출력 형식:
    - feeds와 snacks 각각 3개씩
    - 각 항목에 아래 정보를 포함 (description만 출력)
    - description: 제품 특징, 영양 성분, 어떤 강아지에게 적합한지 전문적으로 설명
    AIMessage 예시: *반드시 JSON 형식으로 출력*
    {{
        "feeds": [
            {{
                "description": "소형견 푸들을 위한 고단백 사료. 소화가 용이하며 털 건강과 면역력 강화에 도움을 줍니다. 활동량이 많은 성견에게 적합합니다.",
            }},
            ...
        ],
        "snacks": [
            {{
                "description": "부드러운 닭가슴살 기반 간식으로, 성장기 강아지나 소화가 예민한 반려견에게 적합. 단백질 함량이 높아 근육 발달에 도움.",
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

    messages = result.get("messages", [])

    # ToolMessage만 필터링
    tool_messages = [msg for msg in messages if isinstance(msg, ToolMessage)]
    ai_messages = [msg for msg in messages if isinstance(msg, AIMessage)]

    print("::::: tool_messages[0].content : ",tool_messages[0].content)
    
    feeds_message = json.loads(tool_messages[0].content)
    snacks_message = json.loads(tool_messages[1].content)
    description_message = json.loads(ai_messages[1].content)

    if feeds_message is None or snacks_message is None or description_message is None:
        print("ERROR :: LLM에서 데이터를 추출하지 못했습니다.")
        print(f"ERROR :: {result}")
        return None

    feeds: List[FeedData] = [
    FeedData(
        title=item["title"],
        description= description["description"],
        price=int(item["price"]), 
        link=item["link"],
        image=item["image"]
    )
    for item, description in zip(feeds_message, description_message["feeds"])]

    snacks: List[FeedData] = [
    FeedData(
        title=item["title"],
        description= description["description"], 
        price=int(item["price"]),
        link=item["link"],
        image=item["image"]
    )
    for item, description in zip(snacks_message, description_message["snacks"])]

    return FeedRecommendationData(feeds=feeds, snacks=snacks)


def product_card(name, desc, price, link, img):
    st.markdown(
        f"""
        <div style="border:1px solid #ddd; border-radius:12px; padding:14px; margin-bottom:10px;">
            <a href="{link}" target="_blank" style="text-decoration:none; color:#000;">
                <img src="{img}" width="120" style="border-radius:8px; float:left; margin-right:14px;" />
                <h4 style="margin:0;">{name}</h4>
                <p style="margin:4px 0; font-size:14px;">{desc}</p>
                <b style="color:#008000;">{format(price, ',')}원</b>
            </a>
            <div style="clear:both;"></div>
        </div>
        """,
        unsafe_allow_html=True
    )

# product_card(
#     name="닭가슴살 네츄럴 4kg + 덴탈껌 정품증정",
#     desc="소형견을 위한 고단백 저지방 사료, 털과 면역력 강화에 도움",
#     price=19900,
#     link="https://smartstore.naver.com/main/products/11647514172",
#     img="https://example.com/sample.jpg"
# )