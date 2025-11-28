"""
LangChain SQL Agent - Gemini를 사용한 통계 쿼리 에이전트
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain.agents.agent_types import AgentType
from langchain.agents import AgentExecutor
from config import settings
from database import db


class StatisticsAgent:
    """통계 쿼리를 위한 AI 에이전트"""

    def __init__(self, model_name: str = "gemini-1.5-pro"):
        """
        Args:
            model_name: 사용할 Gemini 모델 (기본: gemini-1.5-pro)
        """
        self.model_name = model_name
        self.llm = None
        self.sql_database = None
        self.agent_executor = None
        self._initialize()

    def _initialize(self):
        """LLM 및 SQL Agent 초기화"""
        # Gemini LLM 초기화
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=settings.google_api_key,
            temperature=0,
            convert_system_message_to_human=True
        )

        # SQL Database 래퍼 초기화
        engine = db.connect_sql()
        self.sql_database = SQLDatabase(
            engine=engine,
            sample_rows_in_table_info=3
        )

        # SQL Agent 생성
        self.agent_executor = create_sql_agent(
            llm=self.llm,
            db=self.sql_database,
            agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10
        )

    def query(self, question: str) -> dict:
        """
        자연어 질문을 받아 SQL 쿼리를 생성하고 결과 반환

        Args:
            question: 사용자의 자연어 질문

        Returns:
            dict: 쿼리 결과와 메타데이터
        """
        try:
            result = self.agent_executor.invoke({"input": question})

            return {
                "success": True,
                "question": question,
                "answer": result.get("output", ""),
                "intermediate_steps": result.get("intermediate_steps", [])
            }

        except Exception as e:
            return {
                "success": False,
                "question": question,
                "error": str(e)
            }

    def get_available_tables(self) -> list[str]:
        """사용 가능한 테이블 목록 반환"""
        return db.get_table_names()

    def get_table_schema(self, table_name: str) -> str:
        """특정 테이블의 스키마 정보 반환"""
        return self.sql_database.get_table_info([table_name])


class CustomStatisticsAgent(StatisticsAgent):
    """커스텀 프롬프트를 사용하는 통계 에이전트"""

    def __init__(self, model_name: str = "gemini-1.5-pro", custom_prefix: str = None):
        """
        Args:
            model_name: 사용할 Gemini 모델
            custom_prefix: 커스텀 시스템 프롬프트
        """
        self.custom_prefix = custom_prefix or self._get_korean_prefix()
        super().__init__(model_name)

    def _get_korean_prefix(self) -> str:
        """한국어 통계 분석을 위한 커스텀 프롬프트"""
        return """당신은 통계 데이터 분석 전문가입니다.
사용자의 질문을 이해하고 적절한 SQL 쿼리를 생성하여 결과를 제공합니다.

다음 지침을 따르세요:
1. 사용자의 질문을 정확히 이해합니다
2. 필요한 테이블과 컬럼을 파악합니다
3. 효율적인 SQL 쿼리를 작성합니다
4. 결과를 명확하고 이해하기 쉽게 설명합니다
5. 시계열 데이터의 경우 날짜/시간 기준으로 정렬합니다
6. 집계 함수(SUM, AVG, COUNT 등)를 적절히 활용합니다
7. 결과는 한국어로 설명합니다

## 차트 시각화 가이드

질문의 성격에 따라 적절한 차트 타입을 추천하세요:

**파이 차트가 적합한 경우:**
- 비율, 비중, 분포를 물어볼 때
- 전체 중 각 부분이 차지하는 비율
- 예: "포맷별 비중", "지역별 분포"
- 데이터: [{"name": "카테고리", "value": 비율%}]

**막대 차트가 적합한 경우:**
- 개수, 수량을 비교할 때
- Top N, 순위 비교
- 시계열 데이터 (월별, 일별)
- 예: "조회수 밴드별 개수", "월별 조회수"
- 데이터: [{"name": "항목", "value": 수치}]

**차트 없이 텍스트만 적합한 경우:**
- 단순 숫자 하나 (평균, 총합, 개수)
- 예: "전체 개수는?", "평균 조회수는?"

답변할 때 차트가 필요하다고 판단되면 데이터를 구조화하여 제공하세요.

사용 가능한 도구를 활용하여 정확한 답변을 제공하세요."""

    def _initialize(self):
        """커스텀 프롬프트로 Agent 초기화"""
        # Gemini LLM 초기화
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=settings.google_api_key,
            temperature=0,
            convert_system_message_to_human=True
        )

        # SQL Database 래퍼 초기화
        engine = db.connect_sql()
        self.sql_database = SQLDatabase(
            engine=engine,
            sample_rows_in_table_info=3
        )

        # 커스텀 프롬프트로 SQL Agent 생성
        self.agent_executor = create_sql_agent(
            llm=self.llm,
            db=self.sql_database,
            agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10,
            prefix=self.custom_prefix
        )
