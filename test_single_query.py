"""
단일 질문 테스트 (Supabase 사용)
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
import os
from dotenv import load_dotenv
from database import db

load_dotenv()

# Gemini LLM 초기화
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY 환경변수가 필요합니다")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=api_key,
    temperature=0,
    convert_system_message_to_human=True
)

# Supabase PostgreSQL Database 연결
engine = db.connect_sql()
sql_database = SQLDatabase(engine=engine, sample_rows_in_table_info=3)

# SQL Agent 생성
agent_executor = create_sql_agent(
    llm=llm,
    db=sql_database,
    agent_type="zero-shot-react-description",
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=5
)

# 단일 질문 테스트
question = "지역별 영상 개수 Top 5를 알려줘"
print(f"\n❓ 질문: {question}")
print("-" * 60)

result = agent_executor.invoke({"input": question})
print(f"\n✅ 답변: {result.get('output', '')}")
