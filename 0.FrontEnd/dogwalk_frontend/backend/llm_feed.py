import os
import json
import requests
import streamlit as st
from backend.func.dataclass import *
from backend.func.openai_llm import *
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor
import time

def naver_search(query: str, display: int = 3) -> List[Dict]:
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
    start = time.time()

    with ThreadPoolExecutor() as executor:
        future_feeds = executor.submit(naver_search, "강아지 사료 추천", 1)
        future_snacks = executor.submit(naver_search, "강아지 간식 추천", 1)
        
        feeds_message = future_feeds.result()
        snacks_message = future_snacks.result()

    search_results = {
        "feeds": [{"title": f["title"]} for f in feeds_message],
        "snacks": [{"title": s["title"]} for s in snacks_message]
    }

    prompt_template = """
    당신은 반려견 영양 전문가입니다.
    다음 강아지 정보로 사료(feeds)와 간식(snacks)을 추천하세요.

    강아지 정보:
    - 견종: {breed}
    - 나이: {age}개월
    - 몸무게: {weight}kg

    검색 결과:
    {search_results}

    출력:
    - 각 제품에 description만 포함, 제품 특징, 영양 성분, 어떤 강아지에게 적합한지 전문적으로 설명
    - 다른 텍스트, 설명, 인사말 금지
    - 각 제품의 title은 참고만, description에 title의 단어를 어떤 포함하지 말 것
    - 문장형 (2~3문장)
    예시: *반드시 json 형식 출력*
    {{
        "feeds": [{{"description": "사료 설명"}}],
        "snacks": [{{"description": "간식 설명"}}]
    }}
    """

    system_prompt = prompt_template.format(
    breed=dog_info.breed,
    age=dog_info.age,
    weight=dog_info.weight,
    search_results=json.dumps(search_results, ensure_ascii=False)
    )

    result = llm_very_low.invoke(system_prompt)
    try:
        description = json.loads(result.content+"}")
    except json.JSONDecodeError:
        empty_list = [{"description": ""} for _ in range(len(feeds_message))]
        description = {"feeds": empty_list, "snacks": empty_list}


    feeds: List[FeedData] = [
    FeedData(
        title=item["title"],
        description= desc["description"],
        price=int(item["price"]), 
        link=item["link"],
        image=item["image"]
    )
    for item, desc in zip(feeds_message, description["feeds"])]

    snacks: List[FeedData] = [
    FeedData(
        title=item["title"],
        description= desc["description"], 
        price=int(item["price"]),
        link=item["link"],
        image=item["image"]
    )
    for item, desc in zip(snacks_message, description["snacks"])]
    end = time.time()
    print(f"실행 시간: {end - start:.2f}초")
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