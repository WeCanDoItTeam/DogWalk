from pathlib import Path

# LangChain 임포트 (올바른 버전)
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate
from backend.func.cons import *
from backend.func.dataclass import *
from backend.func.openai_llm import *
from backend.func.redis_connect import *
import os

def rag_data():
    # ============================================================================
    # 3단계: 임베딩 및 벡터 스토어 생성
    # ============================================================================
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small",chunk_size=10)

    #db_dir = "backend/chroma_db_dog_qa"

    # 현재 파일의 디렉토리
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 같은 레벨의 db 폴더 경로
    db_dir = os.path.join(current_dir, 'chroma_db_dog_qa')

    print("chroma_db_dog_qa의 경로"+db_dir)  # db 폴더의 절대 경로 출력
    # 기존 DB가 있으면 로드
    if Path(db_dir).exists():
        print(f"기존 {db_dir}에서 로드")
        vectorstore = Chroma(
            persist_directory=db_dir,
            embedding_function=embeddings
        )

    vectorstore.persist()  # 명시적 저장 (선택사항)
    print(f"벡터 스토어 준비 완료")

    # ============================================================================
    # 4단계: Retriever 설정
    # ============================================================================
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

    # ============================================================================
    # 5단계: LLM 및 프롬프트 설정
    # ============================================================================
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # 강아지 질병 프롬프트 템플릿
    template = """너는 반려견의 건강 상담을 제공하는 수의사야. 보호자의 궁금한 점을 해결해줘.
    다음 문맥을 사용하여 질문에 답하세요. 문맥에서 답을 찾을 수 없다면, 모른다고 말하세요.

    문맥:
    {context}

    질문: {input}

    답변: 위의 문맥을 바탕으로 질문에 대해 자세하고 정확한 답변을 한국어로 제공해주세요."""

    prompt = ChatPromptTemplate.from_template(template)

    # ============================================================================
    # 6단계: RAG 체인 구성 (최신 방식)
    # ============================================================================
    # 방법 1: create_stuff_documents_chain + create_retrieval_chain 사용
    combine_docs_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, combine_docs_chain)

    # ============================================================================
    # 7단계: 질의 및 응답
    # ============================================================================
    def get_dog_disease_recommendation(question: str):
        """강아지 질병"""
        result = rag_chain.invoke({"input": question})
        return result["answer"]

    # 테스트
    # if __name__ == "__main__":
    #     # 질문 예시
    #     queries = [
    #         "강아지의 눈에 충혈이 조금 있습니다. 무슨 질환이 의심되나요? 생활에서 주의할 점도 알려주세요."
    #     ]
        
    #     for query in queries:
    #         print(f"\n질문: {query}")
    #         answer = get_dog_disease_recommendation(query)
    #         print(f"답변: {answer}\n")
if __name__ == "__main__":
    rag_data()
    