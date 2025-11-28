"""
하이브리드 에이전트 - SQL + Vector 검색 통합
경영진 질문에 최적화된 라우팅 로직
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from agent import CustomStatisticsAgent
from vector_agent import VectorSearchAgent
from config import settings
from enum import Enum
from typing import Optional
import re


class QueryType(Enum):
    """쿼리 유형 분류"""
    SQL = "sql"              # 통계, 집계, 수치 질문
    VECTOR = "vector"        # 의미 검색, 유사 콘텐츠 찾기
    HYBRID = "hybrid"        # 복합 질문 (통계 + 의미)


class HybridStatisticsAgent:
    """SQL과 벡터 검색을 결합한 하이브리드 에이전트"""

    # SQL 쿼리 키워드 (통계/집계 관련)
    SQL_KEYWORDS = [
        "몇 개", "몇개", "개수", "수량", "총", "전체",
        "평균", "합계", "최대", "최소", "비율", "비중", "분포",
        "성장률", "증가", "감소", "추이", "트렌드",
        "상위", "하위", "top", "bottom", "랭킹", "순위",
        "월별", "일별", "기간", "언제",
        "지역별", "국가별", "포맷별", "유형별",
        "ER", "engagement", "조회수", "views"
    ]

    # 벡터 검색 키워드 (의미/유사도 관련)
    VECTOR_KEYWORDS = [
        "찾아", "검색", "비슷한", "유사한", "관련된",
        "어떤 영상", "어떤 콘텐츠", "예시", "사례",
        "레시피", "조리법", "먹는 방법",
        "반응", "리액션", "표정", "고통",
        "치즈", "우유", "계란", "토핑",  # 재료 관련
        "챌린지", "도전", "시식",
        "밈", "유머", "재미있는"
    ]

    def __init__(self):
        """에이전트 초기화"""
        self.sql_agent = None
        self.vector_agent = None
        self.router_llm = None
        self._initialize()

    def _initialize(self):
        """SQL 에이전트와 벡터 에이전트 초기화"""
        # SQL 에이전트 (기존)
        self.sql_agent = CustomStatisticsAgent()

        # 벡터 검색 에이전트
        self.vector_agent = VectorSearchAgent()

        # 라우터용 LLM (가벼운 모델)
        self.router_llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=settings.google_api_key,
            temperature=0
        )

    def classify_query(self, question: str) -> QueryType:
        """
        질문 유형 분류 (규칙 기반 + LLM 폴백)

        Args:
            question: 사용자 질문

        Returns:
            QueryType (SQL, VECTOR, HYBRID)
        """
        question_lower = question.lower()

        # 1. 키워드 기반 빠른 분류
        sql_score = sum(1 for kw in self.SQL_KEYWORDS if kw in question_lower)
        vector_score = sum(1 for kw in self.VECTOR_KEYWORDS if kw in question_lower)

        # 명확한 경우 빠른 반환
        if sql_score >= 2 and vector_score == 0:
            return QueryType.SQL
        if vector_score >= 2 and sql_score == 0:
            return QueryType.VECTOR
        if sql_score >= 1 and vector_score >= 1:
            return QueryType.HYBRID

        # 2. 애매한 경우 LLM으로 분류
        return self._classify_with_llm(question)

    def _classify_with_llm(self, question: str) -> QueryType:
        """LLM을 사용한 쿼리 분류"""
        prompt = f"""다음 질문을 분류해주세요.

질문: {question}

분류 기준:
- SQL: 통계, 수치, 집계, 비율, 추이 등 정량적 분석 질문
- VECTOR: 특정 콘텐츠 검색, 유사 영상 찾기, 의미 기반 검색
- HYBRID: 통계와 콘텐츠 검색이 모두 필요한 복합 질문

한 단어로만 답하세요: SQL, VECTOR, 또는 HYBRID"""

        try:
            response = self.router_llm.invoke(prompt)
            result = response.content.strip().upper()

            if "HYBRID" in result:
                return QueryType.HYBRID
            elif "VECTOR" in result:
                return QueryType.VECTOR
            else:
                return QueryType.SQL
        except Exception:
            # 실패 시 기본값
            return QueryType.SQL

    def query(self, question: str) -> dict:
        """
        질문 처리 (자동 라우팅)

        Args:
            question: 사용자 질문

        Returns:
            처리 결과
        """
        # 1. 질문 유형 분류
        query_type = self.classify_query(question)

        # 2. 유형별 처리
        if query_type == QueryType.SQL:
            return self._handle_sql_query(question)
        elif query_type == QueryType.VECTOR:
            return self._handle_vector_query(question)
        else:  # HYBRID
            return self._handle_hybrid_query(question)

    def _handle_sql_query(self, question: str) -> dict:
        """SQL 쿼리 처리"""
        result = self.sql_agent.query(question)
        result["query_type"] = "sql"
        return result

    def _handle_vector_query(self, question: str) -> dict:
        """벡터 검색 처리"""
        # 필터 조건 추출 (선택적)
        filters = self._extract_filters(question)

        result = self.vector_agent.search_similar_videos(
            query=question,
            k=10,
            **filters
        )
        result["query_type"] = "vector"

        # 결과를 자연어로 요약
        if result.get("results"):
            result["summary"] = self._summarize_vector_results(question, result["results"])

        return result

    def _handle_hybrid_query(self, question: str) -> dict:
        """하이브리드 쿼리 처리 (SQL + Vector)"""
        # 1. SQL로 통계 정보 가져오기
        sql_result = self.sql_agent.query(question)

        # 2. Vector로 관련 콘텐츠 검색
        vector_result = self.vector_agent.search_similar_videos(
            query=question,
            k=5
        )

        # 3. 결과 병합
        return {
            "success": True,
            "query_type": "hybrid",
            "question": question,
            "statistics": sql_result.get("answer", ""),
            "related_content": vector_result.get("results", []),
            "answer": self._merge_results(question, sql_result, vector_result)
        }

    def _extract_filters(self, question: str) -> dict:
        """질문에서 필터 조건 추출"""
        filters = {}

        # 지역 필터
        regions = {
            "미국": "US", "북미": "US",
            "한국": "KR", "일본": "JP",
            "동남아": "SEA", "유럽": "EU"
        }
        for kr, code in regions.items():
            if kr in question:
                filters["region"] = code
                break

        # 조회수 필터
        if "바이럴" in question or "인기" in question:
            filters["min_views"] = 100000
        if "100만" in question or "밀리언" in question:
            filters["min_views"] = 1000000

        # 포맷 필터
        formats = ["챌린지", "리뷰", "먹방", "레시피", "POV", "밈"]
        for fmt in formats:
            if fmt in question:
                filters["format_type"] = fmt
                break

        return filters

    def _summarize_vector_results(self, question: str, results: list) -> str:
        """벡터 검색 결과를 자연어로 요약"""
        if not results:
            return "관련 콘텐츠를 찾지 못했습니다."

        prompt = f"""다음 검색 결과를 바탕으로 질문에 답변해주세요.

질문: {question}

검색된 영상들:
{self._format_results_for_summary(results[:5])}

간결하고 인사이트 있는 답변을 작성하세요."""

        try:
            response = self.router_llm.invoke(prompt)
            return response.content
        except Exception:
            return f"{len(results)}개의 관련 콘텐츠를 찾았습니다."

    def _format_results_for_summary(self, results: list) -> str:
        """결과를 요약용 텍스트로 포맷"""
        lines = []
        for i, r in enumerate(results, 1):
            meta = r.get("metadata", {})
            lines.append(
                f"{i}. {r.get('content', '')[:100]}... "
                f"(조회수: {meta.get('views', 'N/A')}, "
                f"지역: {meta.get('region', 'N/A')})"
            )
        return "\n".join(lines)

    def _merge_results(self, question: str, sql_result: dict, vector_result: dict) -> str:
        """SQL과 Vector 결과 병합하여 답변 생성"""
        prompt = f"""다음 정보를 바탕으로 질문에 종합적으로 답변해주세요.

질문: {question}

[통계 분석 결과]
{sql_result.get('answer', '통계 정보 없음')}

[관련 콘텐츠]
{self._format_results_for_summary(vector_result.get('results', [])[:3])}

통계와 실제 콘텐츠를 연결하여 인사이트를 제공하세요."""

        try:
            response = self.router_llm.invoke(prompt)
            return response.content
        except Exception:
            return sql_result.get("answer", "결과를 생성할 수 없습니다.")


# 경영진 질문 예시 및 라우팅 테스트
EXECUTIVE_QUESTIONS = {
    QueryType.SQL: [
        "전체 12,000개 영상에서 월별 조회수 성장률 추이는?",
        "조회수 상위 1%의 크리에이터 팔로워 수 분포는?",
        "나노·마이크로 크리에이터(1k~50k) 비중은?",
        "북미, 동남아, 유럽 등 주요 국가별 분포는?",
        "상위 크리에이터 Top100의 평균 ER은?",
    ],
    QueryType.VECTOR: [
        "치즈를 추가한 레시피 영상을 찾아줘",
        "고통스러운 반응을 보이는 영상 예시",
        "까르보 해킹 관련 콘텐츠",
        "밀크 핵 레시피가 포함된 영상",
    ],
    QueryType.HYBRID: [
        "레시피 변형 영상이 일반 챌린지보다 바이럴 성공률이 높은가?",
        "치즈 추가 레시피의 평균 조회수와 대표 사례는?",
        "동남아 시장에서 인기 있는 콘텐츠 유형과 예시",
    ]
}
