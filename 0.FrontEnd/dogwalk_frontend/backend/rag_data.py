from pathlib import Path
import json

# LangChain 임포트 (올바른 버전)
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate
from backend.func.cons import *
from backend.func.dataclass import *
from backend.func.openai_llm import *
from langchain_core.chat_history import InMemoryChatMessageHistory 
from langchain_core.runnables.history import RunnableWithMessageHistory 

def create_vectorstore():
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small",chunk_size=10)

    db_dir = "backend/chroma_db_dog_qa"

    vectorstore = None
    # 기존 DB가 있으면 로드
    try:
        if Path(db_dir).exists():
            print(f"기존 {db_dir}에서 로드")
            vectorstore = Chroma(
                persist_directory=db_dir,
                embedding_function=embeddings
            )
        vectorstore.persist()  # 명시적 저장 (선택사항)
        print(f"벡터 스토어 준비 완료")
    except Exception as e:
        print("오류:", e)
    
    return vectorstore

session_store = {}
def get_session_history(session_id: str): 
    """세션 ID별 히스토리 반환 (없으면 생성)""" 
    if session_id not in session_store: 
        session_store[session_id] = InMemoryChatMessageHistory() 
    return session_store[session_id] 

def create_chain():
    vectorstore = create_vectorstore()

    if vectorstore is None: return None

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

    template = """
    너는 반려견의 건강 상담을 제공하는 수의사야. 보호자의 궁금한 점을 해결해줘.

    !준수해야 할 원칙:
    - 사용자가 질문을 하지 않고 단순한 잡담, 인사, 감정 표현 등을 할 경우 RAG(문맥 검색)를 사용하지 말고, 일반적인 반응만 제공한다.
    - 질문이 명확하면 문맥(context)을 활용할 수 있다. 문맥에 정보가 없더라도 일반적인 지식과 경험을 사용하여 답변한다.
    - 문맥을 활용할 경우에는 전문적이고 구체적인 답변을 제공한다. (최소 3문장 이상)
    - 이전 대화(history)가 있을 경우, 이를 기반으로 사용자의 상황이나 맥락을 고려하여 답변한다.

    이전 대화: {history}

    문맥: {context}

    질문: {input}

    강아지 정보: {doginfo}

    답변: 위 지침을 준수하여, 질문에 대해 정확하고 친절하게 한국어로 답변해라.
    - 문맥이 있으면 전문적 답변
    - 문맥이 없으면 RAG는 사용하지 않고 일반 지식 기반 답변 (이전 대화 고려)
    - 질문이 없으면 RAG는 사용하지 않고 일반적인 반응만 제공 (이전 대화 고려)
    - 이전 대화가 있으면 그 내용을 고려
    - 강아지 정보 기반 답변 (이름(name), 나이(age), 견종(breed), 성별(gender))
    """

    prompt = ChatPromptTemplate.from_template(template)

    combine_docs_chain = create_stuff_documents_chain(llm_low, prompt)
    rag_chain = create_retrieval_chain(retriever, combine_docs_chain)

    rag_with_memory = RunnableWithMessageHistory( rag_chain, 
                                                get_session_history, 
                                                input_messages_key="input", # 입력 필드명 
                                                history_messages_key="history", # 저장될 히스토리 필드명 
                                                output_messages_key="answer" # 응답 필드명 
                                                ) 
    return rag_with_memory
    
llm_instance = None
def get_dog_disease_recommendation(question: str, doginfo, session_id: str = "user"):
    """강아지 질병"""
    global llm_instance
    if llm_instance is None:
        llm_instance = create_chain()

    try:
        result = llm_instance.invoke({"input": question, "doginfo": json.dumps(doginfo, ensure_ascii=False)},
                                    config={"configurable": {"session_id": session_id}})
        return result.get("answer", "죄송합니다, 답변을 생성할 수 없습니다.")
    except Exception as e:
        print("LLM 호출 실패:", e)
        return "죄송합니다, 일시적인 오류가 발생했습니다."


