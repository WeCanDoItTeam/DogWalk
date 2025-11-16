import os
from langchain_openai import ChatOpenAI
from cons import *


#======== [ OpenAI ] ========

# Open API Key 불러오기
openai_api_key = os.getenv("OPENAI_API_KEY")
if not openai_api_key:
    raise ValueError("OPENAI_API_KEY가 설정되지 않았습니다.")

# LLM 가져오기
llm_low = ChatOpenAI(model=MODEL_GPT_4O_MINI, temperature=0, openai_api_key=openai_api_key)
llm_high = ChatOpenAI(model=MODEL_GPT_4, temperature=0, openai_api_key=openai_api_key)